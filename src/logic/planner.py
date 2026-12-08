"""Planificador de actuaciones: dónde programar N actividades nuevas para reducir más el déficit.

Dos estrategias: "mayor" (cada actividad va a la combinación barrio x tipo con más déficit pendiente) y
"cerrar" (se completa barrio a barrio, empezando por los que menos les falta, para sacar cuantos más del déficit).
Las necesidades (`corresponden`) no cambian: lo que se añade cubre déficit, no lo mueve de sitio.
"""
import pandas as pd

MAX_ACTIVIDADES = 150
UMBRAL_DEFICIT = 0.5  # por debajo de este déficit una celda ya no recibe más actividades
ESTRATEGIAS = {"mayor": "Donde más falta", "cerrar": "Sacar barrios del déficit"}
COSTE_POR_DEFECTO = 2500  # € por actividad: supuesto editable, no un dato


def _celdas(df: pd.DataFrame, tipo: str | None) -> pd.Series:
    celdas = df[df["brecha"] <= -UMBRAL_DEFICIT]
    if tipo:
        celdas = celdas[celdas["grupo"] == tipo]
    return celdas.set_index(["cod_barrio", "barrio", "grupo"])["brecha"].astype(float).copy()


def _secuencia_mayor(pendiente: pd.Series, n_max: int) -> list:
    filas = []
    for _ in range(n_max):
        if pendiente.empty or pendiente.min() > -UMBRAL_DEFICIT:
            break
        clave = pendiente.idxmin()
        filas.append(clave)
        pendiente[clave] += 1
    return filas


def _secuencia_cerrar(df: pd.DataFrame, pendiente: pd.Series, n_max: int) -> list:
    """Barrio a barrio, de menor a mayor déficit total; a cada uno le da lo justo para dejar de tener déficit."""
    totales = df.groupby("cod_barrio")["brecha"].sum()
    filas = []
    for cod in totales[totales <= -1].sort_values(ascending=False).index:
        celdas = pendiente[pendiente.index.get_level_values("cod_barrio") == cod]
        for _ in range(int(-totales[cod])):
            if celdas.empty or celdas.min() > -UMBRAL_DEFICIT or len(filas) >= n_max:
                break
            clave = celdas.idxmin()
            filas.append(clave)
            celdas[clave] += 1
    return filas


def secuencia(df: pd.DataFrame, tipo: str | None = None, estrategia: str = "mayor", n_max: int = MAX_ACTIVIDADES) -> pd.DataFrame:
    """Orden en que se asignarían hasta n_max actividades: una fila por actividad (cod_barrio, barrio, grupo)."""
    pendiente = _celdas(df, tipo)
    filas = _secuencia_cerrar(df, pendiente, n_max) if estrategia == "cerrar" else _secuencia_mayor(pendiente, n_max)
    return pd.DataFrame(filas, columns=["cod_barrio", "barrio", "grupo"])


def deficit_total(df: pd.DataFrame, extra: pd.DataFrame | None = None) -> float:
    """Suma de lo que falta (solo celdas con déficit), tras añadir las actividades de `extra`."""
    brecha = df.set_index(["cod_barrio", "grupo"])["brecha"].astype(float)
    if extra is not None and len(extra):
        brecha = brecha.add(extra.groupby(["cod_barrio", "grupo"]).size(), fill_value=0)
    return float(-brecha[brecha < 0].sum())


def barrios_con_deficit(df: pd.DataFrame, extra: pd.DataFrame | None = None) -> int:
    """Barrios a los que aún les falta 1 o más actividades en total, tras añadir las de `extra`."""
    por_barrio = df.groupby("cod_barrio")["brecha"].sum()
    if extra is not None and len(extra):
        por_barrio = por_barrio.add(extra.groupby("cod_barrio").size(), fill_value=0)
    return int((por_barrio <= -1).sum())


def curva(df: pd.DataFrame, seq: pd.DataFrame, paso: int = 5) -> pd.DataFrame:
    """Barrios que siguen con déficit según cuántas actividades se programen (0, paso, 2·paso…)."""
    puntos = list(range(0, len(seq) + 1, paso))
    if puntos[-1] != len(seq):
        puntos.append(len(seq))
    return pd.DataFrame({"n": puntos, "barrios": [barrios_con_deficit(df, seq.head(n)) for n in puntos]})


def resumen(df: pd.DataFrame, seq: pd.DataFrame, n: int, coste: float) -> dict:
    """Cifras del plan con las n primeras actividades de la secuencia."""
    plan = seq.head(n)
    antes, despues = deficit_total(df), deficit_total(df, plan)
    brecha_barrio = df.groupby("cod_barrio")["brecha"].sum()
    nueva = brecha_barrio.add(plan.groupby("cod_barrio").size(), fill_value=0)
    return {
        "asignadas": len(plan), "sin_asignar": n - len(plan), "antes": antes, "despues": despues,
        "reduccion": (antes - despues) / antes if antes else 0.0, "coste": len(plan) * coste,
        "barrios": plan["cod_barrio"].nunique(),
        "barrios_salen": int(((brecha_barrio <= -1) & (nueva > -1)).sum()),
    }


def plan_por_barrio(seq: pd.DataFrame, n: int) -> pd.DataFrame:
    """Tabla barrio x tipo con cuántas actividades recibe cada barrio, ordenada de más a menos."""
    t = seq.head(n).groupby(["barrio", "grupo"]).size().unstack(fill_value=0)
    return t.loc[t.sum(axis=1).sort_values(ascending=False).index]
