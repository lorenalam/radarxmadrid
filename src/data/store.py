"""Carga (una vez) los datos ya procesados para la app. Solo lee ficheros; no importa geopandas."""
import json
from functools import lru_cache

import pandas as pd

from src import config
from src.synthetic import rules

# Los 6 tipos con color (+ "Otras"): "Cursos y talleres" y "Letras y debate" se unen (docs/DESIGN.md).
_UNIR = {"Cursos y talleres": "Cursos y letras", "Letras y debate": "Cursos y letras"}


def _precio_numerico(df: pd.DataFrame) -> pd.Series:
    """Precio en euros para filtrar por presupuesto: 0 si es gratis, el importe o su estimación; vacío si se desconoce."""
    gratis = df["gratuito"] | (df["precio_clase"] == "probable_gratuito")
    importe = df["precio_eur"].where(df["precio_origen"] == "texto", df["precio_orientativo_eur"])
    return importe.mask(gratis, 0.0)


def grupo_visual(categoria: pd.Series) -> pd.Series:
    grupo = categoria.map(rules.GRUPO_DE_CATEGORIA).fillna(rules.GRUPO_POR_DEFECTO)
    return grupo.replace(_UNIR)


@lru_cache(maxsize=1)
def barrios() -> pd.DataFrame:
    return pd.read_csv(config.PROCESSED / "barrios_indicadores.csv")


@lru_cache(maxsize=1)
def geojson() -> dict:
    return json.loads((config.PROCESSED / "barrios.geojson").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def eventos() -> pd.DataFrame:
    """Eventos (puntuales y de larga duración) con barrio, distrito, tipo visual y afluencia prevista (simulada)."""
    df = pd.read_csv(config.PROCESSED / "eventos.csv", parse_dates=["fecha_inicio", "fecha_fin"])
    df = df.copy()
    b = barrios().set_index("cod_barrio")
    df["barrio"] = df["cod_barrio"].map(b["barrio"]).fillna("")
    df["barrio_corto"] = df["barrio"].str.split(" - ").str[0]
    df["distrito"] = df["cod_barrio"].map(b["distrito"]).fillna("")
    df["grupo"] = grupo_visual(df["categoria"])
    df["precio_num"] = _precio_numerico(df)
    afluencia = pd.read_csv(config.ROOT / "data" / "synthetic" / "afluencia_prevista.csv")[["id", "nivel"]]
    df = df.merge(afluencia.rename(columns={"nivel": "afluencia"}), on="id", how="left")
    return df.sort_values(["larga_duracion", "fecha_inicio", "hora_inicio"], na_position="last").reset_index(drop=True)


def fecha_referencia() -> pd.Timestamp:
    """Día de la foto de datos: primer día con eventos puntuales. La app lo trata como 'hoy' para ser reproducible."""
    ev = eventos()
    return ev.loc[~ev["larga_duracion"], "fecha_inicio"].min()


def unir_grupo(grupo: pd.Series) -> pd.Series:
    """Pasa los 8 grupos del modelo a los 7 de la interfaz (une Cursos y talleres con Letras y debate)."""
    return grupo.replace(_UNIR)


@lru_cache(maxsize=1)
def brecha() -> pd.DataFrame:
    """Oferta real frente a lo que corresponde, por barrio y tipo de la interfaz (origen mixto)."""
    df = pd.read_csv(config.ROOT / "data" / "synthetic" / "brecha_actual.csv")
    df["grupo"] = unir_grupo(df["grupo"])
    df = df.groupby(["cod_barrio", "grupo"], as_index=False)[["reales", "corresponden", "brecha"]].sum()
    b = barrios().set_index("cod_barrio")
    df["barrio"] = df["cod_barrio"].map(b["barrio"]).str.split(" - ").str[0]
    df["distrito"] = df["cod_barrio"].map(b["distrito"])
    df["pob_total"] = df["cod_barrio"].map(b["pob_total"])
    return df


@lru_cache(maxsize=1)
def necesidades() -> pd.DataFrame:
    """Actividades al mes que corresponden a cada barrio, tramo de edad y tipo (simulado)."""
    df = pd.read_csv(config.ROOT / "data" / "synthetic" / "necesidades_barrio.csv")
    df["grupo"] = unir_grupo(df["grupo"])
    return df.groupby(["cod_barrio", "tramo", "grupo", "mes"], as_index=False)[["pob_tramo", "corresponden"]].agg({"pob_tramo": "first", "corresponden": "sum"})


@lru_cache(maxsize=1)
def modelo_necesidades() -> dict:
    import joblib

    return joblib.load(config.ROOT / "models" / "necesidades.joblib")


@lru_cache(maxsize=1)
def tipologia():
    """Tipos de barrio (K-Means sobre el perfil social). Se calcula una vez al arrancar: son 131 barrios y tarda milisegundos."""
    from src.models import typology

    return typology.ajustar(barrios())


@lru_cache(maxsize=1)
def metricas() -> dict:
    """Métricas de validación de los modelos (models/metricas.json)."""
    return json.loads((config.ROOT / "models" / "metricas.json").read_text(encoding="utf-8"))


@lru_cache(maxsize=1)
def resumen_datos() -> dict:
    """Cifras para la página de metodología, calculadas de los datos reales."""
    todos = pd.read_csv(config.PROCESSED / "eventos.csv", usecols=["larga_duracion", "cod_barrio"])
    return {
        "eventos": len(todos),
        "puntuales": int((~todos["larga_duracion"]).sum()),
        "larga": int(todos["larga_duracion"].sum()),
        "barrios": len(barrios()),
        "habitantes": int(barrios()["pob_total"].sum()),
        "equipamientos": len(pd.read_csv(config.PROCESSED / "equipamientos.csv")),
    }


@lru_cache(maxsize=1)
def personas() -> pd.DataFrame:
    """Seis vecinos ficticios (simulados) para la demostración de «Ver como…»."""
    df = pd.read_csv(config.ROOT / "data" / "synthetic" / "personas.csv")
    df["tipos"] = df["intereses"].apply(lambda t: sorted(set(unir_grupo(pd.Series(t.split(","))))))
    df["distrito"] = df["cod_barrio"].map(barrios().set_index("cod_barrio")["distrito"])
    return df


def persona(nombre: str | None) -> pd.Series | None:
    """Ficha de una persona ficticia por su nombre; None si no existe."""
    df = personas()
    sel = df[df["nombre"] == nombre]
    return sel.iloc[0] if len(sel) else None


@lru_cache(maxsize=1)
def centroides() -> dict[int, tuple[float, float]]:
    """(lat, lon) aproximado del centro de cada barrio: media de los vértices de su polígono mayor."""
    out = {}
    for f in geojson()["features"]:
        g = f["geometry"]
        anillos = [g["coordinates"][0]] if g["type"] == "Polygon" else [p[0] for p in g["coordinates"]]
        mayor = max(anillos, key=len)
        out[int(f["properties"]["cod_barrio"])] = (sum(c[1] for c in mayor) / len(mayor), sum(c[0] for c in mayor) / len(mayor))
    return out
