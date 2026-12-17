#!/usr/bin/env python3
"""Prepara el lienzo de entrada del método «coche fijo» (skill quadis-fondos-magnific-json v1.1).

Entrada: recorte del coche en PNG con transparencia (o foto + máscara).
Salida:
  - <salida>.png        lienzo 1536×2752 con el coche en tamaño y posición fijos y marco rojo de 7 px
                        en el perímetro (lo que se sube a Magnific).
  - <salida>_coche.png  la misma capa del coche sin marco (referencia para integrar_coche.py).
  - <salida>.json       ficha con la geometría (la lee integrar_coche.py).

Parámetros fijos de la skill: lienzo 9:16 de 1536×2752 (nativo de NB2.1), coche de 960 px de ancho,
centrado en horizontal (x=288) y con el centro vertical hacia el 46 % de la altura.

Uso:
  python3 preparar_lienzo.py recorte.png salida/troc            # → salida/troc.png, _coche.png, .json
  python3 preparar_lienzo.py recorte.png salida/troc --gris     # fondo gris plano en vez de transparente
  python3 preparar_lienzo.py oficial.png salida/taigo --fondo-blanco   # foto oficial sobre blanco liso
"""
import argparse
import json
import os
import sys

import cv2
import numpy as np

LIENZO_W, LIENZO_H = 1536, 2752
COCHE_W = 960
CENTRO_Y = 0.46
MARCO = 7
ROJO = (255, 0, 0)  # RGB


def leer_rgba(ruta, fondo_blanco=False):
    img = cv2.imread(ruta, cv2.IMREAD_UNCHANGED)
    if img is None:
        sys.exit(f"No se puede leer {ruta}")
    if img.ndim == 2:
        img = cv2.cvtColor(img, cv2.COLOR_GRAY2BGRA)
    if img.shape[2] == 3:
        img = cv2.cvtColor(img, cv2.COLOR_BGR2BGRA)
    rgba = cv2.cvtColor(img, cv2.COLOR_BGRA2RGBA)
    if fondo_blanco:
        return quitar_fondo_blanco(rgba)
    if (rgba[..., 3] < 250).mean() < 0.03:
        sys.exit(f"{ruta} no tiene transparencia: hace falta el recorte del coche (Magnific images_remove_background, "
                 "3 créditos) o, si es una foto oficial sobre blanco liso, la opción --fondo-blanco")
    return rgba


def quitar_fondo_blanco(rgba, tolerancia=16):
    """Fotos oficiales sobre blanco liso: rellena desde los bordes los píxeles casi blancos y conectados.
    No sirve para fotos de concesión con fondo real (eso va a Magnific)."""
    rgb = cv2.cvtColor(rgba[..., :3], cv2.COLOR_RGB2BGR)
    h, w = rgb.shape[:2]
    rgb = cv2.copyMakeBorder(rgb, 1, 1, 1, 1, cv2.BORDER_CONSTANT, value=(255, 255, 255))
    marca = np.zeros((h + 4, w + 4), np.uint8)
    t = (tolerancia,) * 3
    cv2.floodFill(rgb, marca, (0, 0), (255, 0, 255), t, t, cv2.FLOODFILL_FIXED_RANGE | cv2.FLOODFILL_MASK_ONLY | (255 << 8))
    fondo = marca[2:-2, 2:-2] > 0
    coche = (~fondo).astype(np.uint8)
    # se queda la pieza más grande (el coche) y se suaviza el borde
    n, et, st, _ = cv2.connectedComponentsWithStats(coche)
    if n > 1:
        mayor = 1 + int(np.argmax(st[1:, cv2.CC_STAT_AREA]))
        coche = (et == mayor).astype(np.uint8)
    alfa = cv2.GaussianBlur(coche * 255, (3, 3), 0.8)
    out = rgba.copy()
    out[..., 3] = alfa
    return out


def limpiar_alfa(rgba):
    """Rellena huecos dentro de la silueta (lunas transparentes), erosiona 1 px y suaviza 1 px."""
    alfa = rgba[..., 3]
    duro = (alfa > 127).astype(np.uint8)
    # huecos = zonas transparentes no conectadas con el borde de la imagen
    relleno = duro.copy()
    h, w = duro.shape
    marco = np.zeros((h + 2, w + 2), np.uint8)
    inundado = (1 - duro).astype(np.uint8)
    cv2.floodFill(inundado, marco, (0, 0), 2)
    huecos = inundado == 1
    relleno[huecos] = 1
    n_huecos = int(cv2.connectedComponents(huecos.astype(np.uint8))[0] - 1)
    # en los huecos el alfa pasa a 255 conservando el color original (si lo hay)
    nuevo = alfa.copy()
    nuevo[huecos] = 255
    k = np.ones((3, 3), np.uint8)
    erosion = cv2.erode(relleno, k, iterations=1)
    nuevo = np.where(erosion > 0, np.maximum(nuevo, 255 * erosion), 0).astype(np.uint8)
    nuevo = cv2.GaussianBlur(nuevo, (3, 3), 0.8)
    out = rgba.copy()
    out[..., 3] = nuevo
    return out, n_huecos


