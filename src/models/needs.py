"""Modelo 2: actividades que le corresponden a cada barrio (reparto equitativo).

Criterio: "si la oferta total de Madrid se repartiera según la necesidad de cada barrio,
cuántas actividades de cada tipo le tocarían a cada grupo de edad en cada mes".
 - Total mensual por tipo: histórico semanal enriquecido, calibrado con la oferta real.
 - Reparto: demanda enriquecida por barrio, tramo de edad y tipo (población x preferencia x renta).
 - Modelo: regresión de Poisson interpretable que aprende ese reparto y permite escenarios
   (p. ej. +15 % de población infantil). NO es una previsión: estima bajo un criterio.
"""
import numpy as np
import pandas as pd
from sklearn.compose import ColumnTransformer
from sklearn.linear_model import PoissonRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupKFold
from sklearn.pipeline import Pipeline
from sklearn.preprocessing import OneHotEncoder

from src.enriched import rules

SEMANAS_POR_MES = 52 / 12
CATEGORICAS = ["tramo_grupo", "grupo_mes"]


def monthly_totals(historico: pd.DataFrame) -> pd.DataFrame:
    """Actividades al mes en toda la ciudad por (tipo, mes natural): media semanal x semanas por mes."""
    h = historico.assign(semana=pd.to_datetime(historico["semana"]))
    h["mes"] = (h["semana"] + pd.Timedelta(days=3)).dt.month
    por_semana = h.groupby(["semana", "mes", "grupo"])["eventos"].sum().reset_index()
    medias = por_semana.groupby(["grupo", "mes"])["eventos"].mean() * SEMANAS_POR_MES
    return medias.rename("total_ciudad").reset_index()


def _grid(indicadores: pd.DataFrame) -> pd.DataFrame:
    """Todas las combinaciones barrio x tramo x tipo x mes con su población y renta."""
    largo = indicadores.melt(id_vars=["cod_barrio", "renta_hogar"], value_vars=rules.TRAMOS, var_name="tramo", value_name="pob_tramo")
    grid = largo.merge(pd.DataFrame({"grupo": rules.GRUPOS}), how="cross").merge(pd.DataFrame({"mes": range(1, 13)}), how="cross")
    return grid


def _features(grid: pd.DataFrame, renta_media: float, renta_std: float) -> pd.DataFrame:
    renta_z = (grid["renta_hogar"] - renta_media) / renta_std
    X = pd.DataFrame(
        {
            "log_pob": np.log(np.maximum(grid["pob_tramo"], 1)),
            "renta_z": renta_z,
            "tramo_grupo": grid["tramo"] + "|" + grid["grupo"],
            "grupo_mes": grid["grupo"] + "|" + grid["mes"].astype(str),
        }
    )
    for g in rules.GRUPOS:  # efecto de la renta distinto en cada tipo de actividad
        X[f"renta_{g}"] = renta_z * (grid["grupo"] == g)
    return X


def build_target(indicadores: pd.DataFrame, demanda: pd.DataFrame, totales: pd.DataFrame) -> pd.DataFrame:
    """Rejilla con el objetivo: total ciudad (tipo, mes) x cuota de demanda del barrio y tramo en ese tipo."""
    grid = _grid(indicadores)
    d = demanda.rename(columns={"interes_mes": "interes"})[["cod_barrio", "grupo", "tramo", "interes"]]
    d["cuota"] = d["interes"] / d.groupby("grupo")["interes"].transform("sum")
    grid = grid.merge(d[["cod_barrio", "grupo", "tramo", "cuota"]], on=["cod_barrio", "grupo", "tramo"])
    grid = grid.merge(totales, on=["grupo", "mes"])
    grid["corresponden"] = grid["total_ciudad"] * grid["cuota"]
    return grid


def _modelo() -> Pipeline:
    pre = ColumnTransformer(
        [("cat", OneHotEncoder(handle_unknown="ignore"), CATEGORICAS)],
        remainder="passthrough",
        verbose_feature_names_out=False,
    )
    return Pipeline([("pre", pre), ("glm", PoissonRegressor(alpha=1e-6, max_iter=3000))])


