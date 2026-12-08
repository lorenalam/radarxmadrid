"""Lectura de los ficheros originales de data/raw (sin transformar su contenido)."""
import geopandas as gpd
import pandas as pd

from src import config


def _read_csv(name: str, encoding: str) -> pd.DataFrame:
    df = pd.read_csv(config.RAW / name, sep=";", encoding=encoding)
    df.columns = df.columns.str.strip()  # la primera cabecera trae un espacio
    return df


def load_events() -> pd.DataFrame:
    return _read_csv("eventos.csv", "latin-1")


def load_barrios() -> gpd.GeoDataFrame:
    return gpd.read_file(f"/vsizip/{config.RAW / 'barrios.zip'}/BARRIOS.shp")


def load_padron() -> pd.DataFrame:
    cols = [
        "COD_DIST_BARRIO",
        "COD_EDAD_INT",
        "ESPANOLESHOMBRES",
        "ESPANOLESMUJERES",
        "EXTRANJEROSHOMBRES",
        "EXTRANJEROSMUJERES",
    ]
    df = pd.read_csv(config.RAW / "padron.csv", sep=";", encoding="utf-8-sig", usecols=lambda c: c.strip() in cols)
    df.columns = df.columns.str.strip()
    return df


def load_panel() -> pd.DataFrame:
    """Panel de indicadores de distritos y barrios (renta, paro, estudios...). Solo filas de barrio."""
    cols = ["cod_distrito", "cod_barrio", "año", "indicador_completo", "indicador_nivel1", "indicador_nivel2", "valor_indicador"]
    df = pd.read_csv(config.RAW / "indicadores_barrios.csv", sep=";", encoding="utf-8-sig", usecols=lambda c: c.strip() in cols)
    df.columns = df.columns.str.strip()
    for col in ("indicador_completo", "indicador_nivel1", "indicador_nivel2"):
        df[col] = df[col].str.strip()  # hay valores como 'Neta ' con espacio final
    return df[df["cod_barrio"].notna()]


def load_equipamiento(name: str) -> pd.DataFrame:
    return _read_csv(f"{name}.csv", "latin-1")
