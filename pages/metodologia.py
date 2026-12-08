import dash
from dash import html

dash.register_page(__name__, path="/metodologia", title="RadarXmadrid · Metodología")
layout = html.Main(html.Div([html.H2("Metodología"), html.P("Aquí se explicará de dónde salen los datos y qué es real, orientativo o simulado. En construcción.")], className="panel"), className="pagina")