def train(indicadores: pd.DataFrame, demanda: pd.DataFrame, historico: pd.DataFrame) -> tuple[Pipeline, pd.DataFrame, dict]:
    """Entrena el modelo y valida con barrios no vistos. Devuelve modelo, rejilla con objetivo y métricas."""
    grid = build_target(indicadores, demanda, monthly_totals(historico))
    media, std = indicadores["renta_hogar"].mean(), indicadores["renta_hogar"].std()
    X, y = _features(grid, media, std), grid["corresponden"]

    oof = np.zeros(len(grid))
    for entrena, valida in GroupKFold(min(5, grid["cod_barrio"].nunique())).split(X, y, groups=grid["cod_barrio"]):
        oof[valida] = _modelo().fit(X.iloc[entrena], y.iloc[entrena]).predict(X.iloc[valida])
    base = grid["total_ciudad"] * grid["pob_tramo"] / grid.groupby(["grupo", "mes"])["pob_tramo"].transform("sum")  # solo población
    metricas = {
        "filas_entrenamiento": int(len(grid)),
        "r2_barrios_no_vistos": round(r2_score(y, oof), 4),
        "mae_barrios_no_vistos": round(mean_absolute_error(y, oof), 4),
        "r2_base_solo_poblacion": round(r2_score(y, base), 4),
        "mae_base_solo_poblacion": round(mean_absolute_error(y, base), 4),
        "elasticidad_poblacion": None,
        "validacion": "5 bloques agrupados por barrio; el objetivo se deriva de datos enriquecidos",
    }
    modelo = _modelo().fit(X, y)
    coef = dict(zip(modelo.named_steps["pre"].get_feature_names_out(), modelo.named_steps["glm"].coef_))
    metricas["elasticidad_poblacion"] = round(float(coef["log_pob"]), 3)  # 1 = proporcional a la población
    metricas["_renta_media_std"] = [float(media), float(std)]
    return modelo, grid, metricas


def predict(modelo: Pipeline, indicadores: pd.DataFrame, renta_media_std: tuple[float, float]) -> pd.DataFrame:
    """Actividades que corresponden por barrio, tramo, tipo y mes para unos indicadores (reales o de un escenario)."""
    grid = _grid(indicadores)
    grid["corresponden"] = modelo.predict(_features(grid, *renta_media_std))
    return grid[["cod_barrio", "tramo", "grupo", "mes", "pob_tramo", "corresponden"]]


def escenario_poblacion(indicadores: pd.DataFrame, cod_barrio: int | list[int], tramo: str, cambio_pct: float) -> pd.DataFrame:
    """Copia de los indicadores con el tramo de uno o varios barrios multiplicado por (1 + cambio_pct/100)."""
    out = indicadores.copy()
    cods = [cod_barrio] if isinstance(cod_barrio, (int, np.integer)) else list(cod_barrio)
    esta = out["cod_barrio"].isin(cods)
    out.loc[esta, tramo] = (out.loc[esta, tramo] * (1 + cambio_pct / 100)).round()
    return out


def gap_with_real(corresponden: pd.DataFrame, eventos: pd.DataFrame, today: pd.Timestamp, dias: int = rules.VENTANA_CALIBRACION_DIAS) -> pd.DataFrame:
    """Brecha del periodo actual: eventos puntuales reales por barrio y tipo menos lo que le corresponde.

    El total por tipo es el real; el modelo solo decide el reparto. Por construcción la brecha suma 0 por tipo.
    """
    from src.enriched import history

    ventana = eventos[~eventos["larga_duracion"] & eventos["cod_barrio"].notna()
                      & (eventos["fecha_inicio"] <= today.normalize() + pd.Timedelta(days=dias)) & (eventos["fecha_fin"] >= today.normalize())].copy()
    ventana["grupo"] = history.asignar_grupo(ventana["categoria"])
    reales = ventana.groupby(["cod_barrio", "grupo"]).size().rename("reales").reset_index()
    cuota = corresponden.groupby(["cod_barrio", "grupo", "mes"])["corresponden"].sum().reset_index()
    cuota = cuota[cuota["mes"] == today.month].drop(columns="mes")
    cuota["cuota"] = cuota["corresponden"] / cuota.groupby("grupo")["corresponden"].transform("sum")
    total = reales.groupby("grupo")["reales"].sum().rename("total_real")
    out = cuota.drop(columns="corresponden").merge(total, on="grupo").merge(reales, on=["cod_barrio", "grupo"], how="left").fillna({"reales": 0})
    out["corresponden"] = (out["total_real"] * out["cuota"]).round(2)
    out["brecha"] = (out["reales"] - out["corresponden"]).round(2)
    return out[["cod_barrio", "grupo", "reales", "corresponden", "brecha"]]
