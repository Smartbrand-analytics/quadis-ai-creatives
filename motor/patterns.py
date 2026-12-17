"""
AI Creatives · catálogo de patrones (capa de plataforma, fija de sb)

Un patrón es una retícula con nombre definida para los lienzos de referencia (ver references/plataformas.md
y references/patrones.md). No sabe nada del cliente: el brand pack solo aporta colores, fuentes, logos y estilo.

geometry(pattern, format, has) devuelve la «variante» que entiende el motor: cajas en px de cada slot presente,
tamaños tipográficos y orden del cuerpo. `has` es el conjunto de slots que la pieza trae de verdad
(chip, legal, logo2, ai_badge…), porque la pila inferior cambia según lo que haya que colocar.
"""

# ───────────────────────── lienzos y zonas seguras ─────────────────────────
# safe: lo que la interfaz de la plataforma puede tapar o recortar. m: margen de composición de sb.
FORMATS = {
    'feed_45':       dict(w=1080, h=1350, safe=dict(top=54, bottom=54, left=54, right=54),     m=70, platform='meta'),
    'square':        dict(w=1080, h=1080, safe=dict(top=54, bottom=54, left=54, right=54),     m=70, platform='any'),
    'vertical_916':  dict(w=1080, h=1920, safe=dict(top=270, bottom=390, left=65, right=65),   m=70, platform='meta'),
    'landscape_191': dict(w=1200, h=628,  safe=dict(top=63, bottom=63, left=120, right=120),   m=48, platform='any', chip=False),  # 628 px de alto: sin chip
    'google_45':     dict(w=960,  h=1200, safe=dict(top=120, bottom=120, left=96, right=96),   m=64, platform='google'),
}
ALL = list(FORMATS)
NO_916 = [f for f in ALL if f != 'vertical_916']

# ───────────────────────── catálogo ─────────────────────────
# required/optional: slots. google: si el patrón sirve para Google (sin chip, sin nada que parezca botón).
PATTERNS = {
    'clean':         dict(formats=ALL,    required=['photo'],                 optional=['ai_badge'],                                              google=True),
    'hero_overlay':  dict(formats=ALL,    required=['photo', 'h', 'logo'],    optional=['sub', 'price', 'chip', 'legal', 'logo2', 'ai_badge'],   google='extra'),
    'photo_band':    dict(formats=ALL,    required=['photo', 'h', 'logo'],    optional=['sub', 'data', 'bullets', 'price', 'chip', 'legal', 'logo2', 'ai_badge'], google='extra'),
    'split':         dict(formats=NO_916, required=['photo', 'h', 'logo'],    optional=['sub', 'price', 'chip', 'legal', 'logo2', 'ai_badge'],   google='extra'),
    'product_card':  dict(formats=ALL,    required=['cutout', 'h', 'logo'],   optional=['price', 'sub', 'legal', 'chip', 'logo2', 'ai_badge'],   google='extra'),
    'text_only':     dict(formats=ALL,    required=['h', 'logo'],             optional=['sub', 'data', 'bullets', 'price', 'chip', 'legal', 'logo2'], google=False),
    'data_point':    dict(formats=ALL,    required=['data', 'h', 'logo'],     optional=['sub', 'photo', 'chip', 'legal', 'logo2', 'ai_badge'],   google=False),
    'quote':         dict(formats=ALL,    required=['quote', 'author', 'logo'], optional=['photo', 'chip', 'logo2', 'ai_badge'],                google=False),
    'duo':           dict(formats=['feed_45', 'square', 'vertical_916'], required=['photo', 'photo2', 'logo'], optional=['h', 'sub', 'chip', 'legal', 'logo2', 'ai_badge'], google=False),
    'carousel_card': dict(formats=['square'], required=['photo', 'index', 'logo'], optional=['h', 'sub', 'price', 'legal', 'ai_badge'],         google=False),
}

# Tamaño del titular con foto / sin foto por lienzo (px sobre el lienzo real)
HEADLINE = {'feed_45': (72, 96), 'square': (64, 84), 'vertical_916': (76, 100), 'landscape_191': (44, 56), 'google_45': (58, 74)}
LOGO_W = {'feed_45': 200, 'square': 190, 'vertical_916': 200, 'landscape_191': 150, 'google_45': 170}


def frame(f):
    """Márgenes de composición: nunca por debajo de la zona segura."""
    s = f['safe']; m = f['m']
    return max(s['left'], m), max(s['top'], m), max(s['right'], m), max(s['bottom'], m)


