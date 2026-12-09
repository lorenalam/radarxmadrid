"""Figuras de la vista del Ayuntamiento: rejilla barrio x tipo, ranking, mapa de brecha y necesidades."""
import pandas as pd
import plotly.graph_objects as go

from src.logic import agenda, gap
from src.viz import theme

CORTO = {"Cursos y letras": "Cursos", "Exposiciones y cine": "Expos.", "Familiar e infantil": "Familiar", "Fiestas y Navidad": "Fiestas"}
TOPE_COLOR = 4.0  # la escala se recorta en ±4 actividades; el número de la celda es el real


def _escala_brecha() -> list[list]:
    return [[i / (len(theme.DIVERGENTE) - 1), c] for i, c in enumerate(theme.DIVERGENTE)]


def _corto(nombre: str, n: int = 22) -> str:
    return nombre if len(nombre) <= n else nombre[: n - 1] + "…"


def rejilla(df: pd.DataFrame, seleccionado: int | None) -> go.Figure:
    m = gap.matriz(df)
    nombres = df.drop_duplicates("cod_barrio").set_index("cod_barrio")["barrio"]
    etiquetas = [_corto(nombres[c]) for c in m.index]
    fig = go.Figure(
        go.Heatmap(
            z=m.values.clip(-TOPE_COLOR, TOPE_COLOR), x=[CORTO.get(c, c) for c in m.columns], y=etiquetas, zmid=0, zmin=-TOPE_COLOR, zmax=TOPE_COLOR,
            colorscale=_escala_brecha(), showscale=False, xgap=3, ygap=3,
            text=[[f"{v:+.1f}" for v in fila] for fila in m.values], texttemplate="%{text}", textfont=dict(size=12),
            customdata=[[(c, nombres[c], g, v) for g, v in zip(m.columns, fila)] for c, fila in zip(m.index, m.values)],
            hovertemplate="<b>%{customdata[1]}</b><br>%{customdata[2]}: %{customdata[3]:+.1f} actividades<extra></extra>",
        )
    )
    fig.update_yaxes(autorange="reversed", tickfont=dict(size=12), automargin=True, ticklabelstandoff=12)
    fig.update_xaxes(side="top", tickangle=-40, tickfont=dict(size=11), automargin=True, fixedrange=True, ticklabelstandoff=8)
    if seleccionado in list(m.index):
        i = list(m.index).index(seleccionado)
        fig.add_shape(type="rect", xref="paper", yref="y", x0=0, x1=1, y0=i - 0.5, y1=i + 0.5, line=dict(color=theme.TINTA, width=3))
    fig.update_layout(margin=dict(l=4, r=4, t=64, b=4), height=max(400, 28 * len(m) + 70))
    return fig


def ranking(df: pd.DataFrame, seleccionado: int | None, n: int = 10) -> go.Figure:
    top = gap.por_barrio(df).head(n).iloc[::-1]
    pocos = top["pob_total"] < gap.POCOS_HABITANTES
    colores = [theme.SENAL if c != seleccionado else theme.TINTA for c in top["cod_barrio"]]
    fig = go.Figure(
        go.Bar(
            x=-top["brecha"], y=[_corto(b, 26) for b in top["barrio"]], orientation="h", marker=dict(color=colores, line=dict(color=theme.TINTA, width=2)),
            text=[f"{-v:.1f}" + ("  · pocos habitantes" if p else "") for v, p in zip(top["brecha"], pocos)], textposition="outside", cliponaxis=False,
            customdata=top["cod_barrio"], hovertemplate="<b>%{y}</b><br>Faltan %{x:.1f} actividades<extra></extra>",
        )
    )
    fig.update_xaxes(visible=False)
    fig.update_yaxes(automargin=True, tickfont=dict(size=12), ticklabelstandoff=12)
    fig.update_layout(margin=dict(l=8, r=96, t=12, b=8), height=max(320, 38 * n + 20), bargap=0.32)
    return fig


