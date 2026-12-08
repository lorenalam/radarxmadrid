"""Panel del planificador de actuaciones (vista del Ayuntamiento): controles y huecos para sus resultados."""
from dash import dcc, html

from src.components.kpi import chip_origen
from src.logic import planner
from src.viz import theme

_AYUDA = (
    "Reparte N actividades nuevas entre barrios y tipos para cubrir el déficit. Usa la brecha del modelo de necesidades (que se apoya en demanda enriquecida) "
    "y un coste por actividad que tú puedes cambiar: es un supuesto, no un dato."
)
_GRAFICO = {"displayModeBar": False}


def panel_planificador() -> html.Section:
    tipos = [{"label": "Todos los tipos", "value": ""}] + [{"label": t, "value": t} for t in theme.COLOR_TIPO if t != "Otras"] + [{"label": "Otras", "value": "Otras"}]
    return html.Section(
        [
            html.Div([html.H3("Planificador de actuaciones"), chip_origen("enriquecido", _AYUDA)], className="plan-titulo"),
            html.P("¿Dónde programar actividades nuevas para reducir el déficit? Elige cuántas, de qué tipo y con qué criterio.", className="nota"),
            html.Div(
                [
                    html.Div([html.Label("Actividades nuevas", htmlFor="pl-n", className="nota"), dcc.Slider(id="pl-n", min=10, max=planner.MAX_ACTIVIDADES, step=10, value=50, marks={10: "10", 50: "50", 100: "100", 150: "150"}, tooltip={"placement": "bottom"})], className="plan-control plan-control-ancho"),
                    html.Div([html.Label("Tipo", htmlFor="pl-tipo", className="nota"), dcc.Dropdown(id="pl-tipo", options=tipos, value="", clearable=False, className="selector")], className="plan-control"),
                    html.Div([html.Label("Criterio", className="nota"), dcc.RadioItems(id="pl-estrategia", options=[{"label": v, "value": k} for k, v in planner.ESTRATEGIAS.items()], value="cerrar", className="chips", inline=True)], className="plan-control"),
                    html.Div([html.Label("Coste por actividad (€, supuesto)", htmlFor="pl-coste", className="nota"), dcc.Input(id="pl-coste", type="number", min=0, step=100, value=planner.COSTE_POR_DEFECTO, debounce=True, className="campo")], className="plan-control"),
                ],
                className="plan-controles",
            ),
            html.Div(id="pl-kpis", className="kpis"),
            html.P(id="pl-nota", className="resumen-escenario"),
            html.Div(
                [
                    html.Div([html.H4("Dónde ponerlas", className="plan-sub"), html.Div(dcc.Graph(id="pl-barras", config=_GRAFICO), role="img", **{"aria-label": "Barras apiladas con las actividades nuevas que recibe cada barrio, por tipo."})]),
                    html.Div([html.H4("Cuántos barrios dejan de tener déficit", className="plan-sub"), html.Div(dcc.Graph(id="pl-curva", config=_GRAFICO), role="img", **{"aria-label": "Líneas con los barrios que siguen con déficit según las actividades programadas, para cada criterio."})]),
                ],
                className="plan-graficos",
            ),
            html.Div([html.Button("Descargar plan (CSV)", id="pl-descargar", n_clicks=0, className="boton"), dcc.Download(id="pl-descarga")], className="plan-pie"),
        ],
        className="panel plan plan-herramienta",
    )
