#!/usr/bin/env python3
"""
AI Creatives · motor de composición (v1.6 · 12 nov 2026 · patrones de plataforma + brand pack de tokens + contraste + panorámicas)

No conoce a ningún cliente. Las retículas son los patrones del core (patterns.py, definidos sobre los lienzos de Meta y
Google); el brand pack aporta colores, fuentes, logos, estilo y reglas. Un cliente cuyo manual impone una retícula propia
la lleva en `layouts` de su brand pack (retícula a medida), que sigue funcionando igual que antes.

El motor y los esquemas pueden vivir en cualquier sitio (p. ej. dentro del plugin).
La carpeta de trabajo es el directorio actual, o la que indique la variable AIC_ROOT:
  clientes/<cliente>/brand_pack.json
  clientes/<cliente>/kit/                       ← lo crea `setup`
  clientes/<cliente>/campanas/<campaña>.json
  clientes/<cliente>/campanas/<campaña>/sources/<clave>.png   ← escenas de Magnific
  clientes/<cliente>/campanas/<campaña>/out/<versión>/{png,pdf} ← lo crea `build`

Uso:
  python3 <ruta>/motor.py setup clientes/<cliente>/brand_pack.json
  python3 <ruta>/motor.py check clientes/<cliente>/campanas/<campaña>.json
  python3 <ruta>/motor.py build clientes/<cliente>/campanas/<campaña>.json

Requisitos: python3, pillow, fonttools, jsonschema, playwright (chromium), poppler-utils.
Las escenas no viajan con el motor: se descargan de Magnific (creations_get → url)
a campanas/<campaña>/sources/<clave>.png antes de `build`.
"""
import asyncio, base64, json, os, re, subprocess, sys, urllib.request

CORE = os.path.abspath(os.path.dirname(__file__))          # donde están el motor y los esquemas
ROOT = os.path.abspath(os.environ.get('AIC_ROOT', os.getcwd()))  # carpeta de trabajo con clientes/
sys.path.insert(0, CORE)
from patterns import PATTERNS, FORMATS, geometry, photo_boxes, META_DISCLAIMER_BOTTOM  # noqa: E402

SLOT_KEYS_COPY = ('h', 'sub', 'data', 'bullets', 'price', 'legal', 'quote', 'author')
AI_BADGE = {'generated': 'AI GENERATED', 'modified': 'AI MODIFIED'}


# ───────────────────────────── utilidades ─────────────────────────────
def load(path):
    with open(path, encoding='utf-8') as f:
        return json.load(f)

def validate(doc, schema_name):
    import jsonschema
    schema = load(os.path.join(CORE, schema_name))
    errors = sorted(jsonschema.Draft202012Validator(schema).iter_errors(doc), key=lambda e: list(e.path))
    return [f"{'/'.join(map(str, e.path)) or '(raíz)'}: {e.message}" for e in errors]

def client_dir(client):
    return os.path.join(ROOT, 'clientes', client)

def kit_dir(client):
    return os.path.join(client_dir(client), 'kit')

def font_ttf(font):
    return f"{font['family']}-{font['weight']}{'-italic' if font.get('style') == 'italic' else ''}.ttf"

def b64(path, mime):
    with open(path, 'rb') as f:
        return f'data:{mime};base64,' + base64.b64encode(f.read()).decode()


# ───────────────────────────── 1. SETUP ─────────────────────────────
def download(spec, dst):
    if 'path' in spec:
        subprocess.run(['cp', spec['path'], dst], check=True)
        return
    url = spec.get('url') or f"https://drive.usercontent.google.com/download?id={spec['drive_id']}&export=download"
    urllib.request.urlretrieve(url, dst)

def to_ttf(src, dst, force_bold=False):
    """OTF (CFF) → TTF (glyf). En PDF, las OTF salen como Type 3; las TTF, como CID TrueType con su nombre.
    force_bold corrige fuentes Bold que declaran peso 400."""
    from fontTools.ttLib import TTFont, newTable
    f = TTFont(src)
    if 'CFF ' in f:
        from fontTools.pens.cu2quPen import Cu2QuPen
        from fontTools.pens.ttGlyphPen import TTGlyphPen
        gs = f.getGlyphSet(); order = f.getGlyphOrder(); glyf = {}
        for g in order:
            p = TTGlyphPen(gs); gs[g].draw(Cu2QuPen(p, 1.0, reverse_direction=True)); glyf[g] = p.glyph()
        del f['CFF ']
        if 'VORG' in f: del f['VORG']
        f['glyf'] = newTable('glyf'); f['glyf'].glyphOrder = order; f['glyf'].glyphs = glyf
        f['loca'] = newTable('loca')
        m = f['maxp']; m.tableVersion = 0x00010000
        for a in ('maxZones', 'maxTwilightPoints', 'maxStorage', 'maxFunctionDefs', 'maxInstructionDefs',
                  'maxStackElements', 'maxSizeOfInstructions', 'maxComponentElements'):
            setattr(m, a, 0)
        m.maxZones = 1
        f['head'].glyphDataFormat = 0
        post = f['post']; post.formatType = 2.0; post.extraNames = []; post.mapping = {}; post.glyphOrder = order
        f.sfntVersion = '\x00\x01\x00\x00'
    if force_bold:
        f['OS/2'].usWeightClass = 700
        f['OS/2'].fsSelection = (f['OS/2'].fsSelection & ~64) | 32
        f['head'].macStyle |= 1
    f.save(dst)

def logo_to_svg(src, dst, trim_with=None):
    """Logos .ai/.pdf → SVG recortado a su contenido. trim_with: versión con contraste visible para medir el recorte."""
    from PIL import Image, ImageOps
    if src.lower().endswith('.svg') and not trim_with:
        subprocess.run(['cp', src, dst], check=True)
        return
    base = dst[:-4]
    subprocess.run(['pdftocairo', '-svg', src, base + '_full.svg'], check=True)
    subprocess.run(['pdftocairo', '-png', '-r', '150', '-singlefile', trim_with or src, base + '_prev'], check=True)
    im = Image.open(base + '_prev.png').convert('L')
    bb = ImageOps.invert(im).point(lambda p: 255 if p > 20 else 0).getbbox()
    s = 72 / 150; x0, y0, x1, y1 = [v * s for v in bb]
    t = open(base + '_full.svg').read(); head = re.search(r'<svg[^>]*>', t).group(0)
    nh = re.sub(r'width="[^"]*"', f'width="{x1-x0:.2f}pt"', head)
    nh = re.sub(r'height="[^"]*"', f'height="{y1-y0:.2f}pt"', nh)
    nh = re.sub(r'viewBox="[^"]*"', f'viewBox="{x0:.2f} {y0:.2f} {x1-x0:.2f} {y1-y0:.2f}"', nh)
    open(dst, 'w').write(t.replace(head, nh, 1))
    for tmp in (base + '_full.svg', base + '_prev.png'):
        os.remove(tmp)

def setup(bp_path):
    bp = load(bp_path)
    errs = validate(bp, 'brand_pack.schema.json')
    if errs:
        sys.exit('Brand pack no válido:\n  ' + '\n  '.join(errs))
    kit = kit_dir(bp['client']); os.makedirs(kit, exist_ok=True)
    if bp['kit'].get('storage') == 'client_link':
        print('AVISO: el kit se descarga de enlaces del cliente. Copiarlo a almacenamiento de sb.')
    for name, spec in bp['kit']['files'].items():
        dst = os.path.join(kit, name)
        if not os.path.exists(dst):
            download(spec, dst)
    for font in bp['fonts']:
        to_ttf(os.path.join(kit, font['file']), os.path.join(kit, font_ttf(font)), font.get('force_bold', False))
        if font.get('missing_glyphs'):
            print(f"AVISO fuente {font['family']} {font['weight']}: le falta {font['missing_glyphs']}")
    for key, logo in bp['logos'].items():
        trim = os.path.join(kit, logo['trim_with']) if logo.get('trim_with') else None
        logo_to_svg(os.path.join(kit, logo['file']), os.path.join(kit, f'logo_{key}.svg'), trim)
    print(f"Kit de {bp['name']} listo en {kit}:")
    for f in sorted(os.listdir(kit)):
        if f.endswith(('.ttf', '.svg')):
            print('  ' + f)


