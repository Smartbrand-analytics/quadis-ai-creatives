#!/usr/bin/env python3
"""Plantilla fija de Kia: compone una pieza con las zonas de los PSD de QUADIS ARmotors.

Kia no encaja en la maqueta común del motor (Enric, 3-12): sus piezas tienen zonas fijas para el título, la versión,
el logo con su lema, el bloque del precio, una raya fina y el legal. Las medidas salen de las piezas reales del Sportage
(noviembre de 2026) y del Seltos (agosto de 2026), 1080×1080 y Reel 1080×1920, medidas píxel a píxel:

  arriba, a 62 px del borde izquierdo:
    título    «Nuevo» fino + «Kia Sportage.» negrita, ~92 px; en una línea si cabe (Seltos) o en dos (Sportage)
    versión   fina, ~50 px, debajo del título («1.6 HEV Concept 4x2», «Diseñado para explorar.»)
    etiqueta  «AI MODIFIED» / «AI GENERATED» arriba a la derecha, a la altura del título
  abajo, apoyado en el borde inferior (todo se coloca desde el legal hacia arriba):
    legal     ~20 px, justificado, de 62 a 1024 px
    raya      blanca y fina, 28 px por encima del legal
    logo      logotipo Kia blanco de 350 px de ancho con «Movement that inspires» debajo (fino, mismo ancho)
    precio    a la derecha, alineado con el logo por arriba: texto antes del precio fino («Condúcelo desde:», «Desde»),
              precio grande (negrita en el Sportage, fino en el Seltos) y una línea debajo opcional («En 48 meses.»)
  degradado oscuro abajo, para que se lea el texto

En 9:16 (Reel) es la misma composición desplazada 181 px hacia abajo (como en el Reel del Sportage) y la foto
se oscurece hasta casi negro por debajo. En 4:5 (no hay pieza de referencia) el título va arriba y el bloque de
abajo se apoya en el borde inferior, con los mismos márgenes que en 1:1.

Uso:
  python3 plantilla_kia.py <datos.json> <salida.png>
  datos.json: {"formato": "sq|feed45|v916", "fondo": "<png>", "kit": "<carpeta con las fuentes y el logo>",
               "textos": {"antetitulo": "Nuevo", "titular": "Kia Sportage.", "subtitulo": "1.6 HEV Concept 4x2",
                          "antes_precio": "Condúcelo desde:", "precio": "296€/mes.", "linea_precio": "En 48 meses.",
                          "precio_fino": false, "legal": "*Precio financiando…"},
               "ia": "modified|generated|null", "distintivo": "<png opcional: pegatina DGT>",
               "coche": {"cx": 0.5, "cy": 0.46, "ancho": 0.625}}   # dónde está el coche en el fondo; por defecto,
                                                                  # el de los fondos del encargo; null = ajustar sin más
Escribe la pieza y, al lado, <salida>_informe.json con las comprobaciones (texto que no cabe, legal reducido…).
"""
import base64
import html
import json
import os
import sys

FORMATOS = {"sq": (1080, 1080), "feed45": (1080, 1350), "v916": (1080, 1920)}
DESPLAZAMIENTO_REEL = 181  # el bloque 1:1 empieza aquí en el Reel del Sportage
LEMA = "Movement that inspires"
IA = {"modified": "MODIFIED", "generated": "GENERATED"}


def b64(ruta, tipo):
    with open(ruta, "rb") as f:
        return f"data:{tipo};base64," + base64.b64encode(f.read()).decode()


def logo_recortado(ruta):
    """El SVG del kit trae aire alrededor (viewBox 164×110): se recorta al logotipo para medirlo como en los PSD."""
    s = open(ruta, encoding="utf-8").read()
    s = s.replace('width="164" height="110" viewBox="0 0 164 110"', 'viewBox="22.654 41 118.76 27.902" preserveAspectRatio="xMinYMid meet"')
    return "data:image/svg+xml;base64," + base64.b64encode(s.encode()).decode()


def e(t):
    return html.escape(t or "")


