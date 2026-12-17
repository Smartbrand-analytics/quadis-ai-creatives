#!/usr/bin/env python3
"""Logo de concesión que solo existe en PNG (Munich y Ducati: en Drive no hay vector; Enric, 3-12: «si no están, tiramos de PNG»)
→ SVG con el PNG dentro, que el motor usa igual que los vectoriales. Recorta el aire, y pinta el logo de un color plano
conservando la transparencia (así salen la versión blanca y la negra a partir de una sola).

Uso: python3 -I png_a_svg.py <entrada.png> <color #RRGGBB> <salida.svg>
"""
import base64
import io
import sys

from PIL import Image

entrada, color, salida = sys.argv[1:4]
im = Image.open(entrada).convert("RGBA")
alfa = im.getchannel("A")
if alfa.getextrema() == (255, 255):  # sin transparencia: la saca del brillo (logo oscuro sobre blanco)
    alfa = Image.eval(im.convert("L"), lambda v: 255 - v)
caja = alfa.point(lambda v: 255 if v > 8 else 0).getbbox()
alfa = alfa.crop(caja)
r, g, b = (int(color[i:i + 2], 16) for i in (1, 3, 5))
plano = Image.new("RGBA", alfa.size, (r, g, b, 255))
plano.putalpha(alfa)
buf = io.BytesIO()
plano.save(buf, "PNG", optimize=True)
w, h = plano.size
datos = base64.b64encode(buf.getvalue()).decode()
with open(salida, "w", encoding="utf-8") as f:
    f.write(f'<svg xmlns="http://www.w3.org/2000/svg" xmlns:xlink="http://www.w3.org/1999/xlink" width="{w}" height="{h}" viewBox="0 0 {w} {h}">'
            f'<image width="{w}" height="{h}" href="data:image/png;base64,{datos}" xlink:href="data:image/png;base64,{datos}"/></svg>\n')
print(salida, w, h)
