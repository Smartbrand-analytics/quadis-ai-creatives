# Encargos de diseño de la Mesa · manual de la sesión que los atiende


La Mesa de montaje (https://claude.ai/artifact/PRyPJ2N8KxP41H8HFoknZV) guarda cada encargo en su almacén, colección `encargos`, documento `<itemId>`, y dispara la tarea programada «QUADIS Mesa · encargos de diseño». Cada disparo abre una sesión nueva que sigue este manual. También hay una pasada cada hora en horario laboral, por si un disparo no llega.

Reglas que no se saltan:
- Solo Magnific, la Mesa y Bunny (carpeta de lienzos). **No se escribe en Monday ni se toca Meta.** El equipo revisa las piezas en la Mesa.
- Créditos: como mucho `tope_creditos` del encargo (1.000 por defecto). Si una repetición lo superaría, no se repite.
- El coche no se inventa: método coche fijo (skill quadis-fondos-magnific-json) con `scripts/fondos/`. Una escena que no pasa la verificación no se compone.
- Ningún texto lo dibuja la IA: los textos de la pieza son los del encargo (`textos`), validados por la Mesa contra el brief.

## 0. Preparar la sesión (una vez por sesión)

Todo lo que hace falta está en el **kit de encargos**, un artefacto privado: https://claude.ai/artifact/2jH3qoHLntGP8xEtczQAYj (se publica desde el repositorio `quadis-ai-creatives`, rama `main`; la sesión no necesita el repositorio).

1. Artifact `read` del kit con `paths`: `docs/ENCARGOS_DISENO.md`, `marcas/README.md`, `scripts/fondos/encargo.py`, `scripts/fondos/preparar_lienzo.py`, `scripts/fondos/integrar_coche.py`, `scripts/fondos/prompt_coche_fijo.py`, `scripts/fondos/plantilla_kia.py`, `motor/motor.py`, `motor/patterns.py`, `motor/brand_pack.schema.json`, `motor/campaign.schema.json`. Y, por cada encargo, su brand pack (campo `brand_pack` del encargo, p. ej. `quadis-vw`, `quadis-byd`, `quadis-peugeot`, `quadis-audi`, `quadis-kia`): `marcas/<brand_pack>/brand_pack.json` y todos los archivos que lista su `kit.files` (logos SVG y fuentes): los de la marca están en `marcas/<brand_pack>/kit_src/` y los logos de concesión, comunes a todos los packs, en `marcas/concesiones/` (índice en `marcas/concesiones/concesiones.json`). Sin `out_dir`: se guardan en la carpeta del artefacto de la sesión con su ruta; esa carpeta es `$KIT` (la raíz que contiene `scripts/`, `marcas/` y `motor/`).
2. Fuentes: ya están en el kit, dentro de `marcas/<brand_pack>/kit_src/` (`.otf`/`.ttf`; tienen licencia de QUADIS o de la marca y no salen de la sesión). Si un archivo de `kit.files` no está en el kit, el encargo termina en «error» con el motivo. Un brand pack con `validated` vacío es un borrador: se usa igual (las piezas van a revisión en la Mesa), pero el aviso «brand pack sin validar por diseño» se añade al campo `notas` del encargo.
3. `pip install -q opencv-python-headless numpy pillow fonttools jsonschema playwright`.

En los pasos siguientes, `scripts/fondos/encargo.py` es `python3 $KIT/scripts/fondos/encargo.py`. El motor de composición sale de `$KIT/motor/` (no hace falta el plugin).

## 1. Elegir el encargo

ArtifactData `list` de la colección `encargos` en la Mesa. Si el disparo trae un `item_id`, ese; si no, todos los que estén en `estado: "pedido"`, del más antiguo al más nuevo. Si no hay ninguno, terminar sin hacer nada.

Por cada encargo: ArtifactData `update` de `encargos/<itemId>` con `estado: "en_curso"`, `inicio: <ahora ISO>` y `if_version` = la `version` leída (todas las escrituras del almacén van con la versión que se acaba de leer; si falla por versión, releer y repetir). Carpeta de trabajo: `$SCRATCH/encargo_<itemId>_<ronda>/`; guardar en ella el documento como `encargo.json`.

## 2. Foto del coche → recorte de Magnific

1. Bajar la foto: Artifact `read` con `url` de la Mesa y `path: <coche.asset>`; renombrarla a `<dir>/foto.<ext>`.
2. `python3 $KIT/scripts/fondos/encargo.py foto <dir>` → URL pública en `foto_url.txt`.
3. Magnific `creations_upload_image` con esa URL y `folderReference` del proyecto «QUADIS · Mesa · creatividades» (`858d95cc-3640-4d59-830f-2d403836c89d`).
4. `images_remove_background` (3 créditos) → `creations_wait` → bajar `url` a `<dir>/recorte.png`.

## 3. Lienzo y prompts

```bash
python3 $KIT/scripts/fondos/encargo.py lienzo <dir>     # lienzo con marco rojo + URL en lienzo_url.txt
python3 $KIT/scripts/fondos/encargo.py prompts <dir>    # prompts.json: modelo, parámetros y coste por escena
```

Magnific `creations_upload_image` con la URL de `lienzo_url.txt` (mismo proyecto) → identificador del lienzo. Si `prompts.json` dice `dentro_del_tope: false`, quitar escenas del final hasta que quepa y anotarlo.

## 4. Generar los fondos

Por cada escena de `prompts.json`: `images_generate` con todos los campos de `images_generate` (modo, resolución, tamaño o proporción, `extraSettings`, `count: 1`, prompt), `references: [{type: "image", identifier: <lienzo>}]` y `folderReference` del proyecto. Lanzar todas y esperar con `creations_wait` (hasta 8 a la vez). Bajar cada `url` a `<dir>/generadas/<escena>.png`. Apuntar el identificador de Magnific de cada escena.

## 5. Integrar y verificar

```bash
python3 $KIT/scripts/fondos/encargo.py integrar <dir>
```

Cada escena que no pase (desvío, tamaño, coche irreconocible, marco) se repite **una vez** con otra semilla si cabe en el tope; se vuelve a integrar. Si vuelve a fallar, queda fuera.

## 6. Componer

```bash
python3 $KIT/scripts/fondos/encargo.py componer <dir>
```

Compone las escenas que pasan con el brand pack del encargo (feed 4:5 + stories 9:16 por escena, patrón `hero_overlay`). Por defecto las piezas **no llevan logo de concesión** (Enric, 3-12). Solo si el encargo trae `logo_concesion: true` (el brief lo pide o son WOW Days y peticiones globales parecidas: PMax, Social, landing, emails; la Mesa marca la casilla sola si el brief habla de WOW Days), `componer` pone `quadis_<concesion>_blanco` como `logo2` del tema oscuro y `quadis_<concesion>_negro` del claro (`concesion` es la clave de `marcas/concesiones/concesiones.json`, p. ej. `marza`). El motor lo coloca a la derecha del logo de marca, en la misma línea y centrado, con las medidas de la captura de Enric (logo de marca a unos 80 px de alto en 1080, concesión a 0,63 y separación 0,47); sin logo de marca, en su sitio. Las 25 concesiones tienen logo (Munich y Ducati, de PNG). Si se pidió y la concesión no tiene logo, las piezas salen sin él y `resultado.json` trae `aviso_concesion`: ese aviso va a `notas` del encargo. El logo de marca va salvo que el encargo traiga `logo_marca: false` (si no lo trae, manda `rules.brand_logo_default` del pack: Peugeot, sin logo); sin él, `componer` quita `logo` de los temas y el motor compone sin logo de marca. **Kia no usa el motor**: `componer` lo detecta (`brand_pack: quadis-kia`) y compone cada escena con su plantilla fija, `scripts/fondos/plantilla_kia.py` (zonas de sus piezas reales), en 1:1 (lienzo `sq`) y 9:16. Textos de Kia en el encargo: `antetitulo` («Nuevo», fino), `titular` (modelo en negrita, «Kia Sportage.»), `subtitulo` (versión), `antes_precio` (texto propio delante del precio; si no hay, «Desde» o «Por» según `precio_prefijo`), `precio` + `precio_unidad`, `linea_precio` («En 48 meses.»), `precio_fino` y `legal`. El logo Kia va siempre; si el encargo pide logo de concesión, se avisa (la plantilla aún no lo lleva). `resultado.json` trae los avisos de cada pieza (título o legal que no caben) y la hoja de piezas queda en `<dir>/hoja_piezas.png`: mirarla antes de subir. Delante del precio va `textos.precio_prefijo` del encargo («desde» en vehículo nuevo, «por» en ocasión, o nada; si no viene, «desde»). `componer` escribe `resultado.json` con las piezas y su nombre del builder (`{itemId}_Estatica_{n}_{idioma}_{feed45|v916}.png`; Kia: `sq` en vez de `feed45`). Mirar la hoja de piezas antes de subir: texto completo, logo visible, coche entero. Si algo está mal, no se sube esa pieza y se dice por qué.

## 7. Entregar en la Mesa

1. Subir los PNG como assets de la Mesa: Artifact `publish` con `url` de la Mesa, `asset: true` y `file_paths` (hasta 25). Cada resultado trae su `id`.
2. ArtifactData `update` de `encargos/<itemId>`:
   - `estado: "listo"`, `fin: <ahora ISO>`, `creditos: <gastados>`;
   - `piezas: [{nombre, asset, formato, n, idioma, lienzo, escena, etiqueta_ia}]`;
   - `informe: {<escena>: {ok, fallos, desvio_px, delta_e, magnific_id}}`;
   - `notas`: una o dos frases en castellano llano (qué escenas salieron, cuáles se descartaron y por qué).
3. La Mesa importa las piezas a la ficha como «en revisión»; el equipo las aprueba o pide cambios allí.

Si algo falla y no se puede seguir: `update` con `estado: "error"`, `error: <qué ha pasado, en castellano llano>`, `creditos` gastados hasta ese momento. Nunca dejar un encargo en `en_curso`.
