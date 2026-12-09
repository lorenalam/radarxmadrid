"""Indicadores de la vista del Ayuntamiento: brecha entre oferta real y oferta que corresponde."""
import numpy as np
import pandas as pd

from src.data import store
from src.models import needs
from src.enriched import rules

POCOS_HABITANTES = 5000
TRAMOS = {"pob_0_14": "0-14", "pob_15_29": "15-29", "pob_30_64": "30-64", "pob_65_mas": "65+"}


def por_barrio(df: pd.DataFrame) -> pd.DataFrame:
    """Suma por barrio: reales, corresponden y brecha (negativa = faltan actividades)."""
    return (
        df.groupby(["cod_barrio", "barrio", "distrito", "pob_total"], as_index=False)[["reales", "corresponden", "brecha"]].sum()
        .sort_values("brecha").reset_index(drop=True)
    )


def filtrar_distrito(df: pd.DataFrame, distrito: str | None) -> pd.DataFrame:
    return df[df["distrito"] == distrito] if distrito else df


def indicadores_clave(df: pd.DataFrame) -> dict:
    """Las cifras de cabecera. Se calculan sobre el conjunto filtrado."""
    barrios = por_barrio(df)
    mal_repartidas = df.loc[df["brecha"] > 0, "brecha"].sum()
    por_tipo = df[df["brecha"] < 0].groupby("grupo")["brecha"].sum().sort_values()
    peor = barrios.iloc[0]
    return {
        "barrios_total": len(barrios),
        "barrios_deficit": int((barrios["brecha"] <= -1).sum()),
        "reales": float(df["reales"].sum()),
        "mal_repartidas": float(mal_repartidas),
        "tipo_peor": por_tipo.index[0] if len(por_tipo) else "",
        "tipo_peor_valor": float(-por_tipo.iloc[0]) if len(por_tipo) else 0.0,
        "barrio_peor": peor["barrio"],
        "barrio_peor_valor": float(-peor["brecha"]),
    }


def matriz(df: pd.DataFrame, n: int = 15) -> pd.DataFrame:
    """Barrios con más déficit (filas) por tipo de actividad (columnas) con la brecha en cada celda."""
    orden = por_barrio(df).head(n)["cod_barrio"]
    m = df[df["cod_barrio"].isin(orden)].pivot(index="cod_barrio", columns="grupo", values="brecha").reindex(orden)
    return m


def necesidad_barrio(cods: int | list[int], tramo: str, mes: int) -> pd.Series:
    """Actividades al mes que le corresponden a un barrio (o a un conjunto), por tipo (modelo, enriquecido)."""
    n = store.necesidades()
    cods = [cods] if isinstance(cods, (int, np.integer)) else list(cods)
    sel = n[n["cod_barrio"].isin(cods) & (n["tramo"] == tramo) & (n["mes"] == mes)]
    return sel.groupby("grupo")["corresponden"].sum()


def escenario(cods: int | list[int], tramo: str, mes: int, cambio_pct: float) -> pd.Series:
    """Lo mismo con la población del tramo cambiada en cambio_pct % (reentrena nada: solo predice)."""
    cods = [cods] if isinstance(cods, (int, np.integer)) else list(cods)
    ind = store.barrios()
    ind = ind[ind["cod_barrio"].isin(cods)]
    ind = needs.escenario_poblacion(ind, cods, tramo, cambio_pct)
    m = store.modelo_necesidades()
    pred = needs.predict(m["modelo"], ind, tuple(m["renta_media_std"]))
    pred = pred[(pred["tramo"] == tramo) & (pred["mes"] == mes)].copy()
    pred["grupo"] = store.unir_grupo(pred["grupo"])
    return pred.groupby("grupo")["corresponden"].sum()


assert set(TRAMOS) == set(rules.TRAMOS)


def barrio_efectivo(df: pd.DataFrame, elegido: int | None) -> int:
    """El barrio elegido si está en el conjunto filtrado; si no, el de mayor déficit."""
    barrios = por_barrio(df)
    if elegido in set(barrios["cod_barrio"]):
        return int(elegido)
    return int(barrios.iloc[0]["cod_barrio"])
