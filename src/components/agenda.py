"""Sección «Cuándo pasa» de la vista del Ayuntamiento: oferta por día y mapa de calor de día y hora."""
from dash import dcc, html

from src.components.kpi import chip_origen
from src.data import store
from src.logic import agenda
from src.viz import gap as fig_gap

_GRAFICO = {"displayModeBar": False}


def panel_agenda() -> html.Section:
    ev = store.eventos()
    r = agenda.resumen_semana(ev)
    n = f"{len(agenda.con_fecha(ev)):,}".replace(",", ".")
    return html.Section(
        [
            html.Div([html.H3("Cuándo pasa la oferta"), chip_origen("real", "Agenda real del Ayuntamiento: actividades con fecha de las próximas 5 semanas.")], className="plan-titulo"),
            html.P(
                f"De las {n} actividades con fecha, el {r['dia_fuerte'].lower()} es el día con más oferta ({r['pct_dia_fuerte']:.0f} %) y el fin de semana concentra el {r['pct_finde']:.0f} %.",
                className="resumen-escenario",
            ),
            html.Div(
                [
                    html.Div([html.H4("Día a día", className="plan-sub"), html.P("Fin de semana en gris.", className="nota"),
                              html.Div(dcc.Graph(figure=fig_gap.oferta_diaria(agenda.por_dia(ev)), config=_GRAFICO), role="img", **{"aria-label": "Actividades por día de las próximas cinco semanas, apiladas por tipo."})]),
                    html.Div([html.H4("Qué día y a qué hora", className="plan-sub"), html.P("Cuanto más oscuro, más actividades empiezan a esa hora.", className="nota"),
                              html.Div(dcc.Graph(figure=fig_gap.semana_hora_mapa(agenda.semana_hora(ev)), config=_GRAFICO), role="img", **{"aria-label": "Mapa de calor con las actividades por día de la semana y hora de inicio."})]),
                ],
                className="tipos-fila",
            ),
        ],
        className="panel plan panel-verde",
    )
