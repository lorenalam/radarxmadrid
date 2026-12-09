"""Cuándo pasa la oferta: actividades con fecha por día, por día de la semana y hora, y eventos sin ubicación."""
import pandas as pd

DIAS = ["Lunes", "Martes", "Miércoles", "Jueves", "Viernes", "Sábado", "Domingo"]
HORA_MIN, HORA_MAX = 9, 22  # las horas fuera de este rango se agrupan en los extremos


VENTANA_DIAS = 35  # las 5 semanas de la foto real, igual que en la brecha


def con_fecha(ev: pd.DataFrame) -> pd.DataFrame:
    """Eventos puntuales de las próximas 5 semanas (los de larga duración no tienen un día concreto)."""
    p = ev[~ev["larga_duracion"] & ev["fecha_inicio"].notna()]
    return p[p["fecha_inicio"] < p["fecha_inicio"].min() + pd.Timedelta(days=VENTANA_DIAS)]


def por_dia(ev: pd.DataFrame) -> pd.DataFrame:
    """Actividades por día (filas, todos los días del periodo) y tipo (columnas)."""
    p = con_fecha(ev)
    t = p.groupby(["fecha_inicio", "grupo"]).size().unstack(fill_value=0)
    return t.reindex(pd.date_range(p["fecha_inicio"].min(), p["fecha_inicio"].max()), fill_value=0)


def semana_hora(ev: pd.DataFrame) -> pd.DataFrame:
    """Actividades por día de la semana (filas) y hora de inicio (columnas). Solo cuentan las que tienen hora."""
    p = con_fecha(ev).dropna(subset=["hora_inicio", "dia_semana"])
    hora = p["hora_inicio"].astype(int).clip(HORA_MIN, HORA_MAX)
    t = p.groupby([p["dia_semana"].astype(int), hora]).size().unstack(fill_value=0)
    return t.reindex(index=range(7), columns=range(HORA_MIN, HORA_MAX + 1), fill_value=0)


def sin_ubicacion(ev: pd.DataFrame) -> pd.DataFrame:
    """Eventos con fecha que no tienen coordenadas: salen en la lista pero no en el mapa."""
    p = con_fecha(ev)
    return p[p["lat"].isna()]


def resumen_semana(ev: pd.DataFrame) -> dict:
    """El día de la semana con más actividades y el porcentaje que concentra el fin de semana."""
    por_dia_semana = con_fecha(ev).groupby(con_fecha(ev)["fecha_inicio"].dt.dayofweek).size().reindex(range(7), fill_value=0)
    return {"dia_fuerte": DIAS[int(por_dia_semana.idxmax())], "pct_dia_fuerte": por_dia_semana.max() / por_dia_semana.sum() * 100, "pct_finde": por_dia_semana.iloc[5:].sum() / por_dia_semana.sum() * 100}
