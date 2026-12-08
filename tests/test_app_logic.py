"""Pruebas de la lógica de la vista de vecinos (filtros, textos y callbacks)."""
import pandas as pd
import pytest

from src.data import store
from src.logic import format as fmt
from src.logic.filters import filtrar, rango_fechas


@pytest.fixture(scope="module")
def ev():
    return store.eventos()


def test_eventos_con_tipo_y_fecha_de_referencia(ev):
    assert ev["larga_duracion"].any() and (~ev["larga_duracion"]).any()
    assert store.fecha_referencia() == ev.loc[~ev["larga_duracion"], "fecha_inicio"].min()
    assert ev["grupo"].notna().all() and ev["grupo"].nunique() <= 7


def test_rangos_de_fechas():
    martes = pd.Timestamp("2026-12-08")
    assert rango_fechas("hoy", martes) == (martes, martes)
    assert rango_fechas("semana", martes)[1] == pd.Timestamp("2026-12-14")
    assert rango_fechas("finde", martes) == (pd.Timestamp("2026-12-12"), pd.Timestamp("2026-12-13"))
    domingo = pd.Timestamp("2026-12-13")
    assert rango_fechas("finde", domingo) == (domingo, domingo)


def test_filtros_se_combinan(ev):
    hoy = store.fecha_referencia()
    rango = rango_fechas("semana", hoy)
    base = filtrar(ev, rango)
    assert len(base) > 0
    assert (base["fecha_inicio"] >= rango[0]).all() and (base["fecha_inicio"] <= rango[1]).all()
    musica = filtrar(ev, rango, grupos=["Música"])
    assert set(musica["grupo"]) == {"Música"} and len(musica) < len(base)
    assert filtrar(ev, rango, gratis=True)["gratuito"].mean() > 0.8
    assert filtrar(ev, rango, accesible=True)["accesible"].all()
    cod = int(base["cod_barrio"].dropna().iloc[0])
    assert (filtrar(ev, rango, barrio=cod)["cod_barrio"] == cod).all()


def test_precio_honesto():
    gratis = {"gratuito": True, "precio_origen": "gratuito", "precio_eur": None, "precio_clase": "gratuito", "precio_orientativo_eur": None}
    assert fmt.precio(gratis) == ("Gratis", False)
    de_pago = {**gratis, "gratuito": False, "precio_origen": "texto", "precio_eur": 3.5, "precio_clase": "de_pago"}
    assert fmt.precio(de_pago) == ("3,5 €", False)
    estimado = {**gratis, "gratuito": False, "precio_origen": "sin_dato", "precio_clase": "probable_pago", "precio_orientativo_eur": 12.0}
    texto, orientativo = fmt.precio(estimado)
    assert texto.startswith("~12 €") and orientativo
    incierto = {**estimado, "precio_clase": "incierto"}
    assert fmt.precio(incierto) == ("Precio sin confirmar", True)


def test_callback_actualiza_y_vacio():
    import app  # noqa: F401  (registra las páginas)
    from pages import vecinos

    figura, lista, resumen, tarjeta = vecinos.actualizar("semana", [], None, None, [], None)
    assert tarjeta is None
    assert len(figura.data) >= 2 and len(lista) > 0
    _, vacio, _, _ = vecinos.actualizar("hoy", ["Fiestas y Navidad"], "Vallecas", "mayores", ["gratis", "accesible"], None)
    assert "No hay eventos" in str(vacio)


def test_seleccion_de_barrio_alterna():
    import app  # noqa: F401
    from pages import vecinos

    click = {"points": [{"location": 401, "customdata": ["Palacio", 5]}]}
    assert vecinos.elegir_barrio(click, None) == 401
    assert vecinos.elegir_barrio(click, 401) is None
    punto = {"points": [{"customdata": [402, "t", "Música"]}]}
    assert vecinos.elegir_barrio(punto, None) == 402


