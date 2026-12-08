"""Filtros de eventos para la vista de vecinos (funciones puras, sin Dash)."""
import pandas as pd

CUANDO = {
    "hoy": "Hoy",
    "semana": "Esta semana",
    "finde": "Fin de semana",
    "mes": "Próximos 30 días",
}


FRANJAS = {"mañana": (0, 14), "tarde": (14, 20), "noche": (20, 25)}


def rango_fechas(clave: str, hoy: pd.Timestamp) -> tuple[pd.Timestamp, pd.Timestamp]:
    """Rango [inicio, fin] (ambos incluidos) para la opción de 'cuándo'."""
    if clave == "hoy":
        return hoy, hoy
    if clave == "finde":
        dia = hoy.day_of_week
        sabado = hoy + pd.Timedelta(days=5 - dia) if dia < 5 else hoy - pd.Timedelta(days=dia - 5)
        return max(sabado, hoy), sabado + pd.Timedelta(days=1)
    if clave == "mes":
        return hoy, hoy + pd.Timedelta(days=29)
    return hoy, hoy + pd.Timedelta(days=6)  # semana (por defecto)


def filtrar(
    df: pd.DataFrame,
    rango: tuple[pd.Timestamp, pd.Timestamp],
    grupos: list[str] | None = None,
    distrito: str | None = None,
    barrio: int | None = None,
    publico: str | None = None,
    gratis: bool = False,
    accesible: bool = False,
    precio_max: float | None = None,
    franja: str | None = None,
    en_cartel: bool = False,
) -> pd.DataFrame:
    """Devuelve los eventos que cumplen todos los filtros activos. Los de larga duración solo entran con en_cartel."""
    puntual = ~df["larga_duracion"]
    m = puntual & (df["fecha_inicio"] >= rango[0]) & (df["fecha_inicio"] <= rango[1])
    if en_cartel:  # larga duración: vale si está abierta en algún día del rango
        m |= df["larga_duracion"] & (df["fecha_inicio"] <= rango[1]) & (df["fecha_fin"] >= rango[0])
    if grupos:
        m &= df["grupo"].isin(grupos)
    if distrito:
        m &= df["distrito"] == distrito
    if barrio:
        m &= df["cod_barrio"] == barrio
    if publico:
        m &= df["publicos"].fillna("").str.split(",").apply(lambda p: publico in p)
    if gratis:
        m &= df["gratuito"] | (df["precio_clase"] == "probable_gratuito")
    if accesible:
        m &= df["accesible"]
    if precio_max is not None:  # si no se conoce el precio, no se descarta
        m &= df["precio_num"].isna() | (df["precio_num"] <= precio_max)
    if franja in FRANJAS:  # si no hay hora, no se descarta
        desde, hasta = FRANJAS[franja]
        m &= df["hora_inicio"].isna() | ((df["hora_inicio"] >= desde) & (df["hora_inicio"] < hasta))
    return df[m]


def ordenar_por_cercania(df: pd.DataFrame, lat: float, lon: float) -> pd.DataFrame:
    """Ordena por distancia aproximada (km) al punto; los que no tienen coordenadas quedan al final."""
    import numpy as np

    dy = (df["lat"] - lat) * 111.2
    dx = (df["lon"] - lon) * 111.2 * np.cos(np.radians(lat))
    return df.assign(distancia_km=np.hypot(dx, dy)).sort_values(["distancia_km", "fecha_inicio"], na_position="last")
