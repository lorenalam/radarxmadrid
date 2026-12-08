"""Punto de entrada de la app de Dash (eventos de barrio de Madrid)."""
from dash import Dash, html

app = Dash(__name__, title="Eventos de barrio · Madrid")
server = app.server  # lo usa gunicorn en Render

app.layout = html.Main(
    [
        html.H1("Eventos de barrio de Madrid"),
        html.P("Qué hay cerca de ti y qué barrios tienen menos oferta de la que les corresponde."),
        html.P("En construcción."),
    ],
    style={"fontFamily": "system-ui, sans-serif", "maxWidth": "720px", "margin": "4rem auto", "padding": "0 1rem"},
)

if __name__ == "__main__":
    app.run(debug=True)
