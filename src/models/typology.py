"""Tipos de barrio: K-Means sobre el perfil social y demográfico (datos reales del padrón y la renta).

Sirve para comparar cada barrio con otros parecidos: si dos barrios se parecen y uno tiene mucha menos oferta,
la diferencia no se explica por su población. La oferta NO entra en el agrupamiento: es lo que se compara después.
"""
from dataclasses import dataclass

import numpy as np
import pandas as pd
from sklearn.cluster import KMeans
from sklearn.metrics import silhouette_score
from sklearn.preprocessing import StandardScaler

CARACTERISTICAS = {
    "pct_0_14": "% de 0 a 14 años", "pct_15_29": "% de 15 a 29 años", "pct_65_mas": "% de 65 o más", "renta_persona": "Renta por persona",
    "tasa_paro": "Tasa de paro", "pct_estudios_superiores": "% con estudios superiores", "pct_extranjera": "% de población extranjera", "densidad": "Densidad (miles/km²)",
}
K_POSIBLES = range(3, 7)
MIN_BARRIOS = 8  # un tipo con menos barrios no sirve para comparar
SEMILLA = 0
# Cómo se nombra un tipo según lo que más lo distingue de la media de Madrid: (característica, signo) -> texto
DESCRIPTORES = {
    ("pct_0_14", 1): "con muchos niños", ("pct_0_14", -1): "con pocos niños", ("pct_15_29", 1): "jóvenes", ("pct_15_29", -1): "con pocos jóvenes",
    ("pct_65_mas", 1): "envejecidos", ("pct_65_mas", -1): "de población joven", ("renta_persona", 1): "de renta alta", ("renta_persona", -1): "de renta baja",
    ("tasa_paro", 1): "con más paro", ("tasa_paro", -1): "con poco paro", ("pct_estudios_superiores", 1): "con estudios altos", ("pct_estudios_superiores", -1): "con pocos estudios superiores",
    ("pct_extranjera", 1): "muy diversos", ("pct_extranjera", -1): "con poca población extranjera", ("densidad", 1): "muy densos", ("densidad", -1): "poco densos",
}


@dataclass
class Tipologia:
    barrios: pd.DataFrame  # cod_barrio, tipo (int), nombre_tipo y las características
    perfiles: pd.DataFrame  # una fila por tipo con la mediana de cada característica y nº de barrios
    z: pd.DataFrame  # barrios en el espacio estandarizado (para buscar parecidos)
    k: int
    silhouette: float


def caracteristicas(barrios: pd.DataFrame) -> pd.DataFrame:
    """Perfil de cada barrio con las ocho características usadas para agrupar."""
    f = pd.DataFrame({"cod_barrio": barrios["cod_barrio"]})
    for tramo in ("0_14", "15_29", "65_mas"):
        f[f"pct_{tramo}"] = barrios[f"pob_{tramo}"] / barrios["pob_total"] * 100
    f["renta_persona"] = barrios["renta_persona"]
    f["tasa_paro"] = barrios["tasa_paro"]
    f["pct_estudios_superiores"] = barrios["pct_estudios_superiores"]
    f["pct_extranjera"] = barrios["pct_extranjera"]
    f["densidad"] = barrios["pob_total"] / barrios["area_km2"] / 1000
    cols = list(CARACTERISTICAS)
    f[cols] = f[cols].fillna(f[cols].median())
    return f


def _elegir_k(x: np.ndarray) -> tuple[int, float]:
    """El k con mejor silhouette entre los que no dejan ningún tipo con menos de MIN_BARRIOS barrios."""
    mejor = None
    for k in K_POSIBLES:
        etiquetas = KMeans(k, n_init=20, random_state=SEMILLA).fit_predict(x)
        if np.bincount(etiquetas).min() < MIN_BARRIOS:
            continue
        s = silhouette_score(x, etiquetas)
        if mejor is None or s > mejor[1]:
            mejor = (k, float(s))
    return mejor


NIVELES_RENTA = {
    3: ["alta", "media", "baja"], 4: ["alta", "media-alta", "media-baja", "baja"],
    5: ["más alta", "media-alta", "media", "media-baja", "más baja"], 6: ["más alta", "alta", "media-alta", "media-baja", "baja", "más baja"],
}
RASGOS_SECUNDARIOS = [c for c in CARACTERISTICAS if c not in ("renta_persona", "pct_estudios_superiores", "tasa_paro")]


def nombrar(centro: pd.Series, posicion: int, k: int) -> str:
    """Nombre llano del tipo: su nivel de renta (según su posición de más a menos renta) y el rasgo no económico que más lo distingue."""
    rasgo = centro[RASGOS_SECUNDARIOS].abs().idxmax()
    return f"Renta {NIVELES_RENTA[k][posicion - 1]}, {DESCRIPTORES[(rasgo, 1 if centro[rasgo] > 0 else -1)]}"


def ajustar(barrios: pd.DataFrame) -> Tipologia:
    f = caracteristicas(barrios)
    cols = list(CARACTERISTICAS)
    z = pd.DataFrame(StandardScaler().fit_transform(f[cols]), columns=cols, index=f["cod_barrio"])
    k, sil = _elegir_k(z.values)
    etiquetas = KMeans(k, n_init=20, random_state=SEMILLA).fit_predict(z.values)
    f["tipo"] = etiquetas
    centros = z.groupby(etiquetas).mean()
    # Los tipos se numeran de mayor a menor renta, para que "tipo 1" signifique lo mismo siempre
    orden = f.groupby("tipo")["renta_persona"].median().sort_values(ascending=False).index
    renumerar = {viejo: nuevo for nuevo, viejo in enumerate(orden, 1)}
    f["tipo"] = f["tipo"].map(renumerar)
    nombres = {renumerar[t]: nombrar(centros.loc[t], renumerar[t], k) for t in centros.index}
    f["nombre_tipo"] = f["tipo"].map(nombres)
    perfiles = f.groupby("tipo")[cols].median().assign(barrios=f.groupby("tipo").size(), nombre=pd.Series(nombres))
    return Tipologia(barrios=f, perfiles=perfiles, z=z, k=k, silhouette=sil)


def parecidos(t: Tipologia, cod_barrio: int, n: int = 5) -> pd.Series:
    """Los n barrios más parecidos (distancia en el espacio estandarizado). Devuelve cod_barrio -> distancia."""
    d = np.sqrt(((t.z - t.z.loc[cod_barrio]) ** 2).sum(axis=1)).drop(cod_barrio)
    return d.nsmallest(n)
