# Ficha de validación · brand pack BYD (QUADIS) · v0.2 · 3-12-2026

**Para:** Enric (diseño) y Marc (criterio). **Logo de concesión:** por defecto los anuncios no lo llevan (Enric, 3-12; Marc solo tiene que darlo por bueno). Si el brief lo pide o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails), la Mesa lo activa en el encargo y sale el de la concesión real (los 25 logos están en `marcas/concesiones/`).

Este brand pack es lo que usa el motor de AI Creatives para montar las piezas de los encargos de la Mesa (tipografía, colores, logos y reglas). Lo ha montado sb a partir del material de Drive «Material cliente» y de los Learnings de Monday, y el 3-12 se ha revisado con las respuestas y las fuentes de Enric. **No se usa en producción hasta que Enric lo valide** (campo `validated` del JSON vacío). Las muestras de abajo son un montaje de estilo con cifras inventadas y un coche de mentira: lo que hay que mirar es logos, tipografía, colores y chip.

## Muestras del motor

| Tema oscuro | Tema claro |
|---|---|
| ![oscuro](muestra_oscuro.png) | ![claro](muestra_claro.png) |

## De dónde sale cada cosa

- Logo: Drive › Logos › Marcas › BYD › Logo.pdf (vector; versiones gris, rojo y blanco recortadas por sb)
- Colores: «Guía identidad visual BYD» (BYD España 2026, circular DMK 41/2026): secundarios #18193F, #4F9EDD, #80C9FF, #B9F6FC y grises #4E5356, #7A8080, #D4D8DB, #EFEFEF; «Dealership Visual Identity 2022»: gris #686D71 (Cool Gray 11 C) y rojo #D70C19 (199 C)
- Tipografías: fuentes que pasó Enric el 3-12. Cuerpo en SF Pro Display (Regular y Bold), como pide la guía 2026. Titulares, precio y chip en DIN Condensed Bold, de momento: de DIN 2014 solo venía la Extra Bold Italic, y DIN Black no tiene el signo €
- Reglas: guía 2026 (jerarquía del logo: blanco por defecto, gris en fondos muy claros, rojo solo Grupo) y Learnings BYD (Monday)
- Logos de concesión: Drive › Logos › Concesiones (SVG), solo para los briefs que lo pidan

## Respuestas de Enric (3-12)

- [x] Colores: bien, pero la foto manda: el fondo se elige según la foto y el color del coche
- [x] Rojo: solo contraste puntual o CTA, y en la práctica casi no se usa
- [x] Chip: bien
- [x] Tamaños: bien, salvo el logo de concesión
- [x] Reglas de foto: bien
- [x] Fondo oscuro: se usa poco; cuando haga falta, mejor azul noche que gris oscuro, según el color del coche
- [x] Logo de concesión: fuera por defecto (regla general)
- [x] Logo de marca: en BYD no siempre va, lo decide el brief. El motor aún lo pone siempre: poder quitarlo es un cambio pendiente del motor
- [x] Maquetación, tamaños y distintivos (precio tachado, descuento, sellos DGT) cambian según la campaña y el brief
- [x] Fuentes: nos ha pasado DIN 2014 y SF Pro, que sb tiene por DeA, no por BYD

## Decisiones tomadas por sb (a confirmar)

- [ ] Titulares, precio y chip en DIN Condensed Bold hasta tener DIN 2014 Bold recta
- [ ] Tema claro como principal: fondo blanco, texto gris oscuro #4E5356, titular azul noche, chip azul medio #4F9EDD con texto blanco, logo BYD gris
- [ ] Tema oscuro (poco uso): fondo azul noche #18193F, texto blanco, chip azul claro #80C9FF con texto azul noche, logo BYD blanco
- [ ] Nombre del modelo en texto hasta tener los logotipos de modelo
- [x] «Desde» delante del precio en VN y «por» en VO (Enric, 3-12). Naming: Marc

## Preguntas abiertas

- [x] Fuentes: se pueden usar las que pasó Enric («que tire con esas», 3-12). Enric pedirá si BYD tiene más fuentes oficiales, también para el naming de los modelos
- [x] DIN Condensed Bold vale por ahora (Enric, 3-12). A veces usan también Montserrat, y la fuente que pasó el cliente (Drive › Tipografias › BYD: Source Sans Pro, libre) también podría valer
- [ ] Logotipos de modelo: sacarlos de la web o de la documentación de BYD, o pedirlos a BYD (en Drive está «Logos modelos BYD.ai»)
- [x] Logo de concesión a 0,63 del alto del logo BYD, a su derecha, separación 0,47 (captura de Enric de WOW Days, 3-12)
- [x] Logo de concesión solo si lo pide el brief o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails). Enric (3-12): «es un sí a todo»; Marc lo confirma formalmente
- [ ] Marc: validar reglas y naming

## Cómo validar

Marcar las casillas que estén bien y anotar al lado lo que haya que cambiar (o decírselo a Josu). Cuando todo esté bien, sb pone la fecha en `validated` y el pack pasa a usarse en los encargos. Los cambios de criterio (naming, precio) los decide Marc y quedan en la KB.

Archivo: `marcas/quadis-byd/brand_pack.json` · logos en `marcas/quadis-byd/kit_src/` · las fuentes con licencia no están en el repositorio (viven en Drive y en el kit de encargos).
