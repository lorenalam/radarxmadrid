"""Barra de filtros de la vista de vecinos."""
from dash import dcc, html

from src.logic.filters import CUANDO
from src.viz import theme

PUBLICOS = {"infancia": "Infancia", "familias": "Familias", "jovenes": "Jóvenes", "mayores": "Mayores", "general": "Público general"}


def _opcion_tipo(grupo: str) -> dict:
    color = theme.COLOR_TIPO[grupo][0]
    return {"label": html.Span([html.I(style={"background": color}), grupo], className="opt-tipo"), "value": grupo}


def barra_filtros(distritos: list[str], personas: list[str]) -> html.Details:
    return html.Details(
        [
            html.Summary("Filtros", className="filtros-resumen"),
            html.Div(
                [
                    dcc.Dropdown(id="f-persona", options=personas, placeholder="Ver como…", className="selector selector-persona"),
                    dcc.RadioItems(id="f-cuando", options=[{"label": v, "value": k} for k, v in CUANDO.items()], value="semana", className="chips chips-uno", inline=True),
                    dcc.Dropdown(id="f-distrito", options=distritos, placeholder="Distrito", className="selector"),
                    dcc.Dropdown(id="f-publico", options=[{"label": v, "value": k} for k, v in PUBLICOS.items()], placeholder="Público", className="selector"),
                    dcc.Checklist(id="f-extras", options=[{"label": "Gratis", "value": "gratis"}, {"label": "Accesible", "value": "accesible"}, {"label": "En cartel", "value": "cartel"}], value=[], className="chips", inline=True),
                ],
                className="fila-filtros",
            ),
            dcc.Checklist(id="f-tipos", options=[_opcion_tipo(g) for g in theme.COLOR_TIPO], value=[], className="chips chips-tipos", inline=True),
        ],
        open=True,
        className="filtros",
    )
