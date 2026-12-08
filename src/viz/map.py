"""Mapa de barrios: gris = cantidad de eventos; puntos de color = tipo de actividad."""
import math

import pandas as pd
import plotly.graph_objects as go

from src.viz import theme

CENTRO = {"lat": 40.425, "lon": -3.68}
ZOOM_INICIAL = 10.1
ZOOM_BARRIO = 13.6  # al elegir un barrio se ven los puntos de color
ZOOM_PUNTOS = 12.4  # por debajo de este zoom los eventos se agrupan
ETIQUETAS_TRAMO = ["0", "1", "2-3", "4-7", "8-15", "16+"]


def zoom_inicial(ancho: float | None) -> float:
    """Zoom que deja Madrid entero en un mapa de ese ancho en píxeles (referencia: 960 px a zoom 10,1)."""
    if not ancho:
        return ZOOM_INICIAL
    return round(min(ZOOM_INICIAL, max(8.8, ZOOM_INICIAL + math.log2(ancho / 960))), 2)


def _escala_en_pasos(colores: list[str]) -> list[list]:
    n = len(colores)
    paso = []
    for i, c in enumerate(colores):
        paso += [[i / n, c], [(i + 1) / n, c]]
    return paso


def figura_mapa(geo: dict, barrios: pd.DataFrame, eventos: pd.DataFrame, seleccionado: int | None, enfocar: tuple[int, tuple[float, float]] | None = None, ancho: float | None = None) -> go.Figure:
    """enfocar = (cod_barrio, (lat, lon)): al elegir un barrio la vista se acerca a él; sin barrio, conserva el zoom del usuario."""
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
        # Hasta ZOOM_PUNTOS los eventos se agrupan en círculos cuyo tamaño crece con cuántos hay; al acercar, vuelven los puntos de color.
        agrupar = lambda tam_extra, color: dict(enabled=True, maxzoom=ZOOM_PUNTOS, step=[8, 30, -1], size=[16 + tam_extra, 24 + tam_extra, 34 + tam_extra], color=color, opacity=1)
        for extra, tam, color in ((6, 17, "#FFFFFF"), (3, 13, theme.TINTA)):
            fig.add_trace(go.Scattermap(lat=pts["lat"], lon=pts["lon"], mode="markers", marker=dict(size=tam, color=color), cluster=agrupar(extra, color), hoverinfo="skip", showlegend=False))
        fig.add_trace(
            go.Scattermap(
                lat=pts["lat"], lon=pts["lon"], mode="markers", showlegend=False,
                marker=dict(size=9, color=[theme.COLOR_TIPO[g][0] for g in pts["grupo"]]), cluster=agrupar(0, "#FFFFFF"),
                customdata=pts[["cod_barrio", "titulo", "grupo"]].fillna(0).values,
                hovertemplate="<b>%{customdata[1]}</b><br>%{customdata[2]}<extra></extra>",
            )
        )
    centro, zoom, revision = (CENTRO, zoom_inicial(ancho), f"mapa-{int((ancho or 0) // 150)}") if not enfocar else ({"lat": enfocar[1][0], "lon": enfocar[1][1]}, ZOOM_BARRIO, f"mapa-{enfocar[0]}")
    fig.update_layout(
        map=dict(style="white-bg", center=centro, zoom=zoom), margin=dict(l=0, r=0, t=0, b=0),
        uirevision=revision, clickmode="event", showlegend=False,
    )
    return fig
