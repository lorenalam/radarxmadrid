"""Limpieza de la agenda de eventos."""
import html
import re

import pandas as pd

from src import config
from src.data import accessibility

_PUBLICOS = {
    "Niños": "infancia",
    "Familias": "familias",
    "Jovenes": "jovenes",
    "Mayores": "mayores",
    "PoblaciónGeneral": "general",
    "Discapacitados": "accesible",
}


def _categoria(tipo: object) -> str:
    """Categoría legible a partir de la ruta TIPO (`/contenido/actividades/Musica/Coro`)."""
    if not isinstance(tipo, str):
        return config.CATEGORIA_SIN_TIPO
    partes = tipo.strip("/").split("/")
    clave = partes[2] if len(partes) > 2 else ""
    return config.CATEGORIAS.get(clave, config.CATEGORIA_OTRAS)


def _publicos(audiencia: object) -> list[str]:
    """Lista de públicos declarados en AUDIENCIA (`/usuario/Niños,/usuario/Familias`)."""
    if not isinstance(audiencia, str):
        return []
    etiquetas = (t.rsplit("/", 1)[-1] for t in audiencia.split(","))
    return [_PUBLICOS[e] for e in etiquetas if e in _PUBLICOS]


def _con_publico(df: pd.DataFrame) -> pd.DataFrame:
    """Añade `publicos` (separados por coma) y `publico_origen` (declarado / inferido / sin_dato)."""
    declarados = df["AUDIENCIA"].map(_publicos)
    inferidos = df["categoria"].map(config.PUBLICO_POR_CATEGORIA)
    publicos, origen = [], []
    for decl, inf in zip(declarados, inferidos):
        if decl:
            publicos.append(",".join(decl))
            origen.append("declarado")
        elif isinstance(inf, str):
            publicos.append(inf)
            origen.append("inferido")
        else:
            publicos.append("")
            origen.append("sin_dato")
    return df.assign(publicos=publicos, publico_origen=origen)


def _precio_eur(precio: object) -> float | None:
    """Primer importe en euros del texto libre de PRECIO ('18 euros', '4 euros por persona')."""
    if not isinstance(precio, str):
        return None
    m = re.search(r"(\d+(?:[.,]\d+)?)\s*(?:euros|€)", precio, flags=re.IGNORECASE)
    return float(m.group(1).replace(",", ".")) if m else None


DURACION_MAXIMA_PUNTUAL_DIAS = 14  # más días que esto no es un evento "de un día", aunque el portal no lo marque
_ETIQUETAS_HTML = re.compile(r"<[^>]+>")


def _limpiar_texto(texto: pd.Series) -> pd.Series:
    """Quita etiquetas HTML y entidades (`&amp;` -> `&`, también las codificadas dos veces) y colapsa espacios."""
    limpio = texto.map(lambda t: html.unescape(html.unescape(_ETIQUETAS_HTML.sub(" ", t))) if isinstance(t, str) else t)
    return limpio.str.replace(r"\s+", " ", regex=True).str.strip()


_TEXTO_GRATIS = re.compile(r"gratuit|acceso libre|entrada libre|libre hasta", flags=re.IGNORECASE)


def _con_precio(df: pd.DataFrame) -> pd.DataFrame:
    """Normaliza gratuidad y precio sin inventar importes.

    `GRATUITO = 0` en el portal significa "no marcado", no "de pago": si el texto de precio dice
    que es gratuito (y no trae importe) se considera gratuito. `precio_origen` toma tres valores:
    gratuito, texto (hay importe) y sin_dato (no se sabe; NO se estima).
    """
    dice_gratis = df["precio_texto"].fillna("").str.contains(_TEXTO_GRATIS) & df["precio_eur"].isna()
    gratuito = df["gratuito"] | dice_gratis
    origen = pd.Series("sin_dato", index=df.index)
    origen[df["precio_eur"].notna()] = "texto"
    origen[gratuito] = "gratuito"
    final = df["precio_eur"].where(~gratuito, 0.0)  # NaN si no se sabe
    return df.assign(gratuito=gratuito, precio_final_eur=final, precio_origen=origen)


def clean_events(raw: pd.DataFrame, today: pd.Timestamp) -> pd.DataFrame:
    """Eventos vigentes a fecha `today`, con columnas limpias y en snake_case."""
    df = raw.drop_duplicates("ID-EVENTO").copy()
    df["categoria"] = df["TIPO"].map(_categoria)
    df = _con_publico(df)
    inicio = pd.to_datetime(df["FECHA"].str[:10])
    fin = pd.to_datetime(df["FECHA-FIN"].str[:10])
    larga = df["LARGA-DURACION"].eq(1) | ((fin - inicio).dt.days > DURACION_MAXIMA_PUNTUAL_DIAS)
    codigos = df["ACCESIBILIDAD-INSTALACION"]
    out = pd.DataFrame(
        {
            "id": df["ID-EVENTO"],
            "titulo": _limpiar_texto(df["TITULO"]),
            "descripcion": _limpiar_texto(df["DESCRIPCION"]),
            "fecha_inicio": inicio,
            "fecha_fin": fin,
            "hora": df["HORA"],
            "hora_inicio": pd.to_numeric(df["HORA"].str[:2], errors="coerce"),
            "dia_semana": inicio.dt.day_of_week.where(~larga),  # 0 = lunes; solo puntuales
            "dias_apertura": df["DIAS-SEMANA"].where(larga),  # solo válido en larga duración
            "larga_duracion": larga,  # marca del portal o más de 14 días
            "gratuito": df["GRATUITO"].eq(1),
            "precio_texto": df["PRECIO"],
            "precio_eur": df["PRECIO"].map(_precio_eur),
            "categoria": df["categoria"],
            "publicos": df["publicos"],
            "publico_origen": df["publico_origen"],
            "instalacion": df["NOMBRE-INSTALACION"],
            "accesible": accessibility.has_code(codigos, accessibility.ACCESIBLE),
            "lengua_signos": accessibility.has_code(codigos, accessibility.LENGUA_SIGNOS),
            "direccion": (df["CLASE-VIAL-INSTALACION"].fillna("") + " " + df["NOMBRE-VIA-INSTALACION"].fillna("")).str.strip(),
            "lat": df["LATITUD"],
            "lon": df["LONGITUD"],
            "url": df["CONTENT-URL"],
        }
    )
    vigentes = out[out["fecha_fin"] >= today.normalize()].reset_index(drop=True)
    return _con_precio(vigentes)
