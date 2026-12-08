"""Modelo 1: afluencia prevista de cada evento (% de aforo que se llenará).

Regresión con gradient boosting. El objetivo (`ocupacion_pct`) es ENRIQUECIDO (ver docs/ENRIQUECIDOS.md),
así que el modelo redescubre las reglas con que se generó: es una demostración de método.
Validación agrupada por sede (un evento nunca se predice con su propia sede en el entrenamiento).
"""
import numpy as np
import pandas as pd
from scipy.stats import norm
from sklearn.base import BaseEstimator, RegressorMixin
from sklearn.ensemble import HistGradientBoostingRegressor
from sklearn.metrics import mean_absolute_error, r2_score
from sklearn.model_selection import GroupKFold, cross_val_predict

from src.enriched import rules

UMBRAL_LLENO_PCT = 80.0  # "se llena" = ocupación >= 80 %
NIVELES = [(75.0, "alta"), (50.0, "media"), (0.0, "baja")]  # desde el umbral hacia abajo


def build_features(eventos: pd.DataFrame, ocupacion: pd.DataFrame, indicadores: pd.DataFrame) -> pd.DataFrame:
    """Tabla de variables (una fila por evento, mismo orden que `eventos` unido con `ocupacion`)."""
    df = eventos.merge(ocupacion[["id", "grupo", "aforo", "ocupacion_pct"]], on="id")
    renta = indicadores.set_index("cod_barrio")["renta_hogar"]
    return pd.DataFrame(
        {
            "grupo": pd.Categorical(df["grupo"], categories=rules.GRUPOS),
            "hora_inicio": df["hora_inicio"].fillna(-1),
            "dia_semana": df["dia_semana"].fillna(-1),
            "gratuito": df["gratuito"].astype(int),
            "larga_duracion": df["larga_duracion"].astype(int),
            "log_aforo": np.log(df["aforo"]),
            "renta_hogar": df["cod_barrio"].map(renta).fillna(renta.median()),
            "p_pago": df["p_pago"].fillna(0.5),
        }
    ).assign(id=df["id"].to_numpy(), sede=df["instalacion"].to_numpy(), objetivo=df["ocupacion_pct"].to_numpy())


def _modelo() -> HistGradientBoostingRegressor:
    return HistGradientBoostingRegressor(
        max_depth=3, learning_rate=0.05, max_iter=250, categorical_features="from_dtype", random_state=rules.SEMILLA
    )


def _grupos_por_sede(sede: pd.Series) -> np.ndarray:
    """Un grupo por sede; los eventos sin sede forman un grupo cada uno."""
    return sede.fillna(pd.Series([f"sin_sede_{i}" for i in range(len(sede))], index=sede.index)).to_numpy()


def train(tabla: pd.DataFrame) -> tuple[HistGradientBoostingRegressor, pd.DataFrame, dict]:
    """Devuelve el modelo final, predicciones fuera de muestra por evento y las métricas."""
    X, y = tabla.drop(columns=["id", "sede", "objetivo"]), tabla["objetivo"]
    grupos = _grupos_por_sede(tabla["sede"])
    cv = GroupKFold(n_splits=min(5, len(set(grupos))))
    oof = cross_val_predict(_modelo(), X, y, cv=cv, groups=grupos)
    base = cross_val_predict(_ModaGrupo(), X, y, cv=cv, groups=grupos)
    sigma = float(np.sqrt(np.mean((y - oof) ** 2)))
    prediccion = pd.DataFrame({"id": tabla["id"], "ocupacion_prevista_pct": np.clip(oof, 2, 100).round(1)})
    prediccion["prob_llenarse"] = (1 - norm.cdf((UMBRAL_LLENO_PCT - prediccion["ocupacion_prevista_pct"]) / sigma)).round(2)
    prediccion["nivel"] = prediccion["ocupacion_prevista_pct"].map(_nivel)
    metricas = {
        "n_eventos": int(len(tabla)),
        "r2_validacion": round(r2_score(y, oof), 3),
        "mae_validacion_pct": round(mean_absolute_error(y, oof), 2),
        "r2_base_media_por_grupo": round(r2_score(y, base), 3),
        "mae_base_pct": round(mean_absolute_error(y, base), 2),
        "sigma_error_pct": round(sigma, 2),
        "validacion": "5 bloques agrupados por sede; el objetivo es enriquecido",
    }
    return _modelo().fit(X, y), prediccion, metricas


def _nivel(ocupacion: float) -> str:
    return next(nombre for umbral, nombre in NIVELES if ocupacion >= umbral)


class _ModaGrupo(RegressorMixin, BaseEstimator):
    """Línea base: ocupación media del grupo de actividad."""

    def fit(self, X, y):
        self.medias_ = pd.Series(np.asarray(y)).groupby(X["grupo"].to_numpy()).mean()
        self.global_ = float(np.mean(y))
        return self

    def predict(self, X):
        return X["grupo"].map(self.medias_).astype(float).fillna(self.global_).to_numpy()
