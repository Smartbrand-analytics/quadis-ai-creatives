#!/usr/bin/env python3
"""Pruebas de scripts/fondos (preparar_lienzo + integrar_coche) con un coche sintético.

Se simula lo que devuelve Magnific: el coche con otra luz y otro color, desplazado unos píxeles,
sobre un fondo nuevo y con el tamaño de salida de cada modelo. El script tiene que devolver el
coche a su sitio (< 1,5 px) y la chapa a su color (ΔE < 5), y detectar un coche inventado.
Uso: python3 tests/test_integrar_coche.py
"""
import os
import sys

import cv2
import numpy as np

AQUI = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, os.path.join(AQUI, "..", "scripts", "fondos"))
import integrar_coche as ic  # noqa: E402
import preparar_lienzo as pl  # noqa: E402

rng = np.random.default_rng(7)
fallos = []


def comprobar(cond, msg):
    print(("  ok   " if cond else "  FALLO ") + msg)
    if not cond:
        fallos.append(msg)


def coche_sintetico(color=(235, 190, 20)):
    """Recorte RGBA de 900×430 con carrocería, lunas, ruedas, ópticas y emblema."""
    w, h = 900, 430
    img = np.zeros((h, w, 4), np.uint8)
    cuerpo = np.array([[30, 330], [40, 240], [150, 215], [270, 120], [560, 105], [700, 200],
                       [850, 225], [880, 300], [870, 345], [30, 345]], np.int32)
    cv2.fillPoly(img, [cuerpo], (*color, 255))
    # sombreado y textura de la chapa
    grad = np.linspace(1.12, 0.82, h)[:, None]
    for c in range(3):
        canal = img[..., c].astype(np.float32) * grad + rng.normal(0, 3, (h, w))
        img[..., c] = np.where(img[..., 3] > 0, np.clip(canal, 0, 255), 0).astype(np.uint8)
    cv2.line(img, (60, 270), (850, 262), (150, 120, 10, 255), 3)  # línea de cintura
    lunas = np.array([[180, 215], [285, 135], [545, 125], [665, 205]], np.int32)
    cv2.fillPoly(img, [lunas], (40, 55, 70, 255))
    cv2.line(img, (420, 130), (415, 210), (*color, 255), 10)  # pilar B
    for cx in (210, 700):
        cv2.circle(img, (cx, 345), 80, (18, 18, 18, 255), -1)
        cv2.circle(img, (cx, 345), 48, (175, 178, 182, 255), -1)
        for k in range(5):
            a = k * 2 * np.pi / 5
            cv2.line(img, (cx, 345), (int(cx + 46 * np.cos(a)), int(345 + 46 * np.sin(a))), (90, 90, 95, 255), 6)
    cv2.ellipse(img, (835, 255), (28, 14), 0, 0, 360, (245, 245, 240, 255), -1)
    cv2.ellipse(img, (55, 262), (18, 11), 0, 0, 360, (200, 20, 20, 255), -1)
    cv2.circle(img, (790, 290), 13, (210, 210, 215, 255), -1)
    return img


def fondo(w, h, semilla):
    r = np.random.default_rng(semilla)
    y = np.linspace(0, 1, h)[:, None, None]
    base = (np.array([40, 70, 110]) * (1 - y) + np.array([150, 120, 90]) * y).repeat(w, axis=1)
    img = base.astype(np.float32)
    for _ in range(60):
        cv2.circle(img, (int(r.integers(0, w)), int(r.integers(0, h))), int(r.integers(10, 120)),
                   tuple(float(v) for v in r.integers(30, 220, 3)), -1)
    img = cv2.GaussianBlur(img, (0, 0), 6) + r.normal(0, 4, img.shape)
    return np.clip(img, 0, 255).astype(np.uint8)


def simular_magnific(capa, dx, dy, salida_wh, dL=-8.0, da=6.0, db=-10.0, escala=1.0, semilla=1):
    """El «modelo»: recolorea y reilumina el coche, lo mueve y lo devuelve a otro tamaño."""
    H, W = capa.shape[:2]
    lab = ic.a_lab(capa[..., :3])
    yy, xx = np.mgrid[0:H, 0:W].astype(np.float32)
    luz = 6 * np.sin(xx / 140.0) * np.cos(yy / 90.0)  # reflejos nuevos
    lab[..., 0] += dL + luz
    lab[..., 1] += da
    lab[..., 2] += db
    coche = np.dstack([ic.de_lab(lab), capa[..., 3]])
    cx, cy = W / 2, H * 0.46
    m = np.array([[escala, 0, cx - escala * cx + dx], [0, escala, cy - escala * cy + dy]], np.float32)
    coche = cv2.warpAffine(coche, m, (W, H), flags=cv2.INTER_LINEAR)
    a = coche[..., 3:4].astype(np.float32) / 255
    img = (coche[..., :3] * a + fondo(W, H, semilla) * (1 - a)).astype(np.uint8)
    ow, oh = salida_wh
    s = ow / W
    r = cv2.resize(img, (ow, round(H * s)), interpolation=cv2.INTER_AREA)
    top = (r.shape[0] - oh) // 2
    if top >= 0:
        return r[top:top + oh], dx * s, dy * s
    return cv2.copyMakeBorder(r, -top, oh - r.shape[0] + top, 0, 0, cv2.BORDER_REFLECT), dx * s, dy * s


