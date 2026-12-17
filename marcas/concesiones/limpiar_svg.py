# Limpia los SVG de concesión descargados de Drive: quita fondos y restos de Illustrator, recorta el viewBox
# al recuadro medido (conc_bbox.json) y los guarda como marcas/concesiones/quadis-<slug>-<color>.svg
import json, re, sys, os
S = sys.argv[1]; dst = sys.argv[2]
bb = json.load(open(f'{S}/conc_bbox.json'))
renombres = {'leonauto-01.svg': 'leonauto', 'leonauto-04.svg': 'leonauto'}
saltar = {'leonauto-02.svg', 'leonauto-03.svg'}
hechos = []
for f, m in sorted(bb.items()):
    if f in saltar: continue
    slug = renombres.get(f) or f.rsplit('-', 1)[0]
    blanco = any(x == 'rgb(255, 255, 255)' for x in m['fills'])
    negro = any(x in ('rgb(0, 0, 0)', 'rgb(1, 2, 2)', 'rgb(35, 25, 22)') for x in m['fills'])
    color = 'blanco' if blanco and not negro else 'negro'
    s = open(f'{S}/concesiones/{f}', encoding='utf-8').read()
    s = re.sub(r'<!--.*?-->', '', s, flags=re.S)
    s = re.sub(r'<!DOCTYPE.*?\]>', '', s, flags=re.S)
    s = re.sub(r'<i:pgf.*?</i:pgf>', '', s, flags=re.S)
    s = re.sub(r'<metadata>.*?</metadata>', '', s, flags=re.S)
    s = re.sub(r'<g id="Fondo"[^>]*>.*?</g>', '', s, flags=re.S)
    vbw = m['vb'][2]
    def rect(mo):
        w = float(re.search(r'width="([\d.]+)"', mo.group(0)).group(1))
        return '' if w >= 0.8 * vbw else mo.group(0)
    s = re.sub(r'<rect[^>]*/>', rect, s)
    x, y, w, h = [round(v, 2) for v in m['bbox']]
    s = re.sub(r'viewBox="[^"]*"', f'viewBox="{x} {y} {w} {h}"', s, count=1)
    s = re.sub(r'\s*style="enable-background:[^"]*"', '', s, count=1)
    s = re.sub(r'\s*x="0px"\s*y="0px"', '', s, count=1)
    s = re.sub(r'\s*xmlns:i="[^"]*"', '', s)
    s = re.sub(r'<svg ', f'<svg width="{w}" height="{h}" ', s, count=1)
    s = re.sub(r'\n\s*\n', '\n', s)
    out = f'{dst}/quadis-{slug}-{color}.svg'
    open(out, 'w', encoding='utf-8').write(s.strip() + '\n')
    hechos.append((f, os.path.basename(out), len(s)))
for h in hechos: print(*h)
