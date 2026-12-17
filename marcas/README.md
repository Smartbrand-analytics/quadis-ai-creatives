# Brand packs de QUADIS (AI Creatives)

Un brand pack por marca: tipografía, colores, logos (marca y concesión) y reglas que usa el motor de composición de ai-creatives (`motor/`) para montar las piezas de los encargos de la Mesa. Esquema: `motor/brand_pack.schema.json`. Un pack solo se usa en producción cuando `validated` lleva fecha (lo valida Enric; el criterio, Marc).

| Pack | Marca | Concesión habitual | Versión | Estado | Ficha |
|---|---|---|---|---|---|
| `quadis-vw` | Volkswagen (y VW Comerciales) | QUADIS Motorsol y otras | 0.3 | borrador revisado con Enric (3-12) | `quadis-vw/FICHA_VALIDACION.md` |
| `quadis-byd` | BYD | QUADIS Dream | 0.2 | borrador revisado con Enric (3-12); fuentes SF Pro y DIN | `quadis-byd/FICHA_VALIDACION.md` |
| `quadis-peugeot` | Peugeot | QUADIS Auto 95 | 0.2 | revisado con Enric (3-12); sin escudo por defecto; sin manual 2021 | `quadis-peugeot/FICHA_VALIDACION.md` |
| `quadis-audi` | Audi | QUADIS Motorsol | 0.2 | revisado con Enric (3-12); falta el documento de los anillos | `quadis-audi/FICHA_VALIDACION.md` |
| `quadis-kia` | Kia | QUADIS ARmotors | 0.2 | diseño automático con su **plantilla fija** (`scripts/fondos/plantilla_kia.py`, 3-12), no con el motor común; 1:1 y 9:16 | `quadis-kia/FICHA_VALIDACION.md` |

La Mesa elige el pack por la marca del ítem (`BRAND_PACKS` en `panel/index.html`) y pasa la concesión en el encargo (`CONCESIONES`: etiqueta «Concesión» de Monday o cuenta elegida → clave). El logo de concesión solo se pone si se marca la casilla del encargo (`logo_concesion`). Las demás marcas se hacen por demanda, con el mismo método.

## Logos de concesión (`concesiones/`)
Todos los packs llevan los mismos logos de concesión, en `marcas/concesiones/quadis-<clave>-blanco.svg` y `-negro.svg` (25 concesiones; índice con nombre, etiquetas de Monday y cuentas en `concesiones.json`). Salen de Drive «Material cliente › Logos › Concesiones › <concesión> › RGB › SVG», versión horizontal (`RGB-H Pos` = negro, `RGB-H Neg` = blanco), limpiados y recortados con `concesiones/medir_svg.js` (mide el dibujo con Playwright) y `concesiones/limpiar_svg.py` (quita el grupo «Fondo» y los rectángulos de fondo de Illustrator y ajusta el `viewBox` al dibujo). Casos: EBRO es apilado (EBRO sobre QUADIS); smart es vertical y solo existe en PDF (la versión blanca la derivó sb); Mitsubishi venía con Pos/Neg cruzados en Drive; Empresas, Rent a Car, Moto Store, Seguros y Select llevan el nombre en naranja QUADIS en las dos versiones. **Sin vector en Drive** (solo PNG): Munich (BMW, MINI, Motorrad) y Ducati Barcelona. Enric (3-12): si no hay vector, PNG. Desde el 3-12 son SVG con el PNG dentro (`concesiones/png_a_svg.py`: recorta el aire y pinta la versión blanca y la negra a partir de una); se ven bien al tamaño de un logo de concesión. Pendiente de Enric: confirmar que VOGE va con el logo de Moto Store.

**Por defecto los anuncios no llevan logo de concesión** (Enric, 3-12: solo cuando el brief lo pide, como en los WOW Days; falta que lo confirme Marc). Por eso los temas de los packs no traen `logo2`. Cómo se pone cuando hace falta: la Mesa escribe en el encargo `concesion` (clave), `concesion_nombre` y `logo_concesion: true`; `scripts/fondos/encargo.py componer` pone `logo2 = quadis_<clave>_blanco` en el tema oscuro y `_negro` en el claro. Pendiente del motor: hoy coloca el `logo2` pequeño arriba a la derecha, no junto al logo de marca y al tamaño de los WOW Days. Para añadir una concesión: bajar sus dos SVG horizontales, limpiarlos, añadirla a `CONCESIONES` de `marcas/gen_packs.py`, regenerar los packs (se reescribe `concesiones.json` y se imprime el mapa `CONCESIONES` para la Mesa) y republicar el kit.