# ───────────────────────────── 2. CHECK ─────────────────────────────
def plain(html):
    t = re.sub(r'<[^>]+>', ' ', html).replace('&amp;', '&').replace('&nbsp;', ' ')
    return ' '.join(t.split())

def check(cfg, bp):
    """Comprobaciones que no necesitan renderizar. Devuelve (errores, avisos)."""
    errors, warnings = [], []
    errors += ['campaña · ' + e for e in validate(cfg, 'campaign.schema.json')]
    errors += ['brand pack · ' + e for e in validate(bp, 'brand_pack.schema.json')]
    if errors:
        return errors, warnings
    pal, rules = bp['palette'], bp.get('palette_rules', {})
    # Colores: toda referencia existe; fondos permitidos; acento solo sobre los fondos que dice el manual
    for tname, th in bp['themes'].items():
        for k, v in th.items():
            if k not in ('logo', 'logo2') and v not in pal:
                errors.append(f'tema {tname}: {k} = «{v}» no está en la paleta')
        if th.get('logo') and th['logo'] not in bp['logos']:  # QUADIS: el logo de marca puede faltar (pieza sin logo de marca)
            errors.append(f"tema {tname}: logo «{th['logo']}» no está en logos")
        if rules.get('backgrounds') and th['background'] not in rules['backgrounds']:
            errors.append(f"tema {tname}: «{th['background']}» no es un fondo permitido")
        acc = rules.get('accent', {})
        if acc.get('color') in (th.get('bullet_marker'), th.get('chip_background')) and th['background'] not in acc.get('only_on', [th['background']]):
            errors.append(f"tema {tname}: «{acc['color']}» solo puede ir sobre {acc['only_on']}")
    # Logo por encima de su tamaño mínimo (retículas a medida)
    for lname, lay in bp.get('layouts', {}).items():
        for vname, var in lay['variants'].items():
            for tname, th in bp['themes'].items():
                mn = bp['logos'][th['logo']].get('min_width_px') if th.get('logo') else None
                if mn and 'logo' in var and var['logo'].get('width', 0) < mn:
                    errors.append(f'{lname}/{vname}: logo de {var["logo"].get("width")} px, mínimo {mn}')
    for tname, th in bp['themes'].items():
        if th.get('logo2') and th['logo2'] not in bp['logos']:
            errors.append(f"tema {tname}: logo2 «{th['logo2']}» no está en logos")
    # Piezas con patrón del core: patrón, lienzo, plataforma y slots obligatorios
    excluded = set(bp['rules'].get('patterns_excluded', []))
    for p in cfg['pieces']:
        if not p.get('pattern'):
            if not p.get('layout') and not p.get('clean'):
                errors.append(f"pieza {p['name']}: falta pattern (del catálogo) o layout (retícula a medida)")
            continue
        if p.get('layout'):
            errors.append(f"pieza {p['name']}: pattern y layout a la vez; elige uno"); continue
        P = PATTERNS.get(p['pattern'])
        if not P:
            errors.append(f"pieza {p['name']}: patrón «{p['pattern']}» no está en el catálogo ({', '.join(PATTERNS)})"); continue
        if p['pattern'] in excluded:
            errors.append(f"pieza {p['name']}: el brand pack veta el patrón «{p['pattern']}»")
        fmt = p.get('format')
        if fmt not in FORMATS:
            errors.append(f"pieza {p['name']}: lienzo «{fmt}» no existe ({', '.join(FORMATS)})"); continue
        if fmt not in P['formats']:
            errors.append(f"pieza {p['name']}: el patrón {p['pattern']} no se define en {fmt}")
        google = p.get('platform') == 'google' or FORMATS[fmt]['platform'] == 'google'
        if google and not P['google']:
            errors.append(f"pieza {p['name']}: el patrón {p['pattern']} no es para Google")
        for slot in P['required']:
            if slot == 'photo' and not (p.get('scene') or p.get('photo')):
                errors.append(f"pieza {p['name']}: el patrón {p['pattern']} necesita scene (clave de sources)")
            if slot == 'photo2' and not (p.get('scene2') or p.get('photo2')):
                errors.append(f"pieza {p['name']}: el patrón {p['pattern']} necesita scene2")
            if slot == 'cutout' and p.get('cutout') not in cfg.get('cutouts', {}):
                errors.append(f"pieza {p['name']}: el patrón {p['pattern']} necesita cutout (clave de cutouts)")
            if slot == 'index' and not p.get('index'):
                errors.append(f"pieza {p['name']}: una tarjeta de carrusel necesita index («1/4»)")
        if p.get('scene') and p['scene'] not in cfg.get('sources', {}):
            errors.append(f"pieza {p['name']}: scene «{p['scene']}» no está en sources")
        if p.get('scene2') and p['scene2'] not in cfg.get('sources', {}):
            errors.append(f"pieza {p['name']}: scene2 «{p['scene2']}» no está en sources")
        if p.get('ai') and p['ai'] not in AI_BADGE:
            errors.append(f"pieza {p['name']}: ai debe ser {' o '.join(AI_BADGE)}")
        if p['pattern'] == 'clean':
            continue
        if not p.get('copy'):
            errors.append(f"pieza {p['name']}: falta copy"); continue
        for lang, copy in cfg['copy'].items():
            d = copy.get(p['copy'])
            if not isinstance(d, dict):
                continue
            for slot in P['required']:
                if slot in SLOT_KEYS_COPY and not d.get(slot):
                    errors.append(f"pieza {p['name']} [{lang}]: el patrón {p['pattern']} necesita «{slot}» en el bloque «{p['copy']}»")
            for k in d:
                if k in SLOT_KEYS_COPY and k not in P['required'] + P['optional']:
                    warnings.append(f"pieza {p['name']} [{lang}]: «{k}» no se compone en el patrón {p['pattern']}")
            if d.get('price') and bp['rules'].get('legal_required') and not d.get('legal'):
                errors.append(f"pieza {p['name']} [{lang}]: precio sin texto legal")
        theme = p.get('theme') or cfg.get('theme')
        if theme not in bp['themes']:
            errors.append(f"pieza {p['name']}: tema «{theme}» no está en el brand pack")
    g = [p['name'] for p in cfg['pieces'] if p.get('pattern') and p.get('format') in FORMATS and p.get('chip', True) and
         (p.get('platform') == 'google' or FORMATS[p['format']]['platform'] == 'google' or not FORMATS[p['format']].get('chip', True)) and
         any(c.get('chip') for c in cfg['copy'].values()) and 'chip' in PATTERNS.get(p['pattern'], {}).get('optional', [])]
    if g:
        warnings.append(f"{len(g)} piezas sin chip: van a Google o son apaisadas 1.91:1 (nada que parezca un botón; sin sitio en 628 px)")
    # Piezas con retícula a medida: layout, variante, foto y tema existen
    for p in cfg['pieces']:
        if p.get('pattern'):
            continue
        if p.get('clean'):
            # Imagen limpia (sin texto ni logo) para PMax: recorte directo, sin idioma
            if not p.get('photo') or p['photo'] not in cfg['photos']:
                errors.append(f"pieza {p['name']}: una imagen limpia necesita una foto de photos")
            if '{lang}' in p['name']:
                errors.append(f"pieza {p['name']}: una imagen limpia no lleva idioma; quita {{lang}} del nombre")
            continue
        if p.get('video'):
            if p['video'] not in cfg.get('videos', {}):
                errors.append(f"pieza {p['name']}: vídeo «{p['video']}» no está en videos")
            if not p.get('photo'):
                errors.append(f"pieza {p['name']}: una animación necesita la foto (marco) de la que sale")
            elif cfg['photos'].get(p['photo'], {}).get('source') != p['video']:
                warnings.append(f"pieza {p['name']}: el vídeo «{p['video']}» no es la animación de la escena de su foto")
        if not p.get('layout') or not p.get('copy'):
            errors.append(f"pieza {p['name']}: falta layout o copy"); continue
        lay = bp.get('layouts', {}).get(p['layout'])
        if not lay:
            errors.append(f"pieza {p['name']}: layout «{p['layout']}» no está en el brand pack"); continue
        need = 'with_photo' if p.get('photo') else 'no_photo'
        if need not in lay['variants']:
            errors.append(f"pieza {p['name']}: el layout {p['layout']} no tiene variante {need}")
        if p.get('photo') and p['photo'] not in cfg['photos']:
            errors.append(f"pieza {p['name']}: foto «{p['photo']}» no está en photos")
        theme = p.get('theme') or cfg.get('theme')
        if theme not in bp['themes']:
            errors.append(f"pieza {p['name']}: tema «{theme}» no está en el brand pack")
        if p.get('line') and p['line'] not in [l['code'] for l in cfg.get('lines', [])]:
            warnings.append(f"pieza {p['name']}: línea «{p['line']}» no está en lines")
    for k, ph in cfg['photos'].items():
        if ph['source'] not in cfg.get('sources', {}):
            warnings.append(f"foto {k}: la fuente «{ph['source']}» no tiene identificador de Magnific en sources")
    # Copy: bloques existen en todos los idiomas; titulares dentro de norma
    hr = bp['rules'].get('headline', {})
    for lang, copy in cfg['copy'].items():
        for p in cfg['pieces']:
            if not p.get('clean') and p.get('pattern') != 'clean' and p.get('copy') not in copy:
                errors.append(f"copy {lang}: falta el bloque «{p['copy']}»")
        for k, d in copy.items():
            if isinstance(d, dict) and 'h' in d:
                t = plain(d['h'])
                if hr.get('max_chars') and len(t) > hr['max_chars']:
                    warnings.append(f'titular [{lang}/{k}] «{t}»: {len(t)} caracteres (máx. {hr["max_chars"]})')
                if hr.get('max_words') and len(t.split()) > hr['max_words']:
                    warnings.append(f'titular [{lang}/{k}] «{t}»: {len(t.split())} palabras (máx. {hr["max_words"]})')
    # Lotes por producto: ningún marcador {p} / {p.campo} puede quedar sin resolver
    import re as _re
    sobrantes = sorted(set(_re.findall(r'\{p(?:\.[^}]*)?\}', json.dumps(cfg, ensure_ascii=False))))
    if sobrantes:
        errors.append('marcadores de producto sin resolver: ' + ', '.join(sobrantes) +
                      ' (revisa que products tenga ese campo y que la pieza lleve for_each)')
    # Texto legal: caja en la retícula, tamaño mínimo y obligatoriedad según el brand pack
    legal_req, legal_min = bp['rules'].get('legal_required'), bp['rules'].get('legal_min_px')
    lsz = bp['typography'].get('legal', {}).get('size_px', 20)
    if legal_min and lsz < legal_min:
        errors.append(f'tipografía legal: {lsz} px, mínimo {legal_min}')
    for p in cfg['pieces']:
        if p.get('clean') or p.get('pattern') == 'clean':
            continue
        if p.get('pattern'):
            if p['pattern'] not in PATTERNS or not p.get('copy'):
                continue
            legal_ok = 'legal' in PATTERNS[p['pattern']]['optional']; where = f"el patrón {p['pattern']}"
        else:
            if not p.get('layout') or p['layout'] not in bp.get('layouts', {}):
                continue
            var = bp['layouts'][p['layout']]['variants'].get('with_photo' if p.get('photo') else 'no_photo', {})
            legal_ok = 'legal' in var; where = f"el layout {p['layout']}"
        for lang, copy in cfg['copy'].items():
            d = copy.get(p.get('copy'))
            if not isinstance(d, dict):
                continue
            if d.get('legal') and not legal_ok:
                errors.append(f"pieza {p['name']} [{lang}]: lleva texto legal y {where} no tiene caja «legal»")
            costly = bool(d.get('price')) or any(('€' in plain(str(d.get(k, '')))) or ('%' in plain(str(d.get(k, '')))) for k in ('h', 'sub', 'data'))
            if (legal_req == 'always' or (legal_req and costly)) and not d.get('legal'):
                errors.append(f"pieza {p['name']} [{lang}]: este cliente exige texto legal{'' if legal_req == 'always' else ' cuando hay precio o cifra de coste'} y el bloque «{p['copy']}» no lo trae")
    if not legal_req and any(isinstance(d, dict) and d.get('legal') for c in cfg['copy'].values() for d in c.values()):
        sot = cfg.get('source_of_truth')
        if not sot:
            warnings.append('hay texto legal y source_of_truth está vacío: el legal debe salir de la fuente de verdad')
    # Textos de Google PMax (límites de Google Ads, ayuda answer/17091269)
    for lang, ta in cfg.get('text_assets', {}).items():
        for key, maxc, mn, mx in (('headlines', 30, 3, 15), ('long_headlines', 90, 1, 5), ('descriptions', 90, 2, 5)):
            items = ta.get(key, [])
            for t in items:
                if len(t) > maxc:
                    errors.append(f'PMax {lang}/{key}: «{t}» tiene {len(t)} caracteres (máx. {maxc})')
            if not (mn <= len(items) <= mx):
                warnings.append(f'PMax {lang}/{key}: {len(items)} textos (Google pide entre {mn} y {mx})')
        if ta.get('headlines') and not any(len(t) <= 15 for t in ta['headlines']):
            warnings.append(f'PMax {lang}: ningún titular de 15 caracteres o menos (Google pide al menos uno)')
        bn = ta.get('business_name')
        if not bn:
            warnings.append(f'PMax {lang}: falta business_name (obligatorio en Google, máx. 25 caracteres)')
        elif len(bn) > 25:
            errors.append(f'PMax {lang}: business_name «{bn}» tiene {len(bn)} caracteres (máx. 25)')
    # Fuente de verdad: avisar si no hay registro de cifras verificadas
    if not cfg.get('source_of_truth'):
        warnings.append('source_of_truth vacío: ninguna cifra tiene fuente y fecha de verificación')
    return errors, warnings


