"""Mapa de barrios: gris = cantidad de eventos; puntos de color = tipo de actividad."""
import pandas as pd
import plotly.graph_objects as go

from src.viz import theme

CENTRO = {"lat": 40.425, "lon": -3.68}
ETIQUETAS_TRAMO = ["0", "1", "2-3", "4-7", "8-15", "16+"]


def _escala_en_pasos(colores: list[str]) -> list[list]:
    n = len(colores)
    paso = []
    for i, c in enumerate(colores):
        paso += [[i / n, c], [(i + 1) / n, c]]
    return paso


def figura_mapa(geo: dict, barrios: pd.DataFrame, eventos: pd.DataFrame, seleccionado: int | None) -> go.Figure:
    por_barrio = eventos.groupby("cod_barrio").size().reindex(barrios["cod_barrio"]).fillna(0)
    tramo = pd.cut(por_barrio, bins=[-1, 0, 1, 3, 7, 15, float("inf")], labels=False)  # tramos fijos: 0, 1, 2-3, 4-7, 8-15, 16+
    fig = go.Figure()
    fig.add_trace(
        go.Choroplethmap(
            geojson=geo, featureidkey="properties.cod_barrio", locations=por_barrio.index, z=tramo.values,
            zmin=-0.5, zmax=5.5, colorscale=_escala_en_pasos(theme.SECUENCIAL), showscale=False,
            marker=dict(line=dict(color="#FFFFFF", width=0.8)),
            customdata=list(zip(barrios.set_index("cod_barrio").loc[por_barrio.index, "barrio"].str.split(" - ").str[0], por_barrio.astype(int))),
            hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]} eventos<extra></extra>",
        )
    )
    if seleccionado:
        fig.add_trace(
            go.Choroplethmap(
                geojson=geo, featureidkey="properties.cod_barrio", locations=[seleccionado], z=[1],
                colorscale=[[0, theme.SENAL], [1, theme.SENAL]], showscale=False, marker=dict(opacity=0.55, line=dict(color=theme.TINTA, width=3)),
                hoverinfo="skip",
            )
        )
    pts = eventos[eventos["lat"].notna()]
    if len(pts):
        for tam, color in ((17, "#FFFFFF"), (13, theme.TINTA)):
            fig.add_trace(go.Scattermap(lat=pts["lat"], lon=pts["lon"], mode="markers", marker=dict(size=tam, color=color), hoverinfo="skip", showlegend=False))
        fig.add_trace(
            go.Scattermap(
                lat=pts["lat"], lon=pts["lon"], mode="markers", showlegend=False,
                marker=dict(size=9, color=[theme.COLOR_TIPO[g][0] for g in pts["grupo"]]),
                customdata=pts[["cod_barrio", "titulo", "grupo"]].fillna(0).values,
                hovertemplate="<b>%{customdata[1]}</b><br>%{customdata[2]}<extra></extra>",
            )
        )
    fig.update_layout(
        map=dict(style="white-bg", center=CENTRO, zoom=10.1), margin=dict(l=0, r=0, t=0, b=0),
        uirevision="mapa", clickmode="event", showlegend=False,
    )
    return fig
