"""Tarjeta de cifra clave y chip de origen del dato (Real / Orientativo / Simulado / Mixto)."""
from dash import html

ORIGEN = {"real": ("Real", ""), "orientativo": ("Orientativo", "chip-orient"), "simulado": ("Simulado", "chip-sim"), "mixto": ("Real + simulado", "chip-orient")}


def chip_origen(tipo: str, ayuda: str = "") -> html.Span:
    texto, clase = ORIGEN[tipo]
    return html.Span(texto, className=f"chip {clase}".strip(), title=ayuda)


def kpi(titulo: str, valor: str, detalle: str, origen: str = "mixto") -> html.Div:
    return html.Div([html.Div(titulo, className="kpi-titulo"), html.Div(valor, className="kpi-valor"), html.Div([html.Span(detalle), chip_origen(origen)], className="kpi-detalle")], className="kpi")
