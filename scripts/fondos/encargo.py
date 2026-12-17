#!/usr/bin/env python3
"""Encargo de diseño de la Mesa: pasos deterministas que ejecuta la sesión de Claude que atiende los encargos.

Los pasos con herramientas (Magnific, almacén y assets de la Mesa) los hace la sesión siguiendo
docs/ENCARGOS_DISENO.md; este script hace todo lo demás, en una carpeta de trabajo por encargo:

  <dir>/encargo.json        el encargo tal como lo guarda la Mesa (encargos/<itemId>)
  <dir>/foto.png            la foto del coche (asset de la Mesa)
  <dir>/recorte.png         el recorte de Magnific (images_remove_background)
  <dir>/lienzo.*            lienzo con marco rojo + ficha (preparar_lienzo.py)
  <dir>/generadas/<escena>.png   lo que devuelve Magnific por escena
  <dir>/integradas/<escena>.png  coche reencuadrado y con su color (integrar_coche.py)
  <dir>/aic/...             carpeta del motor de ai-creatives (brand pack, campaña, piezas)
  <dir>/resultado.json      piezas listas para subir a la Mesa + informe de cada escena

Subcomandos:
  foto <dir>          sube <dir>/foto.<ext> a Bunny y escribe su URL pública en <dir>/foto_url.txt
  lienzo <dir>        recorte.png → lienzo + sube el lienzo a Bunny y escribe su URL pública en <dir>/lienzo_url.txt
  prompts <dir>       escribe <dir>/prompts.json: por escena, modelo, parámetros de images_generate, prompt y coste
  integrar <dir>      integra cada generadas/<escena>.png y resume la verificación
  componer <dir>      compone con el motor de ai-creatives las escenas que pasan y escribe resultado.json
                      (Kia: con su plantilla fija, plantilla_kia.py, en 1:1 y 9:16)
"""
import json
import os
import subprocess
import sys
import urllib.parse

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(os.path.dirname(AQUI))
sys.path.insert(0, AQUI)
import prompt_coche_fijo as pcf  # noqa: E402

BUNNY_ZONA = "smartbrand-validacion-html"
BUNNY_CARPETA = "Quadis Social Ads Builder/fondos/lienzos"
BUNNY_CDN = "https://smartbrand-validacion-html.b-cdn.net"
TOPE_CREDITOS = 1000  # por encargo, salvo que el encargo diga otro


def leer_encargo(d):
    with open(os.path.join(d, "encargo.json"), encoding="utf-8") as f:
        return json.load(f)


def sh(args, **kw):
    print("$", " ".join(args), flush=True)
    return subprocess.run(args, check=True, **kw)


def subir_bunny(local, nombre):
    """Sube un archivo a Bunny (carpeta de trabajo de fondos) y devuelve su URL pública: Magnific importa por URL
    (creations_upload_image); su dominio de subida directa no está permitido en la red de las sesiones."""
    ruta = urllib.parse.quote(f"{BUNNY_CARPETA}/{nombre}")
    cab = ["-H", f"AccessKey: {os.environ['BUNNY_KEY']}"] if os.environ.get("BUNNY_KEY") else []
    tipo = "image/png" if nombre.lower().endswith(".png") else "image/jpeg"
    sh(["curl", "-sS", "--fail-with-body", "-X", "PUT", f"https://storage.bunnycdn.com/{BUNNY_ZONA}/{ruta}",
        "-H", f"Content-Type: {tipo}", *cab, "--data-binary", "@" + local])
    return f"{BUNNY_CDN}/{ruta}"


def cmd_foto(d):
    e = leer_encargo(d)
    fotos = [f for f in os.listdir(d) if f.startswith("foto.")]
    if not fotos:
        sys.exit("Falta <dir>/foto.<ext> (la foto del coche bajada de la Mesa)")
    ext = fotos[0].split(".")[-1].lower()
    url = subir_bunny(os.path.join(d, fotos[0]), f"{e['item_id']}_{e.get('ronda', 1)}_foto.{ext}")
    open(os.path.join(d, "foto_url.txt"), "w").write(url)
    print(url)