# ───────────────────────────── 3. CROPS ─────────────────────────────
def crops(cfg, work):
    """Recorte al píxel de cada marco de foto desde la escena 9:16."""
    from PIL import Image
    src_dir, dst_dir = os.path.join(work, 'sources'), os.path.join(work, 'crops')
    os.makedirs(dst_dir, exist_ok=True)
    out = {}
    for key, c in cfg['photos'].items():
        im = Image.open(os.path.join(src_dir, c['source'] + '.png')).convert('RGB')
        if c.get('tile'):
            i, n = c['tile']; ratio = im.width / im.height
            if abs(ratio - n * c['w'] / c['h']) > .02 * n:
                sys.exit(f"escena «{c['source']}»: una panorámica de {n} tarjetas debe medir {n}:1 (p. ej. {n * c['h']}×{c['h']}); mide {im.width}×{im.height}")
        box = crop_box(c, *im.size)
        dst = os.path.join(dst_dir, key + '.jpg')
        im.crop(box).resize((c['w'] * 2, c['h'] * 2), Image.LANCZOS).save(dst, quality=90)
        out[key] = dst
    return out

def crop_box(c, W, H):
    """Caja de recorte (x0, y0, x1, y1) de un marco de foto sobre una escena de W×H."""
    if c['kind'] == 'strip':
        w = round(H * c['w'] / c['h']); x = max(0, min(round(W * c['center_x'] - w / 2), W - w))
        box = (x, 0, x + w, H)
    elif c['kind'] == 'frame':
        # El mayor rectángulo con la proporción w:h que cabe en la escena, centrado en (center_x, center_y)
        r = c['w'] / c['h']
        w, h = (W, round(W / r)) if W / H < r else (round(H * r), H)
        x = max(0, min(round(W * c.get('center_x', .5) - w / 2), W - w))
        y = max(0, min(round(H * c.get('center_y', .5) - h / 2), H - h))
        box = (x, y, x + w, y + h)
    else:
        h = round(W * c['h'] / c['w']); y = c.get('top_px', 0)
        box = (0, y, W, y + h)
    return box


