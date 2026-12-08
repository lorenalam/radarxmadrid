"""Genera docs/mockups/fuentes.html: la misma tarjeta de Placa con color en 6 pares de fuentes."""
PARES = [
    ("A", "Barlow Condensed + Barlow", "Barlow Condensed", 800, "Barlow", "Rotulación de carretera: clara, muy legible, la más próxima a la placa actual.", "Barlow+Condensed:wght@700;800&family=Barlow:wght@400;600"),
    ("B", "Oswald + Source Sans 3", "Oswald", 700, "Source Sans 3", "Alta y estrecha, con carácter de cartel; cuerpo neutro y cómodo.", "Oswald:wght@600;700&family=Source+Sans+3:wght@400;600"),
    ("C", "Big Shoulders Display + Inter", "Big Shoulders Display", 800, "Inter", "Industrial y urbana, con hombros anchos; más personalidad, menos neutra.", "Big+Shoulders+Display:wght@700;800&family=Inter:wght@400;600"),
    ("D", "Archivo ExtraBold + Archivo", "Archivo", 800, "Archivo", "Una sola familia en dos pesos: sobria, moderna, muy fácil de mantener.", "Archivo:wght@400;600;800"),
    ("E", "Space Grotesk + DM Sans", "Space Grotesk", 700, "DM Sans", "Geométrica y actual, aspecto de producto tecnológico.", "Space+Grotesk:wght@500;700&family=DM+Sans:wght@400;600"),
    ("F", "Bricolage Grotesque + Public Sans", "Bricolage Grotesque", 800, "Public Sans", "Con rasgos propios y algo de humor; más cálida y menos rígida.", "Bricolage+Grotesque:wght@600;800&family=Public+Sans:wght@400;600"),
]
def tarjeta(l, nombre, tit, peso, cuerpo, nota, _):
    mayus = "uppercase" if l in "ABC" else "none"
    return f"""<section class="op" style="--t:'{tit}';--c:'{cuerpo}'">
<div class="et"><b>{l}</b> {nombre}</div><p class="nota">{nota}</p>
<div class="muestra" style="font-family:'{cuerpo}',sans-serif">
<div class="logo" style="font-family:'{tit}',sans-serif;font-weight:{peso};text-transform:{mayus}">RadarXmadrid</div>
<h2 style="font-family:'{tit}',sans-serif;font-weight:{peso};text-transform:{mayus}">Eventos por 1.000 habitantes</h2>
<div class="filtros"><span class="on">Esta semana</span><span>Distrito</span><span>Gratis</span></div>
<article class="ev"><div class="f" style="background:#0072B2;color:#fff;font-family:'{tit}',sans-serif;font-weight:{peso}">08/12<small>19:00</small></div>
<div><h3 style="font-family:'{tit}',sans-serif;font-weight:{peso}">Como si fuera la última vez</h3>
<p>Centro Cultural Buero Vallejo, Canillejas</p><span class="chip" style="background:#0072B2;color:#fff">Música</span><span class="chip">Gratis</span></div></article>
<p class="num"><span style="font-family:'{tit}',sans-serif;font-weight:{peso}">0,21</span> eventos por 1.000 hab. · 1.467 eventos · 131 barrios</p>
</div></section>"""
links = "".join(f'<link href="https://fonts.googleapis.com/css2?family={p[6]}&display=swap" rel="stylesheet">' for p in PARES)
html_ = f"""<!doctype html><html lang="es"><meta charset="utf-8"><meta name="viewport" content="width=device-width,initial-scale=1">
<title>Fuentes para Placa con color</title>{links}
<style>*{{box-sizing:border-box}}body{{margin:0;background:#EEF0F1;color:#101820;font-family:Arial,sans-serif;padding:24px}}
h1{{font-size:20px;margin:0 0 4px}}.sub{{margin:0 0 18px;color:#3A4650;font-size:14px}}
.rejilla{{display:grid;grid-template-columns:repeat(auto-fit,minmax(360px,1fr));gap:16px}}
.op{{background:#fff;border:3px solid #101820;padding:14px}}.et{{font-size:15px}}.et b{{background:#101820;color:#fff;padding:2px 8px;margin-right:6px}}
.nota{{font-size:13px;color:#3A4650;margin:6px 0 12px}}.muestra{{border-top:2px solid #101820;padding-top:12px}}
.logo{{display:inline-block;font-size:24px;border:3px solid #101820;padding:2px 10px;background:#E8B000;margin-bottom:10px}}
h2{{font-size:19px;margin:6px 0 10px}}.filtros{{display:flex;gap:6px;margin-bottom:12px}}.filtros span{{border:2px solid #101820;padding:4px 10px;font-size:14px;font-weight:600}}
.filtros .on{{background:#101820;color:#fff}}.ev{{display:grid;grid-template-columns:62px 1fr;gap:12px;border:3px solid #101820;padding:10px}}
.f{{border:2px solid #101820;text-align:center;padding:8px 4px;font-size:20px;align-self:start}}.f small{{display:block;font-size:12px;margin-top:3px}}
.ev h3{{margin:0 0 3px;font-size:18px;line-height:1.15}}.ev p{{margin:0 0 8px;font-size:13px}}
.chip{{display:inline-block;border:2px solid #101820;font-size:12px;padding:2px 8px;margin-right:6px;font-weight:600}}
.num{{font-size:13px;margin:12px 0 0}}.num span{{font-size:26px}}</style>
<h1>Seis pares de fuentes para Placa con color</h1><p class="sub">Misma tarjeta, mismo color; solo cambia la tipografía. Título y números con la fuente de cabecera, texto con la de cuerpo.</p>
<div class="rejilla">{"".join(tarjeta(*p) for p in PARES)}</div></html>"""
open("docs/mockups/fuentes.html", "w").write(html_)