def cmd_lienzo(d):
    e = leer_encargo(d)
    base = os.path.join(d, "lienzo")
    sh([sys.executable, os.path.join(AQUI, "preparar_lienzo.py"), os.path.join(d, "recorte.png"), base])
    url = subir_bunny(base + ".png", f"{e['item_id']}_{e.get('ronda', 1)}_lienzo.png")
    open(os.path.join(d, "lienzo_url.txt"), "w").write(url)
    print(url)


def cmd_prompts(d):
    e = leer_encargo(d)
    escenas = e.get("escenas") or ["mirador", "ciudad", "montana", "estudio", "degradado"]
    out, total = [], 3  # 3 créditos del recorte
    for esc in escenas:
        texto, tipo = pcf.prompt(e["coche"]["modelo"], e["coche"].get("color_en") or e["coche"].get("color") or "original", esc)
        m = dict(pcf.MODELOS[tipo])
        coste = m.pop("creditos")
        etiqueta = m.pop("etiqueta_ia")
        total += coste
        out.append({"escena": esc, "tipo": tipo, "creditos": coste, "etiqueta_ia": etiqueta,
                    "images_generate": {**m, "count": 1, "prompt": texto}})
    tope = e.get("tope_creditos") or TOPE_CREDITOS
    res = {"escenas": out, "creditos_previstos": total, "tope": tope, "dentro_del_tope": total <= tope}
    json.dump(res, open(os.path.join(d, "prompts.json"), "w"), ensure_ascii=False, indent=2)
    print(f"{len(out)} escenas · {total} créditos previstos (tope {tope})" + ("" if total <= tope else " · SUPERA EL TOPE"))


def cmd_integrar(d):
    gen, integ = os.path.join(d, "generadas"), os.path.join(d, "integradas")
    os.makedirs(integ, exist_ok=True)
    resumen = {}
    for f in sorted(os.listdir(gen)):
        if not f.endswith(".png"):
            continue
        esc = f[:-4]
        r = subprocess.run([sys.executable, os.path.join(AQUI, "integrar_coche.py"), os.path.join(gen, f),
                            os.path.join(d, "lienzo.json"), os.path.join(integ, f)], capture_output=True, text=True)
        print(esc, "·", r.stdout.strip() or r.stderr.strip()[-300:])
        inf_ruta = os.path.join(integ, esc + "_informe.json")
        inf = json.load(open(inf_ruta)) if os.path.exists(inf_ruta) else {"verificacion": {"ok": False, "fallos": [r.stderr[-300:]]}}
        resumen[esc] = inf
    json.dump(resumen, open(os.path.join(d, "integracion.json"), "w"), ensure_ascii=False, indent=2)
    ok = [k for k, v in resumen.items() if v["verificacion"]["ok"]]
    print(f"Pasan {len(ok)} de {len(resumen)}: {', '.join(ok) or 'ninguna'}")


def motor_py():
    """Motor de composición del plugin ai-creatives: el del plugin si la sesión lo tiene; si no, la copia del kit
    de encargos (carpeta motor/ junto a scripts/, ver docs/ENCARGOS_DISENO.md). La copia del kit va primero."""
    import glob
    copia = os.path.join(RAIZ, "motor", "motor.py")
    cands = [copia] if os.path.exists(copia) else []  # la copia probada va primero
    cands += glob.glob("/root/.claude/plugins/synced/*/ai-creatives*/skills/ai-creatives/scripts/motor.py")
    if not cands:
        sys.exit("No encuentro el motor de ai-creatives: ni el plugin ni la copia del kit (motor/motor.py).")
    return cands[0]