# ───────────────────────────── 4. BUILD ─────────────────────────────
def px(v):
    return f'{v:g}px'

def css_box(box):
    return ';'.join(f'{k}:{px(v)}' for k, v in box.items())

def build_css(bp, theme, fonts_css):
    c = lambda key: bp['palette'][key]['hex']
    ty = bp['typography']
    hd, sb, dt, bl, ch, bd = (ty.get(k, {}) for k in ('headline', 'sub', 'data', 'bullets', 'chip', 'body'))
    lg, pr, qt = ty.get('legal', {}), ty.get('price', {}), ty.get('quote', {})
    st = bp.get('style', {})
    legal_css = (f".legal{{position:absolute;font-family:{lg.get('family', bd.get('family'))};font-weight:{lg.get('weight', 400)};"
                 f"font-size:var(--legal,{px(lg.get('size_px', 20))});line-height:{lg.get('line_height', 1.3):g};color:{c(theme['text'])}}}")
    ff = lambda s: s.get('family', bd.get('family'))
    acc_bg, acc_tx = c(theme.get('chip_background', theme['text'])), c(theme.get('chip_text', theme['background']))
    pshape = st.get('price', {}).get('shape', 'none')
    pill = (f'display:inline-block;background:{acc_bg};color:{acc_tx};padding:.18em .5em;border-radius:{px(st.get("price", {}).get("radius", 999))}'
            if pshape == 'pill' else '')
    # Elementos de los patrones del core: precio, cita, recorte, índice de carrusel, degradado e insignia IA
    extra_css = f'''
.price{{font-family:{ff(pr)};font-weight:{pr.get('weight', 700)};font-size:var(--price,{px(pr.get('size_px', 80))});line-height:1.1;margin-top:{px(pr.get('margin_top', 28))};white-space:nowrap}}
.price .val{{{pill}}}
.price .pre,.price .unit{{font-size:.5em;font-weight:{pr.get('weight_unit', 400)}}}
.price .pre{{margin-right:.25em}} .price .unit{{margin-left:.15em}}
.quote{{font-family:{ff(qt) if qt else ff(hd)};font-weight:{qt.get('weight', hd.get('weight', 700))};font-size:var(--quote,{px(qt.get('size_px', 60))});line-height:{qt.get('line_height', 1.2):g};color:{c(theme['headline'])}}}
.author{{font-size:var(--sub,{px(sb.get('size_px', 40))});margin-top:{px(sb.get('margin_top', 32))};opacity:.85}}
.cut{{position:absolute;object-fit:contain;object-position:center}}
.ov{{position:absolute}}
.idx{{position:absolute;font-weight:700;font-size:var(--chip,{px(ch.get('size_px', 28))});padding:.3em .7em;border-radius:999px;background:{acc_bg};color:{acc_tx}}}
.aib{{position:absolute;font-family:{bd['family']};font-weight:600;font-size:var(--aib,20px);letter-spacing:.08em;text-transform:uppercase;padding:.45em .9em;border-radius:999px;background:rgba(0,0,0,.72);color:#fff;white-space:nowrap}}
.pz.center .col,.pz.center h1{{text-align:center}}
'''
    return fonts_css + f'''
*{{margin:0;padding:0;box-sizing:border-box}}
html,body{{background:{c(theme['background'])}}}
.pz{{position:relative;overflow:hidden;background:{c(theme['background'])};color:{c(theme['text'])};font-family:{bd['family']};font-weight:{bd.get('weight', 400)}}}
.ph{{position:absolute;background-size:cover;background-position:center}}
.logo{{position:absolute}}
.col{{position:absolute}}
h1{{font-family:{ff(hd)};font-weight:{hd.get('weight', 700)};{'text-transform:uppercase;' if hd.get('uppercase') else ''}line-height:{hd.get('line_height', 1.05):g};letter-spacing:{hd.get('letter_spacing', 'normal')};text-align:left;color:{c(theme['headline'])}}}
.sub{{font-family:{ff(sb)};font-weight:{sb.get('weight', 400)};font-size:var(--sub,{px(sb.get('size_px', 40))});line-height:{sb.get('line_height', 1.25):g};margin-top:{px(sb.get('margin_top', 32))}}}
.data{{font-family:{ff(dt)};font-weight:{dt.get('weight', 700)};font-size:var(--data,{px(dt.get('size_px', 120))});line-height:{dt.get('line_height', 1):g};margin-top:{px(dt.get('margin_top', 40))}}}
.col .data:first-child{{margin-top:0}}
{legal_css}{extra_css}
ul{{list-style:none;margin-top:{px(bl.get('margin_top', 48))}}}
li{{font-size:var(--li,{px(bl.get('size_px', 34))});line-height:{bl.get('line_height', 1.35):g};border-left:{px(bl.get('marker_width', 5))} solid {c(theme.get('bullet_marker', theme['text']))};padding-left:{px(bl.get('indent', 24))};margin-bottom:{px(bl.get('gap', 28))}}}
li:last-child{{margin-bottom:0}}
li b{{font-weight:700}} li i{{font-style:italic}}
.chip{{position:absolute;background:{c(theme.get('chip_background', theme['text']))};color:{c(theme.get('chip_text', theme['background']))};font-weight:{ch.get('weight', 700)};font-size:var(--chip,{px(ch.get('size_px', 28))});padding:{' '.join(px(v) for v in ch.get('padding', [16, 22]))};white-space:nowrap{';border-radius:' + px(st['chip']['radius']) if st.get('chip', {}).get('radius') else ''}}}
'''

def fonts_css(bp):
    kit = kit_dir(bp['client']); s = ''
    for f in bp['fonts']:
        s += (f"@font-face{{font-family:'{f['family']}';font-weight:{f['weight']};font-style:{f.get('style', 'normal')};"
              f"src:url({b64(os.path.join(kit, font_ttf(f)), 'font/ttf')}) format('truetype')}}\n")
    return s

def price_html(p):
    if isinstance(p, str):
        return f'<div class="price"><span class="val">{p}</span></div>'
    return ('<div class="price">' + (f'<span class="pre">{p["prefix"]}</span>' if p.get('prefix') else '') +
            f'<span class="val">{p["value"]}</span>' + (f'<span class="unit">{p["unit"]}</span>' if p.get('unit') else '') + '</div>')

