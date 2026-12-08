"""Indicadores por barrio: población por edad, equipamientos y oferta de eventos."""
import geopandas as gpd
import pandas as pd

from src import config
from src.data import accessibility, geo

_COLS_POBLACION = ["ESPANOLESHOMBRES", "ESPANOLESMUJERES", "EXTRANJEROSHOMBRES", "EXTRANJEROSMUJERES"]


def population_by_barrio(padron: pd.DataFrame) -> pd.DataFrame:
    """Población total y por tramos de edad para cada barrio (`cod_barrio`)."""
    df = padron.dropna(subset=["COD_DIST_BARRIO"]).copy()  # 4 filas sin barrio
    df["cod_barrio"] = df["COD_DIST_BARRIO"].astype(int)
    df["edad"] = pd.to_numeric(df["COD_EDAD_INT"].astype(str).str.extract(r"(\d+)")[0])  # '100 o +' -> 100
    df["personas"] = df[_COLS_POBLACION].sum(axis=1)

    def tramo(lo: int, hi: int | None = None) -> pd.Series:
        mask = df["edad"] >= lo if hi is None else df["edad"].between(lo, hi)
        return df["personas"].where(mask, 0)

    df["pob_extranjera"] = df[["EXTRANJEROSHOMBRES", "EXTRANJEROSMUJERES"]].sum(axis=1)
    df["pob_mujeres"] = df[["ESPANOLESMUJERES", "EXTRANJEROSMUJERES"]].sum(axis=1)
    df["pob_0_14"] = tramo(0, config.EDAD_INFANCIA_MAX)
    df["pob_15_29"] = tramo(*config.EDAD_JOVENES)
    df["pob_30_64"] = tramo(*config.EDAD_ADULTOS)
    df["pob_65_mas"] = tramo(config.EDAD_MAYORES_MIN)
    cols = ["personas", "pob_0_14", "pob_15_29", "pob_30_64", "pob_65_mas", "pob_extranjera", "pob_mujeres"]
    pob = df.groupby("cod_barrio")[cols].sum().rename(columns={"personas": "pob_total"}).astype(int)
    pob["pct_extranjera"] = (pob["pob_extranjera"] / pob["pob_total"] * 100).round(1)
    pob["pct_mujeres"] = (pob["pob_mujeres"] / pob["pob_total"] * 100).round(1)
    pob["indice_envejecimiento"] = (pob["pob_65_mas"] / pob["pob_0_14"] * 100).round(1)  # mayores por cada 100 niños
    return pob


def prepare_equipamientos(raw_by_name: dict[str, pd.DataFrame], barrios: gpd.GeoDataFrame) -> pd.DataFrame:
    """Equipamientos de todos los tipos, con su barrio calculado por coordenadas."""
    frames = []
    for nombre, tipo in config.TIPOS_EQUIPAMIENTO.items():
        raw = raw_by_name[nombre]
        frames.append(
            pd.DataFrame(
                {
                    "nombre": raw["NOMBRE"].str.strip(),
                    "tipo": tipo,
                    "lat": raw["LATITUD"],
                    "lon": raw["LONGITUD"],
                    "horario": raw["HORARIO"],
                    "transporte": raw["TRANSPORTE"],
                    "accesible": accessibility.has_code(raw["ACCESIBILIDAD"], accessibility.ACCESIBLE),
                }
            )
        )
    df = pd.concat(frames, ignore_index=True).dropna(subset=["lat", "lon"]).reset_index(drop=True)
    df["cod_barrio"] = geo.assign_barrio(df, barrios)
    return df


def count_by_barrio(df: pd.DataFrame, column: str | None = None, prefix: str = "") -> pd.DataFrame:
    """Número de filas por barrio (opcionalmente desglosado por los valores de `column`)."""
    con_barrio = df.dropna(subset=["cod_barrio"])
    if column is None:
        return con_barrio.groupby("cod_barrio").size().rename(f"{prefix}total").to_frame()
    tabla = con_barrio.groupby(["cod_barrio", column]).size().unstack(fill_value=0)
    return tabla.add_prefix(prefix)


def build_indicators(
    barrios: gpd.GeoDataFrame,
    poblacion: pd.DataFrame,
    equipamientos: pd.DataFrame,
    eventos: pd.DataFrame,
    socioeconomico: pd.DataFrame,
) -> pd.DataFrame:
    """Tabla con una fila por barrio: territorio, población, equipamientos y eventos."""
    base = pd.DataFrame(barrios.drop(columns="geometry")).set_index("cod_barrio")
    puntuales = eventos[~eventos["larga_duracion"]]
    tabla = (
        base.join(poblacion)
        .join(socioeconomico)
        .join(count_by_barrio(equipamientos, "tipo", prefix="n_"))
        .join(count_by_barrio(eventos, prefix="eventos_"))
        .join(count_by_barrio(puntuales, prefix="eventos_puntuales_"))
    )
    columnas_conteo = tabla.columns.difference(base.columns).difference(poblacion.columns).difference(socioeconomico.columns)
    tabla[columnas_conteo] = tabla[columnas_conteo].fillna(0).astype(int)
    tabla["eventos_por_1000_hab"] = (tabla["eventos_total"] / tabla["pob_total"] * 1000).round(2)
    return tabla.reset_index()
