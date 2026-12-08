"""Genera dos maquetas estáticas (HTML) con datos reales de data/processed.
Uso: PYTHONPATH=. venv/bin/python docs/mockups/generar.py"""
import json, math, html
import pandas as pd

RAIZ = "data/processed/"
geo = json.load(open(RAIZ + "barrios.geojson"))
ind = pd.read_csv(RAIZ + "barrios_indicadores.csv").set_index("cod_barrio")
ev = pd.read_csv(RAIZ + "eventos.csv")

K = math.cos(math.radians(40.4))
def proy(lon, lat): return lon * K, -lat

def anillos(g):
    polis = [g["coordinates"]] if g["type"] == "Polygon" else g["coordinates"]
    return [p[0] for p in polis]

pts = [proy(*c) for f in geo["features"] for a in anillos(f["geometry"]) for c in a]
x0, x1 = min(p[0] for p in pts), max(p[0] for p in pts)
y0, y1 = min(p[1] for p in pts), max(p[1] for p in pts)
W, H = 700, 700 * (y1 - y0) / (x1 - x0)
def px(lon, lat):
    x, y = proy(lon, lat)
    return (x - x0) / (x1 - x0) * W, (y - y0) / (y1 - y0) * H

def color(v, escala, cortes):
    return escala[sum(v > c for c in cortes)]

vals = ind["eventos_por_1000_hab"].fillna(0)
cortes = list(vals.quantile([.2, .4, .6, .8, .95]))

def mapa(escala, borde, sel_color, pin):
    out = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="Mapa de barrios de Madrid por eventos por 1.000 habitantes">']
    for f in geo["features"]:
        cod = f["properties"]["cod_barrio"]
        d = ""
        for a in anillos(f["geometry"]):
            d += "M" + "L".join("%.1f,%.1f" % px(*c) for c in a) + "Z"
        out.append(f'<path d="{d}" fill="{color(vals.get(cod, 0), escala, cortes)}" stroke="{borde}" stroke-width=".6"/>')
    sem = ev[(ev.larga_duracion == False) & ev.lat.notna()].sort_values("fecha_inicio").head(60)
    for _, r in sem.iterrows():
        x, y = px(r.lon, r.lat)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="3.2" fill="{pin}" stroke="{borde}" stroke-width="1"/>')
    out.append("</svg>")
    return "".join(out)

lista = ev[(ev.larga_duracion == False) & ev.cod_barrio.notna()].sort_values(["fecha_inicio", "hora_inicio"]).head(40)
lista = lista.drop_duplicates("instalacion").head(4)
def precio(r):
    if r.gratuito: return "Gratis"
    if r.precio_origen == "texto" and pd.notna(r.precio_eur): return f"{r.precio_eur:g} €"
    return "Gratis probable" if r.precio_clase == "probable_gratuito" else f"~{r.precio_orientativo_eur:.0f} €"
def tarjetas():
    out = []
    for _, r in lista.iterrows():
        b = ind.loc[int(r.cod_barrio), "barrio"].split(" - ")[0]
        fecha = pd.to_datetime(r.fecha_inicio).strftime("%d/%m")
        out.append(f'<article class="ev"><div class="ev-f">{fecha}<small>{html.escape(str(r.hora))[:5]}</small></div>'
                   f'<div><h3>{html.escape(r.titulo[:70])}</h3><p>{html.escape(str(r.instalacion))}, {html.escape(b)}</p>'
                   f'<span class="chip">{precio(r)}</span><span class="chip">{html.escape(r.categoria[:26])}</span></div></article>')
    return "".join(out)