def navegadores():
    """El Playwright de Python que instala pip pide otra versión de Chromium que la de /opt/pw-browsers:
    se le da una carpeta con enlaces a los navegadores instalados."""
    carpeta = os.path.join(RAIZ, ".pw-navegadores")
    os.makedirs(carpeta, exist_ok=True)
    try:
        from playwright._repo_version import version  # noqa: F401
        import playwright, re
        info = json.load(open(os.path.join(os.path.dirname(playwright.__file__), "driver", "package", "browsers.json")))
        for b in info["browsers"]:
            nombre = b["name"].replace("-", "_")
            origen = sorted(x for x in os.listdir("/opt/pw-browsers") if re.match(nombre + r"-\d+$", x))
            destino = os.path.join(carpeta, f"{nombre}-{b['revision']}")
            if origen and not os.path.exists(destino):
                os.symlink(os.path.join("/opt/pw-browsers", origen[-1]), destino)
    except Exception as ex:  # si falla, el motor dirá qué navegador busca
        print("aviso navegadores:", ex)
    return carpeta


def aplicar_concesion(bp, e):
    """Logo de concesión (logo2 de los temas). Por defecto los anuncios NO lo llevan (Enric, 3-12; pendiente de que lo confirme Marc):
    los temas del pack vienen sin logo2. Solo si el encargo trae logo_concesion = true (el brief lo pide, como en los WOW Days) se pone
    quadis_<clave>_blanco en el tema oscuro y quadis_<clave>_negro en el claro (clave de marcas/concesiones/concesiones.json).
    Devuelve un aviso si se pidió y no hay logo para esa concesión (la pieza sale sin él)."""
    for th in bp["themes"].values():
        th.pop("logo2", None)
    if not e.get("logo_concesion"):
        return None
    conc = e.get("concesion")
    if conc and f"quadis_{conc}_blanco" in bp["logos"] and f"quadis_{conc}_negro" in bp["logos"]:
        for tema, color in (("oscuro", "blanco"), ("claro", "negro")):
            if tema in bp["themes"]:
                bp["themes"][tema]["logo2"] = f"quadis_{conc}_{color}"
        return None
    return (f"El encargo pide el logo de la concesión «{e.get('concesion_nombre') or conc or 'sin concesión'}», pero no está en el brand pack "
            f"{bp['client']}: las piezas salen sin logo de concesión. Hay que añadir su SVG a marcas/concesiones/.")


def aplicar_logo_marca(bp, e):
    """Logo de marca: va salvo que el encargo traiga logo_marca = false. Si el encargo no lo dice, manda rules.brand_logo_default
    del pack (Peugeot: false; Enric, 3-12). Sin logo de marca se quita «logo» de los temas y el motor compone sin él."""
    lleva = e.get("logo_marca")
    if lleva is None:
        lleva = bp.get("rules", {}).get("brand_logo_default", True)
    if not lleva:
        for th in bp["themes"].values():
            th.pop("logo", None)
    return bool(lleva)


# Marcas con plantilla fija en vez del motor de ai-creatives: Kia (Enric, 3-12: no encaja en la maqueta común; zonas de sus PSD)
PLANTILLAS_FIJAS = {"quadis-kia": "plantilla_kia"}


def hoja(rutas, salida, alto=640):
    """Hoja de piezas para revisarlas de un vistazo antes de subirlas (como la del motor)."""
    from PIL import Image
    ims = [Image.open(r).convert("RGB") for r in rutas if os.path.exists(r)]
    if not ims:
        return
    ims = [i.resize((round(i.width * alto / i.height), alto)) for i in ims]
    h = Image.new("RGB", (sum(i.width for i in ims) + 20 * (len(ims) + 1), alto + 40), (255, 255, 255))
    x = 20
    for i in ims:
        h.paste(i, (x, 20))
        x += i.width + 20
    h.save(salida)


