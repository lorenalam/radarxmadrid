"""Bloques de la página de metodología."""
from dash import html

from src.components.kpi import chip_origen


def seccion(titulo: str, *hijos, nota: str | None = None) -> html.Section:
    cab = [html.H3(titulo)] + ([html.P(nota, className="nota")] if nota else [])
    return html.Section([*cab, *hijos], className="panel met-seccion")


def tarjeta_origen(tipo: str, que: str, donde: str) -> html.Div:
    return html.Div([chip_origen(tipo), html.P(que, className="met-que"), html.P(donde, className="nota")], className=f"met-origen met-origen-{tipo}")


def tabla(cabeceras: list[str], filas: list[list]) -> html.Div:
    cuerpo = [html.Tr([html.Td(c) for c in f]) for f in filas]
    return html.Div(html.Table([html.Thead(html.Tr([html.Th(c) for c in cabeceras])), html.Tbody(cuerpo)], className="met-tabla"), className="tabla-scroll")


def modelo(titulo: str, pregunta: str, cifras: list[tuple[str, str]], aviso: str, origen: str = "enriquecido", acento: str = "#0072B2") -> html.Div:
    return html.Div(
        [
            html.H4(titulo), html.P(pregunta),
            html.Div([html.Div([html.Div(v, className="kpi-valor"), html.Div(t, className="nota")]) for t, v in cifras], className="met-cifras"),
            html.P(aviso, className="nota"), html.Div([chip_origen(origen, aviso)], className="etiquetas"),
        ],
        className="met-modelo", style={"--acento": acento},
    )