def mapa_brecha(geo: dict, df: pd.DataFrame, seleccionado: int | None) -> go.Figure:
    b = gap.por_barrio(df)
    fig = go.Figure(
        go.Choroplethmap(
            geojson=geo, featureidkey="properties.cod_barrio", locations=b["cod_barrio"], z=b["brecha"].clip(-TOPE_COLOR, TOPE_COLOR),
            zmid=0, zmin=-TOPE_COLOR, zmax=TOPE_COLOR, colorscale=_escala_brecha(), showscale=False, marker=dict(line=dict(color="#FFFFFF", width=0.6)),
            customdata=list(zip(b["barrio"], b["brecha"])), hovertemplate="<b>%{customdata[0]}</b><br>%{customdata[1]:+.1f} actividades<extra></extra>",
        )
    )
    if seleccionado:
        fig.add_trace(
            go.Choroplethmap(
                geojson=geo, featureidkey="properties.cod_barrio", locations=[seleccionado], z=[1], colorscale=[[0, "rgba(0,0,0,0)"], [1, "rgba(0,0,0,0)"]],
                showscale=False, marker=dict(line=dict(color=theme.TINTA, width=3)), hoverinfo="skip",
            )
        )
    fig.update_layout(map=dict(style="white-bg", center={"lat": 40.425, "lon": -3.68}, zoom=9.4), margin=dict(l=0, r=0, t=0, b=0), uirevision="brecha")
    return fig


def necesidades(base: pd.Series, escenario: pd.Series) -> go.Figure:
    tipos = [t for t in theme.COLOR_TIPO if t in base.index]
    colores = [theme.COLOR_TIPO[t][0] for t in tipos]
    fig = go.Figure()
    fig.add_trace(go.Bar(y=tipos, x=base[tipos], orientation="h", name="Hoy", marker=dict(color=colores, line=dict(color=theme.TINTA, width=2)), hovertemplate="%{y}: %{x:.2f} al mes<extra>Hoy</extra>"))
    fig.add_trace(
        go.Bar(
            y=tipos, x=escenario[tipos], orientation="h", name="Escenario (hipotético)",
            marker=dict(color=colores, pattern=dict(shape="/", fgcolor=theme.TINTA, size=6, bgcolor="#FFFFFF"), line=dict(color=theme.TINTA, width=2)),
            hovertemplate="%{y}: %{x:.2f} al mes<extra>Escenario</extra>",
        )
    )
    fig.update_yaxes(autorange="reversed", automargin=True, ticklabelstandoff=12)
    fig.update_xaxes(title=dict(text="Actividades al mes que le corresponden", standoff=16), automargin=True, ticklabelstandoff=6)
    fig.update_layout(barmode="group", bargap=0.3, bargroupgap=0.06, margin=dict(l=8, r=16, t=40, b=8), height=420, legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0))
    return fig


def plan_barras(tabla: pd.DataFrame, n_barrios: int = 12) -> go.Figure:
    """Actividades nuevas por barrio (los que más reciben), apiladas por tipo."""
    t = tabla.head(n_barrios).iloc[::-1]
    fig = go.Figure()
    for tipo in [g for g in theme.COLOR_TIPO if g in t.columns]:
        fig.add_trace(
            go.Bar(
                y=[_corto(b, 26) for b in t.index], x=t[tipo], orientation="h", name=CORTO.get(tipo, tipo), marker=dict(color=theme.COLOR_TIPO[tipo][0], line=dict(color=theme.TINTA, width=1.5)),
                hovertemplate="<b>%{y}</b><br>" + tipo + ": %{x} nuevas<extra></extra>",
            )
        )
    fig.update_xaxes(title=dict(text="Actividades nuevas", standoff=16), dtick=1, automargin=True, ticklabelstandoff=6)
    fig.update_yaxes(automargin=True, ticklabelstandoff=12)
    fig.update_layout(barmode="stack", bargap=0.3, margin=dict(l=8, r=16, t=40, b=8), height=max(360, 34 * len(t) + 110), legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0, font=dict(size=11)))
    return fig


def plan_curva(curvas: dict[str, pd.DataFrame], nombres: dict[str, str], n: int, estrategia: str) -> go.Figure:
    """Barrios que siguen con déficit según las actividades programadas, una línea por estrategia y un punto en el plan elegido."""
    estilo = {"mayor": (theme.TINTA, "solid"), "cerrar": (theme.SENAL, "solid")}
    fig = go.Figure()
    for clave, c in curvas.items():
        color, dash = estilo[clave]
        fig.add_trace(go.Scatter(x=c["n"], y=c["barrios"], mode="lines", name=nombres[clave], line=dict(color=color, width=4, dash=dash), hovertemplate="%{x} actividades: %{y} barrios con déficit<extra>" + nombres[clave] + "</extra>"))
    c = curvas[estrategia]
    punto = c.iloc[(c["n"] - n).abs().argmin()]
    fig.add_trace(go.Scatter(x=[punto["n"]], y=[punto["barrios"]], mode="markers", showlegend=False, marker=dict(size=14, color="#FFFFFF", line=dict(color=theme.TINTA, width=3)), hoverinfo="skip"))
    fig.update_xaxes(title=dict(text="Actividades nuevas programadas", standoff=16), automargin=True, ticklabelstandoff=6)
    fig.update_yaxes(title=dict(text="Barrios con déficit", standoff=12), rangemode="tozero", automargin=True, ticklabelstandoff=8)
    fig.update_layout(margin=dict(l=8, r=16, t=40, b=8), height=360, legend=dict(orientation="h", y=1.0, yanchor="bottom", x=0))
    return fig


