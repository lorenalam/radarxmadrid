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


def load_equipamiento(name: str) -> pd.DataFrame:
    return _read_csv(f"{name}.csv", "latin-1")