print("Lienzo")
lienzo, capa, ficha = pl.preparar(coche_sintetico())
c = ficha["coche"]
comprobar(lienzo.shape[:2] == (2752, 1536), "lienzo 1536×2752")
comprobar(c["w"] == 960 and c["x"] == 288, f"coche 960 px de ancho en x=288 ({c})")
centro_y = (c["y"] + c["h"] / 2) / 2752
comprobar(abs(centro_y - 0.46) < 0.002, f"centro vertical al 46 % ({centro_y:.3f})")
comprobar(lienzo[3, 700, 0] == 255 and lienzo[3, 700, 1] == 0 and lienzo[3, 700, 3] == 255, "marco rojo en el borde")
comprobar(lienzo[20, 20, 3] == 0, "fondo transparente dentro del marco")
comprobar(capa[0, 0, 3] == 0 and capa[c["y"] + c["h"] // 2, 768, 3] == 255, "capa del coche sin marco")

casos = [
    ("NB2.1 (3072×5504, sin desvío)", (3072, 5504), 0.0, 0.0, 1.0, True),
    ("GPT 2.6 (1520×2688, desvío 9/16 px)", (1520, 2688), 9.4, 15.7, 1.0, True),
    ("Seedream 5.5 (1440×2560, desvío −12/18 px)", (1440, 2560), -12.3, 18.2, 1.0, True),
    ("Magnific One (coche +3 %)", (1520, 2688), 3.0, 12.0, 1.03, False),
]
for nombre, wh, dx, dy, esc, debe_pasar in casos:
    print(nombre)
    gen, _, _ = simular_magnific(capa, dx, dy, wh, escala=esc, semilla=len(nombre))
    salida, mascara, inf = ic.integrar(gen, ficha, capa)
    d = inf["desvio_corregido_px"]
    print(f"     desvío medido {d} (real {dx}, {dy}) · residual {inf['desvio_residual_px']} · "
          f"ΔE {inf['color']['delta_e_antes']} → {inf['color']['delta_e_despues']} · escala {inf['escala_coche']}")
    if esc == 1.0:
        comprobar(abs(d[0] - dx) < 1.5 and abs(d[1] - dy) < 1.5, "desvío medido ≈ desvío real")
        comprobar(inf["desvio_residual_px"] is not None and inf["desvio_residual_px"] < 1.5, "residual < 1,5 px")
        comprobar(inf["color"]["delta_e_antes"] > 5, "ΔE alto antes de corregir")
        comprobar(inf["color"]["delta_e_despues"] < 5, "ΔE < 5 después")
    comprobar(inf["verificacion"]["ok"] == debe_pasar,
              ("pasa la verificación" if debe_pasar else "no pasa y avisa del tamaño") + f" {inf['verificacion']['fallos']}")

print("Pintura neutra (coche blanco)")
lienzo_b, capa_b, ficha_b = pl.preparar(coche_sintetico((236, 236, 232)))
gen, _, _ = simular_magnific(capa_b, 5.0, -7.0, (1520, 2688), dL=-12, da=2, db=6, semilla=3)
_, mascara, inf = ic.integrar(gen, ficha_b, capa_b)
comprobar("neutra" in inf["color"]["mascara"], f"detecta pintura neutra ({inf['color']['mascara']})")
comprobar(inf["color"]["delta_e_despues"] < inf["color"]["delta_e_antes"], "el color mejora")
comprobar(inf["desvio_residual_px"] < 1.5, f"residual < 1,5 px ({inf['desvio_residual_px']})")

print("La chapa no incluye lunas ni ruedas")
m, desc, _ = ic.mascara_chapa(capa)
s = c["w"] / 851  # silueta sintética: x 30–880, y 105–425
def en_lienzo(xs, ys):
    return (int(c["y"] + (ys - 105) * s), int(c["x"] + (xs - 30) * s))
luna = en_lienzo(480, 175)
rueda = en_lienzo(210, 345 + 65)
comprobar(m[luna] == 0 and m[rueda] == 0, f"lunas y ruedas fuera de la máscara ({desc})")

print("Coche inventado")
otro = simular_magnific(pl.preparar(coche_sintetico())[1] * 0, 0, 0, (1520, 2688), semilla=9)[0]
_, _, inf = ic.integrar(otro, ficha, capa)
comprobar(not inf["verificacion"]["ok"], f"no pasa ({inf['verificacion']['fallos'][:1]})")

print("Restos del marco rojo")
gen, _, _ = simular_magnific(capa, 0, 0, (1536, 2752), semilla=5)
gen[:7, :] = (255, 0, 0)
gen[-7:, :] = (255, 0, 0)
gen[:, :7] = (255, 0, 0)
gen[:, -7:] = (255, 0, 0)
_, _, inf = ic.integrar(gen, ficha, capa)
comprobar(any("marco" in f for f in inf["verificacion"]["fallos"]), "avisa del marco dibujado")

print()
print("TODO BIEN" if not fallos else f"{len(fallos)} FALLOS")
sys.exit(1 if fallos else 0)
