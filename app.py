"""Punto de entrada de la app de Dash: RadarXmadrid (eventos de barrio de Madrid)."""
import dash
from dash import Dash, Input, Output, dcc, html

from src.components.layout import NAV, cabecera, pie
from src.data import store
from src.viz.theme import registrar_plantilla

registrar_plantilla()

app = Dash(__name__, use_pages=True, suppress_callback_exceptions=True, title="RadarXmadrid", update_title=None)
server = app.server  # lo usa gunicorn en Render
app.index_string = app.index_string.replace("{%favicon%}", '<link rel="icon" type="image/svg+xml" href="/assets/favicon.svg">')

app.layout = html.Div(
    [dcc.Location(id="url"), cabecera(), dash.page_container, pie(store.fecha_referencia().strftime("%d/%m/%Y"))],
    className="app",
)


@app.callback([Output(f"nav-{h.strip('/') or 'vecinos'}", "className") for _, h in NAV], Input("url", "pathname"))
def marcar_activo(ruta):
    return ["nav-link nav-activo" if (ruta or "/") == h else "nav-link" for _, h in NAV]


if __name__ == "__main__":
    app.run(debug=True)
