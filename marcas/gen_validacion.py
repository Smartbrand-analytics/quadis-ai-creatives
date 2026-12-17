# Genera marcas/validacion.html (ficha de validación de los brand packs para Enric y Marc) a partir de
# marcas/<pack>/FICHA_VALIDACION.md y brand_pack.json. Se ejecuta desde la raíz del repo: python3 marcas/gen_validacion.py
import os
import json, re, html
PACKS = [("quadis-vw", "Volkswagen", "VW"), ("quadis-byd", "BYD", "BYD"), ("quadis-peugeot", "Peugeot", "Peugeot"), ("quadis-audi", "Audi", "Audi"), ("quadis-kia", "Kia", "Kia")]
FECHA = "3-12-2026"
GENERAL = [  # respuestas generales de Enric (3-12), comunes a todas las marcas
    "Logos de concesión: no van en los anuncios salvo que el brief lo pida o sean WOW Days y peticiones globales parecidas (PMax, Social, landing, emails). Enric: «es un sí a todo»; Marc lo confirma formalmente. En la Mesa es una casilla del encargo, apagada por defecto (marcada si el brief habla de WOW Days)",
    "Tamaño y sitio del logo de concesión: a la derecha del de marca, en la misma línea; medidas sacadas de la captura de Enric (WOW Days VW Motorsol): logo de marca de unos 80 px de alto en 1080 (si el del tema es mayor, baja), concesión a 0,63 de ese alto y separación 0,47. El motor ya lo hace así; muestra en la sección de Volkswagen. Munich y Ducati no tienen vector: se usan sus PNG",
    "Color de contraste de VW para un segundo destacado o el CTA: naranja #EA7C00 (aprox.). BYD: DIN Condensed Bold vale por ahora; a veces Montserrat, y la del cliente (Source Sans Pro) también podría valer",
    "Maquetación, tamaños y distintivos (precio tachado, descuento, sellos DGT…) cambian según la campaña y el brief: los packs son la base, no una plantilla cerrada",
    "Logo de marca: en VW, Audi y Kia normalmente sí; en BYD lo decide el brief; en Peugeot, por defecto no. La Mesa tiene una casilla en cada encargo (desmarcada en Peugeot) y el motor ya compone sin logo de marca",
    "Temas según la foto (oscuro o claro). Si aun así el texto no se lee, degradado negro o blanco a transparente detrás del texto; el motor ya lo pone",
    "Delante del precio: «desde» en vehículo nuevo, «por» en ocasión, según el brief (en la Mesa, «Delante del precio»)",
    "Kia no encaja en la maqueta común: tiene zonas fijas que se replican de sus PSD. Desde el 3-12 tiene su plantilla fija, medida en las piezas reales del Sportage y del Seltos, y ya se puede encargar en automático (1:1 y 9:16)",
]
HEAD = '<title>Brand packs QUADIS</title>\n<meta name="claude:viewport-fit-sides" content="cover">\n<link rel="stylesheet" href="https://fonts.googleapis.com/css2?family=Inter:wght@400;500;600&family=Space+Grotesk:wght@500;600&display=swap">\n<style>\n/* Ficha de validación: una columna de lectura, muestras grandes, listas con casillas; neutros con sesgo azul (QUADIS) */\n:root { --bg:#f6f7fa; --sup:#ffffff; --fg:#141a26; --tenue:#5b6577; --linea:#dbe0e8; --acento:#0a3d91; --ok:#1d7a4d; --sans:"Inter",system-ui,sans-serif; --disp:"Space Grotesk","Inter",sans-serif; }\n@media (prefers-color-scheme: dark) { :root:not([data-theme="light"]) { --bg:#0f1319; --sup:#171c25; --fg:#e8ecf3; --tenue:#9aa5b8; --linea:#2a313d; --acento:#7fb0ff; --ok:#5ccf8f; color-scheme:dark; } }\n:root[data-theme="dark"] { --bg:#0f1319; --sup:#171c25; --fg:#e8ecf3; --tenue:#9aa5b8; --linea:#2a313d; --acento:#7fb0ff; --ok:#5ccf8f; color-scheme:dark; }\nbody { background:var(--bg); color:var(--fg); font:15px/1.55 var(--sans); margin:0; padding-block:28px 64px; padding-left:max(16px,env(safe-area-inset-left,0px)); padding-right:max(16px,env(safe-area-inset-right,0px)); }\nmain { max-width:1040px; margin:0 auto; display:grid; gap:40px; }\nh1,h2,h3 { font-family:var(--disp); text-wrap:balance; margin:0; }\nh1 { font-size:30px; } h2 { font-size:24px; } h3 { font-size:13px; text-transform:uppercase; letter-spacing:.06em; color:var(--tenue); margin-bottom:8px; }\n.intro { display:grid; gap:10px; max-width:70ch; } .intro p { margin:0; color:var(--tenue); }\nnav { display:flex; flex-wrap:wrap; gap:8px; } nav a { color:var(--acento); text-decoration:none; border:1px solid var(--linea); border-radius:999px; padding:4px 12px; font-weight:500; }\nsection { background:var(--sup); border:1px solid var(--linea); border-radius:10px; padding:22px; display:grid; gap:18px; min-width:0; }\n.sh .meta { margin:4px 0 0; color:var(--tenue); } code { font:13px ui-monospace,Menlo,monospace; }\n.muestras { display:grid; grid-template-columns:repeat(auto-fit,minmax(240px,1fr)); gap:14px; }\nfigure { margin:0; } figure img { width:100%; max-width:100%; height:auto; border-radius:6px; border:1px solid var(--linea); display:block; }\nfigcaption { font-size:12px; color:var(--tenue); margin-top:6px; }\n.fila { display:flex; flex-wrap:wrap; gap:14px; align-items:center; } .tipo { margin:0; color:var(--tenue); font-size:13px; }\n.pal { display:flex; flex-wrap:wrap; gap:6px; } .sw { display:inline-flex; align-items:center; gap:6px; font-size:12px; color:var(--tenue); } .sw i { width:18px; height:18px; border-radius:4px; border:1px solid var(--linea); display:inline-block; }\n.cols { display:grid; grid-template-columns:repeat(auto-fit,minmax(260px,1fr)); gap:20px; } .cols > div { min-width:0; }\nul { margin:0; padding:0; list-style:none; display:grid; gap:8px; } .src li { padding-left:14px; border-left:2px solid var(--linea); color:var(--tenue); font-size:13.5px; }\n.chk li { display:grid; grid-template-columns:18px 1fr; gap:10px; align-items:start; font-size:14px; } .chk input { margin-top:4px; accent-color:var(--ok); }\n.chk input:checked + label { color:var(--tenue); text-decoration:line-through; }\n.ok li { padding-left:22px; position:relative; font-size:14px; } .ok li::before { content:"✓"; position:absolute; left:0; color:var(--ok); font-weight:600; }\n.general { background:var(--sup); border:1px solid var(--linea); border-radius:10px; padding:18px 22px; } .general ul { margin-top:8px; }\nfooter { color:var(--tenue); font-size:13px; max-width:70ch; }\na:focus-visible, input:focus-visible { outline:2px solid var(--acento); outline-offset:2px; }\n'
def esc(t):  # escapa y convierte `código` en <code> y **negrita** en <strong>
    t = re.sub(r"`([^`]+)`", r"<code>\1</code>", html.escape(t, quote=False))
    return re.sub(r"\*\*([^*]+)\*\*", r"<strong>\1</strong>", t)