def recortar_a_silueta(rgba):
    ys, xs = np.where(rgba[..., 3] > 8)
    if len(xs) == 0:
        sys.exit("El recorte está vacío (alfa a cero)")
    return rgba[ys.min():ys.max() + 1, xs.min():xs.max() + 1]


def preparar(rgba, gris=False):
    rgba, n_huecos = limpiar_alfa(rgba)
    rgba = recortar_a_silueta(rgba)
    h0, w0 = rgba.shape[:2]
    escala = COCHE_W / w0
    coche_h = round(h0 * escala)
    interp = cv2.INTER_CUBIC if escala > 1 else cv2.INTER_AREA
    coche = cv2.resize(rgba, (COCHE_W, coche_h), interpolation=interp)
    x = (LIENZO_W - COCHE_W) // 2
    y = round(LIENZO_H * CENTRO_Y - coche_h / 2)

    capa = np.zeros((LIENZO_H, LIENZO_W, 4), np.uint8)
    capa[y:y + coche_h, x:x + COCHE_W] = coche

    lienzo = capa.copy()
    if gris:
        fondo = np.zeros_like(lienzo)
        fondo[..., :3] = 128
        fondo[..., 3] = 255
        a = lienzo[..., 3:4].astype(np.float32) / 255
        lienzo[..., :3] = (lienzo[..., :3] * a + fondo[..., :3] * (1 - a)).astype(np.uint8)
        lienzo[..., 3] = 255
    lienzo[:MARCO, :] = (*ROJO, 255)
    lienzo[-MARCO:, :] = (*ROJO, 255)
    lienzo[:, :MARCO] = (*ROJO, 255)
    lienzo[:, -MARCO:] = (*ROJO, 255)

    ficha = {
        "metodo": "quadis-fondos-magnific-json v1.1 (marco rojo)",
        "lienzo": [LIENZO_W, LIENZO_H],
        "coche": {"x": x, "y": y, "w": COCHE_W, "h": coche_h},
        "recorte_original": [w0, h0],
        "escala_recorte": round(escala, 4),
        "huecos_rellenados": n_huecos,
        "marco_px": MARCO,
        "fondo": "gris 128" if gris else "transparente",
    }
    return lienzo, capa, ficha


def guardar_rgba(ruta, rgba):
    cv2.imwrite(ruta, cv2.cvtColor(rgba, cv2.COLOR_RGBA2BGRA))


def main():
    ap = argparse.ArgumentParser(description=__doc__, formatter_class=argparse.RawDescriptionHelpFormatter)
    ap.add_argument("recorte", help="PNG del coche con transparencia")
    ap.add_argument("salida", help="ruta base de salida, sin extensión")
    ap.add_argument("--gris", action="store_true", help="fondo gris plano (128) en vez de transparente")
    ap.add_argument("--fondo-blanco", action="store_true",
                    help="la foto es oficial sobre blanco liso: quitar el blanco (sin Magnific)")
    a = ap.parse_args()
    os.makedirs(os.path.dirname(os.path.abspath(a.salida)), exist_ok=True)
    lienzo, capa, ficha = preparar(leer_rgba(a.recorte, a.fondo_blanco), a.gris)
    guardar_rgba(a.salida + ".png", lienzo)
    guardar_rgba(a.salida + "_coche.png", capa)
    ficha["archivos"] = {"lienzo": os.path.basename(a.salida + ".png"),
                         "coche": os.path.basename(a.salida + "_coche.png")}
    with open(a.salida + ".json", "w", encoding="utf-8") as f:
        json.dump(ficha, f, ensure_ascii=False, indent=2)
    c = ficha["coche"]
    print(f"Lienzo {LIENZO_W}×{LIENZO_H}: coche {c['w']}×{c['h']} en ({c['x']}, {c['y']}); "
          f"huecos rellenados: {ficha['huecos_rellenados']}")


if __name__ == "__main__":
    main()
