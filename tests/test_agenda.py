"""Cuándo pasa la oferta: tablas por día y por día-hora, y eventos sin ubicación."""
from src.data import store
from src.logic import agenda


def test_por_dia_no_deja_huecos_y_suma_lo_mismo():
    ev = store.eventos()
    t = agenda.por_dia(ev)
    assert t.index.is_monotonic_increasing and (t.index.to_series().diff().dropna() == t.index[1] - t.index[0]).all()
    assert t.values.sum() == len(agenda.con_fecha(ev))


def test_semana_hora_tiene_siete_dias_y_no_supera_el_total():
    t = agenda.semana_hora(store.eventos())
    assert t.shape[0] == 7 and t.values.sum() <= len(agenda.con_fecha(store.eventos()))


def test_sin_ubicacion_no_tiene_coordenadas():
    assert agenda.sin_ubicacion(store.eventos())["lat"].isna().all()
