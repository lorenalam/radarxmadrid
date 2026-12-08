import geopandas as gpd
import pandas as pd
from shapely.geometry import Polygon

from src.data import events, geo, indicators


def _barrios():
    """Dos barrios cuadrados de 1 km en ETRS89 (Madrid: x~440000, y~4474000)."""
    cuadrado = lambda x: Polygon([(x, 4474000), (x + 1000, 4474000), (x + 1000, 4475000), (x, 4475000)])
    raw = gpd.GeoDataFrame(
        {"CODDIS": [1, 1], "NUM_BAR": [1, 8], "COD_DISBAR": ["11", "18"], "NOMBRE": ["Palacio", "Sol"], "NOMDIS": ["Centro"] * 2, "AREA": [1e6, 1e6]},
        geometry=[cuadrado(440000), cuadrado(441000)],
        crs="EPSG:25830",
    )
    return geo.prepare_barrios(raw)


def test_sol_usa_codigo_del_padron():
    assert sorted(_barrios()["cod_barrio"]) == [101, 106]


def test_assign_barrio_por_coordenadas():
    b = _barrios()
    centro = b.geometry.iloc[0].centroid
    punto = gpd.GeoSeries([centro], crs=b.crs).to_crs("EPSG:4326").iloc[0]
    df = pd.DataFrame({"lat": [punto.y, None, 0.0], "lon": [punto.x, None, 0.0]})
    resultado = geo.assign_barrio(df, b)
    assert resultado.iloc[0] == 101
    assert resultado.iloc[1:].isna().all()  # sin coordenadas o fuera de los barrios


def _raw_events():
    return pd.DataFrame(
        {
            "ID-EVENTO": [1, 2, 2, 3],
            "TITULO": [" Cuento ", "Curso viejo", "Curso viejo", "Concierto"],
            "DESCRIPCION": [None] * 4,
            "FECHA": ["2026-12-10 00:00:00.0", "2026-01-01 00:00:00.0", "2026-01-01 00:00:00.0", "2026-12-01 00:00:00.0"],
            "FECHA-FIN": ["2026-12-10 23:59:00.0", "2026-06-01 23:59:00.0", "2026-06-01 23:59:00.0", "2027-01-31 23:59:00.0"],
            "HORA": ["18:30", None, None, "12:00"],
            "DIAS-SEMANA": [None, None, None, "L,M,X"],
            "ACCESIBILIDAD-INSTALACION": ["1", None, None, "1,6"],
            "LARGA-DURACION": [0, 0, 0, 1],
            "GRATUITO": [1, 0, 0, 0],
            "PRECIO": [None, None, None, "18 euros"],
            "TIPO": ["/contenido/actividades/CuentacuentosTiteresMarionetas", None, None, "/contenido/actividades/Musica/Coro"],
            "AUDIENCIA": [None, None, None, "/usuario/Niños,/usuario/Familias"],
            "NOMBRE-INSTALACION": [None] * 4,
            "CLASE-VIAL-INSTALACION": [None] * 4,
            "NOMBRE-VIA-INSTALACION": [None] * 4,
            "LATITUD": [None] * 4,
            "LONGITUD": [None] * 4,
            "CONTENT-URL": [None] * 4,
        }
    )


def test_clean_events_filtra_vigentes_y_duplicados():
    limpio = events.clean_events(_raw_events(), pd.Timestamp("2026-12-08"))
    assert list(limpio["id"]) == [1, 3]  # el evento 2 ya acabó y estaba duplicado
    assert limpio.loc[0, "titulo"] == "Cuento"


def test_clean_events_categoria_publico_y_precio():
    limpio = events.clean_events(_raw_events(), pd.Timestamp("2026-12-08")).set_index("id")
    assert limpio.loc[1, "categoria"] == "Cuentacuentos y títeres"
    assert (limpio.loc[1, "publicos"], limpio.loc[1, "publico_origen"]) == ("infancia", "inferido")
    assert (limpio.loc[3, "publicos"], limpio.loc[3, "publico_origen"]) == ("infancia,familias", "declarado")
    assert limpio.loc[3, "precio_eur"] == 18.0


def test_population_by_barrio_tramos_de_edad():
    padron = pd.DataFrame(
        {
            "COD_DIST_BARRIO": [101.0, 101.0, 101.0, None],
            "COD_EDAD_INT": ["        5", "       70", "100 o +", "       10"],  # niño, mayor, mayor, sin barrio
            "ESPANOLESHOMBRES": [1, 2, 3, 9],
            "ESPANOLESMUJERES": [1, 0, 0, 9],
            "EXTRANJEROSHOMBRES": [0, 1, 0, 9],
            "EXTRANJEROSMUJERES": [0, 0, 0, 9],
        }
    )
    fila = indicators.population_by_barrio(padron).loc[101]
    assert (fila["pob_total"], fila["pob_0_14"], fila["pob_65_mas"]) == (8, 2, 6)


