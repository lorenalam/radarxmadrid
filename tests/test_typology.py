"""Tipos de barrio: agrupamiento K-Means y comparación con barrios parecidos."""
import pytest

from src.data import store
from src.logic import typology as logica
from src.models import typology


@pytest.fixture(scope="module")
def t():
    return store.tipologia()


def test_cada_barrio_tiene_un_tipo_y_ninguno_es_diminuto(t):
    assert len(t.barrios) == len(store.barrios()) == 131
    assert t.barrios["tipo"].between(1, t.k).all()
    assert t.barrios.groupby("tipo").size().min() >= typology.MIN_BARRIOS


def test_los_tipos_van_de_mas_a_menos_renta(t):
    renta = t.perfiles["renta_persona"].to_list()
    assert renta == sorted(renta, reverse=True)
    assert t.perfiles["nombre"].is_unique


def test_agrupamiento_es_reproducible():
    a, b = typology.ajustar(store.barrios()), typology.ajustar(store.barrios())
    assert a.barrios["tipo"].to_list() == b.barrios["tipo"].to_list()
    assert a.silhouette == pytest.approx(b.silhouette)


def test_parecidos_excluyen_al_propio_barrio(t):
    cod = int(t.barrios["cod_barrio"].iloc[0])
    p = typology.parecidos(t, cod, 5)
    assert cod not in p.index and len(p) == 5 and p.is_monotonic_increasing


def test_resumen_y_parecidos(t):
    brecha = store.brecha()
    r = logica.resumen_tipos(t, brecha)
    assert r["barrios"].sum() == 131
    d = logica.con_parecidos(t, brecha, int(brecha["cod_barrio"].iloc[0]))
    assert d["elegido"].to_list() == [True] + [False] * 5


def test_perfil_comparado_tiene_las_ocho_caracteristicas(t):
    d = logica.perfil_comparado(t, int(t.barrios["cod_barrio"].iloc[0]))
    assert len(d) == len(typology.CARACTERISTICAS) and d[["barrio", "parecidos"]].notna().all().all()
