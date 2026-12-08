"""Tarjeta de la persona ficticia elegida en «Ver como…»."""
from dash import html

from src.components.kpi import chip_origen


def tarjeta_persona(p) -> html.Div:
    extras = [f"Hasta {p['presupuesto_max_eur']:g} €", f"Prefiere {p['franja_preferida']}"] + (["Necesita accesibilidad"] if p["necesita_accesibilidad"] else [])
    return html.Div(
        [
            html.Div([html.Strong(f"{p['nombre']}, {p['edad']}"), html.Span(f" · {p['perfil']} · {p['barrio']}")]),
            html.Div([html.Span(t, className="chip") for t in extras] + [chip_origen("simulado", "Persona inventada para la demostración.")], className="etiquetas"),
        ],
        className="persona-card",
    )