TONOS_TIPO = ["#101820", "#4D4D4D", "#777777", "#BDBDBD", "#E4E4E4"]  # de más a menos renta: más oscuro, más renta


def mapa_tipos(geo: dict, t) -> go.Figure:
    """Mapa de Madrid coloreado por tipo de barrio (los tipos van de más a menos renta)."""
    b = t.barrios
    n = len(t.perfiles)
    fig = go.Figure(
        go.Choroplethmap(
            geojson=geo, featureidkey="properties.cod_barrio", locations=b["cod_barrio"], z=b["tipo"], zmin=1, zmax=n,
            colorscale=_escala_tipos(n), showscale=False, marker=dict(line=dict(color="#FFFFFF", width=0.6)),
            customdata=list(zip(b["nombre_tipo"], b["tipo"])), hovertemplate="<b>%{text}</b><br>%{customdata[0]}<extra></extra>", text=b["cod_barrio"].map(_nombres_barrio()),
        )
    )
    fig.update_layout(map=dict(style="white-bg", center={"lat": 40.425, "lon": -3.68}, zoom=9.4), margin=dict(l=0, r=0, t=0, b=0), uirevision="tipos")
    return fig


def _escala_tipos(n: int) -> list[list]:
    """Escala en escalones: un tono fijo por tipo."""
    tonos = [TONOS_TIPO[round(i * (len(TONOS_TIPO) - 1) / max(n - 1, 1))] for i in range(n)]
    pasos = []
    for i, c in enumerate(tonos):
        pasos += [[i / n, c], [(i + 1) / n, c]]
    return pasos


def _nombres_barrio() -> pd.Series:
    from src.data import store

    return store.barrios().set_index("cod_barrio")["barrio"].str.split(" - ").str[0]


def tipos_brecha(resumen: pd.DataFrame) -> go.Figure:
    """Brecha mediana por barrio en cada tipo: oro si faltan actividades, pizarra si sobran."""
    r = resumen.iloc[::-1]
    colores = [theme.SENAL if v < 0 else "#9AA5AE" for v in r["brecha_mediana"]]
    fig = go.Figure(
        go.Bar(
            x=r["brecha_mediana"], y=[f"Tipo {i}" for i in r.index], orientation="h", marker=dict(color=colores, line=dict(color=theme.TINTA, width=2)),
            text=[f"{v:+.1f}" for v in r["brecha_mediana"]], textposition="outside", cliponaxis=False,
            customdata=list(zip(r["nombre"], r["barrios"], r["pct_deficit"])),
            hovertemplate="<b>Tipo %{y}</b><br>%{customdata[0]}<br>%{customdata[1]} barrios, %{customdata[2]:.0f} % con déficit<extra></extra>",
        )
    )
    fig.add_vline(x=0, line=dict(color=theme.TINTA, width=2))
    fig.update_xaxes(title=dict(text="Actividades que faltan (−) o sobran (+) en el barrio típico", standoff=16), zeroline=False, automargin=True, ticklabelstandoff=6)
    fig.update_yaxes(automargin=True, ticklabelstandoff=12)
    fig.update_layout(margin=dict(l=8, r=40, t=12, b=8), height=330, bargap=0.35)
    return fig


def parecidos_barras(d: pd.DataFrame) -> go.Figure:
    """Oferta por 1.000 habitantes del barrio elegido (negro) frente a los barrios más parecidos, con su media como línea."""
    media = d.loc[~d["elegido"], "reales_por_1000"].mean()
    d = d.iloc[::-1]
    colores = [theme.TINTA if e else "#BDBDBD" for e in d["elegido"]]
    fig = go.Figure(
        go.Bar(
            x=d["reales_por_1000"], y=[_corto(b, 26) for b in d["barrio"]], orientation="h", marker=dict(color=colores, line=dict(color=theme.TINTA, width=2)),
            text=[f"{v:.2f} · {r:.0f} act." for v, r in zip(d["reales_por_1000"], d["reales"])], textposition="outside", cliponaxis=False,
            customdata=d["pob_total"], hovertemplate="<b>%{y}</b><br>%{x:.2f} actividades por 1.000 habitantes<br>%{customdata:,.0f} habitantes<extra></extra>",
        )
    )
    fig.add_vline(x=media, line=dict(color=theme.SENAL, width=3, dash="dash"), annotation_text=f"Media de parecidos: {media:.2f}", annotation_position="top", annotation_font=dict(size=12))
    fig.update_xaxes(title=dict(text="Actividades por 1.000 habitantes", standoff=16), automargin=True, ticklabelstandoff=6, rangemode="tozero")
    fig.update_yaxes(automargin=True, ticklabelstandoff=12)
    fig.update_layout(margin=dict(l=8, r=90, t=36, b=8), height=360, bargap=0.35)
    return fig


