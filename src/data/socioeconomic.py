"""Indicadores socioeconómicos reales por barrio (panel del Ayuntamiento)."""
import pandas as pd

from src import config


def _ultimo_valor(panel: pd.DataFrame, mascara: pd.Series, nombre: str) -> pd.Series:
    """Valor del año más reciente disponible de un indicador, indexado por código del panel."""
    filas = panel[mascara]
    filas = filas[filas["año"] == filas["año"].max()].copy()
    filas["valor"] = pd.to_numeric(filas["valor_indicador"].astype(str).str.replace(",", ".", regex=False), errors="coerce")
    filas["cod_panel"] = filas["cod_barrio"].astype(int)
    return filas.drop_duplicates("cod_panel").set_index("cod_panel")["valor"].rename(nombre)


def build_socioeconomic(panel: pd.DataFrame, barrios: pd.DataFrame) -> pd.DataFrame:
    """Renta, paro y estudios superiores por barrio, con el `cod_barrio` del resto del proyecto."""
    ind = panel["indicador_completo"]
    nivel2 = panel["indicador_nivel2"]
    renta_hogar = _ultimo_valor(panel, ind.eq(config.PANEL_RENTA_HOGAR), "renta_hogar")
    renta_persona = _ultimo_valor(panel, ind.eq(config.PANEL_RENTA_PERSONA) & nivel2.eq("Neta"), "renta_persona")
    paro = _ultimo_valor(panel, ind.eq(config.PANEL_PARO), "tasa_paro")
    estudios_total = _ultimo_valor(panel, ind.eq(config.PANEL_ESTUDIOS_TOTAL) & nivel2.eq("Total"), "estudios_total")
    estudios_sup = _ultimo_valor(panel, ind.str.startswith(config.PANEL_ESTUDIOS_SUPERIORES_PREFIJO, na=False), "estudios_sup")

    tabla = pd.concat([renta_hogar, renta_persona, paro, estudios_total, estudios_sup], axis=1)
    tabla["pct_estudios_superiores"] = (tabla["estudios_sup"] / tabla["estudios_total"] * 100).round(1)
    tabla = tabla.drop(columns=["estudios_total", "estudios_sup"])
    claves = barrios[["cod_barrio", "cod_panel"]].set_index("cod_panel")
    return claves.join(tabla).set_index("cod_barrio")
