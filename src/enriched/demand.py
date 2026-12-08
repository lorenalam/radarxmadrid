"""C3: demanda vecinal enriquecida por barrio, grupo de actividad y tramo de edad."""
import numpy as np
import pandas as pd

from src.enriched import rules


def generate_demand(indicadores: pd.DataFrame) -> pd.DataFrame:
    """Interés mensual (consultas + guardados) = población del tramo x preferencia x renta x ruido."""
    rng = np.random.default_rng(rules.SEMILLA + 2)
    renta_z = ((indicadores["renta_hogar"] - indicadores["renta_hogar"].mean()) / indicadores["renta_hogar"].std()).to_numpy()
    filas = []
    for tramo in rules.TRAMOS:
        pref = rules.PREFERENCIAS[tramo]
        for j, grupo in enumerate(rules.GRUPOS):
            efecto_renta = 1 + rules.EFECTO_RENTA_DEMANDA.get(grupo, 0.0) * renta_z
            ruido = rng.lognormal(0, rules.DEMANDA_RUIDO, len(indicadores))
            interes = indicadores[tramo].to_numpy() * pref[j] * rules.INTERES_POR_PERSONA_MES * efecto_renta * ruido
            filas.append(
                pd.DataFrame(
                    {"cod_barrio": indicadores["cod_barrio"], "grupo": grupo, "tramo": tramo, "interes_mes": interes.round(1), "origen": rules.ORIGEN}
                )
            )
    return pd.concat(filas, ignore_index=True)