def perfil_puntos(d: pd.DataFrame, nombre: str) -> go.Figure:
    """Por qué se parecen: cada característica del barrio (negro) y de sus parecidos (gris), en desviaciones respecto a la media de Madrid."""
    d = d.iloc[::-1]
    y = [_corto(c, 26) for c in d["caracteristica"]]
    fig = go.Figure()
    for i, (a, b) in enumerate(zip(d["barrio"], d["parecidos"])):
        fig.add_shape(type="line", x0=a, x1=b, y0=y[i], y1=y[i], line=dict(color="#8A8A8A", width=3), layer="below")
    fig.add_trace(go.Scatter(x=d["parecidos"], y=y, mode="markers", name="Barrios parecidos (media)", marker=dict(size=14, color="#BDBDBD", line=dict(color=theme.TINTA, width=2)),
                             hovertemplate="Parecidos: %{x:+.1f}<extra></extra>"))
    fig.add_trace(go.Scatter(x=d["barrio"], y=y, mode="markers", name=_corto(nombre, 22), marker=dict(size=14, symbol="square", color=theme.TINTA),
                             hovertemplate="Barrio: %{x:+.1f}<extra></extra>"))
    fig.add_vline(x=0, line=dict(color=theme.TINTA, width=1))
    fig.update_xaxes(title=dict(text="Frente a la media de Madrid (0)", standoff=16), automargin=True, ticklabelstandoff=6, zeroline=False)
    fig.update_yaxes(automargin=True, ticklabelstandoff=12)
    fig.update_layout(margin=dict(l=8, r=16, t=36, b=8), height=360, legend=dict(orientation="h", y=1.12, x=0))
    return fig


def oferta_diaria(t: pd.DataFrame) -> go.Figure:
    """Actividades por día, apiladas por tipo (área); el fin de semana va sombreado."""
    fig = go.Figure()
    for tipo in [x for x in theme.COLOR_TIPO if x in t.columns]:
        fig.add_trace(go.Scatter(
            x=t.index, y=t[tipo], name=tipo, stackgroup="uno", mode="lines", line=dict(width=1.5, color=theme.TINTA), fillcolor=theme.COLOR_TIPO[tipo][0],
            hovertemplate=f"{tipo}: %{{y}}<extra></extra>",
        ))
    for dia in t.index[t.index.dayofweek == 5]:
        fig.add_vrect(x0=dia - pd.Timedelta(hours=12), x1=dia + pd.Timedelta(hours=36), fillcolor="#101820", opacity=0.07, line_width=0, layer="below")
    fig.update_xaxes(tickformat="%-d %b", dtick=7 * 86400000, tickangle=0, automargin=True, ticklabelstandoff=6)
    fig.update_yaxes(title=dict(text="Actividades por día", standoff=16), automargin=True, ticklabelstandoff=6)
    fig.update_layout(margin=dict(l=8, r=16, t=16, b=8), height=420, hovermode="x unified", legend=dict(orientation="h", y=-0.2, yanchor="top", x=0, font=dict(size=12)))
    return fig


def semana_hora_mapa(t: pd.DataFrame) -> go.Figure:
    """Mapa de calor: día de la semana por hora de inicio (gris: cuanta más oferta, más oscuro)."""
    horas = [f"{h}h" for h in t.columns]
    horas[0], horas[-1] = f"≤{t.columns[0]}h", f"≥{t.columns[-1]}h"
    fig = go.Figure(go.Heatmap(
        z=t.values, x=horas, y=[d[:3] for d in agenda.DIAS], xgap=3, ygap=3, showscale=False,
        colorscale=[[i / (len(theme.SECUENCIAL) - 1), c] for i, c in enumerate(theme.SECUENCIAL)],
        text=[[str(v) if v else "" for v in fila] for fila in t.values], texttemplate="%{text}", textfont=dict(size=12),
        hovertemplate="%{y} a las %{x}: %{z} actividades<extra></extra>",
    ))
    fig.update_yaxes(autorange="reversed", automargin=True, ticklabelstandoff=10)
    fig.update_xaxes(automargin=True, ticklabelstandoff=6, side="top")
    fig.update_layout(margin=dict(l=8, r=16, t=40, b=8), height=380)
    return fig