def secciones(md):
    out, actual = {}, None
    for l in md.splitlines():
        if l.startswith("## "):
            actual = l[3:].strip(); out[actual] = []
        elif actual and l.startswith("- "):
            out[actual].append(re.sub(r"^- (\[[ x]\] )?", "", l).strip())
    return out
def lista_chk(pid, clave, items):
    return '<ul class="chk">' + "".join(f'<li><input type="checkbox" id="{pid}-{clave}-{i}"><label for="{pid}-{clave}-{i}">{esc(t)}</label></li>' for i, t in enumerate(items)) + "</ul>"
partes = []
for pid, nombre, corto in PACKS:
    bp = json.load(open(f"marcas/{pid}/brand_pack.json", encoding="utf-8"))
    sec = secciones(open(f"marcas/{pid}/FICHA_VALIDACION.md", encoding="utf-8").read())
    familias = list(dict.fromkeys(f["family"] for f in bp["fonts"]))
    pal = "".join(f'<span class="sw" title="{k} {v["hex"]}"><i style="background:{v["hex"]}"></i>{k}</span>' for k, v in bp["palette"].items())
    cols = [f'<div><h3>De dónde sale</h3><ul class="src">' + "".join(f"<li>{esc(t)}</li>" for t in sec.get("De dónde sale cada cosa", [])) + "</ul></div>"]
    resp = next((v for k, v in sec.items() if k.startswith("Respuestas de Enric")), None)
    if resp:
        cols.append('<div><h3>Respuestas de Enric (3-12)</h3><ul class="ok">' + "".join(f"<li>{esc(t)}</li>" for t in resp) + "</ul></div>")
    visto = next((v for k, v in sec.items() if k.startswith("Lo que ha visto sb")), None)
    if visto:
        cols.append('<div><h3>Lo que ha visto sb en las piezas reales</h3><ul class="src">' + "".join(f"<li>{esc(t)}</li>" for t in visto) + "</ul></div>")
    cols.append("<div><h3>Decisiones de sb, a confirmar</h3>" + lista_chk(pid, "d", sec.get("Decisiones tomadas por sb (a confirmar)", [])) + "</div>")
    cols.append("<div><h3>Preguntas abiertas</h3>" + lista_chk(pid, "p", sec.get("Preguntas abiertas", [])) + "</div>")
    estado = f"validado el {bp['validated']}" if bp.get("validated") else "sin validar"
    revisado = "revisado con Enric el 3-12" if resp else "pendiente de las respuestas de Enric"
    if pid == "quadis-kia":  # Kia va con su plantilla fija (scripts/fondos/plantilla_kia.py), en 1:1 y 9:16 como sus piezas
        muestras = (f'<div class="muestras"><figure><img src="{pid}/muestra_1x1.png" alt="Muestra 1:1 {nombre}"><figcaption>Plantilla Kia · 1:1 (fondo de estudio de prueba)</figcaption></figure>'
                    f'<figure><img src="{pid}/muestra_9x16.png" alt="Muestra 9:16 {nombre}"><figcaption>Plantilla Kia · Reel 9:16</figcaption></figure></div>\n')
    else:
        muestras = (f'<div class="muestras"><figure><img src="{pid}/muestra_oscuro.png" alt="Muestra tema oscuro {nombre}"><figcaption>Tema oscuro</figcaption></figure>'
                    f'<figure><img src="{pid}/muestra_claro.png" alt="Muestra tema claro {nombre}"><figcaption>Tema claro</figcaption></figure>'
                    + (f'<figure><img src="{pid}/muestra_concesion.png" alt="Muestra con logo de concesión {nombre}"><figcaption>Con logo de concesión (medidas de la captura de Enric)</figcaption></figure>'
                       if os.path.exists(f"marcas/{pid}/muestra_concesion.png") else "") + '</div>\n')
    partes.append(f'<section id="{pid}">\n<header class="sh"><h2>{nombre}</h2><p class="meta">pack <code>{pid}</code> v{bp["version"]} · {revisado} · {estado}</p></header>\n'
                  + muestras +
                  f'<div class="fila"><div class="pal">{pal}</div><p class="tipo">Tipografía: {esc(", ".join(familias))}</p></div>\n'
                  f'<div class="cols">\n' + "\n".join(cols) + "\n</div></section>")
