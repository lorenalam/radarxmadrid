"""Pruebas de la vista del Ayuntamiento: indicadores, rejilla, escenarios y callbacks."""
import pytest

from src.data import store
from src.logic import gap


@pytest.fixture(scope="module")
def df():
    return store.brecha()


def test_brecha_suma_cero_por_tipo(df):
    assert df.groupby("grupo")["brecha"].sum().abs().max() < 0.5
    assert df["grupo"].nunique() == 7 and df["cod_barrio"].nunique() == 131


def test_indicadores_coherentes(df):
    k = gap.indicadores_clave(df)
    assert 0 < k["barrios_deficit"] <= k["barrios_total"] == 131
    assert 0 < k["mal_repartidas"] <= k["reales"]
    assert gap.por_barrio(df).iloc[0]["barrio"] == k["barrio_peor"]


def test_matriz_ordenada_por_deficit(df):
    m = gap.matriz(df, n=10)
    assert m.shape == (10, 7)
    totales = m.sum(axis=1).values
    assert (totales[:-1] <= totales[1:]).all()


def test_filtro_distrito_y_barrio_efectivo(df):
    d = gap.filtrar_distrito(df, "Centro")
    assert set(d["distrito"]) == {"Centro"}
    assert gap.barrio_efectivo(d, 99999) in set(d["cod_barrio"])
    cod = int(d["cod_barrio"].iloc[0])
    assert gap.barrio_efectivo(d, cod) == cod


def test_escenario_escala_con_la_poblacion():
    cod = int(store.barrios()["cod_barrio"].iloc[0])
    base = gap.necesidad_barrio(cod, "pob_0_14", 12)
    mas = gap.escenario(cod, "pob_0_14", 12, 20)
    menos = gap.escenario(cod, "pob_0_14", 12, -20)
    assert mas.sum() > base.sum() > menos.sum()
    assert abs(gap.escenario(cod, "pob_0_14", 12, 0).sum() - base.sum()) < 0.05 * base.sum() + 0.05


def test_callbacks_del_ayuntamiento():
    import app  # noqa: F401
    from pages import ayuntamiento as pagina

    kpis, grid, rank, mapa = pagina.actualizar(None, None)
    assert len(kpis) == 4 and len(grid.data) == 1 and len(rank.data) == 1 and len(mapa.data) >= 1
    titulo, fig, texto = pagina.detalle(None, "Centro", "pob_0_14", 12, 25)
    assert titulo.startswith("Qué le corresponde") and len(fig.data) == 2 and "+25" in texto
    assert pagina.barrio_de_click("ay-grid", {"points": [{"customdata": [1701, "x", "Música", -1.0]}]}) == 1701
    assert pagina.barrio_de_click("ay-rank", {"points": [{"customdata": 806}]}) == 806
    assert pagina.barrio_de_click("ay-mapa", {"points": [{"location": 401}]}) == 401