def geometry(pid, fid, has, photo_only=False, bottom_safe=None):
    """Variante de un patrón para un lienzo. has: slots presentes (set). photo_only: solo las cajas de foto/recorte,
    para recortar escenas antes de saber el copy."""
    P, f = PATTERNS[pid], FORMATS[fid]
    if bottom_safe:
        f = dict(f, safe=dict(f['safe'], bottom=max(f['safe']['bottom'], bottom_safe)))
    W, H = f['w'], f['h']; s = W / 1080
    L, T, R, B = frame(f)
    has = {x for x in has if x in P['required'] + P['optional']}
    hp = HEADLINE[fid][0 if 'photo' in P['required'] or 'cutout' in P['required'] else 1]
    gap = round(24 * s)
    v = {'canvas': [W, H], 'safe_zones': dict(f['safe']), 'format': fid, 'pattern': pid,
         'headline_px': hp, 'sub_px': round(hp * .5), 'bullet_px': round(hp * .45), 'data_px': round(hp * 1.9),
         'price_px': round(hp * 1.15), 'legal_px': max(24, round(24 * s)), 'chip_px': round(28 * s), 'quote_px': round(hp * .85),
         'order': ['h', 'sub', 'price', 'data', 'bullets'], 'align': 'left'}
    logo_w = LOGO_W[fid]; logo_h = round(logo_w * .35)       # alto estimado para apilar; el QA mide el real
    badge_w = round(190 * s)
    inner = W - L - R
    land = fid == 'landscape_191'

    # Pila inferior (legal → chip → columna si va anclada abajo). Las alturas reales las mide el motor en el
    # navegador (STACK_JS) y recoloca; aquí solo se fijan el margen inferior, el hueco y el ancho.
    v['stack'] = {'bottom': B, 'gap': gap}
    def bottom_stack(left, width, bottom):
        if 'legal' in has:
            b = v.get('ai_badge', {})
            clash = b.get('right') is not None and b.get('bottom') is not None and (W - b['right'] - badge_w) < left + width
            v['legal'] = {'left': left, 'width': width - (badge_w + gap if clash else 0), 'bottom': bottom}
        if 'chip' in has:
            v['chip'] = {'left': left, 'bottom': bottom}
        return bottom

    def badge(right, bottom, over_photo=False):
        if 'ai_badge' in has:
            v['ai_badge'] = {'left': L, 'bottom': bottom} if over_photo else {'right': right, 'bottom': bottom}

    def logos(left, top, right=None, beside=False):
        v['logo'] = {'left': left, 'top': top, 'width': logo_w}
        if 'logo2' in has:
            v['logo2'] = ({'left': left + logo_w + gap * 2, 'top': top, 'width': round(logo_w * .8)} if beside else
                          {'right': right if right is not None else R, 'top': top, 'width': round(logo_w * .8)})

    if pid == 'clean':
        v['photo'] = {'left': 0, 'top': 0, 'width': W, 'height': H}; badge(R, B)

    elif pid == 'hero_overlay':
        v['photo'] = {'left': 0, 'top': 0, 'width': W, 'height': H}
        v['overlay'] = {'left': 0, 'right': 0, 'bottom': 0, 'height': round(H * (.55 if not land else .9)), 'solid_pct': 35}
        if photo_only: return v
        logos(L, T); badge(R, B)
        y = bottom_stack(L, inner, B)
        v['column'] = {'left': L, 'width': round(inner * (.9 if not land else .62)), 'bottom': y}

    elif pid == 'photo_band':
        if land:
            pw = round(W * .5)
            v['photo'] = {'left': 0, 'top': 0, 'width': pw, 'height': H}
            if photo_only: return v
            x = pw + round(gap * 1.5); w = W - x - R
            logos(x, T, beside=True); badge(R, B, over_photo=True)
            bottom_stack(x, w, B)
            v['column'] = {'left': x, 'width': w, 'top': T + logo_h + gap}
        else:
            ph = round(H * {'feed_45': .474, 'square': .5, 'vertical_916': .52, 'google_45': .47}[fid])
            v['photo'] = {'left': 0, 'top': 0, 'width': W, 'height': ph}
            if photo_only: return v
            lt = ph + round(gap * 1.25)
            logos(L, lt); badge(R, B)
            bottom_stack(L, inner, B)
            v['column'] = {'left': L, 'width': inner, 'top': lt + logo_h + round(gap * 1.6)}
            v['flex'] = {'id': 'photo', 'min_height': round(H * .3)}

    elif pid == 'split':
        pw = round(W * .5)
        v['photo'] = {'left': 0, 'top': 0, 'width': pw, 'height': H}
        if photo_only: return v
        x = pw + round(gap * 1.5); w = W - x - R
        logos(x, T, beside=land); badge(R, B, over_photo=True)
        bottom_stack(x, w, B)
        v['column'] = {'left': x, 'width': w, 'top': T + logo_h + round(gap * 1.6)}
        v['headline_px'] = round(hp * (.85 if not land else 1)); v['sub_px'] = round(v['headline_px'] * .5)

    elif pid == 'product_card':
        if land:
            cw = round(W * .46)
            v['cutout'] = {'right': R, 'top': T, 'width': cw, 'height': H - T - B}
            if photo_only: return v
            w = W - L - cw - R
            logos(L, T, beside=True); badge(R, B)
            bottom_stack(L, w, B)
            v['column'] = {'left': L, 'width': w, 'top': T + logo_h + round(gap * 1.6)}
        else:
            top = T + logo_h + gap
            ch_ = round(H * {'feed_45': .46, 'square': .42, 'vertical_916': .42, 'google_45': .44}[fid])
            v['cutout'] = {'left': L, 'top': top, 'width': inner, 'height': ch_}
            if photo_only: return v
            logos(L, T); badge(R, B)
            bottom_stack(L, inner, B)
            v['column'] = {'left': L, 'width': inner, 'top': top + ch_ + round(gap * 1.5)}
            v['flex'] = {'id': 'cutout', 'min_height': round(H * .25), 'keep_top': True}

    elif pid in ('text_only', 'data_point'):
        if 'photo' in has and pid == 'data_point':
            v['photo'] = {'left': 0, 'top': 0, 'width': W, 'height': H}
            v['overlay'] = {'left': 0, 'top': 0, 'width': W, 'height': H, 'veil': .82}
        if photo_only: return v
        logos(L, T); badge(R, B)
        bottom_stack(L, inner, B)
        v['column'] = {'left': L, 'width': round(inner * (.95 if not land else .8)), 'top': T + logo_h + round(gap * 2)}
        v['v_center'] = True
        if pid == 'data_point':
            v['order'] = ['data', 'h', 'sub']; v['data_px'] = round(hp * (2.6 if not land else 2.0))

    elif pid == 'quote':
        if 'photo' in has:
            d = round((W if not land else H) * (.24 if not land else .42))
            v['photo'] = {'right': R, 'top': T, 'width': d, 'height': d, 'round': True}
        if photo_only: return v
        logos(L, T, beside='photo' in has); badge(R, B)
        bottom_stack(L, inner, B)
        v['column'] = {'left': L, 'width': round(inner * (.78 if 'photo' in has else .95)), 'top': T + logo_h + round(gap * 2.2)}
        v['order'] = ['quote', 'author']; v['v_center'] = 'photo' not in has

    elif pid == 'duo':
        ph = round(H * {'feed_45': .55, 'square': .55, 'vertical_916': .5}[fid]); half = W // 2
        v['photo'] = {'left': 0, 'top': 0, 'width': half, 'height': ph}
        v['photo2'] = {'left': half, 'top': 0, 'width': W - half, 'height': ph}
        if photo_only: return v
        lt = ph + round(gap * 1.25)
        logos(L, lt); badge(R, B)
        bottom_stack(L, inner, B)
        v['column'] = {'left': L, 'width': inner, 'top': lt + logo_h + round(gap * 1.6)}
        v['headline_px'] = round(hp * .9); v['sub_px'] = round(v['headline_px'] * .5)
        v['flex'] = {'id': 'photo', 'min_height': round(H * .3), 'also': 'photo2'}

    elif pid == 'carousel_card':
        v['photo'] = {'left': 0, 'top': 0, 'width': W, 'height': H}
        v['overlay'] = {'left': 0, 'right': 0, 'bottom': 0, 'height': round(H * .5), 'solid_pct': 30}
        if photo_only: return v
        logos(L, T); badge(R, B)
        v['index'] = {'right': R, 'top': T}
        y = bottom_stack(L, inner, B)
        v['column'] = {'left': L, 'width': round(inner * .9), 'bottom': y}
        v['headline_px'] = round(hp * .9); v['sub_px'] = round(v['headline_px'] * .5)

    return v


def photo_boxes(pid, fid):
    """Cajas de foto (photo, photo2, cutout) de un patrón en un lienzo, para recortar las escenas."""
    v = geometry(pid, fid, set(PATTERNS[pid]['required'] + PATTERNS[pid]['optional']), photo_only=True)
    return {k: v[k] for k in ('photo', 'photo2', 'cutout') if k in v}


META_DISCLAIMER_BOTTOM = 672   # 35 % de 1920: lo que tapa Meta en Reels cuando el anuncio lleva su aviso legal
