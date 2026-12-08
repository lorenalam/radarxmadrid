"""Barrios y cruce espacial (punto -> barrio)."""
import geopandas as gpd
import pandas as pd

from src import config


def prepare_barrios(raw: gpd.GeoDataFrame) -> gpd.GeoDataFrame:
    """Barrios con código del padrón (`cod_barrio`), nombre, distrito y área, en ETRS89."""
    cod = raw["CODDIS"].astype(int) * 100 + raw["NUM_BAR"].astype(int)
    cod = cod.replace({config.COD_BARRIO_SOL_SHAPEFILE: config.COD_BARRIO_SOL_PADRON})
    return gpd.GeoDataFrame(
        {
            "cod_barrio": cod,
            "cod_panel": raw["COD_DISBAR"].astype(int),  # código del panel de indicadores
            "barrio": raw["NOMBRE"].str.strip(),
            "distrito": raw["NOMDIS"].str.strip(),
            "area_km2": raw["AREA"] / 1e6,
        },
        geometry=raw.geometry,
        crs=raw.crs,
    )


def assign_barrio(df: pd.DataFrame, barrios: gpd.GeoDataFrame) -> pd.Series:
    """Código de barrio de cada fila según `lat`/`lon`; NA si no tiene coordenadas o cae fuera."""
    con_coord = df.dropna(subset=["lat", "lon"])
    puntos = gpd.GeoDataFrame(
        geometry=gpd.points_from_xy(con_coord["lon"], con_coord["lat"]),
        index=con_coord.index,
        crs=config.CRS_WGS84,
    ).to_crs(barrios.crs)
    unido = gpd.sjoin(puntos, barrios[["cod_barrio", "geometry"]], how="left", predicate="within")
    unido = unido[~unido.index.duplicated()]  # un punto en el borde puede caer en dos barrios
    return unido["cod_barrio"].reindex(df.index).astype("Int64")


def barrios_for_web(barrios: gpd.GeoDataFrame, tolerance_m: float = 20) -> gpd.GeoDataFrame:
    """Geometría simplificada y en lat/lon, lista para dibujar en un mapa web."""
    web = barrios.copy()
    web["geometry"] = web.geometry.simplify(tolerance_m, preserve_topology=True)
    return web.to_crs(config.CRS_WGS84)