def precio_html(precio):
    """La cifra va grande y lo que la sigue, si lleva letras («€/mes.»), algo más pequeño, como en el Sportage;
    «27.270€*» va todo del mismo tamaño, como en el Seltos."""
    import re
    m = re.match(r"^([\d.,]+)(.*)$", precio.strip())
    if m and re.search(r"[A-Za-z]", m.group(2)):
        return e(m.group(1)) + "<small>" + e(m.group(2)) + "</small>"
    return e(precio)


# Dónde va el coche en las piezas reales (Sportage 1:1): unos 780 px de ancho, centrado, con el centro a 520 px
# del borde de arriba de la composición 1:1, entre la versión y el logo.
COCHE_ANCHO, COCHE_CENTRO_Y = 780, 520
# Dónde está el coche en los fondos del encargo (preparar_lienzo.py): lienzo 1536×2752, coche de 960 px centrado y con su centro al 46 %
COCHE_FONDO = {"cx": 0.5, "cy": 0.46, "ancho": 960 / 1536}


def encuadre(d, W, H):
    """Coloca la foto para que el coche caiga en su sitio de la maqueta Kia sin dejar huecos. «coche» del encargo
    describe dónde está el coche en el fondo (fracciones del ancho y del alto); por defecto, el de los fondos del encargo.
    Con «coche»: null la foto se ajusta sin más (cubre el lienzo, centrada)."""
    from PIL import Image
    c = d.get("coche", COCHE_FONDO)
    if not c:
        return "inset:0;width:100%;height:100%;object-fit:cover"
    fw, fh = Image.open(d["fondo"]).size
    arriba = DESPLAZAMIENTO_REEL if d["formato"] == "v916" else (H - 1080) // 2 if d["formato"] == "feed45" else 0
    cx, cy = W / 2, arriba + COCHE_CENTRO_Y
    s = COCHE_ANCHO / (c["ancho"] * fw)
    # que la foto cubra todo el lienzo: si no llega, se agranda (el coche sale algo más grande)
    s = max(s, W / fw, H / fh, cy / (c["cy"] * fh), (H - cy) / ((1 - c["cy"]) * fh),
            cx / (c["cx"] * fw), (W - cx) / ((1 - c["cx"]) * fw))
    return (f"left:{cx - c['cx'] * fw * s:.1f}px;top:{cy - c['cy'] * fh * s:.1f}px;"
            f"width:{fw * s:.1f}px;height:{fh * s:.1f}px")