def componer_plantilla_fija(d, e, integ, prompts, escenas, marca):
    """Kia: cada escena que pasa se compone con la plantilla fija en 1:1 (lienzo «sq» de la Mesa) y 9:16, los formatos
    de sus piezas reales. El logo Kia va siempre; la plantilla aún no lleva logo de concesión (si el encargo lo pide, se avisa)."""
    import importlib
    plantilla = importlib.import_module(PLANTILLAS_FIJAS[marca])
    kit = os.path.join(RAIZ, "marcas", marca, "kit_src")
    t = dict(e["textos"])
    t["precio_fino"] = t.get("precio_fino") in (True, "true", "sí", "si", "1")
    idioma = e.get("idioma", "es")
    n0 = int(e.get("n_inicial", 1))
    out = os.path.join(d, "piezas")
    os.makedirs(out, exist_ok=True)
    aviso = None
    if e.get("logo_concesion"):
        aviso = ("El encargo pide el logo de la concesión, pero la plantilla de Kia aún no lo lleva: las piezas salen sin él. "
                 "Si el brief lo necesita (WOW Days), pieza de diseño.")
        print("AVISO:", aviso)
    mapa, informes = [], {}
    for i, esc in enumerate(escenas):
        n = n0 + i
        ai = {"AI MODIFIED": "modified", "AI GENERATED": "generated"}.get(prompts[esc]["etiqueta_ia"] or "")
        for lienzo in ("sq", "v916"):
            nombre = f"{e['item_id']}_Estatica_{n}_{idioma}_{lienzo}.png"
            ruta = os.path.join(out, nombre)
            datos = {"formato": lienzo, "fondo": os.path.join(d, "integradas", esc + ".png"), "kit": kit, "textos": t, "ia": ai}
            inf = plantilla.componer(datos, ruta)
            informes[nombre] = inf
            mapa.append({"nombre": nombre, "formato": "Estatica", "n": n, "idioma": idioma, "lienzo": lienzo, "escena": esc,
                         "etiqueta_ia": prompts[esc]["etiqueta_ia"], "ruta": ruta, "existe": os.path.exists(ruta),
                         "avisos": inf.get("avisos", [])})
    hoja([m["ruta"] for m in mapa], os.path.join(d, "hoja_piezas.png"))
    res = {"item_id": e["item_id"], "ronda": e.get("ronda", 1), "piezas": mapa, "plantilla": PLANTILLAS_FIJAS[marca],
           "logo_marca": True, "concesion": e.get("concesion"), "logo_concesion": None, "aviso_concesion": aviso,
           "escenas": {k: {"ok": v["verificacion"]["ok"], "fallos": v["verificacion"]["fallos"],
                           "desvio_px": v.get("desvio_residual_px"), "delta_e": (v.get("color") or {}).get("delta_e_despues")}
                       for k, v in integ.items()}}
    json.dump(res, open(os.path.join(d, "resultado.json"), "w"), ensure_ascii=False, indent=2)
    avisos = sorted({a for m in mapa for a in m["avisos"]})
    print(f"{sum(m['existe'] for m in mapa)} piezas compuestas con la plantilla de Kia en {out} (hoja: {d}/hoja_piezas.png)")
    for a in avisos:
        print("AVISO:", a)


