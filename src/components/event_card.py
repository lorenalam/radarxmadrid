"""Tarjeta de evento: fecha con el color del tipo, título, lugar y etiquetas."""
from dash import html

from src.logic import format as fmt
from src.viz import theme


def tarjeta_evento(row) -> html.Article:
    relleno, texto = theme.COLOR_TIPO[row["grupo"]]
    texto_precio, orientativo = fmt.precio(row)
    etiquetas = [
        html.Span(row["grupo"], className="chip", style={"background": relleno, "color": texto}),
        html.Span(texto_precio, className="chip chip-orient" if orientativo else "chip"),
    ]
    if row.get("accesible"):
        etiquetas.append(html.Span("Accesible", className="chip"))
    if row.get("afluencia") == "alta":
        etiquetas.append(html.Span("Suele llenarse · enriquecido", className="chip chip-enr"))
    lugar = ", ".join(x for x in (str(row["instalacion"]) if str(row["instalacion"]) != "nan" else "", row["barrio_corto"]) if x)
    titulo = html.A(row["titulo"], href=row["url"], target="_blank", rel="noopener") if isinstance(row.get("url"), str) else row["titulo"]
    if row["larga_duracion"]:
        dias = fmt.dias_apertura(row.get("dias_apertura"))
        if dias:
            etiquetas.append(html.Span(dias, className="chip"))
        tile = [html.Small("Hasta", className="hasta"), fmt.fecha_corta(row["fecha_fin"]), html.Small("En cartel")]
    else:
        tile = [fmt.fecha_corta(row["fecha_inicio"]), html.Small(fmt.hora(row))]
    return html.Article(
        [
            html.Div(tile, className="fecha", style={"background": relleno, "color": texto}),
            html.Div([html.H3(titulo), html.P(lugar), html.Div(etiquetas, className="etiquetas")]),
        ],
        className="evento",
    )