def construir_html(d):
    W, H = FORMATOS[d["formato"]]
    t = d["textos"]
    kit = d["kit"]
    fuentes = "".join(
        f"@font-face{{font-family:'Kia Signature';font-weight:{peso};src:url({b64(os.path.join(kit, f'KiaSignature-{nombre}.otf'), 'font/otf')})}}"
        for peso, nombre in ((300, "Light"), (400, "Regular"), (700, "Bold")))
    fondo = b64(d["fondo"], "image/png")
    estilo_fondo = encuadre(d, W, H)
    logo = logo_recortado(os.path.join(kit, "logo-kia-blanco.svg"))
    # Zona de la composición 1:1: en el Reel empieza 181 px más abajo; en 4:5 ocupa todo el alto
    top = DESPLAZAMIENTO_REEL if d["formato"] == "v916" else 0
    alto = 1080 if d["formato"] != "feed45" else H
    if d["formato"] == "v916":
        degradado = ("linear-gradient(to bottom, rgba(0,0,0,.18) 0%, rgba(0,0,0,0) 22%, rgba(0,0,0,0) 40%, "
                     "rgba(0,0,0,.45) 60%, rgba(0,0,0,.75) 78%, rgba(0,0,0,.88) 100%)")
    else:
        degradado = "linear-gradient(to bottom, rgba(0,0,0,.18) 0%, rgba(0,0,0,0) 25%, rgba(0,0,0,0) 45%, rgba(0,0,0,.55) 100%)"
    ia = IA.get(d.get("ia") or "")
    antes = t.get("antes_precio") or {"desde": "Desde", "por": "Por"}.get(t.get("precio_prefijo", "desde"), "")
    precio = (t.get("precio") or "") + (t.get("precio_unidad") or "")
    peso_precio = 300 if t.get("precio_fino") else 700
    distintivo = b64(d["distintivo"], "image/png") if d.get("distintivo") else None
    return W, H, f"""<!doctype html><html><head><meta charset="utf-8"><style>
{fuentes}
*{{margin:0;padding:0;box-sizing:border-box}}
body{{width:{W}px;height:{H}px;overflow:hidden;font-family:'Kia Signature';color:#fff;background:#05141F}}
#fondo{{position:absolute;{estilo_fondo}}}
#velo{{position:absolute;inset:0;background:{degradado}}}
#zona{{position:absolute;left:0;top:{top}px;width:{W}px;height:{alto}px}}
#titulo{{position:absolute;left:58px;top:78px;font-size:86px;line-height:76px;letter-spacing:-.5px;white-space:nowrap}}
#titulo .fino{{font-weight:300}} #titulo .neg{{font-weight:700}}
#sub{{position:absolute;left:57px;font-weight:300;font-size:44px;line-height:50px;white-space:nowrap}}
#ia{{position:absolute;right:50px;top:79px;height:34px;padding:0 16px 0 14px;border-radius:17px;border:1.5px solid rgba(255,255,255,.55);
     background:rgba(40,40,40,.62);display:flex;align-items:center;gap:8px;font-weight:700;white-space:nowrap}}
#ia b{{font-size:24px;letter-spacing:.5px}} #ia span{{font-size:17px;letter-spacing:2.2px}}
#distintivo{{position:absolute;right:45px;top:133px;width:92px}}
#abajo{{position:absolute;left:62px;right:54px;bottom:54px;display:flex;flex-direction:column}}
#fila{{position:relative}}
#logo{{width:350px;display:flex;flex-direction:column}}
#logo img{{width:350px;height:82px;display:block}}
#logo .lema{{font-weight:300;font-size:32px;line-height:32px;margin-top:22px;margin-left:-4px;white-space:nowrap}}
#precio{{position:absolute;right:22px;top:0;bottom:0;display:flex;flex-direction:column;align-items:flex-start;justify-content:center}}
#precio.corto .antes{{font-size:32px;line-height:34px;margin-top:0}}
#precio .antes{{font-weight:300;font-size:22.5px;line-height:24px;margin-top:-3px}}
#precio .valor{{font-weight:{peso_precio};font-size:78px;line-height:80px;letter-spacing:-.5px;white-space:nowrap;margin-top:4px}}
#precio .valor small{{font-size:.78em}}
#precio .despues{{font-weight:300;font-size:27px;line-height:30px;margin-top:-3px}}
#raya{{height:1.5px;background:#fff;margin-top:22px}}
#legal{{font-weight:300;font-size:20px;line-height:25px;text-align:justify;text-align-last:left;margin-top:24px;hyphens:none}}
</style></head><body>
<img id="fondo" src="{fondo}"><div id="velo"></div>
<div id="zona">
 <div id="titulo"><span class="fino">{e(t.get('antetitulo'))}</span><span id="sep"> </span><span class="neg">{e(t.get('titular'))}</span></div>
 {f'<div id="sub">{e(t.get("subtitulo"))}</div>' if t.get('subtitulo') else ''}
 {f'<div id="ia"><b>AI</b><span>{ia}</span></div>' if ia else ''}
 {f'<img id="distintivo" src="{distintivo}">' if distintivo else ''}
 <div id="abajo">
  <div id="fila">
   <div id="logo"><img src="{logo}"><div class="lema">{LEMA}</div></div>
   <div id="precio" class="{'corto' if len(antes) <= 8 else ''}">{f'<div class="antes">{e(antes)}</div>' if antes else ''}{f'<div class="valor">{precio_html(precio)}</div>' if precio else ''}{f'<div class="despues">{e(t.get("linea_precio"))}</div>' if t.get('linea_precio') else ''}</div>
  </div>
  <div id="raya"></div>
  {f'<div id="legal">{e(t.get("legal"))}</div>' if t.get('legal') else ''}
 </div>
</div>
<script>
// Ajustes que dependen de lo que mide el texto (se llama con las fuentes ya cargadas): título en una o dos líneas, tamaños que no caben, legal largo
window.ajustar = () => {{
const Z = document.getElementById('zona'), T = document.getElementById('titulo'), avisos = [];
const ia = document.getElementById('ia');
const limiteTitulo = (ia ? ia.offsetLeft - 30 : {W} - 56) - 62;
const pre = T.querySelector('.fino').textContent.trim();
let fs = 86;
if (pre && T.scrollWidth > limiteTitulo) {{ document.getElementById('sep').outerHTML = '<br>'; }}
else {{ fs = 92; T.style.fontSize = '92px'; T.style.top = '66px'; while (T.scrollWidth > limiteTitulo && fs > 86) {{ fs -= 2; T.style.fontSize = fs + 'px'; }} }} while (T.scrollWidth > limiteTitulo && fs > 60) {{ fs -= 2; T.style.fontSize = fs + 'px'; T.style.lineHeight = Math.round(fs * .88) + 'px'; }}
if (T.scrollWidth > limiteTitulo) avisos.push('El título no cabe ni a 60 px');
const S = document.getElementById('sub');
if (S) {{ S.style.top = (T.offsetTop + T.offsetHeight + 16) + 'px';
  let f2 = 44; while (S.scrollWidth > {W} - 120 && f2 > 32) {{ f2 -= 2; S.style.fontSize = f2 + 'px'; }}
  if (S.scrollWidth > {W} - 120) avisos.push('La versión no cabe'); }}
const P = document.getElementById('precio'), V = P.querySelector('.valor'), F = document.getElementById('fila');
let fp = 78; while (V && P.offsetLeft < 350 + 40 && fp > 48) {{ fp -= 2; V.style.fontSize = fp + 'px'; }}
if (V && P.offsetLeft < 350 + 40) avisos.push('El precio no cabe al lado del logo');
const L = document.getElementById('legal'), A = document.getElementById('abajo');
const techo = () => (S ? S.offsetTop + S.offsetHeight : T.offsetTop + T.offsetHeight) + 40;
let fl = 20; while (L && A.offsetTop < techo() + 200 && fl > 14) {{ fl -= 1; L.style.fontSize = fl + 'px'; L.style.lineHeight = Math.round(fl * 1.25) + 'px'; }}
if (L && fl < 20) avisos.push('Legal reducido a ' + fl + ' px por largo');
if (L && A.offsetTop < techo()) avisos.push('El legal es demasiado largo: pisa el título. Pasarlo a una pieza aparte de legal, como en el Stonic');
window.__informe = {{ avisos, titulo_lineas: Math.round(T.offsetHeight / parseFloat(getComputedStyle(T).lineHeight)), titulo_px: fs,
  precio_px: fp, legal_px: L ? fl : null, legal_lineas: L ? Math.round(L.offsetHeight / parseFloat(getComputedStyle(L).lineHeight)) : 0 }};
}};
</script></body></html>"""


def componer(d, salida):
    from playwright.sync_api import sync_playwright
    W, H, doc = construir_html(d)
    with sync_playwright() as p:
        b = p.chromium.launch()
        pg = b.new_page(viewport={"width": W, "height": H})
        pg.set_content(doc)
        pg.evaluate("document.fonts.ready.then(() => document.fonts.load('300 20px \"Kia Signature\"'))")
        informe = pg.evaluate("document.fonts.ready.then(() => { ajustar(); return window.__informe; })")
        pg.screenshot(path=salida, clip={"x": 0, "y": 0, "width": W, "height": H})
        b.close()
    informe["formato"] = d["formato"]
    with open(os.path.splitext(salida)[0] + "_informe.json", "w", encoding="utf-8") as f:
        json.dump(informe, f, ensure_ascii=False, indent=1)
    return informe


if __name__ == "__main__":
    if len(sys.argv) != 3:
        sys.exit(__doc__)
    with open(sys.argv[1], encoding="utf-8") as f:
        datos = json.load(f)
    print(json.dumps(componer(datos, sys.argv[2]), ensure_ascii=False))
