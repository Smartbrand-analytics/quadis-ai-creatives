#!/usr/bin/env python3
"""Integra una imagen generada en Magnific con el coche fijo (skill quadis-fondos-magnific-json v1.1).

Qué hace, en orden:
  1. Reescala la imagen generada al ancho del lienzo (1536 px), sin estirar.
  2. Mide el desvío del coche frente al recorte: bordes (Canny) + matchTemplate, con una búsqueda
     de escala pequeña (0,96–1,04) por si el modelo ha encogido o agrandado el coche.
  3. Refina el desvío con ECC (subpíxel) dentro de la silueta del coche.
  4. Desplaza toda la imagen para que el coche caiga exactamente en el recorte.
  5. Devuelve el color medio de la chapa (LAB) y mantiene el 80 % de la luz generada (los reflejos y
     brillos nuevos alrededor de esa media). No toca cristales, ópticas, ruedas ni emblemas: la máscara
     de chapa se saca del color del recorte original.
  6. Verifica: desvío residual (< 1,5 px), ΔE del color medio de la chapa (CIEDE2000, < 5), restos del marco rojo.

Salidas: la imagen integrada (PNG), un informe JSON y una hoja de revisión (_revision.jpg) con el
contorno del recorte sobre el resultado y la máscara de chapa usada.

Uso:
  python3 integrar_coche.py generada.png lienzos/troc.json salida/troc_mirador.png
  python3 integrar_coche.py generada.png lienzos/troc.json salida.png --hue 85 --final
Opciones:
  --hue H       tono de la pintura en grados LAB (0–360); si no se da, se calcula del recorte
  --luz 0.8     parte de la variación de luz generada que se mantiene (1 = toda)
  --sin-color   solo reencuadrar
  --final       además, la estática 1080×1920 (reescalado + recorte centrado)
Código de salida: 0 si pasa la verificación, 2 si no pasa (la imagen se escribe igual).
"""
import argparse
import json
import math
import os
import sys

import cv2
import numpy as np

UMBRAL_DESVIO = 1.5
UMBRAL_DELTA_E = 5.0


# ---------------------------------------------------------------- lectura

def leer_rgb(ruta):
    img = cv2.imread(ruta, cv2.IMREAD_UNCHANGED)
    if img is None:
        sys.exit(f"No se puede leer {ruta}")
    if img.ndim == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGR)
    if img.shape[2] == 4:
        img = img[..., :3]
    return cv2.cvtColor(img, cv2.COLOR_BGR2RGB)


def leer_ficha(ruta):
    with open(ruta, encoding="utf-8") as f:
        ficha = json.load(f)
    base = os.path.dirname(os.path.abspath(ruta))
    capa = cv2.imread(os.path.join(base, ficha["archivos"]["coche"]), cv2.IMREAD_UNCHANGED)
    if capa is None or capa.shape[2] != 4:
        sys.exit("No se encuentra la capa del coche de la ficha (…_coche.png con transparencia)")
    return ficha, cv2.cvtColor(capa, cv2.COLOR_BGRA2RGBA)


# ---------------------------------------------------------------- geometría

def ajustar_al_lienzo(gen, w, h):
    """Reescala por ancho, sin estirar, y centra en vertical (recorta o rellena por reflejo)."""
    gh, gw = gen.shape[:2]
    s = w / gw
    nh = round(gh * s)
    interp = cv2.INTER_AREA if s < 1 else cv2.INTER_CUBIC
    r = cv2.resize(gen, (w, nh), interpolation=interp)
    if nh == h:
        return r, s, 0
    if nh > h:
        top = (nh - h) // 2
        return r[top:top + h], s, -top
    top = (h - nh) // 2
    r = cv2.copyMakeBorder(r, top, h - nh - top, 0, 0, cv2.BORDER_REFLECT)
    return r, s, top


def gris(rgb):
    return cv2.cvtColor(rgb, cv2.COLOR_RGB2GRAY)


def bordes(g):
    g = cv2.GaussianBlur(g, (5, 5), 1.2)
    e = cv2.Canny(g, 40, 120)
    # tolerancia: bordes engordados y suavizados para que la correlación tenga pendiente
    e = cv2.dilate(e, np.ones((3, 3), np.uint8))
    return cv2.GaussianBlur(e.astype(np.float32), (7, 7), 2)


