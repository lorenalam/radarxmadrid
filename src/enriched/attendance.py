"""C2: aforo, ocupación (reservas), interés y valoración enriquecidos para cada evento real."""
import numpy as np
import pandas as pd

from src.enriched import history, rules


def _sigmoide(z: np.ndarray) -> np.ndarray:
    return 1 / (1 + np.exp(-z))


def generate_attendance(eventos: pd.DataFrame, indicadores: pd.DataFrame) -> pd.DataFrame:
    """Una fila por evento real (`id`), con columnas enriquecidas."""
    rng = np.random.default_rng(rules.SEMILLA + 1)
    ef = rules.EFECTO_OCUPACION
    grupo = history.asignar_grupo(eventos["categoria"])
    renta = indicadores.set_index("cod_barrio")["renta_hogar"]
    renta_z = ((renta - renta.mean()) / renta.std()).reindex(eventos["cod_barrio"]).fillna(0).to_numpy()

    sede_grande = eventos["instalacion"].map(eventos["instalacion"].value_counts()).fillna(0) >= rules.UMBRAL_SEDE_GRANDE
    aforo = grupo.map(rules.AFORO_BASE).to_numpy() * rng.lognormal(0, 0.35, len(eventos)) * np.where(sede_grande, rules.FACTOR_SEDE_GRANDE, 1.0)
    aforo = np.maximum(10, aforo.round(-1 if aforo.mean() > 100 else 0)).astype(int)

    hora = eventos["hora_inicio"].fillna(0)
    z = (
        rules.OCUPACION_BASE_LOGIT
        + ef["gratuito"] * eventos["gratuito"]
        + ef["hora_punta"] * hora.between(17, 20)
        + ef["fin_de_semana"] * (eventos["dia_semana"].fillna(0) >= 5)
        + ef["familiar"] * (grupo == "Familiar e infantil")
        + ef["fiestas"] * (grupo == "Fiestas y Navidad")
        + ef["larga_duracion"] * eventos["larga_duracion"]
        + ef["renta_z"] * renta_z
        + rng.normal(0, rules.OCUPACION_RUIDO, len(eventos))
    )
    ocupacion = np.clip(_sigmoide(z.to_numpy(float)), 0.02, 1.0)
    reservas = np.round(aforo * ocupacion).astype(int)
    valoracion = np.clip(
        rules.VALORACION_MEDIA + rules.VALORACION_EFECTO_OCUPACION * (ocupacion - 0.5) + rng.normal(0, rules.VALORACION_RUIDO, len(eventos)), 1, 5
    )
    return pd.DataFrame(
        {
            "id": eventos["id"],
            "grupo": grupo,
            "aforo": aforo,
            "reservas": reservas,
            "ocupacion_pct": (reservas / aforo * 100).round(1),
            "guardados": rng.poisson(reservas * 0.8 + 5),
            "valoracion": valoracion.round(1),
            "origen": rules.ORIGEN,
        }
    )
