"""Vista de vecinos: ¿qué hay cerca de mí esta semana? (layout V1, mapa protagonista)."""
import dash
from dash import Input, Output, State, dcc, html, no_update

from src.components.event_card import tarjeta_evento
from src.components.filters import barra_filtros
from src.components.layout import estado_vacio
from src.data import store
from src.logic.filters import CUANDO, filtrar, rango_fechas
from src.viz import theme
from src.viz.map import ETIQUETAS_TRAMO, figura_mapa

dash.register_page(__name__, path="/", title="RadarXmadrid · Vecinos")

MAX_TARJETAS = 40
_DISTRITOS = sorted(store.barrios()["distrito"].unique())

layout = html.Main(
    [
        barra_filtros(_DISTRITOS),
        html.Div(
            [
                html.Section(
                    [
                        html.H2("Dónde pasa", className="titulo-mapa"),
                        dcc.Loading(dcc.Graph(id="mapa", config={"displayModeBar": False, "scrollZoom": True}, className="grafico-mapa"), type="dot", color="#101820"),
                        html.Div(["Eventos por barrio:", *[html.Span([html.I(style={"background": c}), t]) for c, t in zip(theme.SECUENCIAL, ETIQUETAS_TRAMO)]], className="leyenda-mapa"),
                    ],
                    className="panel mapa-panel",
                ),
                html.Aside([html.Div(id="resumen", className="resumen"), html.Div(id="lista", className="lista")], className="lateral"),
            ],
            className="cuerpo",
        ),
        dcc.Store(id="sel-barrio"),
    ],
    className="pagina",
)


@dash.callback(
    Output("mapa", "figure"), Output("lista", "children"), Output("resumen", "children"),
    Input("f-cuando", "value"), Input("f-tipos", "value"), Input("f-distrito", "value"), Input("f-publico", "value"),
    Input("f-extras", "value"), Input("sel-barrio", "data"),
)
def actualizar(cuando, tipos, distrito, publico, extras, barrio):
    ev = store.eventos()
    rango = rango_fechas(cuando, store.fecha_referencia())
    base = dict(grupos=tipos, distrito=distrito, publico=publico, gratis="gratis" in (extras or []), accesible="accesible" in (extras or []))
    en_mapa = filtrar(ev, rango, **base)  # el mapa muestra todos los barrios; la selección solo resalta
    en_lista = filtrar(ev, rango, barrio=barrio, **base) if barrio else en_mapa
    nombre = store.barrios().set_index("cod_barrio")["barrio"].get(barrio, "").split(" - ")[0] if barrio else ""
    figura = figura_mapa(store.geojson(), store.barrios(), en_mapa, barrio)
    n = len(en_lista)
    resumen = [html.Strong(f"{n} eventos" if n != 1 else "1 evento"), f" · {CUANDO[cuando].lower()}" + (f" · {nombre}" if nombre else "")]
    if barrio:
        resumen.append(html.Button("Ver todos los barrios", id="quitar-barrio", className="boton boton-peq"))
    if n == 0:
        return figura, estado_vacio("No hay eventos con estos filtros", "quitar-filtros"), resumen
    tarjetas = [tarjeta_evento(r) for _, r in en_lista.head(MAX_TARJETAS).iterrows()]
    if n > MAX_TARJETAS:
        tarjetas.append(html.P(f"Mostrando {MAX_TARJETAS} de {n}. Afina con los filtros.", className="nota"))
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
