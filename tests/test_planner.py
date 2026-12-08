"""Planificador de actuaciones: reparto de actividades nuevas según el déficit."""
import pytest

from src.data import store
from src.logic import planner


@pytest.fixture(scope="module")
def df():
    return store.brecha()


@pytest.mark.parametrize("estrategia", list(planner.ESTRATEGIAS))
def test_solo_asigna_a_celdas_con_deficit(df, estrategia):
    seq = planner.secuencia(df, estrategia=estrategia)
    celdas = df.set_index(["cod_barrio", "grupo"])["brecha"]
    por_celda = seq.groupby(["cod_barrio", "grupo"]).size()
    assert (celdas[por_celda.index] < 0).all()
    assert len(seq) <= planner.MAX_ACTIVIDADES


def test_cada_actividad_reduce_una_unidad_de_deficit(df):
    seq = planner.secuencia(df)
    assert planner.deficit_total(df, seq.head(40)) == pytest.approx(planner.deficit_total(df) - 40)


def test_cerrar_saca_mas_barrios_que_mayor(df):
    salen = {e: planner.resumen(df, planner.secuencia(df, estrategia=e), 100, 2500)["barrios_salen"] for e in planner.ESTRATEGIAS}
    assert salen["cerrar"] > salen["mayor"]


def test_un_tipo_con_poco_deficit_deja_actividades_sin_asignar(df):
    seq = planner.secuencia(df, "Exposiciones y cine")
    r = planner.resumen(df, seq, planner.MAX_ACTIVIDADES, 2500)
    assert set(seq["grupo"]) <= {"Exposiciones y cine"}
    assert r["asignadas"] + r["sin_asignar"] == planner.MAX_ACTIVIDADES


def test_coste_y_tabla_del_plan(df):
    seq = planner.secuencia(df)
    assert planner.resumen(df, seq, 30, 1000)["coste"] == 30_000
    assert planner.plan_por_barrio(seq, 30).to_numpy().sum() == 30
