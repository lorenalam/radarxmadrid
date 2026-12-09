"""Vista del Ayuntamiento: ¿qué barrios tienen menos oferta de la que les corresponde, y de qué tipo? (layout C1)."""
import dash
from dash import Input, Output, State, ctx, dcc, html, no_update

from src.components.agenda import panel_agenda
from src.components.kpi import chip_origen, kpi
from src.components.planner import panel_planificador
from src.components.tipos import panel_tipos
from src.data import store
from src.logic import gap, planner
from src.logic import typology as logica_tipos
from src.viz import gap as fig_gap
from src.viz import theme

dash.register_page(__name__, path="/ayuntamiento", title="RadarXmadrid · Ayuntamiento")

_DISTRITOS = sorted(store.barrios()["distrito"].unique())
_BARRIOS = store.barrios().sort_values("barrio")
_OPCIONES_BARRIO = [{"label": "Todos los barrios", "value": 0}] + [{"label": b.split(" - ")[0], "value": int(c)} for c, b in zip(_BARRIOS["cod_barrio"], _BARRIOS["barrio"])]
_MESES = ["enero", "febrero", "marzo", "abril", "mayo", "junio", "julio", "agosto", "septiembre", "octubre", "noviembre", "diciembre"]
_GRAFICO = {"displayModeBar": False}
_AYUDA = (
    "Compara las actividades reales de las próximas 5 semanas con las que le corresponderían a cada barrio si el total se repartiera según "
    "la necesidad (población por edad y preferencias enriquecidas). Negativo: faltan. Positivo: sobran. La suma por tipo es cero por construcción."
)

layout = html.Main(
    [
        html.Div(
            [
                html.H2("¿Dónde falta oferta y de qué tipo?"),
                chip_origen("mixto", _AYUDA),
                dcc.Dropdown(id="ay-distrito", options=_DISTRITOS, placeholder="Todos los distritos", className="selector"),
            ],
            className="ay-cabecera banner banner-azul",
        ),
        html.Div(id="ay-kpis", className="kpis"),
        html.Div(
            [
                html.Section(
                    [html.H3("Barrios con más déficit, por tipo de actividad"), html.P("Actividades de las próximas 5 semanas frente a las que corresponden. Oro: faltan. Pizarra: sobran.", className="nota"),
                     html.Div(dcc.Graph(id="ay-grid", config=_GRAFICO), role="img", **{"aria-label": "Rejilla de los 15 barrios con más déficit por tipo de actividad: cada celda indica cuántas actividades faltan (negativo) o sobran (positivo)."})],
                    className="panel panel-verde",
                ),
                html.Section(
                    [html.H3("Mapa de la brecha"), html.P("Un clic elige barrio.", className="nota"),
                     html.Div(dcc.Graph(id="ay-mapa", config=_GRAFICO, className="ay-mapa"), role="img", **{"aria-label": "Mapa de Madrid coloreado por barrio según falten o sobren actividades."})],
                    className="panel panel-cielo",
                ),
            ],
            className="ay-fila ay-fila-1",
        ),
        html.Div(
            [
                html.Section([html.H3("Dónde actuar primero"), html.P("Actividades que faltan, en las próximas 5 semanas.", className="nota"), dcc.Graph(id="ay-rank", config=_GRAFICO)], className="panel panel-bermellon"),
                html.Section(
                    [
                        html.H3(id="ay-detalle-titulo"),
                        dcc.Dropdown(id="ay-corr-barrio", options=_OPCIONES_BARRIO, value=0, clearable=False, searchable=True, className="selector selector-barrio", placeholder="Elige un barrio"),
                        html.Div(
                            [
                                dcc.RadioItems(id="ay-tramo", options=[{"label": v, "value": k} for k, v in gap.TRAMOS.items()], value="pob_0_14", className="chips", inline=True),
                                dcc.Dropdown(id="ay-mes", options=[{"label": m.capitalize(), "value": i} for i, m in enumerate(_MESES, 1)], value=int(store.fecha_referencia().month), clearable=False, className="selector"),
                            ],
                            className="fila-filtros",
                        ),
                        html.Label("Si la población de ese tramo cambia:", htmlFor="ay-pct", className="nota"),
                        dcc.Slider(id="ay-pct", min=-30, max=50, step=5, value=0, marks={-30: "-30 %", 0: "0", 25: "+25 %", 50: "+50 %"}, tooltip={"placement": "bottom"}),
                        html.P(id="ay-escenario", className="resumen-escenario"),
                        dcc.Graph(id="ay-necesidades", config=_GRAFICO),
                        html.Div([chip_origen("enriquecido", "El modelo se apoya en una demanda enriquecida: demuestra el método, no descubre nada sobre Madrid.")], className="etiquetas"),
                    ],
                    className="panel panel-rosa",
                ),
            ],
            className="ay-fila ay-fila-2",
        ),
        panel_agenda(),
        panel_tipos(),
        panel_planificador(),
        dcc.Store(id="ay-barrio"),
    ],
    className="pagina",
)