BASE = """
*{box-sizing:border-box}body{margin:0}
header{display:flex;align-items:center;gap:20px;padding:14px 28px}
.logo{font-size:26px}
nav{display:flex;gap:6px;margin-left:auto}
nav span{padding:7px 14px}
.filtros{display:flex;gap:8px;flex-wrap:wrap;padding:0 28px 14px}
.filtros span{padding:7px 14px;font-size:14px}
main{display:grid;grid-template-columns:1fr 400px;gap:20px;padding:0 28px 28px;height:calc(100vh - 128px)}
.mapa{position:relative;overflow:hidden;display:flex;align-items:center;justify-content:center}
.mapa svg{width:100%;max-height:100%}
.lateral{display:flex;flex-direction:column;gap:12px;overflow:auto}
.ev{display:grid;grid-template-columns:62px 1fr;gap:12px;padding:12px}
.ev-f{font-size:22px;line-height:1}.ev-f small{display:block;font-size:13px;margin-top:4px}
.ev h3{margin:0 0 3px;font-size:16px;line-height:1.2}.ev p{margin:0 0 8px;font-size:13px}
.chip{display:inline-block;font-size:12px;padding:2px 8px;margin-right:6px}
.leyenda{position:absolute;left:16px;bottom:14px;font-size:12px;display:flex;align-items:center;gap:8px}
.leyenda i{display:inline-block;width:26px;height:10px}
.tit{font-size:13px;margin:0 0 2px}
"""

def pagina(nombre, css, escala, borde, pin, marca, lema):
    barras = "".join(f'<i style="background:{c}"></i>' for c in escala)
    return f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>{nombre}</title><style>{BASE}{css}</style>