def cmd_componer(d):
    e = leer_encargo(d)
    integ = json.load(open(os.path.join(d, "integracion.json")))
    prompts = {p["escena"]: p for p in json.load(open(os.path.join(d, "prompts.json")))["escenas"]}
    escenas = [k for k, v in integ.items() if v["verificacion"]["ok"]]
    if not escenas:
        sys.exit("Ninguna escena pasa la verificación: no se compone nada")
    marca = e.get("brand_pack") or "quadis-vw"
    if marca in PLANTILLAS_FIJAS:
        return componer_plantilla_fija(d, e, integ, prompts, escenas, marca)
    aic = os.path.join(d, "aic")
    cli = os.path.join(aic, "clientes", marca)
    camp = f"encargo-{e['item_id']}"
    src = os.path.join(cli, "campanas", camp, "sources")
    os.makedirs(src, exist_ok=True)
    bp = json.load(open(os.path.join(RAIZ, "marcas", marca, "brand_pack.json")))
    for f in bp["kit"]["files"].values():  # rutas del kit relativas a la raíz del repo
        f["path"] = os.path.join(RAIZ, f["path"])
    logo_marca = aplicar_logo_marca(bp, e)
    aviso_concesion = aplicar_concesion(bp, e)
    if aviso_concesion:
        print("AVISO:", aviso_concesion)
    json.dump(bp, open(os.path.join(cli, "brand_pack.json"), "w"), ensure_ascii=False, indent=1)
    for esc in escenas:
        subprocess.run(["cp", os.path.join(d, "integradas", esc + ".png"), os.path.join(src, esc + ".png")], check=True)
    t = e["textos"]
    bloque = {"h": t["titular"]}
    if t.get("subtitulo"):
        bloque["sub"] = t["subtitulo"]
    if t.get("precio"):
        bloque["price"] = {"prefix": t.get("precio_prefijo", "desde"), "value": t["precio"], "unit": t.get("precio_unidad", "")}
    if t.get("legal"):
        bloque["legal"] = t["legal"]
    idioma = e.get("idioma", "es")
    n0 = int(e.get("n_inicial", 1))
    piezas, mapa = [], []
    for i, esc in enumerate(escenas):
        n = n0 + i
        ai = {"AI MODIFIED": "modified", "AI GENERATED": "generated"}.get(prompts[esc]["etiqueta_ia"] or "")
        for lienzo, fmt in (("feed45", "feed_45"), ("v916", "vertical_916")):
            nombre = f"{e['item_id']}_Estatica_{n}_{idioma}_{lienzo}"
            p = {"name": nombre, "pattern": "hero_overlay", "format": fmt, "scene": esc, "copy": "pieza"}
            if ai:
                p["ai"] = ai
            piezas.append(p)
            mapa.append({"nombre": nombre + ".png", "formato": "Estatica", "n": n, "idioma": idioma, "lienzo": lienzo,
                         "escena": esc, "etiqueta_ia": prompts[esc]["etiqueta_ia"]})
    cfg = {"client": marca, "campaign": camp, "version": f"{int(e.get('ronda', 1)):02d}A", "objective": "conversion",
           "mode": "sin_datos", "theme": e.get("tema", "oscuro"), "languages": [idioma],
           "source_of_truth": [{"figure": t["precio"], "url": f"monday:{e['item_id']}", "verified": e.get("fecha", "")[:10]}] if t.get("precio") else [],
           "sources": {esc: integ[esc].get("magnific_id", esc) for esc in escenas}, "photos": {}, "pieces": piezas,
           "copy": {idioma: {**({"chip": t["chip"]} if t.get("chip") else {}), "pieza": bloque}}}
    ruta_cfg = os.path.join(cli, "campanas", camp + ".json")
    json.dump(cfg, open(ruta_cfg, "w"), ensure_ascii=False, indent=1)
    env = {**os.environ, "AIC_ROOT": aic, "PLAYWRIGHT_BROWSERS_PATH": navegadores()}
    sh([sys.executable, motor_py(), "setup", os.path.join(cli, "brand_pack.json")], env=env, cwd=aic)
    sh([sys.executable, motor_py(), "build", ruta_cfg], env=env, cwd=aic)
    out = os.path.join(cli, "campanas", camp, "out", cfg["version"], "png")
    for m in mapa:
        m["ruta"] = os.path.join(out, m["nombre"])
        m["existe"] = os.path.exists(m["ruta"])
    res = {"item_id": e["item_id"], "ronda": e.get("ronda", 1), "piezas": mapa,
           "logo_marca": logo_marca, "concesion": e.get("concesion"), "logo_concesion": bp["themes"].get(e.get("tema", "oscuro"), {}).get("logo2"), "aviso_concesion": aviso_concesion,
           "escenas": {k: {"ok": v["verificacion"]["ok"], "fallos": v["verificacion"]["fallos"],
                           "desvio_px": v.get("desvio_residual_px"), "delta_e": (v.get("color") or {}).get("delta_e_despues")}
                       for k, v in integ.items()}}
    json.dump(res, open(os.path.join(d, "resultado.json"), "w"), ensure_ascii=False, indent=2)
    print(f"{sum(m['existe'] for m in mapa)} piezas compuestas en {out}")


if __name__ == "__main__":
    if len(sys.argv) != 3 or sys.argv[1] not in ("foto", "lienzo", "prompts", "integrar", "componer"):
        sys.exit(__doc__)
    {"foto": cmd_foto, "lienzo": cmd_lienzo, "prompts": cmd_prompts, "integrar": cmd_integrar, "componer": cmd_componer}[sys.argv[1]](sys.argv[2])
