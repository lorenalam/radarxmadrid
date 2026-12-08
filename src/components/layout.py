"""Cabecera, pie y estados comunes."""
from dash import dcc, html

NAV = [("Vecinos", "/"), ("Ayuntamiento", "/ayuntamiento"), ("Metodología", "/metodologia")]


def cabecera() -> html.Header:
    return html.Header(
        [
            html.A([html.Img(src="/assets/favicon.svg", alt="", className="logo-icono"), html.Span("RadarXmadrid", className="logo")], href="/", className="marca", **{"aria-label": "RadarXmadrid, ir al inicio"}),
            html.Span("Qué pasa en tu barrio esta semana", className="lema"),
            html.Nav([dcc.Link(n, href=h, id=f"nav-{h.strip('/') or 'vecinos'}", className="nav-link") for n, h in NAV]),
        ],
        className="cabecera",
    )


def pie(fecha_datos: str) -> html.Footer:
    return html.Footer(
        [
            html.Span(f"Datos: Ayuntamiento de Madrid (datos.madrid.es), licencia CC BY 4.0. Foto de la agenda: {fecha_datos}."),
            html.Span("Algunos datos son enriquecidos y se marcan con borde discontinuo."),
        ],
        className="pie",
    )


def estado_vacio(titulo: str, boton_id: str | None = None) -> html.Div:
    hijos = [html.H3(titulo)]
    if boton_id:
        hijos.append(html.Button("Quitar filtros", id=boton_id, className="boton"))
    return html.Div(hijos, className="vacio")


def esqueleto_lista(n: int = 4) -> list[html.Div]:
    """Tarjetas vacías con la forma final mientras carga la primera lista."""
    return [html.Div([html.Div(className="esq-fecha"), html.Div([html.Div(className="esq-linea"), html.Div(className="esq-linea esq-corta")])], className="evento esqueleto", **{"aria-hidden": "true"}) for _ in range(n)]
