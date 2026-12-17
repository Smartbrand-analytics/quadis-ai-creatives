# Ficha de validación · brand pack Volkswagen (QUADIS) · v0.3 · 3-12-2026

**Para:** Enric (diseño) y Marc (criterio). **Logo de concesión:** por defecto los anuncios no lo llevan (Enric, 3-12; Marc solo tiene que darlo por bueno). Si el brief lo pide o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails), la Mesa lo activa en el encargo y sale el de la concesión real (los 25 logos están en `marcas/concesiones/`).

Este brand pack es lo que usa el motor de AI Creatives para montar las piezas de los encargos de la Mesa (tipografía, colores, logos y reglas). Lo ha montado sb a partir del material de Drive «Material cliente» y de los Learnings de Monday, y el 3-12 se ha revisado con las respuestas de Enric. **No se usa en producción hasta que Enric lo valide** (campo `validated` del JSON vacío). Las muestras de abajo son un montaje de estilo con cifras inventadas y un coche de mentira: lo que hay que mirar es logos, tipografía, colores y chip.

## Muestras del motor

| Tema oscuro | Tema claro |
|---|---|
| ![oscuro](muestra_oscuro.png) | ![claro](muestra_claro.png) |

## De dónde sale cada cosa

- Logos: Drive › Material cliente › Logos › Marcas › Volkswagen › 02_Digital › 01_Regular (SVG DarkBlue y White, 2023)
- Tipografías: Drive › Tipografias › Volkswagen (VW Head Regular/Bold, VW Text Regular/Bold)
- Colores: «Guía Volkswagen para el entorno digital» §2.7 (white000 #FFFFFF, black000 #000000, blue200 #00B0F0, blue600 #001E50)
- Reglas: guía digital §2.4–2.7 y Learnings Volkswagen (Monday)
- Convivencia marca+concesión (solo si el brief la pide): WOW Days Marzá VW, Social › Estáticas › 01 (1080×1080)
- Logos de concesión: Drive › Logos › Concesiones (SVG)

## Respuestas de Enric (3-12)

- [x] Temas oscuro y claro: bien como concepto. La foto manda: cuando llena la pieza, el color del tema solo se ve en la banda de texto
- [x] VW Head Bold en titular y precio: bien
- [x] Azul claro: buen contraste
- [x] Chip de color: bien; lo habitual es azul claro con texto azul oscuro
- [x] Alto del logo VW: bien
- [x] Fotos oficiales (configurador para VN, foto de la concesión para VO): bien
- [x] Logo de concesión: fuera por defecto. Si un brief lo pide, junto al logo de marca como en los WOW Days y más grande (el que salía en la muestra era enano)
- [x] Precio: «desde» en vehículo nuevo; en vehículo de ocasión normalmente «por». Lo dice el brief. La Mesa ya deja elegir desde, por o nada
- [x] Maquetación, tamaños y distintivos (precio tachado, descuento, sellos DGT) cambian según la campaña y el brief: el pack es la base, no una plantilla cerrada
- [x] Logo de marca en VW: normalmente sí
- [x] Sobre «Letamendi, Mogalto»: eran nombres inventados por error en el borrador. Ya no están; la lista real de concesiones es la de `marcas/concesiones/concesiones.json`

## Decisiones tomadas por sb (a confirmar)

- [ ] Si el brief pide logo de concesión: primero la marca, después la concesión, en la misma línea y centrada, con las medidas de la captura de Enric: emblema de unos 80 px de alto visible en 1080, concesión a 0,63 de ese alto y separación 0,47 (medidas de la captura de Enric de WOW Days VW Motorsol). El motor ya lo hace así; muestra en `muestra_concesion.png`
- [ ] Tamaños mínimos de los logos (min_width_px)
- [ ] Azul claro solo para destacar: nunca de fondo ni en tramas (Learnings)

## Preguntas abiertas

- [x] Color de contraste para un segundo destacado o el CTA: naranja #EA7C00, aproximado (Enric, 3-12). Si hay código exacto, pasárnoslo
- [x] Tamaño del logo de concesión: unos 30 px de alto con el logo de marca a 45×45 px, ancho a proporción (Enric, 3-12). Con su captura de WOW Days (3-12) quedan: emblema de unos 80 px de alto visible en 1080, concesión a 0,63 de ese alto y separación 0,47 (medidas de la captura de Enric de WOW Days VW Motorsol). Sin concesión, el emblema VW sigue a unos 135 px
- [x] Munich y Ducati: no hay vector; se usan sus PNG de Drive (Enric, 3-12). Hecho: los dos ya tienen logo blanco y negro
- [x] Logo de concesión solo si lo pide el brief o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails). Enric (3-12): «es un sí a todo»; Marc lo confirma formalmente
- [x] Precio: «desde» en VN y «por» en VO (Enric, 3-12). Marc lo deja en la KB

## Cómo validar

Marcar las casillas que estén bien y anotar al lado lo que haya que cambiar (o decírselo a Josu). Cuando todo esté bien, sb pone la fecha en `validated` y el pack pasa a usarse en los encargos. Los cambios de criterio (naming, precio) los decide Marc y quedan en la KB.

Archivo: `marcas/quadis-vw/brand_pack.json` · logos en `marcas/quadis-vw/kit_src/` · las fuentes con licencia no están en el repositorio (viven en Drive y en el kit de encargos).
