"""Vista de vecinos: ¿qué hay cerca de mí esta semana? (layout V1, mapa protagonista)."""
import dash
from dash import Input, Output, State, dcc, html, no_update

from src.components.event_card import tarjeta_evento
from src.components.filters import barra_filtros
from src.components.layout import esqueleto_lista, estado_vacio
from src.data import store
from src.logic import agenda
from src.logic.filters import CUANDO, filtrar, rango_fechas
from src.viz import theme
from src.viz.map import ETIQUETAS_TRAMO, figura_mapa

dash.register_page(__name__, path="/", title="RadarXmadrid · Vecinos")

MAX_TARJETAS = 30
MAX_CARTEL = 15
_DISTRITOS = sorted(store.barrios()["distrito"].unique())

layout = html.Main(
    [
        barra_filtros(_DISTRITOS),
        html.Div(
            [
                html.Section(
                    [
                        html.H2("Dónde pasa", className="titulo-mapa"),
                        html.Div(
                            dcc.Loading(dcc.Graph(id="mapa", config={"displayModeBar": False, "scrollZoom": True}, className="grafico-mapa"), type="dot", color="#101820"),
                            role="img", **{"aria-label": "Mapa de los barrios de Madrid con los eventos del periodo elegido. La lista de al lado recoge los mismos eventos en texto."},
                        ),
                        html.Div(["Eventos por barrio:", *[html.Span([html.I(style={"background": c}), t]) for c, t in zip(theme.SECUENCIAL, ETIQUETAS_TRAMO)]], className="leyenda-mapa"),
                    ],
                    className="panel mapa-panel",
                ),
                html.Aside([html.Div(id="resumen", className="resumen"), html.Div(esqueleto_lista(), id="lista", className="lista")], className="lateral"),
            ],
            className="cuerpo",
        ),
        dcc.Store(id="sel-barrio"), dcc.Store(id="ancho-mapa"),
    ],
    className="pagina",
)


def _aviso_sin_mapa(fechados):
    """Aviso de los eventos con fecha sin coordenadas: salen en la lista pero no en el mapa."""
    sin = agenda.sin_ubicacion(fechados)
    if sin.empty:
        return None
    con = len(fechados) - len(sin)
    return html.Details(
        [
            html.Summary(f"{len(sin)} de {len(fechados)} no salen en el mapa (sin sede indicada)"),
            html.Div(html.I(style={"width": f"{con / len(fechados) * 100:.0f}%"}), className="sin-mapa-barra", title=f"{con} con ubicación"),
            html.Ul([html.Li(f"{t} ({g})") for t, g in zip(sin["titulo"].head(8), sin["grupo"].head(8))]),
        ],
        className="sin-mapa",
    )


@dash.callback(
    Output("mapa", "figure"), Output("lista", "children"), Output("resumen", "children"),
    Input("f-cuando", "value"), Input("f-tipos", "value"), Input("f-distrito", "value"), Input("f-publico", "value"),
    Input("f-extras", "value"), Input("sel-barrio", "data"), Input("ancho-mapa", "data"),
)
def actualizar(cuando, tipos, distrito, publico, extras, barrio, ancho=None):
    ev = store.eventos()
    rango = rango_fechas(cuando, store.fecha_referencia())
    cartel = "cartel" in (extras or [])
    base = dict(grupos=tipos, distrito=distrito, publico=publico, gratis="gratis" in (extras or []), accesible="accesible" in (extras or []))
    en_mapa = filtrar(ev, rango, en_cartel=cartel, **base)  # el mapa muestra todos los barrios; la selección solo resalta
    en_lista = filtrar(ev, rango, barrio=barrio, en_cartel=cartel, **base) if barrio else en_mapa
    nombre = store.barrios().set_index("cod_barrio")["barrio"].get(barrio, "").split(" - ")[0] if barrio else ""
    figura = figura_mapa(store.geojson(), store.barrios(), en_mapa, barrio, (barrio, store.centroides()[barrio]) if barrio else None, ancho)
    fechados, en_cartel = en_lista[~en_lista["larga_duracion"]], en_lista[en_lista["larga_duracion"]]
    n = len(en_lista)
    resumen = [html.Strong(f"{len(fechados)} con fecha" if not cartel else f"{n} eventos"), f" · {CUANDO[cuando].lower()}" + (f" · {nombre}" if nombre else "")]
    if cartel:
        resumen.append(html.Span(f"{len(fechados)} con fecha y {len(en_cartel)} en cartel", className="nota"))
    else:
        otros = len(filtrar(ev, rango, barrio=barrio, en_cartel=True, **base)) - len(fechados)
        if otros > 0:
            resumen.append(html.Span(f"+{otros} en cartel (exposiciones y larga duración): actívalas con «En cartel»", className="nota"))
    aviso = _aviso_sin_mapa(fechados)
    if aviso:
        resumen.append(aviso)
    if barrio:
        resumen.append(html.Button("Ver todos los barrios", id="quitar-barrio", className="boton boton-peq"))
    if n == 0:
        return figura, estado_vacio("No hay eventos con estos filtros", "quitar-filtros"), resumen
    tarjetas = [tarjeta_evento(r) for _, r in fechados.head(MAX_TARJETAS).iterrows()]
    if len(fechados) > MAX_TARJETAS:
        tarjetas.append(html.P(f"Mostrando {MAX_TARJETAS} de {len(fechados)} con fecha. Afina con los filtros.", className="nota"))
    if len(en_cartel):
        tarjetas.append(html.H3(f"En cartel estos días ({len(en_cartel)})", className="titulo-cartel"))
        tarjetas += [tarjeta_evento(r) for _, r in en_cartel.head(MAX_CARTEL).iterrows()]
        if len(en_cartel) > MAX_CARTEL:
            tarjetas.append(html.P(f"Mostrando {MAX_CARTEL} de {len(en_cartel)} en cartel. Afina con los filtros.", className="nota"))
    return figura, tarjetas, resumen


@dash.callback(Output("sel-barrio", "data"), Input("mapa", "clickData"), State("sel-barrio", "data"), prevent_initial_call=True)
def elegir_barrio(click, actual):
    if not click:
        return no_update
    punto = click["points"][0]
    # Barrio del polígono: "location". Punto de evento: el primer dato de "customdata" es su barrio.
    cod = punto.get("location") or (punto.get("customdata") or [None])[0]
    cod = int(cod) if cod else None
    return None if cod == actual else cod


@dash.callback(
    Output("sel-barrio", "data", allow_duplicate=True), Output("f-cuando", "value"), Output("f-tipos", "value"),
    Output("f-distrito", "value"), Output("f-publico", "value"), Output("f-extras", "value"),
    Input("quitar-filtros", "n_clicks"), prevent_initial_call=True,
)
def quitar_filtros(n):
    return (None, "semana", [], None, None, []) if n else (no_update,) * 6


@dash.callback(Output("sel-barrio", "data", allow_duplicate=True), Input("quitar-barrio", "n_clicks"), prevent_initial_call=True)
def quitar_barrio(n):
    return None if n else no_update


# Ancho del mapa en el navegador: sirve para que Madrid entre entero también en el móvil.
dash.clientside_callback(
    "function(_) { var w = window.innerWidth; return w < 900 ? w - 32 : Math.max(w - 480, 300); }",
    Output("ancho-mapa", "data"), Input("url", "pathname"),
)
