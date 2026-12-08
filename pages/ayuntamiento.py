import dash
from dash import html

dash.register_page(__name__, path="/ayuntamiento", title="RadarXmadrid · Ayuntamiento")
layout = html.Main(html.Div([html.H2("Ayuntamiento"), html.P("Aquí irá el análisis de dónde falta oferta y de qué tipo. En construcción.")], className="panel"), className="pagina")