def _df(distrito):
    return gap.filtrar_distrito(store.brecha(), distrito)


@dash.callback(
    Output("ay-kpis", "children"), Output("ay-grid", "figure"), Output("ay-rank", "figure"), Output("ay-mapa", "figure"),
    Input("ay-distrito", "value"), Input("ay-barrio", "data"),
)
def actualizar(distrito, elegido):
    df = _df(distrito)
    sel = gap.barrio_efectivo(df, elegido)
    k = gap.indicadores_clave(df)
    tarjetas = [
        kpi("Barrios con déficit", f"{k['barrios_deficit']} de {k['barrios_total']}", "faltan 1 o más actividades", acento="#D55E00"),
        kpi("Mal repartidas", f"{k['mal_repartidas']:.0f} de {k['reales']:.0f}", f"{k['mal_repartidas'] / max(k['reales'], 1):.0%} habría que moverlas", acento="#0072B2"),
        kpi("Tipo que más falta", k["tipo_peor"], f"faltan {k['tipo_peor_valor']:.0f} en total", acento=theme.COLOR_TIPO.get(k["tipo_peor"], ("#8A949C",))[0]),
        kpi("Barrio con más déficit", k["barrio_peor"], f"faltan {k['barrio_peor_valor']:.1f} actividades", acento="#CC79A7"),
    ]
    return tarjetas, fig_gap.rejilla(df, sel), fig_gap.ranking(df, sel), fig_gap.mapa_brecha(store.geojson(), df, sel)


@dash.callback(
    Output("ay-barrio", "data"), Input("ay-grid", "clickData"), Input("ay-rank", "clickData"), Input("ay-mapa", "clickData"), Input("ay-distrito", "value"),
    prevent_initial_call=True,
)
def elegir(grid, rank, mapa, _distrito):
    if ctx.triggered_id == "ay-distrito":
        return None
    click = {"ay-grid": grid, "ay-rank": rank, "ay-mapa": mapa}.get(ctx.triggered_id)
    return barrio_de_click(ctx.triggered_id, click) if click else no_update


def barrio_de_click(origen: str, click: dict) -> int:
    """Código de barrio según dónde se hizo clic: rejilla, ranking o mapa."""
    p = click["points"][0]
    if origen == "ay-grid":
        return int(p["customdata"][0])
    if origen == "ay-rank":
        return int(p["customdata"])
    return int(p["location"])


# Un clic en el mapa, la rejilla o el ranking elige también el barrio de «Qué le corresponde».
dash.clientside_callback("function(c) { return c ? c : window.dash_clientside.no_update; }", Output("ay-corr-barrio", "value"), Input("ay-barrio", "data"))


@dash.callback(
    Output("ay-detalle-titulo", "children"), Output("ay-necesidades", "figure"), Output("ay-escenario", "children"),
    Input("ay-corr-barrio", "value"), Input("ay-distrito", "value"), Input("ay-tramo", "value"), Input("ay-mes", "value"), Input("ay-pct", "value"),
)
def detalle(barrio, distrito, tramo, mes, pct):
    todos = barrio in (0, None)
    cods = sorted(_df(distrito)["cod_barrio"].unique()) if todos else int(barrio)
    nombre = (distrito or "Madrid") if todos else store.barrios().set_index("cod_barrio").loc[cods, "barrio"].split(" - ")[0]
    base = gap.necesidad_barrio(cods, tramo, mes)
    esc = gap.escenario(cods, tramo, mes, pct)
    dif = esc.sum() - base.sum()
    alcance = "En todos los barrios de " + nombre if todos else nombre
    texto = (
        f"{alcance}, con {pct:+d} % de población de {gap.TRAMOS[tramo]} años, corresponden {esc.sum():.1f} actividades al mes ({dif:+.1f})."
        if pct else f"A {nombre} le corresponden {base.sum():.1f} actividades al mes para {gap.TRAMOS[tramo]} años. Mueve el control para simular un cambio de población."
    )
    return f"Qué le corresponde a {nombre}", fig_gap.necesidades(base, esc), texto


