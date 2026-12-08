"""C1: histórico semanal enriquecido de eventos por barrio y grupo de actividad."""
import numpy as np
import pandas as pd

from src.enriched import rules


def asignar_grupo(categoria: pd.Series) -> pd.Series:
    return categoria.map(rules.GRUPO_DE_CATEGORIA).fillna(rules.GRUPO_POR_DEFECTO)


def _interpolar_mes(indice_por_mes: dict[int, float], fechas: pd.DatetimeIndex) -> np.ndarray:
    """Índice mensual suavizado: valor en mitad de cada mes e interpolación lineal (cíclica) entre ellos."""
    mitades = np.array([pd.Timestamp(2001, m, 15).day_of_year for m in range(1, 13)])
    valores = np.array([indice_por_mes[m] for m in range(1, 13)])
    xs = np.concatenate([mitades - 365, mitades, mitades + 365])
    return np.interp(fechas.day_of_year, xs, np.tile(valores, 3))


def _estacionalidad(lunes: pd.DatetimeIndex) -> np.ndarray:
    """Matriz (semanas x grupos) con el índice estacional de cada grupo."""
    mitad_semana = lunes + pd.Timedelta(days=3)
    general = _interpolar_mes(rules.ESTACION_MES, mitad_semana)
    fiestas = _interpolar_mes(rules.ESTACION_FIESTAS, mitad_semana)
    matriz = np.tile(general[:, None], (1, len(rules.GRUPOS)))
    matriz[:, rules.GRUPOS.index("Fiestas y Navidad")] = fiestas
    return matriz


def _tasas_base(eventos: pd.DataFrame, barrios: pd.Index) -> np.ndarray:
    """Matriz (barrios x grupos): eventos puntuales reales por barrio y grupo, suavizada."""
    puntuales = eventos[~eventos["larga_duracion"] & eventos["cod_barrio"].notna()].copy()
    puntuales["grupo"] = asignar_grupo(puntuales["categoria"])
    cuenta = puntuales.groupby(["cod_barrio", "grupo"]).size().unstack(fill_value=0)
    cuenta = cuenta.reindex(index=barrios, columns=rules.GRUPOS, fill_value=0).to_numpy(float)
    mezcla_global = cuenta.sum(axis=0) / cuenta.sum()
    total_barrio = cuenta.sum(axis=1, keepdims=True)
    cuota = (cuenta + rules.SUAVIZADO_EVENTOS * mezcla_global) / (total_barrio + rules.SUAVIZADO_EVENTOS)
    return (total_barrio + rules.SUAVIZADO_EVENTOS) * cuota


def generate_history(eventos: pd.DataFrame, barrios: pd.Index, today: pd.Timestamp) -> pd.DataFrame:
    """Dos años de eventos semanales. Se escala para que la semana típica de la foto real (hoy +5 semanas) coincida."""
    rng = np.random.default_rng(rules.SEMILLA)
    lunes_actual = today.normalize() - pd.Timedelta(days=today.day_of_week)
    semanas = pd.date_range(end=lunes_actual - pd.Timedelta(weeks=1), periods=rules.N_SEMANAS, freq="7D")
    tasa = _tasas_base(eventos, barrios)

    futuras = pd.date_range(lunes_actual, periods=rules.VENTANA_CALIBRACION_DIAS // 7, freq="7D")
    esperado_semana = (_estacionalidad(futuras) * tasa.sum(axis=0)).sum() / len(futuras)
    ventana = (eventos["fecha_inicio"] >= today.normalize()) & (eventos["fecha_inicio"] <= today.normalize() + pd.Timedelta(days=rules.VENTANA_CALIBRACION_DIAS))
    real_semana = (ventana & ~eventos["larga_duracion"]).sum() / len(futuras)
    escala = real_semana / esperado_semana

    tendencia = np.linspace(*rules.TENDENCIA, rules.N_SEMANAS)
    mu = escala * tendencia[:, None, None] * _estacionalidad(semanas)[:, None, :] * tasa[None, :, :]
    muestra = rng.poisson(rng.gamma(rules.DISPERSION, mu / rules.DISPERSION))

    idx = np.argwhere(muestra > 0)
    return pd.DataFrame(
        {
            "semana": semanas[idx[:, 0]].date,
            "cod_barrio": barrios.to_numpy()[idx[:, 1]],
            "grupo": np.array(rules.GRUPOS)[idx[:, 2]],
            "eventos": muestra[muestra > 0],
            "origen": rules.ORIGEN,
        }
    )