nav = "".join(f'<a href="#{pid}">{corto}</a>' for pid, _, corto in PACKS)
cuerpo = f"""</style>
<main>
<div class="intro"><h1>Brand packs QUADIS · validación de diseño</h1>
<p>Cinco brand packs de la primera tanda (Volkswagen, BYD, Peugeot, Audi y Kia), montados por sb el 2-12-2026 con el material de Drive «Material cliente» y los Learnings de Monday, y revisados el {FECHA} con las respuestas de Enric (general y las cinco marcas). El motor de AI Creatives los usa para componer las piezas de los encargos de la Mesa: tipografía, colores, logos y reglas.</p>
<p>Las muestras son montajes de estilo con cifras inventadas y un coche de mentira: lo que hay que mirar es logos, tipografía, colores y chip. Ningún pack se usa como definitivo hasta que Enric lo valide. Las casillas son para ir marcando lo que está bien; lo que haya que cambiar, a Josu.</p>
<nav>{nav}</nav></div>
<div class="general"><h3>Respuestas generales de Enric (3-12) y lo que ya está aplicado</h3><ul class="ok">""" + "".join(f"<li>{esc(t)}</li>" for t in GENERAL) + """</ul></div>
""" + "\n".join(partes) + """
<footer>Si un brief pide logo de concesión: primero la marca, después la concesión, en la misma línea, con un tamaño que se lea (patrón WOW Days). Las fuentes con licencia no están en el repositorio. Archivos: <code>marcas/&lt;pack&gt;/</code> del repositorio quadis-social-ads; esta página la genera <code>marcas/gen_validacion.py</code>.</footer>
</main>
<script>
// Las casillas se recuerdan solo en este navegador (comodidad del que revisa); no llegan a nadie más.
for (const i of document.querySelectorAll('.chk input')) { try { i.checked = localStorage.getItem('bp-' + i.id) === '1'; } catch (e) {} i.addEventListener('change', () => { try { localStorage.setItem('bp-' + i.id, i.checked ? '1' : '0'); } catch (e) {} }); }
</script>
"""
open("marcas/validacion.html", "w", encoding="utf-8").write(HEAD + cuerpo)
print("escrito marcas/validacion.html")
