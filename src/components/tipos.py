"""Sección «Tipos de barrio» de la vista del Ayuntamiento: mapa, ficha de cada tipo, brecha por tipo y barrios parecidos."""
from dash import dcc, html

from src.components.kpi import chip_origen
from src.data import store
from src.logic import typology as logica
from src.viz import gap as fig_gap

_AYUDA = (
    "Los barrios se agrupan con K-Means según su perfil real (edad, renta, paro, estudios, población extranjera y densidad). La oferta no entra en el agrupamiento: "
    "se compara después. La brecha sí mezcla datos reales (eventos) con demanda enriquecida."
)
_GRAFICO = {"displayModeBar": False}


def _fila_tipo(i: int, perfil, tono: str) -> html.Tr:
    return html.Tr(
        [
            html.Td([html.I(style={"background": tono}, className="muestra"), f"Tipo {i}"], className="tipo-celda"),
            html.Td(perfil["nombre"].split(", ", 1)[1].capitalize() if ", " in perfil["nombre"] else perfil["nombre"], className="tipo-rasgo"),
            html.Td(f"{perfil['barrios']:.0f}"),
            html.Td(f"{perfil['renta_persona']:,.0f} €".replace(",", ".")),
            html.Td(f"{perfil['pct_65_mas']:.0f} %"),
            html.Td(f"{perfil['pct_0_14']:.0f} %"),
            html.Td(f"{perfil['pct_extranjera']:.0f} %"),
        ]
    )


def ficha_tipos(t) -> html.Div:
    """Tabla que explica cada tipo; sus muestras de color son también la leyenda del mapa."""
    cabecera = html.Tr([html.Th(h) for h in ("Tipo", "Rasgo", "Barrios", "Renta/persona", "65+", "0-14", "Extranj.")])
    filas = [_fila_tipo(i, p, fig_gap.TONOS_TIPO[round((i - 1) * (len(fig_gap.TONOS_TIPO) - 1) / max(len(t.perfiles) - 1, 1))]) for i, p in t.perfiles.iterrows()]
    return html.Div(html.Table([html.Thead(cabecera), html.Tbody(filas)], className="tabla-tipos"), className="tabla-scroll")


def panel_tipos() -> html.Section:
    t = store.tipologia()
    resumen = logica.resumen_tipos(t, store.brecha())
    return html.Section(
        [
            html.Div([html.H3("Tipos de barrio"), chip_origen("mixto", _AYUDA)], className="plan-titulo"),
            html.P(
                f"Los {len(t.barrios)} barrios se agrupan en {t.k} tipos según su población y su renta, de más a menos renta. Cuanto más oscuro, más renta. "
                f"Los barrios forman un continuo (silhouette {t.silhouette:.2f}): los tipos simplifican, no son compartimentos estancos.",
                className="nota",
            ),
            html.Div(
                [
                    html.Div(html.Div(dcc.Graph(figure=fig_gap.mapa_tipos(store.geojson(), t), config=_GRAFICO, className="ay-mapa"), role="img", **{"aria-label": "Mapa de Madrid coloreado por tipo de barrio, de más a menos renta."})),
                    html.Div([ficha_tipos(t), html.H4("¿Qué tipo sale peor parado?", className="plan-sub"), html.Div(dcc.Graph(figure=fig_gap.tipos_brecha(resumen), config=_GRAFICO), role="img", **{"aria-label": "Brecha mediana de actividades por barrio en cada tipo de barrio."})]),
                ],
                className="tipos-fila",
            ),
            html.H4(id="tp-titulo", className="plan-sub"),
            html.P(id="tp-texto", className="resumen-escenario"),
            html.Div(
                [
                    html.Div([html.H4("¿Cuánta oferta tienen?", className="plan-sub"), html.Div(dcc.Graph(id="tp-parecidos", config=_GRAFICO), role="img", **{"aria-label": "Oferta por 1.000 habitantes del barrio elegido frente a los cinco barrios más parecidos."})]),
                    html.Div([html.H4("¿Por qué se parecen?", className="plan-sub"), html.Div(dcc.Graph(id="tp-perfil", config=_GRAFICO), role="img", **{"aria-label": "Perfil del barrio elegido frente a la media de los cinco barrios más parecidos, en las ocho características usadas para agruparlos."})]),
                ],
                className="tipos-fila",
            ),
        ],
        className="panel plan panel-azul",
    )
