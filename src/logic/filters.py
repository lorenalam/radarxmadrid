"""Filtros de eventos para la vista de vecinos (funciones puras, sin Dash)."""
import pandas as pd

CUANDO = {
    "hoy": "Hoy",
    "semana": "Esta semana",
    "finde": "Fin de semana",
    "mes": "Próximos 30 días",
}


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
) -> pd.DataFrame:
    """Devuelve los eventos que cumplen todos los filtros activos."""
    m = (df["fecha_inicio"] >= rango[0]) & (df["fecha_inicio"] <= rango[1])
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
    return df[m]