<header><div class="logo">{marca}</div><div class="lema">{lema}</div><nav><span class="on">Vecinos</span><span>Ayuntamiento</span><span>Metodología</span></nav></header>
<div class="filtros"><span class="on">Esta semana</span><span>Categoría</span><span>Distrito</span><span>Público</span><span>Gratis</span><span>Accesible</span></div>
<main><section class="mapa card"><div class="tit-mapa">Eventos por 1.000 habitantes y barrio</div>{mapa(escala, borde, "", pin)}
<div class="leyenda">menos {barras} más</div></section>
<aside class="lateral"><p class="tit">Próximos cerca de ti</p>{tarjetas()}</aside></main></html>"""

placa = pagina("Dirección 1 · Placa", """
body{background:#EEF0F1;color:#101820;font-family:"Archivo Narrow","Arial Narrow","Helvetica Neue",Arial,sans-serif;font-stretch:condensed}
header{border-bottom:3px solid #101820;background:#fff}
.logo{font-weight:800;font-size:30px;letter-spacing:-.5px;text-transform:uppercase;border:3px solid #101820;padding:2px 12px}
.lema{font-size:15px;color:#3A4650}
nav span,.filtros span{border:2px solid #101820;background:#fff;font-weight:700;font-size:15px}
nav .on,.filtros .on{background:#101820;color:#fff}
.filtros{padding-top:14px}
.card,.ev{background:#fff;border:3px solid #101820}
.tit-mapa{position:absolute;top:14px;left:16px;font-weight:800;font-size:18px;text-transform:uppercase}
.tit{font-weight:800;text-transform:uppercase;font-size:15px}
.ev-f{font-weight:800;color:#D8450F}.ev h3{font-weight:800}
.chip{border:2px solid #101820;font-weight:700}
.chip:first-of-type{background:#F2B400}
""", ["#F1F1F1","#CFCFCF","#A3A3A3","#6E6E6E","#3A3A3A","#101010"], "#fff", "#D8450F", "RadarXmadrid", "Qué pasa en tu barrio esta semana")

verbena = pagina("Dirección 2 · Verbena", """
body{background:#0D1230;color:#F1F3FF;font-family:"Inter","Segoe UI",system-ui,sans-serif}
header{background:transparent}
.logo{font-weight:700;font-size:24px;letter-spacing:.2px;color:#FFD060}
.lema{font-size:14px;color:#AEB6E6}
nav span,.filtros span{border-radius:999px;background:#1A2150;color:#D6DBFF;border:1px solid #2C3672}
nav .on,.filtros .on{background:#FFD060;color:#0D1230;border-color:#FFD060;font-weight:600}
.card,.ev{background:#151B44;border:1px solid #2C3672;border-radius:18px}
.tit-mapa{position:absolute;top:16px;left:18px;font-weight:600;font-size:16px;color:#D6DBFF}
.tit{color:#AEB6E6}
.ev-f{font-weight:700;color:#FFD060}.ev p{color:#AEB6E6}
.chip{border-radius:999px;background:#232B66;color:#E4E7FF}
.chip:first-of-type{background:#FFD060;color:#0D1230;font-weight:600}
.leyenda{color:#AEB6E6}
""", ["#00204D","#31446B","#666970","#948E77","#C8B866","#FFEA46"], "#0D1230", "#FF6B6B", "RadarXmadrid", "Planes en tu barrio, esta noche y esta semana")

madrono = pagina("Dirección 3 · Madroño", """
body{background:#F3F6F3;color:#16231F;font-family:"Source Sans 3","Segoe UI",system-ui,sans-serif}
header{background:transparent}
.logo{font-family:Georgia,"Times New Roman",serif;font-weight:600;font-size:26px;color:#17665A}
.lema{font-size:14px;color:#44524D}
nav span,.filtros span{border-radius:8px;background:#fff;color:#16231F;border:1px solid rgba(22,35,31,.15)}
nav .on,.filtros .on{background:#17665A;color:#fff;border-color:#17665A;font-weight:600}
.card,.ev{background:#fff;border:1px solid rgba(22,35,31,.12);border-radius:12px}
.tit-mapa{position:absolute;top:16px;left:18px;font-family:Georgia,serif;font-weight:600;font-size:17px}
.tit{color:#44524D}
.ev-f{font-weight:700;color:#A8590F}.ev h3{font-family:Georgia,serif;font-weight:600}.ev p{color:#44524D}
.chip{border-radius:6px;background:#E6F3F0;color:#0C3F37}
.chip:first-of-type{background:#DDEFEA}
.leyenda{color:#44524D}
""", ["#E6F3F0","#B4DBD2","#7CBFB1","#3F9C8C","#17665A","#0C3F37"], "#fff", "#A8590F", "RadarXmadrid", "Qué hay cerca de ti esta semana")

open("docs/mockups/direccion_1_placa.html", "w").write(placa)
open("docs/mockups/direccion_2_verbena.html", "w").write(verbena)
print("ok", len(lista))
open("docs/mockups/direccion_3_madrono.html", "w").write(madrono)

# ---------- Dirección 4: Placa con color (color = categoría, gris = cantidad) ----------
from src.synthetic import rules as _r
GRUPOS_COLOR = {  # grupo -> (relleno, texto)
    "Música": ("#0072B2", "#FFFFFF"), "Escena": ("#D55E00", "#101820"),
    "Familiar e infantil": ("#009E73", "#101820"), "Fiestas y Navidad": ("#E8B000", "#101820"),
    "Exposiciones y cine": ("#CC79A7", "#101820"), "Cursos y letras": ("#56B4E9", "#101820"),
    "Otras": ("#8A949C", "#101820"),
}
def grupo(cat):
    g = _r.GRUPO_DE_CATEGORIA.get(cat, _r.GRUPO_POR_DEFECTO)
    return "Cursos y letras" if g in ("Cursos y talleres", "Letras y debate") else g
ev["grupo"] = ev.categoria.map(grupo)
lista = lista.assign(grupo=lista.categoria.map(grupo))

def mapa_color():
    out = [f'<svg viewBox="0 0 {W:.0f} {H:.0f}" role="img" aria-label="Mapa de barrios; los puntos de color son eventos por tipo">']
    for f in geo["features"]:
        cod = f["properties"]["cod_barrio"]
        d = "".join("M" + "L".join("%.1f,%.1f" % px(*c) for c in a) + "Z" for a in anillos(f["geometry"]))
        out.append(f'<path d="{d}" fill="{color(vals.get(cod, 0), ["#F1F1F1","#D9D9D9","#BDBDBD","#9A9A9A","#777777","#4D4D4D"], cortes)}" stroke="#fff" stroke-width=".6"/>')
    sem = ev[(ev.larga_duracion == False) & ev.lat.notna()].sort_values("fecha_inicio").head(70)
    for _, r in sem.iterrows():
        x, y = px(r.lon, r.lat)
        out.append(f'<circle cx="{x:.1f}" cy="{y:.1f}" r="5" fill="{GRUPOS_COLOR[r.grupo][0]}" stroke="#101820" stroke-width="1.6"/>')
    return "".join(out) + "</svg>"

def tarjetas_color():
    out = []
    for _, r in lista.iterrows():
        b = ind.loc[int(r.cod_barrio), "barrio"].split(" - ")[0]
        fondo, txt = GRUPOS_COLOR[r.grupo]
        fecha = pd.to_datetime(r.fecha_inicio).strftime("%d/%m")
        out.append(f'<article class="ev"><div class="ev-f" style="background:{fondo};color:{txt}">{fecha}<small>{html.escape(str(r.hora))[:5]}</small></div>'
                   f'<div><h3>{html.escape(r.titulo[:70])}</h3><p>{html.escape(str(r.instalacion))}, {html.escape(b)}</p>'
                   f'<span class="chip" style="background:{fondo};color:{txt}">{r.grupo}</span><span class="chip">{precio(r)}</span></div></article>')
    return "".join(out)

leyenda_cat = "".join(f'<span class="cat"><i style="background:{c[0]}"></i>{g}</span>' for g, c in GRUPOS_COLOR.items() if g != "Otras")
barras_g = "".join(f'<i style="background:{c}"></i>' for c in ["#F1F1F1","#D9D9D9","#BDBDBD","#9A9A9A","#777777","#4D4D4D"])
css4 = """
body{background:#EEF0F1;color:#101820;font-family:"Archivo Narrow","Arial Narrow","Helvetica Neue",Arial,sans-serif;font-stretch:condensed}
header{border-bottom:3px solid #101820;background:#fff}
.logo{font-weight:800;font-size:30px;letter-spacing:-.5px;text-transform:uppercase;border:3px solid #101820;padding:2px 12px;background:#E8B000}
.lema{font-size:15px;color:#3A4650}
nav span,.filtros span{border:2px solid #101820;background:#fff;font-weight:700;font-size:15px}
nav .on,.filtros .on{background:#101820;color:#fff}
.filtros{padding-top:14px}
.cat{display:inline-flex;align-items:center;gap:6px;border:2px solid #101820;background:#fff;padding:5px 12px;font-weight:700;font-size:14px}
.cat i{width:14px;height:14px;border:2px solid #101820;display:inline-block}
.card,.ev{background:#fff;border:3px solid #101820}
.tit-mapa{position:absolute;top:14px;left:16px;font-weight:800;font-size:18px;text-transform:uppercase}
.tit{font-weight:800;text-transform:uppercase;font-size:15px}
.ev-f{font-weight:800;border:2px solid #101820;padding:8px 6px;text-align:center;align-self:start}
.ev h3{font-weight:800}
.chip{border:2px solid #101820;font-weight:700}
main{height:calc(100vh - 168px)}
.leyenda i{border:1px solid #101820}
"""
placa_color = f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Dirección 4 · Placa con color</title><style>{BASE}{css4}</style>
<header><div class="logo">RadarXmadrid</div><div class="lema">Qué pasa en tu barrio esta semana</div><nav><span class="on">Vecinos</span><span>Ayuntamiento</span><span>Metodología</span></nav></header>
<div class="filtros"><span class="on">Esta semana</span><span>Distrito</span><span>Público</span><span>Gratis</span><span>Accesible</span></div>
<div class="filtros">{leyenda_cat}</div>
<main><section class="mapa card"><div class="tit-mapa">Eventos por 1.000 habitantes y barrio</div>{mapa_color()}
<div class="leyenda">menos {barras_g} más</div></section>
<aside class="lateral"><p class="tit">Próximos cerca de ti</p>{tarjetas_color()}</aside></main></html>"""
open("docs/mockups/direccion_4_placa_color.html", "w").write(placa_color)
