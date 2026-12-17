# Ficha de validación · brand pack Kia (QUADIS) · v0.2 · 3-12-2026

**Para:** Enric (diseño) y Marc (criterio). **Logo de concesión:** por defecto los anuncios no lo llevan (Enric, 3-12; Marc solo tiene que darlo por bueno). Si el brief lo pide o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails), la Mesa lo activa en el encargo y sale el de la concesión real (los 25 logos están en `marcas/concesiones/`).

Este brand pack es lo que usa el motor de AI Creatives para montar las piezas de los encargos de la Mesa (tipografía, colores, logos y reglas). Lo ha montado sb a partir del material de Drive «Material cliente» y de los Learnings de Monday, y el 3-12 se ha revisado con las respuestas de Enric. **No se usa en producción hasta que Enric lo valide** (campo `validated` del JSON vacío). **Kia no usa el motor común**: desde el 3-12 tiene su plantilla fija (`scripts/fondos/plantilla_kia.py`), medida píxel a píxel en las piezas reales. Las muestras de abajo son esa plantilla con los textos del Sportage sobre un fondo de estudio de prueba (sin coche).

## Muestras de la plantilla Kia

| 1:1 | Reel 9:16 |
|---|---|
| ![1:1](muestra_1x1.png) | ![9:16](muestra_9x16.png) |

## De dónde sale cada cosa

- Logo: Drive › Logos › Marcas › Kia › Kia Motors New 2021.ai (logotipo 2021, vector; versión blanca por sb)
- Tipografías: Drive › Tipografias › Kia › OTF (Kia Signature Light/Regular/Bold)
- Colores: negro medianoche #05141F y blanco de la identidad 2021 (código habitual, por confirmar); grises aproximados. La única guía en Drive es la de publicidad de concesionarios de 2019 (identidad anterior) y remite al Global Communication Manual
- Reglas: no hay doc de Learnings Kia en Monday; las de la guía 2019 (caja de precio, legal en Kia Medium) se anotan como referencia
- Logos de concesión: Drive › Logos › Concesiones (SVG), solo para los briefs que lo pidan

## Respuestas de Enric (3-12)

- [x] **La distribución común no encaja en Kia.** Kia tiene zonas definidas que se replican siempre: misma ubicación de H1, H2, H3, H4, precio y legal, sin modificación posible. Hay que revisar sus PSD; no hay margen para proponer nada fuera de esa estructura. Hecho: plantilla fija de Kia (3-12)
- [x] Manual: el que hay en Drive (guía de publicidad de concesionarios 2019) es el último, así que vale ese
- [x] Kia Signature es la tipografía corporativa de todos los textos: unos en negrita y otros no

## Lo que ha visto sb en las piezas reales

- [x] PSD en Drive, en la carpeta de PSD de ARmotors; el más reciente es «20261112-QUADISARmotors-Kia Sportage desde 296.psd»
- [x] Maqueta del Sportage (1080×1080): arriba a la izquierda el titular en dos líneas («Nuevo» en fino y el modelo en negrita con punto final) y la versión en fino; arriba a la derecha la etiqueta AI y el distintivo DGT; abajo a la izquierda el logotipo Kia grande con el lema «Movement that inspires»; abajo a la derecha «Condúcelo desde:», el precio grande en negrita y «En 48 meses.»; una línea a todo el ancho y el legal justificado debajo
- [x] En 9:16 (Reel) es la misma composición que en 1:1, 181 px más abajo; por debajo, la foto se oscurece hasta casi negro
- [x] El Seltos (agosto) tiene la misma estructura con el título en una línea y algo más grande, «Desde» más grande y el precio en fino
- [x] Midiendo la plantilla contra las piezas: Sportage 1:1 y Reel, todas las zonas a 2-3 px; Seltos, a menos de 10 px (el título va a 90 px porque a 92 tocaría la etiqueta AI)

## Decisiones tomadas por sb (a confirmar)

- [ ] Plantilla fija de Kia en vez del motor común, con las zonas de las piezas reales; la Mesa ya encarga Kia en automático, en 1:1 y 9:16 (los formatos de sus piezas)
- [ ] Referencia: el Sportage de noviembre (el más reciente). El precio va en negrita salvo que el encargo pida fino (Seltos); «Desde» o «Por» solos van más grandes que un texto largo como «Condúcelo desde:»
- [ ] Título: en una línea si cabe sin tocar la etiqueta AI; si no, en dos («Nuevo» arriba)
- [ ] El coche se encuadra a unos 780 px de ancho entre la versión y el logo, como en las piezas
- [ ] Legal largo: baja hasta 14 px; si aun así pisa el título, se avisa para hacer una pieza de legal aparte, como en el Stonic
- [ ] El logo Kia va siempre; la plantilla aún no lleva logo de concesión ni distintivo DGT desde la Mesa
- [x] «Desde» delante del precio en VN y «por» en VO (Enric, 3-12). Naming: Marc

## Preguntas abiertas

- [ ] Enric: revisar la plantilla con un encargo real
- [ ] Enric: ¿dónde va el logo de concesión en Kia cuando el brief lo pida (WOW Days)?
- [ ] Enric: distintivo DGT (ECO, CERO…): ¿va siempre que el coche lo tenga? Si es así, la Mesa lo pedirá en el encargo
- [x] Logo de concesión solo si lo pide el brief o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails). Enric (3-12): «es un sí a todo»; Marc lo confirma formalmente
- [ ] Marc: validar reglas y naming; no hay Learnings Kia en Monday

## Cómo validar

Marcar las casillas que estén bien y anotar al lado lo que haya que cambiar (o decírselo a Josu). Cuando todo esté bien, sb pone la fecha en `validated` y el pack pasa a usarse en los encargos. Los cambios de criterio (naming, precio) los decide Marc y quedan en la KB.

Archivo: `marcas/quadis-kia/brand_pack.json` · logos en `marcas/quadis-kia/kit_src/` · las fuentes con licencia no están en el repositorio (viven en Drive y en el kit de encargos).
