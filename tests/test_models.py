import numpy as np
import pandas as pd

from src.models import attendance, needs
from src.synthetic import attendance as sim_attendance
from src.synthetic import demand, history, rules
from tests.test_synthetic import HOY, _eventos, _indicadores


def _tabla_afluencia(n=500):
    ev = _eventos(n)
    ocup = sim_attendance.generate_attendance(ev, _indicadores())
    ev["p_pago"] = 0.1
    return attendance.build_features(ev, ocup, _indicadores())


def test_afluencia_mejora_a_la_linea_base_y_da_probabilidades_validas():
    _, pred, met = attendance.train(_tabla_afluencia())
    assert met["r2_validacion"] > met["r2_base_media_por_grupo"]
    assert pred["prob_llenarse"].between(0, 1).all() and pred["ocupacion_prevista_pct"].between(0, 100).all()
    assert set(pred["nivel"]) <= {"alta", "media", "baja"}


def _entorno_necesidades():
    ind = _indicadores()
    ev = _eventos(300)
    hist = history.generate_history(ev, pd.Index(ind["cod_barrio"]), HOY)
    return ind, ev, demand.generate_demand(ind), hist


def test_necesidades_el_total_de_la_ciudad_se_reparte_entero():
    ind, _, dem, hist = _entorno_necesidades()
    modelo, grid, met = needs.train(ind, dem, hist)
    por_tipo = grid.groupby(["grupo", "mes"])["corresponden"].sum()
    totales = needs.monthly_totals(hist).set_index(["grupo", "mes"])["total_ciudad"].reindex(por_tipo.index).dropna()
    np.testing.assert_allclose(por_tipo.reindex(totales.index), totales, rtol=1e-6)
    assert 0.8 < met["elasticidad_poblacion"] < 1.2  # con solo 3 barrios; con los 131 reales sale 0,999


def test_escenario_de_poblacion_escala_las_necesidades():
    ind, _, dem, hist = _entorno_necesidades()
    modelo, _, met = needs.train(ind, dem, hist)
    renta = tuple(met["_renta_media_std"])
    base = needs.predict(modelo, ind, renta)
    mas = needs.predict(modelo, needs.escenario_poblacion(ind, 101, "pob_0_14", 20), renta)
    filtro = lambda d: d[(d["cod_barrio"] == 101) & (d["tramo"] == "pob_0_14")]["corresponden"].sum()
    assert 1.15 < filtro(mas) / filtro(base) < 1.25


def test_brecha_suma_cero_por_tipo():
    ind, ev, dem, hist = _entorno_necesidades()
    modelo, _, met = needs.train(ind, dem, hist)
    ev = ev.assign(fecha_fin=ev["fecha_inicio"])
    brecha = needs.gap_with_real(needs.predict(modelo, ind, tuple(met["_renta_media_std"])), ev, HOY)
    assert np.allclose(brecha.groupby("grupo")["brecha"].sum(), 0, atol=0.1)