def body(d, size, order=None):
    """Cuerpo de la columna. Sin order: el orden de siempre (titular, sub, dato, bullets), que no cambia ninguna pieza antigua."""
    if order is None:
        s = f'<h1 style="font-size:{size}px">{d["h"]}</h1>'
        if 'sub' in d: s += f'<div class="sub">{d["sub"]}</div>'
        if 'data' in d: s += f'<div class="data">{d["data"]}</div>'
        if 'bullets' in d: s += '<ul>' + ''.join(f'<li>{b}</li>' for b in d['bullets']) + '</ul>'
        return s
    s = ''
    for k in order:
        if not d.get(k): continue
        if k == 'h': s += f'<h1 style="font-size:{size}px">{d["h"]}</h1>'
        elif k == 'sub': s += f'<div class="sub">{d["sub"]}</div>'
        elif k == 'data': s += f'<div class="data">{d["data"]}</div>'
        elif k == 'price': s += price_html(d['price'])
        elif k == 'bullets': s += '<ul>' + ''.join(f'<li>{b}</li>' for b in d['bullets']) + '</ul>'
        elif k == 'quote': s += f'<div class="quote">{d["quote"]}</div>'
        elif k == 'author': s += f'<div class="author">{d["author"]}</div>'
    return s

def compose(layout, variant, d, chip, photo, logo, legal=None, extra=None):
    """HTML de una pieza. extra (solo patrones del core): bg, photo2, cutout, logo2, index, ai_badge."""
    W, H = layout['canvas']
    v, x = variant, extra or {}
    h = f'<div class="pz{" center" if v.get("align") == "center" else ""}" style="width:{W}px;height:{H}px">'
    if photo and 'photo' in v:
        rnd = ';border-radius:50%' if v['photo'].get('round') else ''
        box = {k: val for k, val in v['photo'].items() if k != 'round'}
        h += f'<div class="ph" id="photo" style="{css_box(box)}{rnd};background-image:url({photo})"></div>'
    if x.get('photo2') and 'photo2' in v:
        h += f'<div class="ph" id="photo2" style="{css_box(v["photo2"])};background-image:url({x["photo2"]})"></div>'
    if x.get('cutout') and 'cutout' in v:
        h += f'<img class="cut" id="cutout" src="{x["cutout"]}" style="{css_box(v["cutout"])}">'
    if 'overlay' in v and x.get('bg'):
        o = v['overlay']; box = {k: val for k, val in o.items() if k not in ('solid_pct', 'veil')}
        style = (f'background:{x["bg"]};opacity:{o["veil"]}' if 'veil' in o else
                 f'background:linear-gradient(to top,{x["bg"]} 0%,{x["bg"]} {o["solid_pct"]}%,transparent 100%)')
        h += f'<div class="ov" style="{css_box(box)};{style}"></div>'
    if logo and 'logo' in v:  # QUADIS: sin logo de marca si el tema no lo trae
        h += f'<img class="logo" id="logo" src="{logo}" style="{css_box(v["logo"])}">'
    if x.get('logo2') and 'logo2' in v:
        h += f'<img class="logo" id="logo2" src="{x["logo2"]}" style="{css_box(v["logo2"])}">'
    vars_ = ''.join(f';--{k}:{px(v[n])}' for k, n in (('sub', 'sub_px'), ('li', 'bullet_px'), ('data', 'data_px'), ('price', 'price_px'),
                                                      ('quote', 'quote_px'), ('legal', 'legal_px'), ('chip', 'chip_px')) if n in v)
    h += f'<div class="col" id="col" style="{css_box(v["column"])}{vars_}">{body(d, v["headline_px"], v.get("order"))}</div>'
    if chip and 'chip' in v:
        h += f'<div class="chip" id="chip" style="{css_box(v["chip"])}{vars_}">{chip}</div>'
    if legal and 'legal' in v:
        h += f'<div class="legal" id="legal" style="{css_box(v["legal"])}{vars_}">{legal}</div>'
    if x.get('index') and 'index' in v:
        h += f'<div class="idx" id="index" style="{css_box(v["index"])}{vars_}">{x["index"]}</div>'
    if x.get('ai_badge') and 'ai_badge' in v:
        h += f'<div class="aib" id="ai_badge" style="{css_box(v["ai_badge"])};--aib:{px(round(20 * W / 1080))}">{x["ai_badge"]}</div>'
    return W, H, h + '</div>'

QA_JS = '''(sz) => {
  const r = id => { const e = document.getElementById(id); return e ? e.getBoundingClientRect() : null; };
  const col = document.getElementById('col'), c = r('col'), ch = r('chip'), lg = r('logo'), lgl = r('legal');
  const lg2 = r('logo2'), cut = r('cutout'), idx = r('index'), aib = r('ai_badge');
  // Líneas del titular: agrupa los rectángulos de texto que se solapan en vertical
  let lines = 0, bottom = -1e9;
  if (col.querySelector('h1')) {
    const rg = document.createRange(); rg.selectNodeContents(col.querySelector('h1'));
    const rects = [...rg.getClientRects()].filter(x => x.width > 0).sort((a, b) => a.top - b.top);
    for (const x of rects) { if (x.top >= bottom - 1) { lines++; bottom = x.bottom; } else bottom = Math.max(bottom, x.bottom); }
  }
  const out = [];
  const z = sz || {};
  for (const [n, b] of [['logo', lg], ['texto', c], ['chip', ch], ['legal', lgl], ['logo2', lg2], ['recorte', cut], ['indice', idx], ['insignia', aib]]) {
    if (!b) continue;
    if ((z.top && b.top < z.top) || (z.bottom && b.bottom > innerHeight - z.bottom) ||
        (z.left && b.left < z.left) || (z.right && b.right > innerWidth - z.right) ||
        b.right > innerWidth || b.bottom > innerHeight) out.push(n);
  }
  return { overflowX: col.scrollWidth > col.clientWidth + 1,
           overlap: (ch ? (c.bottom > ch.top - 24 && c.top < ch.bottom) : false) ||
                    (lgl ? (c.bottom > lgl.top - 16 && c.top < lgl.bottom) || (ch && ch.bottom > lgl.top - 8 && ch.top < lgl.bottom) : false) ||
                    (cut ? (c.top < cut.bottom - 2 && c.bottom > cut.top && c.left < cut.right && c.right > cut.left) : false) ||
                    (lg2 ? (c.top < lg2.bottom && c.bottom > lg2.top && c.right > lg2.left) : false),
           headlineOverflow: (() => { const h = col.querySelector('h1'); return h ? h.scrollWidth > col.clientWidth + 1 : false; })(),
           legalOverflow: lgl ? document.getElementById('legal').scrollHeight > document.getElementById('legal').clientHeight + 1 && document.getElementById('legal').clientHeight > 0 : false,
           lines, unsafe: out };
}'''

STACK_JS = '''(s) => {
  // Pila inferior de los patrones del core: coloca legal, chip y columna anclada abajo con sus alturas reales
  const g = id => document.getElementById(id);
  let y = s.bottom;
  const legal = g('legal'); if (legal) { legal.style.bottom = y + 'px'; y += legal.offsetHeight + s.gap; }
  const chip = g('chip'); if (chip) { chip.style.bottom = y + 'px'; y += chip.offsetHeight + s.gap; }
  const col = g('col'); if (col && col.style.bottom) col.style.bottom = (y + s.gap * .5) + 'px';
  // Columna anclada arriba sin foto: centrada entre el logo y la pila inferior
  if (col && !col.style.bottom && s.v_center) {
    const lg = g('logo'), lb = lg ? lg.getBoundingClientRect().bottom : 0, top0 = parseFloat(col.style.top);
    const room = (innerHeight - y) - top0, h = col.getBoundingClientRect().height;
    if (room > h) col.style.top = (top0 + (room - h) * .42) + 'px';
  }
  // Columna anclada arriba: si no cabe sobre la pila, la foto o el recorte ceden altura hasta su mínimo
  if (col && !col.style.bottom && s.flex) {
    const top = innerHeight - y, over = col.getBoundingClientRect().bottom + s.gap - top;
    const ph = g(s.flex.id);
    if (over > 0 && ph) {
      const h = ph.getBoundingClientRect().height, d = Math.min(over, h - s.flex.min_height);
      if (d > 0) {
        ph.style.height = (h - d) + 'px'; const p2 = s.flex.also && g(s.flex.also); if (p2) p2.style.height = (h - d) + 'px';
        for (const id of ['logo', 'logo2', 'col']) { const e = g(id); if (e && !(s.flex.keep_top && id !== 'col')) e.style.top = (parseFloat(e.style.top) - d) + 'px'; }
      }
    }
  }
  const aib = g('ai_badge'); if (aib && legal && aib.style.bottom) aib.style.bottom = (s.bottom + Math.max(0, (legal.offsetHeight - aib.offsetHeight) / 2)) + 'px';
}'''

