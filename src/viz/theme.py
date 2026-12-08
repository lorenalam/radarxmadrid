"""Tema de Plotly: mismos colores que assets/tokens.css (dirección Placa con color)."""
import plotly.graph_objects as go
import plotly.io as pio

TINTA = "#101820"
TINTA_2 = "#3A4650"
LINEA = "rgba(16, 24, 32, .18)"
SENAL = "#E8B000"

# Cantidad: grises. Brecha: faltan (oro) a sobran (pizarra), con el centro neutro.
SECUENCIAL = ["#F1F1F1", "#D9D9D9", "#BDBDBD", "#9A9A9A", "#777777", "#4D4D4D"]
DIVERGENTE = ["#8A6100", "#E8B000", "#F4F4F0", "#9AA5AE", "#101820"]

# Tipo de actividad (Okabe-Ito): relleno y color del texto que va encima.
COLOR_TIPO = {
    "Música": ("#0072B2", "#FFFFFF"),
    "Escena": ("#D55E00", TINTA),
    "Familiar e infantil": ("#009E73", TINTA),
    "Fiestas y Navidad": ("#E8B000", TINTA),
    "Exposiciones y cine": ("#CC79A7", TINTA),
    "Cursos y letras": ("#56B4E9", TINTA),
    "Otras": ("#8A949C", TINTA),
}
# Máximo 6 series de color (más "Otras" en gris).
CATEGORICA = [c[0] for t, c in COLOR_TIPO.items() if t != "Otras"]

FUENTE = "Public Sans, system-ui, sans-serif"
FUENTE_TITULO = "Bricolage Grotesque, system-ui, sans-serif"


def registrar_plantilla() -> None:
    """Registra la plantilla 'placa' como predeterminada (autosize, sin tamaño fijo)."""
    plantilla = go.layout.Template()
    plantilla.layout = go.Layout(
        font=dict(family=FUENTE, size=13, color=TINTA),
        title=dict(font=dict(family=FUENTE_TITULO, size=18, color=TINTA)),
        colorway=CATEGORICA,
        paper_bgcolor="rgba(0,0,0,0)",
        plot_bgcolor="rgba(0,0,0,0)",
        margin=dict(l=8, r=8, t=8, b=8),
        xaxis=dict(gridcolor=LINEA, linecolor=TINTA, tickfont=dict(color=TINTA_2)),
        yaxis=dict(gridcolor=LINEA, linecolor=TINTA, tickfont=dict(color=TINTA_2)),
        hoverlabel=dict(bgcolor=TINTA, font=dict(color="#FFFFFF", family=FUENTE)),
        autosize=True,
    )
    pio.templates["placa"] = plantilla
    pio.templates.default = "placa"
