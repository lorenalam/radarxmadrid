import geopandas as gpd
import pandas as pd
from shapely.geometry import Polygon

from src.data import events, geo, indicators


def _barrios():
    """Dos barrios cuadrados de 1 km en ETRS89 (Madrid: x~440000, y~4474000)."""
    cuadrado = lambda x: Polygon([(x, 4474000), (x + 1000, 4474000), (x + 1000, 4475000), (x, 4475000)])
    raw = gpd.GeoDataFrame(
        {"CODDIS": [1, 1], "NUM_BAR": [1, 8], "NOMBRE": ["Palacio", "Sol"], "NOMDIS": ["Centro"] * 2, "AREA": [1e6, 1e6]},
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
            "HORA": [None] * 4,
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