TEXT_JS = '''() => {
  // Rectángulos y color de los textos cuyo contraste se mide sobre el fondo real
  const out = [];
  const add = (name, el) => { if (!el) return; const r = el.getBoundingClientRect(); if (r.width < 2 || r.height < 2) return;
    out.push({name, x: r.left, y: r.top, w: r.width, h: r.height, color: getComputedStyle(el).color}); };
  const col = document.getElementById('col');
  if (col) { add('titular', col.querySelector('h1')); add('sub', col.querySelector('.sub')); add('dato', col.querySelector('.data'));
             add('cita', col.querySelector('.quote')); for (const li of col.querySelectorAll('li')) add('bullet', li); }
  add('legal', document.getElementById('legal'));
  return out;
}'''

# QUADIS: logo de concesión (logo2) a la derecha del logo de marca, en la misma línea y centrado en vertical, con el alto
# visible = ratio × el alto visible del logo de marca (Enric, 3-12: marca 45 px, concesión unos 30 px → 0,67) y separación
# 0,35 × el alto del logo de marca. Mide lo que se ve de cada logo (sin el aire de su SVG) pintándolo en un canvas.
# Sin logo de marca, la concesión ocupa su sitio. Si no cabe hasta el margen derecho, se reduce.
LOGO2_JS = """async (o) => {
  const g = id => document.getElementById(id), l1 = g('logo'), l2 = g('logo2');
  if (!l2) return null;
  const visible = async img => {
    try { await img.decode(); } catch (e) {}
    const w = img.clientWidth, h = img.clientHeight, c = document.createElement('canvas');
    c.width = Math.max(1, Math.round(w)); c.height = Math.max(1, Math.round(h));
    const x = c.getContext('2d'); x.drawImage(img, 0, 0, c.width, c.height);
    const d = x.getImageData(0, 0, c.width, c.height).data; let x0 = c.width, y0 = c.height, x1 = -1, y1 = -1;
    for (let y = 0; y < c.height; y++) for (let i = 0; i < c.width; i++) if (d[(y * c.width + i) * 4 + 3] > 20) {
      if (i < x0) x0 = i; if (i > x1) x1 = i; if (y < y0) y0 = y; if (y > y1) y1 = y; }
    return x1 < 0 ? null : { x0, y0, x1: x1 + 1, y1: y1 + 1, w, h };
  };
  l2.style.right = 'auto';
  const b2 = await visible(l2); if (!b2) return null;
  let alto, izq, centro;
  let b1 = l1 ? await visible(l1) : null;
  if (b1 && o.alto_marca && (b1.y1 - b1.y0) > o.alto_marca) {
    // Con concesión, el logo de marca baja a su alto de WOW Days (captura de Enric); su esquina visible no se mueve
    const k = o.alto_marca / (b1.y1 - b1.y0), x0 = l1.offsetLeft + b1.x0, y0 = l1.offsetTop + b1.y0;
    l1.style.right = 'auto'; l1.style.width = (b1.w * k) + 'px'; l1.style.height = 'auto';
    l1.style.left = (x0 - b1.x0 * k) + 'px'; l1.style.top = (y0 - b1.y0 * k) + 'px';
    b1 = await visible(l1);
  }
  if (b1) {
    const h1 = b1.y1 - b1.y0; alto = h1 * o.ratio;
    izq = l1.offsetLeft + b1.x1 + h1 * o.gap; centro = l1.offsetTop + (b1.y0 + b1.y1) / 2;
  } else {
    alto = o.alto_sin_marca; izq = o.left; centro = o.top + alto / 2;
  }
  let esc = alto / (b2.y1 - b2.y0);
  const maxAncho = o.W - o.R - izq;
  if ((b2.x1 - b2.x0) * esc > maxAncho) esc = maxAncho / (b2.x1 - b2.x0);
  l2.style.width = (b2.w * esc) + 'px'; l2.style.height = 'auto';
  l2.style.left = (izq - b2.x0 * esc) + 'px';
  l2.style.top = (centro - (b2.y0 + b2.y1) / 2 * esc) + 'px';
  return { alto: (b2.y1 - b2.y0) * esc, reducido: esc < alto / (b2.y1 - b2.y0) };
}"""

HIDE_JS = '''(on) => { for (const id of ['col', 'legal', 'chip', 'index', 'ai_badge', 'logo', 'logo2'])
  { const e = document.getElementById(id); if (e) e.style.visibility = on ? 'hidden' : ''; } }'''

HOLE_JS = '''([W, H]) => {
  // Quita la foto y deja su hueco transparente: el fondo del tema cubre todo menos el marco de foto
  const ph = document.querySelector('.ph'), r = ph.getBoundingClientRect(); ph.remove();
  const pz = document.querySelector('.pz'), bg = getComputedStyle(pz).backgroundColor;
  for (const e of [document.documentElement, document.body, pz]) e.style.background = 'transparent';
  const d = document.createElement('div');
  d.style.cssText = `position:absolute;left:0;top:0;width:${W}px;height:${H}px;background:${bg};` +
    `clip-path:path(evenodd,'M0 0 H${W} V${H} H0 Z M${r.left} ${r.top} H${r.right} V${r.bottom} H${r.left} Z')`;
  pz.prepend(d);
  return {x: Math.round(r.left), y: Math.round(r.top), w: Math.round(r.width), h: Math.round(r.height)};
}'''

def compose_video(cfg, piece, work, layer, hole, W, H, dst):
    """Recorta la escena animada al marco de foto (misma caja que la imagen), la coloca y pone encima la capa estática."""
    from PIL import Image
    c = cfg['photos'][piece['photo']]
    src_img = os.path.join(work, 'sources', c['source'] + '.png')
    vid = os.path.join(work, 'sources', piece['video'] + '.mp4')
    Wi, Hi = Image.open(src_img).size
    probe = subprocess.run(['ffprobe', '-v', 'error', '-select_streams', 'v:0', '-show_entries', 'stream=width,height',
                            '-of', 'csv=p=0', vid], capture_output=True, text=True, check=True).stdout.strip().split(',')
    Wv, Hv = int(probe[0]), int(probe[1])
    x0, y0, x1, y1 = crop_box(c, Wi, Hi)
    sx, sy = Wv / Wi, Hv / Hi
    cx, cy = round(x0 * sx), round(y0 * sy)
    cw, ch = min(round((x1 - x0) * sx), Wv - cx), min(round((y1 - y0) * sy), Hv - cy)
    dur = piece.get('duration', 5)
    vf = (f"[0:v]crop={cw}:{ch}:{cx}:{cy},scale={hole['w']}:{hole['h']}:flags=lanczos,setsar=1,"
          f"pad={W}:{H}:{hole['x']}:{hole['y']}:black[b];[b][1:v]overlay=0:0,format=yuv420p")
    subprocess.run(['ffmpeg', '-y', '-loglevel', 'error', '-stream_loop', '-1', '-i', vid, '-loop', '1', '-i', layer,
                    '-filter_complex', vf, '-t', str(dur), '-r', '30', '-c:v', 'libx264', '-crf', '18', '-preset', 'medium',
                    '-an', '-movflags', '+faststart', dst], check=True)