def test_los_tramos_de_edad_suman_la_poblacion_total():
    padron = pd.DataFrame(
        {
            "COD_DIST_BARRIO": [101.0] * 6,
            "COD_EDAD_INT": ["0", "14", "15", "29", "30", "64"],
            "ESPANOLESHOMBRES": [1] * 6,
            "ESPANOLESMUJERES": [0] * 6,
            "EXTRANJEROSHOMBRES": [0] * 6,
            "EXTRANJEROSMUJERES": [0] * 6,
        }
    )
    fila = indicators.population_by_barrio(padron).loc[101]
    assert (fila["pob_0_14"], fila["pob_15_29"], fila["pob_30_64"], fila["pob_65_mas"]) == (2, 2, 2, 0)
    assert fila["pob_total"] == fila[["pob_0_14", "pob_15_29", "pob_30_64", "pob_65_mas"]].sum()


def test_has_code_lee_listas_de_codigos():
    from src.data import accessibility

    codigos = pd.Series(["1", "1,6", "0", None])
    assert accessibility.has_code(codigos, "1").tolist() == [True, True, False, False]
    assert accessibility.has_code(codigos, "6").tolist() == [False, True, False, False]


def test_clean_events_hora_dia_y_accesibilidad():
    limpio = events.clean_events(_raw_events(), pd.Timestamp("2026-12-08")).set_index("id")
    assert limpio.loc[1, "hora_inicio"] == 18 and limpio.loc[1, "dia_semana"] == 3  # jueves 10-dic
    assert pd.isna(limpio.loc[3, "dia_semana"]) and limpio.loc[3, "dias_apertura"] == "L,M,X"  # larga duración
    assert limpio.loc[1, "accesible"] and not limpio.loc[1, "lengua_signos"]


def test_socioeconomico_toma_el_ultimo_ano_y_traduce_codigos():
    from src.data import socioeconomic

    panel = pd.DataFrame(
        {
            "cod_barrio": [11.0, 11.0, 11.0, 11.0],
            "año": [2022.0, 2023.0, 2023.0, 2023.0],
            "indicador_completo": ["Renta neta media anual de los hogares (Urban Audit)"] * 2
            + ["Nivel de estudios de la población mayor/igual de 25 años"]
            + ["Población mayor/igual de 25 años con estudios superiores, grado"],
            "indicador_nivel2": [None, None, "Total", None],
            "valor_indicador": ["40000", "45000", "200", "50"],
        }
    )
    barrios = pd.DataFrame({"cod_barrio": [101], "cod_panel": [11]})
    fila = socioeconomic.build_socioeconomic(panel, barrios).loc[101]
    assert fila["renta_hogar"] == 45000  # año más reciente
    assert fila["pct_estudios_superiores"] == 25.0


def test_precio_gratuito_texto_y_sin_dato_sin_estimar():
    df = pd.DataFrame(
        {
            "precio_texto": ["18 euros", None, "Entrada gratuita", None, "Gratuito con la compra de 5 euros"],
            "precio_eur": [18.0, None, None, None, 5.0],
            "gratuito": [False, False, False, True, False],
        }
    )
    r = events._con_precio(df)
    assert r["precio_origen"].tolist() == ["texto", "sin_dato", "gratuito", "gratuito", "texto"]
    assert r["gratuito"].tolist() == [False, False, True, True, False]  # el texto recupera gratuitos sin marca
    assert r["precio_final_eur"].isna().tolist() == [False, True, False, False, False]  # sin_dato queda vacío


def test_precio_orientativo_usa_sede_y_no_toca_el_dato_real():
    from src.data import pricing

    def ev(titulo, sede, origen, eur):
        return {"titulo": titulo, "instalacion": sede, "categoria": "Música", "precio_origen": origen, "precio_eur": eur,
                "precio_final_eur": 0.0 if origen == "gratuito" else eur}

    filas = [ev(f"g{i}", "Centro Cultural", "gratuito", None) for i in range(10)]
    filas += [ev(f"p{i}", "Teatro", "texto", 20.0) for i in range(6)]
    filas += [ev("nuevo1", "Centro Cultural", "sin_dato", None), ev("nuevo2", "Teatro", "sin_dato", None)]
    r = pricing.add_price_estimates(pd.DataFrame(filas)).set_index("titulo")
    assert r.loc["nuevo1", "precio_clase"] == "probable_gratuito" and r.loc["nuevo1", "precio_orientativo_eur"] == 0
    assert r.loc["nuevo2", "precio_clase"] == "probable_pago" and r.loc["nuevo2", "precio_orientativo_eur"] == 20.0
    assert r.loc["p0", "precio_origen"] == "texto" and r.loc["p0", "p_pago"] == 1.0  # lo real no cambia


def test_texto_sin_entidades_html_y_larga_duracion_corregida():
    raw = _raw_events().iloc[[0, 3]].copy()
    raw["TITULO"] = ["Fito &amp; Fitipaldis", "Residencia"]
    raw["DESCRIPCION"] = ["<p>Hola&nbsp;mundo &amp;gt; fin</p>", None]
    raw["LARGA-DURACION"] = [0, 0]  # el portal no marca el segundo, pero dura meses
    limpio = events.clean_events(raw, pd.Timestamp("2026-12-08")).set_index("id")
    assert limpio.loc[1, "titulo"] == "Fito & Fitipaldis" and limpio.loc[1, "descripcion"] == "Hola mundo > fin"
    assert not limpio.loc[1, "larga_duracion"] and limpio.loc[3, "larga_duracion"]