def test_pagina_metodologia_usa_datos_reales():
    import app  # noqa: F401
    from pages import metodologia

    d = store.resumen_datos()
    assert d["barrios"] == 131 and d["puntuales"] + d["larga"] == d["eventos"]
    texto = str(metodologia.layout())
    assert "Afluencia prevista" in texto and "CC BY 4.0" in texto and str(d["barrios"]) in texto


def test_presupuesto_y_franja(ev):
    rango = rango_fechas("mes", store.fecha_referencia())
    barato = filtrar(ev, rango, precio_max=8)
    assert (barato["precio_num"].fillna(0) <= 8).all() and len(barato) < len(filtrar(ev, rango))
    noche = filtrar(ev, rango, franja="noche")
    assert (noche["hora_inicio"].dropna() >= 20).all()


def test_ver_como_cada_persona_tiene_planes():
    import app  # noqa: F401
    from pages import vecinos

    assert vecinos.filtros_de_persona("Nadie") is None
    for nombre in store.personas()["nombre"]:
        f = vecinos.filtros_de_persona(nombre)
        assert f["tipos"] and f["cuando"] in ("mes", "finde")
        _, lista, _, tarjeta = vecinos.actualizar(f["cuando"], f["tipos"], None, None, f["extras"], None, nombre)
        assert tarjeta is not None and len(lista) > 0, nombre
    antonio = vecinos.filtros_de_persona("Antonio")
    assert antonio["extras"] == ["accesible"]


def test_orden_por_cercania(ev):
    from src.logic.filters import ordenar_por_cercania

    lat, lon = store.centroides()[205]
    orden = ordenar_por_cercania(ev.dropna(subset=["lat"]), lat, lon)
    assert (orden["distancia_km"].diff().dropna() >= -1e-9).all()


def test_en_cartel_suma_los_de_larga_duracion(ev):
    rango = rango_fechas("semana", store.fecha_referencia())
    sin = filtrar(ev, rango)
    con = filtrar(ev, rango, en_cartel=True)
    assert not sin["larga_duracion"].any() and len(con) > len(sin)
    larga = con[con["larga_duracion"]]
    assert (larga["fecha_inicio"] <= rango[1]).all() and (larga["fecha_fin"] >= rango[0]).all()


def test_lista_separa_con_fecha_y_en_cartel():
    import app  # noqa: F401
    from pages import vecinos

    _, lista, resumen, _ = vecinos.actualizar("semana", [], None, None, ["cartel"], None)
    assert "En cartel estos días" in str(lista) and "en cartel" in str(resumen)
    _, lista, resumen, _ = vecinos.actualizar("semana", [], None, None, [], None)
    assert "En cartel estos días" not in str(lista) and "actívalas" in str(resumen)


def test_texto_dias_de_apertura():
    from src.logic.format import dias_apertura

    assert dias_apertura("L,M,X,J,V,S,D") == "Todos los días"
    assert dias_apertura("J") == "Abre: J" and dias_apertura(None) == ""


def test_mapa_agrupa_puntos_y_se_acerca_al_barrio(ev):
    from src.viz.map import ZOOM_BARRIO, ZOOM_INICIAL, ZOOM_PUNTOS, figura_mapa

    rango = rango_fechas("semana", store.fecha_referencia())
    datos = filtrar(ev, rango)
    general = figura_mapa(store.geojson(), store.barrios(), datos, None)
    assert general.layout.map.zoom == ZOOM_INICIAL < ZOOM_PUNTOS
    assert all(t.cluster.enabled for t in general.data if t.type == "scattermap")
    cod = int(datos["cod_barrio"].dropna().iloc[0])
    cerca = figura_mapa(store.geojson(), store.barrios(), datos, cod, (cod, store.centroides()[cod]))
    assert cerca.layout.map.zoom == ZOOM_BARRIO > ZOOM_PUNTOS
    assert cerca.layout.uirevision != general.layout.uirevision