def _lum(rgb):
    def ch(c):
        c = c / 255
        return c / 12.92 if c <= .03928 else ((c + .055) / 1.055) ** 2.4
    r, g, b = rgb
    return .2126 * ch(r) + .7152 * ch(g) + .0722 * ch(b)

def contrast_report(png_bytes, texts):
    """Contraste WCAG mínimo de cada texto sobre el fondo real (captura sin textos), por celdas de la caja.
    Devuelve [(nombre, contraste mínimo)] para los que no llegan: titular/dato/cita ≥ 3.0, el resto ≥ 4.5."""
    import io
    from PIL import Image
    im = Image.open(io.BytesIO(png_bytes)).convert('RGB')
    bad = []
    for t in texts:
        mm = re.findall(r'[\d.]+', t['color'])
        if len(mm) < 3: continue
        lt = _lum(tuple(float(v) for v in mm[:3]))
        x0, y0 = max(0, int(t['x'])), max(0, int(t['y'])); x1, y1 = min(im.width, int(t['x'] + t['w'])), min(im.height, int(t['y'] + t['h']))
        if x1 - x0 < 4 or y1 - y0 < 4: continue
        nx, ny = max(1, min(6, (x1 - x0) // 120)), max(1, min(4, (y1 - y0) // 60))
        worst = 99
        for i in range(nx):
            for j in range(ny):
                cx0, cx1 = x0 + (x1 - x0) * i // nx, x0 + (x1 - x0) * (i + 1) // nx
                cy0, cy1 = y0 + (y1 - y0) * j // ny, y0 + (y1 - y0) * (j + 1) // ny
                cell = im.crop((cx0, cy0, cx1, cy1)).resize((8, 8))
                px_ = list(cell.getdata())
                lb = _lum(tuple(sum(c[k] for c in px_) / len(px_) for k in range(3)))
                hi, lo = max(lt, lb), min(lt, lb)
                worst = min(worst, (hi + .05) / (lo + .05))
        need = 3.0 if t['name'] in ('titular', 'dato', 'cita') else 4.5
        if worst < need:
            bad.append((t['name'], round(worst, 1)))
    return bad

async def render(cfg, bp, photos, work):
    from playwright.async_api import async_playwright
    out = os.path.join(work, 'out', cfg['version'])
    os.makedirs(out + '/png', exist_ok=True); os.makedirs(out + '/pdf', exist_ok=True)
    kit = kit_dir(bp['client'])
    logos = {k: b64(os.path.join(kit, f'logo_{k}.svg'), 'image/svg+xml') for k in bp['logos']}
    imgs = {k: b64(v, 'image/jpeg') for k, v in photos.items()}
    fcss = fonts_css(bp)
    max_lines = bp['rules'].get('headline', {}).get('max_lines')
    report = []
    # Imágenes limpias (PMax): recorte a tamaño final, sin texto ni logo, una sola vez para todos los idiomas
    from PIL import Image
    for piece in [x for x in cfg['pieces'] if x.get('clean')]:
        c = cfg['photos'][piece['photo']]
        name = piece['name'].format(campaign=cfg['campaign'], version=cfg['version'], w=c['w'], h=c['h'],
                                    format=piece.get('format', ''), pattern=piece.get('pattern', ''))
        Image.open(photos[piece['photo']]).resize((c['w'], c['h']), Image.LANCZOS).save(f'{out}/png/{name}.png')
        report.append((name, {'overflowX': False, 'overlap': False, 'unsafe': [], 'lines': 0}))
    # Textos de PMax: un CSV por idioma, listo para subir
    import csv
    for lang, ta in cfg.get('text_assets', {}).items():
        with open(f'{out}/pmax_textos_{cfg["campaign"]}-{lang}_{cfg["version"]}.csv', 'w', newline='', encoding='utf-8') as f:
            wr = csv.writer(f); wr.writerow(['tipo', 'texto', 'caracteres'])
            for key in ('headlines', 'long_headlines', 'descriptions'):
                for t in ta.get(key, []): wr.writerow([key, t, len(t)])
            if ta.get('business_name'): wr.writerow(['business_name', ta['business_name'], len(ta['business_name'])])
    cuts = {k: b64(os.path.join(work, 'sources', v if v.endswith('.png') else v + '.png'), 'image/png')
            for k, v in cfg.get('cutouts', {}).items()}
    hexc = lambda key: bp['palette'][key]['hex']
    async with async_playwright() as p:
        b = await p.chromium.launch()
        for lang, copy in cfg['copy'].items():
            for piece in [x for x in cfg['pieces'] if not x.get('clean')]:
                theme = bp['themes'][piece.get('theme') or cfg['theme']]
                d = copy[piece['copy']]
                if piece.get('pattern'):
                    # Patrón del core: la retícula sale del catálogo según los slots que trae la pieza
                    fmt = piece['format']
                    google = piece.get('platform') == 'google' or FORMATS[fmt]['platform'] == 'google'
                    chip = None if google or piece.get('chip') is False or not FORMATS[fmt].get('chip', True) else copy.get('chip')
                    has = {k for k in SLOT_KEYS_COPY if d.get(k)} | ({'logo'} if theme.get('logo') else set())
                    has |= {k for k, cond in (('photo', piece.get('photo')), ('photo2', piece.get('photo2')), ('cutout', piece.get('cutout')),
                                              ('chip', chip), ('logo2', theme.get('logo2')), ('ai_badge', piece.get('ai')),
                                              ('index', piece.get('index'))) if cond}
                    variant = geometry(piece['pattern'], fmt, has,
                                       bottom_safe=META_DISCLAIMER_BOTTOM if piece.get('meta_disclaimer') and fmt == 'vertical_916' else None)
                    layout = {'canvas': variant['canvas'], 'safe_zones': variant['safe_zones']}
                    extra = dict(bg=hexc(theme['background']), photo2=imgs.get(piece.get('photo2')), cutout=cuts.get(piece.get('cutout')),
                                 logo2=logos.get(theme.get('logo2')) if theme.get('logo2') else None, index=piece.get('index'),
                                 ai_badge=AI_BADGE.get(piece.get('ai')))
                else:
                    layout = bp['layouts'][piece['layout']]
                    variant = layout['variants']['with_photo' if piece.get('photo') else 'no_photo']
                    chip, extra = copy.get('chip'), None
                W, H, html = compose(layout, variant, d, chip, imgs.get(piece.get('photo')), logos.get(theme.get('logo')), d.get('legal'), extra)
                name = piece['name'].format(campaign=cfg['campaign'], lang=lang, version=cfg['version'], w=W, h=H,
                                            format=piece.get('format', ''), pattern=piece.get('pattern', ''))
                pg = await b.new_page(viewport={'width': W, 'height': H})
                css = build_css(bp, theme, fcss)
                await pg.set_content(f'<html><head><style>{css}@page{{size:{W}px {H}px;margin:0}}</style></head><body>{html}</body></html>')
                await pg.evaluate('document.fonts.ready')
                if extra and extra.get('logo2') and variant.get('logo2'):  # QUADIS: concesión junto al logo de marca
                    cb = (bp.get('co_branding') or [{}])[0]
                    lb = variant.get('logo', {})
                    await pg.evaluate(LOGO2_JS, {'ratio': cb.get('height_ratio', 0.63), 'gap': cb.get('gap_ratio', 0.47), 'W': W,
                                                 'alto_marca': round(W * cb.get('brand_height_w', 0.074)),
                                                 'R': lb.get('left', 0),  # margen derecho = el izquierdo del logo
                                                 'left': lb.get('left', 0), 'top': lb.get('top', 0),
                                                 'alto_sin_marca': round(W * cb.get('brand_height_w', 0.074) * cb.get('height_ratio', 0.63))})
                if variant.get('stack'):
                    await pg.evaluate(STACK_JS, dict(variant['stack'], flex=variant.get('flex'), v_center=variant.get('v_center', False)))
                m = await pg.evaluate(QA_JS, layout.get('safe_zones'))
                # Contraste real: captura sin textos ni logos y medición por celdas bajo cada texto
                texts = await pg.evaluate(TEXT_JS)
                await pg.evaluate(HIDE_JS, True)
                bg_png = await pg.screenshot(clip={'x': 0, 'y': 0, 'width': W, 'height': H})
                await pg.evaluate(HIDE_JS, False)
                m['lowContrast'] = contrast_report(bg_png, texts)
                if piece.get('video'):
                    # Animación: la escena animada va debajo; texto, logo y chip son la misma capa estática de la pieza
                    hole = await pg.evaluate(HOLE_JS, [W, H])
                    os.makedirs(f'{work}/video_tmp', exist_ok=True)
                    layer = f'{work}/video_tmp/{name}_capa.png'
                    await pg.screenshot(path=layer, clip={'x': 0, 'y': 0, 'width': W, 'height': H}, omit_background=True)
                    os.makedirs(f'{out}/mp4', exist_ok=True)
                    compose_video(cfg, piece, work, layer, hole, W, H, f'{out}/mp4/{name}.mp4')
                    await pg.close()
                    report.append((name + '.mp4', m)); continue
                await pg.screenshot(path=f'{out}/png/{name}.png', clip={'x': 0, 'y': 0, 'width': W, 'height': H})
                await pg.pdf(path=f'{out}/pdf/{name}.pdf', width=f'{W}px', height=f'{H}px', print_background=True)
                await pg.close()
                m['too_many_lines'] = bool(max_lines and m['lines'] > max_lines)
                report.append((name, m))
        await b.close()
    bad = [(n, {k: v for k, v in m.items() if v and k != 'lines'}) for n, m in report
           if m['overflowX'] or m['overlap'] or m['unsafe'] or m.get('too_many_lines') or m.get('legalOverflow') or m.get('headlineOverflow') or m.get('lowContrast')]
    print(f'{len(report)} piezas en {out}')
    print('QA maqueta: OK' if not bad else 'QA maqueta: FALLAN\n  ' + '\n  '.join(f'{n}: {m}' for n, m in bad))
    sample = os.path.join(out, 'pdf', sorted(os.listdir(out + '/pdf'))[0]) if os.listdir(out + '/pdf') else None
    if not sample: return not bad
    print(subprocess.run(['pdffonts', sample], capture_output=True, text=True).stdout)
    return not bad

def subst(obj, key, vals):
    """Sustituye {p} y {p.campo} en todos los textos de obj."""
    if isinstance(obj, str):
        obj = obj.replace('{p}', key)
        for k, v in vals.items():
            obj = obj.replace('{p.%s}' % k, str(v))
        return obj
    if isinstance(obj, list):
        return [subst(x, key, vals) for x in obj]
    if isinstance(obj, dict):
        return {subst(k, key, vals): subst(v, key, vals) for k, v in obj.items()}
    return obj

def expand(cfg):
    """Lote por producto: replica piezas con for_each y claves con {p} de photos, sources y copy.
    Nunca toca lo que no lleve {p}; una campaña sin products se queda igual."""
    prods = cfg.get('products') or {}
    def tpl(d):
        out = {k: v for k, v in d.items() if '{p' not in k}
        for pk, pv in prods.items():
            for k, v in d.items():
                if '{p' in k:
                    out[subst(k, pk, pv)] = subst(v, pk, pv)
        return out
    if prods:
        cfg['photos'] = tpl(cfg.get('photos', {}))
        if cfg.get('sources'):
            cfg['sources'] = tpl(cfg['sources'])
        cfg['copy'] = {lang: tpl(c) for lang, c in cfg['copy'].items()}
    pieces = []
    for p in cfg['pieces']:
        if p.get('for_each') == 'products':
            for pk, pv in prods.items():
                q = subst({k: v for k, v in p.items() if k != 'for_each'}, pk, pv)
                pieces.append(q)
        else:
            pieces.append(p)
    cfg['pieces'] = pieces
    # Carrusel panorámico: una escena N:1 partida en N tarjetas (for_each: "cards" + panorama: N)
    pieces = []
    for p in cfg['pieces']:
        if p.get('for_each') == 'cards' and p.get('panorama'):
            n = int(p['panorama'])
            for i in range(1, n + 1):
                q = {k: v for k, v in p.items() if k != 'for_each'}
                q = json.loads(json.dumps(q).replace('{card}', str(i)).replace('{cards}', str(n)))
                q.setdefault('index', f'{i}/{n}')
                q['center'] = [(i - .5) / n, .5]; q['_strip'] = True; q['_tile'] = (i, n)
                pieces.append(q)
        else:
            pieces.append(p)
    cfg['pieces'] = pieces
    # Texto legal por defecto de la campaña: bloques sin legal propio
    for lang, txt in cfg.get('legal_default', {}).items():
        for k, d in cfg['copy'].get(lang, {}).items():
            if isinstance(d, dict) and 'h' in d and not d.get('legal'):
                d['legal'] = txt
    return cfg

def materialize(cfg):
    """Piezas con patrón del core: deriva los recortes de foto de la geometría del patrón, para no describirlos a mano.
    scene / scene2 (claves de sources) + center opcional [x, y] → entradas en photos. `clean` pasa al recorte directo."""
    cfg.setdefault('photos', {})
    for p in cfg['pieces']:
        pid = p.get('pattern')
        if not pid or pid not in PATTERNS or p.get('format') not in FORMATS or p['format'] not in PATTERNS[pid]['formats']:
            continue
        boxes = photo_boxes(pid, p['format'])
        for slot, scene_key, center_key in (('photo', 'scene', 'center'), ('photo2', 'scene2', 'center2')):
            if slot in boxes and p.get(scene_key) and not p.get(slot):
                cx, cy = p.get(center_key, [.5, .5])
                kind = 'strip' if p.get('_strip') and slot == 'photo' else 'frame'
                key = f"_{p[scene_key]}_{boxes[slot]['width']}x{boxes[slot]['height']}_{cx:g}_{cy:g}_{kind}"
                spec = {'source': p[scene_key], 'kind': kind, 'w': boxes[slot]['width'], 'h': boxes[slot]['height'], 'center_x': cx, 'center_y': cy}
                if p.get('_tile'): spec['tile'] = p['_tile']
                cfg['photos'].setdefault(key, spec)
                p[slot] = key
        if pid == 'clean':
            p['clean'] = True
    return cfg

def campaign_context(cfg_path):
    cfg = materialize(expand(load(cfg_path)))
    bp = load(os.path.join(client_dir(cfg['client']), 'brand_pack.json'))
    work = os.path.join(os.path.dirname(os.path.abspath(cfg_path)), cfg['campaign'])
    return cfg, bp, work

def run_check(cfg, bp):
    errors, warnings = check(cfg, bp)
    for w in warnings: print('AVISO ' + w)
    for e in errors: print('ERROR ' + e)
    print(f'check: {len(errors)} errores, {len(warnings)} avisos')
    return not errors

if __name__ == '__main__':
    cmd = sys.argv[1] if len(sys.argv) > 1 else ''
    if cmd == 'setup' and len(sys.argv) > 2:
        setup(sys.argv[2])
    elif cmd in ('check', 'build') and len(sys.argv) > 2:
        cfg, bp, work = campaign_context(sys.argv[2])
        ok = run_check(cfg, bp)
        if cmd == 'build':
            if not ok:
                sys.exit('No se compone: corrige los errores de check.')
            ok = asyncio.run(render(cfg, bp, crops(cfg, work), work))
        sys.exit(0 if ok else 1)
    else:
        print(__doc__)