def _plan(distrito, tipo):
    """Las dos secuencias (una por criterio) para el conjunto filtrado."""
    df = _df(distrito)
    return df, {k: planner.secuencia(df, tipo or None, k) for k in planner.ESTRATEGIAS}


@dash.callback(
    Output("pl-kpis", "children"), Output("pl-nota", "children"), Output("pl-barras", "figure"), Output("pl-curva", "figure"),
    Input("ay-distrito", "value"), Input("pl-n", "value"), Input("pl-tipo", "value"), Input("pl-estrategia", "value"), Input("pl-coste", "value"),
)
def planificar(distrito, n, tipo, estrategia, coste):
    coste = planner.COSTE_POR_DEFECTO if coste is None else coste
    df, seqs = _plan(distrito, tipo)
    r = planner.resumen(df, seqs[estrategia], n, coste)
    tarjetas = [
        kpi("Déficit cubierto", f"{r['reduccion']:.0%}", f"de {r['antes']:.0f} actividades que faltan", "enriquecido", acento="#009E73"),
        kpi("Barrios que salen del déficit", f"{r['barrios_salen']}", f"{r['barrios']} barrios reciben actividades", "enriquecido", acento="#0072B2"),
        kpi("Coste estimado", f"{r['coste']:,.0f} €".replace(",", "."), f"{r['asignadas']} actividades a {coste:,.0f} €".replace(",", "."), "enriquecido", acento=theme.TINTA),
        kpi("Déficit que queda", f"{r['despues']:.0f}", "actividades pendientes", "enriquecido", acento="#9AA5AE"),
    ]
    nota = f"Solo se pueden repartir {r['asignadas']} de las {n} actividades: no queda más déficit en ese tipo." if r["sin_asignar"] else ""
    curvas = {k: planner.curva(df, s, 10) for k, s in seqs.items()}
    return tarjetas, nota, fig_gap.plan_barras(planner.plan_por_barrio(seqs[estrategia], n)), fig_gap.plan_curva(curvas, planner.ESTRATEGIAS, n, estrategia)


@dash.callback(
    Output("pl-descarga", "data"), Input("pl-descargar", "n_clicks"),
    State("ay-distrito", "value"), State("pl-n", "value"), State("pl-tipo", "value"), State("pl-estrategia", "value"),
    prevent_initial_call=True,
)
def descargar(_clics, distrito, n, tipo, estrategia):
    _, seqs = _plan(distrito, tipo)
    tabla = planner.plan_por_barrio(seqs[estrategia], n)
    tabla["total"] = tabla.sum(axis=1)
    return dcc.send_data_frame(tabla.reset_index().to_csv, "plan_actuaciones.csv", index=False)


@dash.callback(
    Output("tp-titulo", "children"), Output("tp-texto", "children"), Output("tp-parecidos", "figure"), Output("tp-perfil", "figure"),
    Input("ay-barrio", "data"), Input("ay-distrito", "value"),
)
def barrios_parecidos(elegido, distrito):
    sel = gap.barrio_efectivo(_df(distrito), elegido)
    t, brecha = store.tipologia(), store.brecha()
    d = logica_tipos.con_parecidos(t, brecha, sel)
    nombre, propio = d.iloc[0]["barrio"], d.iloc[0]["reales_por_1000"]
    media = d.iloc[1:]["reales_por_1000"].mean()
    tipo = t.perfiles.loc[d.iloc[0]["tipo"], "nombre"]
    if media > 0 and propio < media:
        texto = f"{nombre} ({tipo.lower()}) tiene {propio:.2f} actividades por 1.000 habitantes; los barrios que más se le parecen, {media:.2f} de media."
    else:
        texto = f"{nombre} ({tipo.lower()}) tiene {propio:.2f} actividades por 1.000 habitantes; los barrios que más se le parecen, {media:.2f} de media: no destaca por tener menos."
    return f"{nombre} frente a los barrios que más se le parecen", texto, fig_gap.parecidos_barras(d), fig_gap.perfil_puntos(logica_tipos.perfil_comparado(t, sel), nombre)
