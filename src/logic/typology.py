"""Cifras de la sección «Tipos de barrio»: cómo está la oferta en cada tipo y frente a barrios parecidos."""
import pandas as pd

from src.models import typology


def oferta_por_barrio(brecha: pd.DataFrame) -> pd.DataFrame:
    """Una fila por barrio: actividades reales de las próximas 5 semanas, por 1.000 habitantes, y brecha total."""
    b = brecha.groupby(["cod_barrio", "barrio", "distrito", "pob_total"], as_index=False)[["reales", "corresponden", "brecha"]].sum()
    b["reales_por_1000"] = b["reales"] / b["pob_total"] * 1000
    return b


def resumen_tipos(t: typology.Tipologia, brecha: pd.DataFrame) -> pd.DataFrame:
    """Por tipo: nº de barrios, brecha mediana por barrio, % con déficit y actividades por 1.000 habitantes."""
    d = oferta_por_barrio(brecha).merge(t.barrios[["cod_barrio", "tipo"]], on="cod_barrio")
    g = d.groupby("tipo")
    out = pd.DataFrame(
        {
            "barrios": g.size(), "brecha_mediana": g["brecha"].median(), "pct_deficit": g["brecha"].apply(lambda s: (s <= -1).mean() * 100),
            "reales_por_1000": g["reales"].sum() / g["pob_total"].sum() * 1000,
        }
    )
    return out.join(t.perfiles[["nombre"]])


def con_parecidos(t: typology.Tipologia, brecha: pd.DataFrame, cod_barrio: int, n: int = 5) -> pd.DataFrame:
    """El barrio elegido y los n más parecidos, con su oferta por 1.000 habitantes. La columna `elegido` marca el primero."""
    d = oferta_por_barrio(brecha).set_index("cod_barrio")
    codigos = [cod_barrio, *typology.parecidos(t, cod_barrio, n).index]
    out = d.loc[codigos].reset_index()
    out["elegido"] = out["cod_barrio"] == cod_barrio
    return out.merge(t.barrios[["cod_barrio", "tipo"]], on="cod_barrio")


def perfil_comparado(t: typology.Tipologia, cod_barrio: int, n: int = 5) -> pd.DataFrame:
    """Por característica: valor tipificado del barrio elegido y media de sus parecidos (0 = media de Madrid)."""
    vecinos = typology.parecidos(t, cod_barrio, n).index
    return pd.DataFrame(
        {"caracteristica": [typology.CARACTERISTICAS[c] for c in t.z.columns], "barrio": t.z.loc[cod_barrio].values, "parecidos": t.z.loc[vecinos].mean().values}
    )
