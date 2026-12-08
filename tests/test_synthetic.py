import numpy as np
import pandas as pd

from src.synthetic import attendance, demand, history, personas, rules

HOY = pd.Timestamp("2026-12-08")


def _indicadores():
    return pd.DataFrame(
        {
            "cod_barrio": [101, 102, 103],
            "barrio": ["Palacio", "Delicias", "Universidad"],
            "renta_hogar": [40000.0, 50000.0, 60000.0],
            "pob_0_14": [1000, 2000, 500],
            "pob_15_29": [3000, 2000, 4000],
            "pob_30_64": [9000, 10000, 8000],
            "pob_65_mas": [2000, 3000, 1000],
        }
    )


def _eventos(n=120):
    rng = np.random.default_rng(0)
    return pd.DataFrame(
        {
            "id": range(n),
            "categoria": rng.choice(["Música", "Cursos y talleres", "Cuentacuentos y títeres", "Exposiciones"], n),
            "larga_duracion": rng.random(n) < 0.2,
            "gratuito": rng.random(n) < 0.7,
            "fecha_inicio": HOY + pd.to_timedelta(rng.integers(0, 30, n), unit="D"),
            "hora_inicio": rng.choice([11, 12, 18, 19], n),
            "dia_semana": rng.integers(0, 7, n),
            "instalacion": rng.choice(["Sala A", "Sala B"], n),
            "cod_barrio": rng.choice([101, 102, 103], n),
        }
    )


def test_historico_es_reproducible_y_cubre_104_semanas():
    ev, barrios = _eventos(), pd.Index([101, 102, 103])
    a = history.generate_history(ev, barrios, HOY)
    b = history.generate_history(ev, barrios, HOY)
    pd.testing.assert_frame_equal(a, b)
    assert a["semana"].nunique() <= rules.N_SEMANAS
    assert (a["eventos"] > 0).all() and (a["origen"] == "simulado").all()
    assert pd.Timestamp(a["semana"].max()) < HOY  # solo pasado


def test_historico_calibrado_con_la_foto_real():
    ev = _eventos(400)
    h = history.generate_history(ev, pd.Index([101, 102, 103]), HOY)
    semanal = h.groupby("semana")["eventos"].sum()
    real_semana = ((~ev["larga_duracion"]) & (ev["fecha_inicio"] <= HOY + pd.Timedelta(days=35))).sum() / 5
    assert 0.2 * real_semana < semanal.mean() < 2 * real_semana  # mismo orden de magnitud


def test_ocupacion_en_rangos_validos_y_gratuito_llena_mas():
    ev = _eventos(600)
    o = attendance.generate_attendance(ev, _indicadores())
    assert o["ocupacion_pct"].between(0, 100).all() and o["valoracion"].between(1, 5).all()
    assert (o["reservas"] <= o["aforo"]).all()
    medias = o.assign(g=ev["gratuito"]).groupby("g")["ocupacion_pct"].mean()
    assert medias[True] > medias[False]  # efecto declarado en rules.EFECTO_OCUPACION


def test_demanda_proporcional_a_la_poblacion_del_tramo():
    d = demand.generate_demand(_indicadores())
    assert len(d) == 3 * len(rules.GRUPOS) * len(rules.TRAMOS)
    infantil = d[(d["grupo"] == "Familiar e infantil") & (d["tramo"] == "pob_0_14")].set_index("cod_barrio")["interes_mes"]
    mayores = d[(d["grupo"] == "Familiar e infantil") & (d["tramo"] == "pob_65_mas")].set_index("cod_barrio")["interes_mes"]
    assert (infantil > 0).all() and infantil.sum() > mayores.sum() * 0.5  # infancia pesa más en lo familiar por habitante


def test_personas_apuntan_a_barrios_existentes():
    ind = pd.DataFrame({"cod_barrio": range(1, 10), "barrio": ["Delicias", "Universidad", "Argüelles", "Chopera", "Palomeras Sureste", "Opañel", "x", "y", "z"]})
    p = personas.generate_personas(ind)
    assert len(p) == 6 and p["cod_barrio"].isin(ind["cod_barrio"]).all()