def mascara_coche(capa, erosion=0):
    m = (capa[..., 3] > 200).astype(np.uint8)
    if erosion:
        m = cv2.erode(m, np.ones((3, 3), np.uint8), iterations=erosion)
    return m


def referencia_gris(capa):
    """El coche del recorte sobre gris medio (para bordes y ECC)."""
    a = capa[..., 3:4].astype(np.float32) / 255
    rgb = capa[..., :3].astype(np.float32) * a + 128 * (1 - a)
    return gris(rgb.astype(np.uint8))


def medir_desvio(ref_bordes, gen_bordes, caja, radio=90):
    """Busca el coche (bordes del recorte) en la imagen generada. Devuelve (dx, dy, escala, puntuación)."""
    x, y, w, h = caja
    H, W = gen_bordes.shape
    plantilla0 = ref_bordes[y:y + h, x:x + w]
    mejor = (0.0, 0.0, 1.0, -1.0)
    for esc in (0.96, 0.97, 0.98, 0.99, 1.0, 1.01, 1.02, 1.03, 1.04):
        pw, ph = round(w * esc), round(h * esc)
        plantilla = cv2.resize(plantilla0, (pw, ph)) if esc != 1.0 else plantilla0
        # posición esperada si la escala es alrededor del centro del coche
        cx, cy = x + w / 2, y + h / 2
        ex, ey = cx - pw / 2, cy - ph / 2
        x0, y0 = max(0, int(ex - radio)), max(0, int(ey - radio))
        x1, y1 = min(W, int(ex + pw + radio)), min(H, int(ey + ph + radio))
        zona = gen_bordes[y0:y1, x0:x1]
        if zona.shape[0] < ph or zona.shape[1] < pw:
            continue
        r = cv2.matchTemplate(zona, plantilla, cv2.TM_CCOEFF_NORMED)
        _, val, _, loc = cv2.minMaxLoc(r)
        if val > mejor[3]:
            mejor = (x0 + loc[0] - ex, y0 + loc[1] - ey, esc, float(val))
    return mejor


