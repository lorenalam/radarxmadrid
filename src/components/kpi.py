"""Tarjeta de cifra clave y chip de origen del dato (Real / Orientativo / Enriquecido / Mixto)."""
from dash import html

ORIGEN = {"real": ("Real", ""), "orientativo": ("Orientativo", "chip-orient"), "enriquecido": ("Enriquecido", "chip-enr"), "mixto": ("Real + enriquecido", "chip-orient")}


def chip_origen(tipo: str, ayuda: str = "") -> html.Span:
    texto, clase = ORIGEN[tipo]
    return html.Span(texto, className=f"chip {clase}".strip(), title=ayuda)


def kpi(titulo: str, valor: str, detalle: str, origen: str = "mixto", acento: str | None = None) -> html.Div:
    """Tarjeta de cifra. `acento` (un color) pinta una franja superior que relaciona la cifra con lo que mide."""
    extra = {"className": "kpi kpi-acento", "style": {"--acento": acento}} if acento else {"className": "kpi"}
    return html.Div([html.Div(titulo, className="kpi-titulo"), html.Div(valor, className="kpi-valor"), html.Div([html.Span(detalle), chip_origen(origen)], className="kpi-detalle")], **extra)