## Qué hay en cada carpeta
- `brand_pack.json` · el pack. `source_manual` dice de dónde sale cada dato; `pending`, lo que falta por decidir.
- `kit_src/` · logos de la marca en SVG, ya recortados y limpios (los de concesión están en `marcas/concesiones/`). **Las fuentes no están en el repositorio** (`.gitignore`: tienen licencia de QUADIS o de la marca): viven en Drive «Material cliente › Tipografias» y se publican, fuera del repositorio, como archivos del kit de encargos (artefacto privado), que es de donde las lee la sesión que atiende los encargos.
- `muestra_oscuro.png` y `muestra_claro.png` · montaje de estilo del motor (cifras inventadas, coche de mentira) para la ficha. Kia: `muestra_1x1.png` y `muestra_9x16.png`, de su plantilla fija (`scripts/fondos/plantilla_kia.py`).
- `FICHA_VALIDACION.md` · una página para Enric: fuentes, respuestas suyas ya aplicadas, decisiones tomadas y preguntas abiertas, con casillas. La versión web (`marcas/validacion.html`, artefacto https://claude.ai/artifact/96uHDruimyvUYCmHLkercv) se genera con `python3 marcas/gen_validacion.py` a partir de las fichas y los packs.

## Cómo se hizo (y cómo añadir una marca)
1. Material de Enric en Drive «Material cliente»: `Logos/Marcas/<marca>` (mejor SVG; los `.ai`/`.pdf` se convierten con `pdftocairo -svg` y se recortan por `viewBox`), `Tipografias/<marca>`, `Guidelines/<marca>` y `Logos/Concesiones/<concesión>`.
2. Reglas: doc de Learnings de la marca en Monday (Holy Grail §3) y la guía de la marca si la hay.
3. Escribir el pack con la plantilla de los existentes (mismos tamaños de tipografía; cambian familia, pesos, paleta, temas y reglas) y validarlo: `python3 -c "import json,jsonschema; jsonschema.validate(json.load(open('marcas/<pack>/brand_pack.json')), json.load(open('motor/brand_pack.schema.json')))"`.
4. Probarlo con el motor: copiar las fuentes a `kit_src/`, `AIC_ROOT=<carpeta de trabajo> python3 motor/motor.py setup marcas/<pack>/brand_pack.json` y un `build` con una campaña de muestra. Guardar las muestras y escribir la ficha.
5. Republicar el kit de encargos (pack, `kit_src/` y fuentes) y añadir la marca a `BRAND_PACKS` en la Mesa. Los packs se generan con `python3 marcas/gen_packs.py` desde la raíz del repositorio (escribe los cinco `brand_pack.json` y `concesiones/concesiones.json`, e imprime el mapa `CONCESIONES` para la Mesa).

## Reglas comunes (Enric, 2-12 y 3-12-2026)
- Logo de concesión: fuera por defecto; solo si el brief lo pide. Entonces, primero la marca y después la concesión, en la misma línea y centrados en vertical, con las medidas de la captura de Enric (WOW Days VW Motorsol, 3-12): logo de marca de unos 80 px de alto visible en 1080 (`brand_height_w` 0,074; si el del tema es mayor, el motor lo baja), concesión a 0,63 de ese alto (`height_ratio`) y separación 0,47 (`gap_ratio`). Muestra: `quadis-vw/muestra_concesion.png`.
- Logo de marca: en VW, Audi y Kia normalmente sí; en BYD lo decide el brief; en Peugeot, por defecto no (`rules.brand_logo_default: false`). La Mesa tiene una casilla en cada encargo (`logo_marca`) y el motor compone sin logo de marca si el tema no trae `logo` (cambio propio de QUADIS en `motor/`, ver `motor/README.md`).
- Temas según la foto (oscuro o claro). Si el texto no se lee, degradado del color del fondo a transparente detrás del texto (lo pone el patrón `hero_overlay`).
- Kia no usa la maqueta común: zonas fijas de H1–H4, precio y legal según sus PSD (Drive, carpeta de PSD de ARmotors). Desde el 3-12 se compone con su plantilla fija, `scripts/fondos/plantilla_kia.py`, medida en las piezas reales del Sportage y del Seltos.
- Maquetación, tamaños y distintivos (precio tachado, descuento, sellos DGT) cambian según la campaña y el brief: el pack es la base.
- Precio: «desde» en vehículo nuevo, «por» en ocasión, según el brief (en la Mesa, «Delante del precio»).