def refinar_ecc(ref_g, gen_g, mascara, dx, dy):
    """ECC de traslación, de grueso a fino. Devuelve (dx, dy, correlación) o None si no converge."""
    warp = np.array([[1, 0, dx], [0, 1, dy]], np.float32)
    crit = (cv2.TERM_CRITERIA_EPS | cv2.TERM_CRITERIA_COUNT, 200, 1e-5)
    cc = None
    for f in (0.5, 1.0):
        if f != 1.0:
            r = cv2.resize(ref_g, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
            g = cv2.resize(gen_g, None, fx=f, fy=f, interpolation=cv2.INTER_AREA)
            m = cv2.resize(mascara, None, fx=f, fy=f, interpolation=cv2.INTER_NEAREST)
        else:
            r, g, m = ref_g, gen_g, mascara
        w = warp.copy()
        w[:, 2] *= f
        try:
            cc, w = cv2.findTransformECC(r.astype(np.float32), g.astype(np.float32), w,
                                         cv2.MOTION_TRANSLATION, crit, m, 5)
        except cv2.error:
            return None
        warp = w.copy()
        warp[:, 2] /= f
    return float(warp[0, 2]), float(warp[1, 2]), float(cc)


def gradiente(g):
    g = cv2.GaussianBlur(g.astype(np.float32), (5, 5), 1.5)
    gx = cv2.Sobel(g, cv2.CV_32F, 1, 0, ksize=3)
    gy = cv2.Sobel(g, cv2.CV_32F, 0, 1, ksize=3)
    return cv2.magnitude(gx, gy)


def trasladar(img, dx, dy, escala=1.0, centro=(0, 0)):
    """Mueve la imagen generada para que el coche (desplazado dx, dy y con escala) caiga en el recorte."""
    cx, cy = centro
    # punto del recorte p → punto en la generada: c + escala·(p − c) + d
    m = np.array([[escala, 0, cx - escala * cx + dx],
                  [0, escala, cy - escala * cy + dy]], np.float32)
    h, w = img.shape[:2]
    return cv2.warpAffine(img, m, (w, h), flags=cv2.INTER_LINEAR | cv2.WARP_INVERSE_MAP,
                          borderMode=cv2.BORDER_REFLECT)


# ---------------------------------------------------------------- color

def a_lab(rgb):
    return cv2.cvtColor(rgb.astype(np.float32) / 255, cv2.COLOR_RGB2LAB)


def de_lab(lab):
    rgb = cv2.cvtColor(lab.astype(np.float32), cv2.COLOR_LAB2RGB)
    return np.clip(rgb * 255 + 0.5, 0, 255).astype(np.uint8)


def dif_angular(a, b):
    d = np.abs(a - b) % 360
    return np.minimum(d, 360 - d)


def mascara_chapa(capa, hue=None, erosion=6):
    """Píxeles de pintura del recorte. Devuelve (máscara uint8, descripción, tono)."""
    dentro = mascara_coche(capa, erosion=erosion).astype(bool)
    lab = a_lab(capa[..., :3])
    L, a, b = lab[..., 0], lab[..., 1], lab[..., 2]
    croma = np.hypot(a, b)
    tono = (np.degrees(np.arctan2(b, a)) + 360) % 360
    if hue is None:
        cromaticos = dentro & (croma > 15)
        if cromaticos.sum() > 0.25 * dentro.sum():
            hist, ed = np.histogram(tono[cromaticos], bins=72, range=(0, 360), weights=croma[cromaticos])
            hist = hist + np.roll(hist, 1) + np.roll(hist, -1)
            hue = float((ed[np.argmax(hist)] + 2.5) % 360)
            cerca = cromaticos & (dif_angular(tono, hue) < 20)
            if cerca.any():
                ang = np.radians(tono[cerca])
                hue = float((np.degrees(np.arctan2(np.sin(ang).mean(), np.cos(ang).mean())) + 360) % 360)
    if hue is not None:
        m = dentro & (croma > 12) & (dif_angular(tono, hue) < 25)
        desc = f"pintura de color, tono {hue:.0f}°"
    else:
        neutros = dentro & (croma < 12)
        # pintura neutra: la chapa es la parte clara (lunas, neumáticos, plásticos y sombra quedan por debajo).
        # Umbral de Otsu sobre la luminosidad de los píxeles neutros, nunca por debajo de 45.
        l8 = np.clip(L[neutros] * 2.55, 0, 255).astype(np.uint8).reshape(-1, 1)
        otsu, _ = cv2.threshold(l8, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        umbral = max(otsu / 2.55, 45.0)
        claros = neutros & (L > umbral)
        if claros.sum() < 0.15 * dentro.sum():
            vacia = np.zeros(capa.shape[:2], np.uint8)
            return vacia, "pintura oscura o negra: no se corrige el color (revisar a mano)", None
        pico = float(np.median(L[claros]))
        m = claros
        desc = f"pintura neutra clara (blanco/plata/gris), L≈{pico:.0f}, umbral {umbral:.0f}"
    m = m.astype(np.uint8)
    m = cv2.morphologyEx(m, cv2.MORPH_OPEN, np.ones((3, 3), np.uint8))
    n, etiquetas, stats, _ = cv2.connectedComponentsWithStats(m)
    limpia = np.zeros_like(m)
    for i in range(1, n):
        if stats[i, cv2.CC_STAT_AREA] >= 200:
            limpia[etiquetas == i] = 1
    return limpia, desc, hue


def afinar_mascara(mascara, capa, gen, neutra):
    """Máscara para medir (no para aplicar): fuera lo que en la imagen generada ya no es chapa
    (cristal que se ha oscurecido al reflejar el entorno nuevo) y el entorno de neumáticos y plásticos negros."""
    lab_ref, lab_gen = a_lab(capa[..., :3]), a_lab(gen)
    coche = mascara_coche(capa, erosion=6).astype(bool)
    oscuro = (coche & (lab_ref[..., 0] < 30)).astype(np.uint8)
    cerca_oscuro = cv2.dilate(oscuro, np.ones((3, 3), np.uint8), iterations=12).astype(bool)
    m = mascara.astype(bool) & ~cerca_oscuro
    if neutra and m.sum() > 500:
        lg = np.clip(lab_gen[..., 0][coche] * 2.55, 0, 255).astype(np.uint8).reshape(-1, 1)
        otsu, _ = cv2.threshold(lg, 0, 255, cv2.THRESH_BINARY + cv2.THRESH_OTSU)
        m &= lab_gen[..., 0] > max(otsu / 2.55, 40.0)
    return m.astype(np.uint8) if m.sum() > 500 else mascara


def ciede2000(lab1, lab2):
    """CIEDE2000. Acepta tuplas (L, a, b) o arrays (..., 3)."""
    l1, l2 = np.asarray(lab1, np.float64), np.asarray(lab2, np.float64)
    L1, a1, b1 = l1[..., 0], l1[..., 1], l1[..., 2]
    L2, a2, b2 = l2[..., 0], l2[..., 1], l2[..., 2]
    Cm = (np.hypot(a1, b1) + np.hypot(a2, b2)) / 2
    G = 0.5 * (1 - np.sqrt(Cm ** 7 / (Cm ** 7 + 25.0 ** 7)))
    a1p, a2p = (1 + G) * a1, (1 + G) * a2
    C1p, C2p = np.hypot(a1p, b1), np.hypot(a2p, b2)
    h1p = np.degrees(np.arctan2(b1, a1p)) % 360
    h2p = np.degrees(np.arctan2(b2, a2p)) % 360
    dLp, dCp = L2 - L1, C2p - C1p
    dhp = h2p - h1p
    dhp = np.where(dhp > 180, dhp - 360, np.where(dhp < -180, dhp + 360, dhp))
    dhp = np.where(C1p * C2p == 0, 0, dhp)
    dHp = 2 * np.sqrt(C1p * C2p) * np.sin(np.radians(dhp) / 2)
    Lmp, Cmp = (L1 + L2) / 2, (C1p + C2p) / 2
    suma = h1p + h2p
    hmp = np.where(np.abs(h1p - h2p) <= 180, suma / 2, np.where(suma < 360, (suma + 360) / 2, (suma - 360) / 2))
    hmp = np.where(C1p * C2p == 0, suma, hmp)
    T = (1 - 0.17 * np.cos(np.radians(hmp - 30)) + 0.24 * np.cos(np.radians(2 * hmp))
         + 0.32 * np.cos(np.radians(3 * hmp + 6)) - 0.20 * np.cos(np.radians(4 * hmp - 63)))
    dtheta = 30 * np.exp(-((hmp - 275) / 25) ** 2)
    Rc = 2 * np.sqrt(Cmp ** 7 / (Cmp ** 7 + 25.0 ** 7))
    Sl = 1 + 0.015 * (Lmp - 50) ** 2 / np.sqrt(20 + (Lmp - 50) ** 2)
    Sc = 1 + 0.045 * Cmp
    Sh = 1 + 0.015 * Cmp * T
    Rt = -np.sin(np.radians(2 * dtheta)) * Rc
    d = np.sqrt((dLp / Sl) ** 2 + (dCp / Sc) ** 2 + (dHp / Sh) ** 2 + Rt * (dCp / Sc) * (dHp / Sh))
    return float(d) if d.ndim == 0 else d


def media_lab(lab, m):
    sel = m.astype(bool)
    return tuple(float(lab[..., i][sel].mean()) for i in range(3))


def corregir_color(img, capa, mascara, luz=0.8, aplicar=None):
    """Devuelve la chapa a su color medio (L, a, b) y mantiene `luz` de la variación de luz generada
    (reflejos y brillos nuevos) alrededor de esa media. Mide el ΔE de las medias y la mediana por píxel."""
    lab_ref, lab_gen = a_lab(capa[..., :3]), a_lab(img)
    sel = mascara.astype(bool)
    mr, mg = media_lab(lab_ref, mascara), media_lab(lab_gen, mascara)
    lab_out = lab_gen.copy()
    lab_out[..., 0] = mr[0] + luz * (lab_gen[..., 0] - mg[0])
    lab_out[..., 1] = lab_gen[..., 1] + (mr[1] - mg[1])
    lab_out[..., 2] = lab_gen[..., 2] + (mr[2] - mg[2])
    # se mide en la chapa interior (sin bordes) y se aplica a toda la chapa, hasta el borde del coche
    zona = mascara if aplicar is None else aplicar
    peso = cv2.GaussianBlur(zona.astype(np.float32), (0, 0), 1.5)[..., None]
    peso *= (capa[..., 3:4].astype(np.float32) / 255)
    out = de_lab(lab_gen + peso * (lab_out - lab_gen))
    lab_fin = a_lab(out)
    return out, {
        "delta_e_antes": round(ciede2000(mr, mg), 2),
        "delta_e_despues": round(ciede2000(mr, media_lab(lab_fin, mascara)), 2),
        "delta_e_pixel_antes": round(float(np.median(ciede2000(lab_ref[sel], lab_gen[sel]))), 2),
        "delta_e_pixel_despues": round(float(np.median(ciede2000(lab_ref[sel], lab_fin[sel]))), 2),
        "lab_recorte": [round(v, 1) for v in mr], "lab_generado": [round(v, 1) for v in mg],
    }


# ---------------------------------------------------------------- verificación

def restos_marco(img, banda=14):
    h, w = img.shape[:2]
    borde = np.zeros((h, w), bool)
    borde[:banda], borde[-banda:], borde[:, :banda], borde[:, -banda:] = True, True, True, True
    r, g, b = [img[..., i].astype(int) for i in range(3)]
    rojo = (r > 180) & (g < 70) & (b < 70) & borde
    return float(rojo.sum() / borde.sum())


def hoja_revision(img, capa, mascara, ruta):
    x, y, w, h = cv2.boundingRect(mascara_coche(capa))
    pad = 40
    x0, y0 = max(0, x - pad), max(0, y - pad)
    x1, y1 = min(img.shape[1], x + w + pad), min(img.shape[0], y + h + pad)
    a = img[y0:y1, x0:x1].copy()
    contornos, _ = cv2.findContours(mascara_coche(capa)[y0:y1, x0:x1], cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_NONE)
    cv2.drawContours(a, contornos, -1, (0, 255, 255), 1)
    b = img[y0:y1, x0:x1].copy()
    m = mascara[y0:y1, x0:x1].astype(bool)
    b[m] = (0.5 * b[m] + 0.5 * np.array([255, 0, 255])).astype(np.uint8)
    hoja = np.concatenate([a, np.full((a.shape[0], 8, 3), 255, np.uint8), b], axis=1)
    cv2.imwrite(ruta, cv2.cvtColor(hoja, cv2.COLOR_RGB2BGR), [cv2.IMWRITE_JPEG_QUALITY, 88])


def final_1080(img):
    s = 1080 / img.shape[1]
    r = cv2.resize(img, (1080, round(img.shape[0] * s)), interpolation=cv2.INTER_AREA)
    top = (r.shape[0] - 1920) // 2
    return r[top:top + 1920] if top >= 0 else r


# ---------------------------------------------------------------- principal

def integrar(gen, ficha, capa, hue=None, luz=0.8, color=True):
    W, H = ficha["lienzo"]
    c = ficha["coche"]
    caja = (c["x"], c["y"], c["w"], c["h"])
    ajustada, s, despl_v = ajustar_al_lienzo(gen, W, H)

    ref_g = referencia_gris(capa)
    m_ecc = mascara_coche(capa, erosion=4)
    dx, dy, esc, punt = medir_desvio(bordes(ref_g), bordes(gris(ajustada)), caja)
    centro = (c["x"] + c["w"] / 2, c["y"] + c["h"] / 2)
    if abs(esc - 1) > 1e-6:
        ajustada = trasladar(ajustada, 0, 0, esc, centro)  # primero la escala, después la traslación
        dx, dy = dx / esc, dy / esc  # tras deshacer la escala, el desvío queda en coordenadas del lienzo
    inicial = (dx, dy)

    # ECC sobre el gradiente (más estable que el gris cuando el modelo cambia la luz)
    ref_grad, gen_grad = gradiente(ref_g), gradiente(gris(ajustada))
    fino = refinar_ecc(ref_grad, gen_grad, m_ecc, dx, dy)
    metodo = "ECC (gradiente)"
    if fino is None:
        fino = refinar_ecc(ref_g, gris(ajustada), m_ecc, dx, dy)
        metodo = "ECC (gris)"
    if fino is None or math.hypot(fino[0] - dx, fino[1] - dy) > 6:
        fino = (dx, dy, None)
        metodo = "matchTemplate (ECC no converge)"
    dx, dy, cc = fino

    alineada = trasladar(ajustada, dx, dy)
    res = refinar_ecc(gradiente(ref_g), gradiente(gris(alineada)), m_ecc, 0, 0)
    residual = math.hypot(res[0], res[1]) if res else None

    informe = {
        "entrada": {"tamaño": [gen.shape[1], gen.shape[0]], "escala_a_lienzo": round(s, 4),
                    "relleno_o_recorte_vertical": despl_v},
        "desvio_inicial_px": [round(inicial[0], 2), round(inicial[1], 2)],
        "escala_coche": esc,
        "puntuacion_bordes": round(punt, 3),
        "desvio_corregido_px": [round(dx, 2), round(dy, 2)],
        "metodo_refinado": metodo,
        "correlacion_ecc": round(cc, 4) if cc is not None else None,
        "desvio_residual_px": round(residual, 2) if residual is not None else None,
    }

    salida = alineada
    mascara = np.zeros(capa.shape[:2], np.uint8)
    if color:
        mascara, desc, hue_usado = mascara_chapa(capa, hue)
        if mascara.sum() < 500:
            informe["color"] = {"aviso": "no se corrige el color", "mascara": desc}
        else:
            mascara = afinar_mascara(mascara, capa, alineada, hue_usado is None)
            aplicar, _, _ = mascara_chapa(capa, hue_usado, erosion=1)
            aplicar = cv2.dilate(aplicar, np.ones((3, 3), np.uint8), iterations=2) & mascara_coche(capa)
            salida, medidas = corregir_color(alineada, capa, mascara, luz, aplicar | mascara)
            informe["color"] = {"mascara": desc, "pixeles_chapa": int(mascara.sum()),
                                "luz_generada_mantenida": luz, **medidas,
                                "nota": "delta_e_* = CIEDE2000 entre el color medio de la chapa del recorte y el de la imagen; "
                                        "delta_e_pixel_* = mediana por píxel (informativo: incluye la luz nueva)"}
    informe["restos_marco_rojo"] = round(restos_marco(salida), 4)

    fallos = []
    if residual is None or residual >= UMBRAL_DESVIO:
        fallos.append(f"desvío residual {informe['desvio_residual_px']} px (≥ {UMBRAL_DESVIO})")
    if abs(esc - 1) > 0.015:
        fallos.append(f"el modelo cambió el tamaño del coche (escala {esc}); revisar a mano")
    de = informe.get("color", {}).get("delta_e_despues")
    if color and de is not None and de >= UMBRAL_DELTA_E:
        fallos.append(f"ΔE de la chapa {de} (≥ {UMBRAL_DELTA_E})")
    da = informe.get("color", {}).get("delta_e_antes")
    if da is not None and da > 15:
        informe.setdefault("avisos", []).append(f"el modelo cambió mucho el color de la chapa (ΔE {da} antes de corregir): "
                                                "mirar que la corrección no deje manchas")
    if informe["restos_marco_rojo"] > 0.02:
        fallos.append("quedan restos del marco rojo en el borde")
    if punt < 0.25:
        fallos.append(f"el coche apenas se reconoce en la imagen (puntuación de bordes {punt:.2f}): ¿coche inventado?")
    a_mano = ["el color de la chapa (no se ha corregido)"] if color and de is None else []
    informe["verificacion"] = {"ok": not fallos, "fallos": fallos,
                               "a_mano": a_mano + ["cristales sin rastro del fondo original",
                                          "coche aparcado, no en un carril", "halo y bordes a 100 %"]}
    return salida, mascara, informe


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("generada")
    ap.add_argument("ficha", help="JSON de preparar_lienzo.py")
    ap.add_argument("salida", help="PNG de salida")
    ap.add_argument("--hue", type=float)
    ap.add_argument("--luz", type=float, default=0.8)
    ap.add_argument("--sin-color", action="store_true")
    ap.add_argument("--final", action="store_true")
    a = ap.parse_args()

    ficha, capa = leer_ficha(a.ficha)
    salida, mascara, informe = integrar(leer_rgb(a.generada), ficha, capa, a.hue, a.luz, not a.sin_color)
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    base = os.path.splitext(a.salida)[0]
    cv2.imwrite(a.salida, cv2.cvtColor(salida, cv2.COLOR_RGB2BGR))
    hoja_revision(salida, capa, mascara, base + "_revision.jpg")
    if a.final:
        cv2.imwrite(base + "_1080x1920.png", cv2.cvtColor(final_1080(salida), cv2.COLOR_RGB2BGR))
    informe["archivos"] = {"integrada": os.path.basename(a.salida), "revision": os.path.basename(base + "_revision.jpg")}
    with open(base + "_informe.json", "w", encoding="utf-8") as f:
        json.dump(informe, f, ensure_ascii=False, indent=2)

    v = informe["verificacion"]
    col = informe.get("color", {})
    print(f"Desvío {informe['desvio_inicial_px']} → residual {informe['desvio_residual_px']} px · "
          f"ΔE {col.get('delta_e_antes')} → {col.get('delta_e_despues')} · "
          f"{'OK' if v['ok'] else 'NO PASA: ' + '; '.join(v['fallos'])}")
    sys.exit(0 if v["ok"] else 2)


if __name__ == "__main__":
    main()
