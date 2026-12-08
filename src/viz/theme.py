"""Tema de Plotly: mismos colores que assets/tokens.css (dirección B Madroño)."""
import plotly.graph_objects as go
import plotly.io as pio

TINTA = "#16231F"
TINTA_2 = "#44524D"
LINEA = "rgba(22, 35, 31, .12)"
MARCA = "#17665A"
ATENCION = "#A8590F"

SECUENCIAL = ["#E6F3F0", "#B4DBD2", "#7CBFB1", "#3F9C8C", "#17665A", "#0C3F37"]
DIVERGENTE = ["#A8590F", "#DDA566", "#F4F4F0", "#7CBFB1", "#17665A"]
# Máximo 6 series; el orden evita parejas confundibles con daltonismo.
CATEGORICA = ["#17665A", "#A8590F", "#0072B2", "#CC79A7", "#56B4E9", "#E69F00"]

FUENTE = "Source Sans 3, system-ui, sans-serif"


def registrar_plantilla() -> None:
    """Registra la plantilla 'madrono' como predeterminada (autosize, sin tamaño fijo)."""
    plantilla = go.layout.Template()
    plantilla.layout = go.Layout(
        font=dict(family=FUENTE, size=13, color=TINTA),
        colorway=CATEGORICA,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=8, t=8, b=8),
        xaxis=dict(gridcolor=LINEA, linecolor=LINEA, tickfont=dict(color=TINTA_2)),
        yaxis=dict(gridcolor=LINEA, linecolor=LINEA, tickfont=dict(color=TINTA_2)),
        hoverlabel=dict(bgcolor=TINTA, font=dict(color="#FFFFFF", family=FUENTE)),
        autosize=True,
    )
    pio.templates["madrono"] = plantilla
    pio.templates.default = "madrono"
