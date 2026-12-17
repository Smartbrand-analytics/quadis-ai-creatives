# Ficha de validación · brand pack Audi (QUADIS) · v0.2 · 3-12-2026

**Para:** Enric (diseño) y Marc (criterio). **Logo de concesión:** por defecto los anuncios no lo llevan (Enric, 3-12; Marc solo tiene que darlo por bueno). Si el brief lo pide o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails), la Mesa lo activa en el encargo y sale el de la concesión real (los 25 logos están en `marcas/concesiones/`).

Este brand pack es lo que usa el motor de AI Creatives para montar las piezas de los encargos de la Mesa (tipografía, colores, logos y reglas). Lo ha montado sb a partir del material de Drive «Material cliente» y de los Learnings de Monday, y el 3-12 se ha revisado con las respuestas de Enric. **No se usa en producción hasta que Enric lo valide** (campo `validated` del JSON vacío). Las muestras de abajo son un montaje de estilo con cifras inventadas y un coche de mentira: lo que hay que mirar es logos, tipografía, colores y chip.

## Muestras del motor

| Tema oscuro | Tema claro |
|---|---|
| ![oscuro](muestra_oscuro.png) | ![claro](muestra_claro.png) |

## De dónde sale cada cosa

- Logo: Drive › Logos › Marcas › Audi › Audi.ai (anillos, vector; recorte y versión blanca por sb)
- Tipografías: Drive › Tipografias › Audi (Audi Type Normal/Bold, Audi Type Extended Normal/Bold, TTF 4.03)
- Colores y reglas: «Audi Guidelines» septiembre 2023 §1.3 color (#000000, #FFFFFF, grises #1A1A1A–#666666, rojo progresivo #F50537), §1.4 tipografía, §imagen; Learnings Audi (Monday)
- Logos de concesión: Drive › Logos › Concesiones (SVG), solo para los briefs que lo pidan

## Respuestas de Enric (3-12)

- [x] Colores según el fondo (oscuro o claro, según la foto): bien. Audi suele ser bastante restrictivo con sus guidelines
- [x] Audi Type según las guidelines: bien
- [x] Rojo progresivo: es el acento de Audi; por norma no se usa, solo si aplica en algún caso
- [x] Logo de concesión: solo en casos concretos que vengan en el brief, como en los WOW Days
- [x] Tamaños: bien, salvo el logo de concesión, como en todas
- [x] Reglas de foto: bien
- [x] Anillos: la colocación de la muestra es habitual en sus campañas oficiales. Hay un documento de Audi que fija su posición y cuándo pueden ir cortados

## Decisiones tomadas por sb (a confirmar)

- [ ] Tema oscuro: fondo negro, texto blanco, chip blanco con texto negro, anillos blancos
- [ ] Tema claro: fondo blanco, texto negro, chip negro con texto blanco, anillos negros
- [ ] Titulares en Audi Type Extended Bold; cuerpo en Audi Type Normal; alineado a la izquierda
- [ ] Anillos nunca recortados más de la mitad del primero; fondos reales nunca de noche
- [x] «Desde» delante del precio en VN y «por» en VO (Enric, 3-12). Naming: Marc

## Preguntas abiertas

- [ ] Buscar en los documentos compartidos de Audi (Drive › Guidelines › Audi) el que fija la posición de los anillos y cuándo se pueden cortar
- [ ] Espacio de protección de los anillos: si lo hay, está en esos documentos; probablemente igual al tamaño de los propios aros
- [x] Logo de concesión solo si lo pide el brief o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails). Enric (3-12): «es un sí a todo»; Marc lo confirma formalmente
- [ ] Marc: validar reglas y naming

## Cómo validar

Marcar las casillas que estén bien y anotar al lado lo que haya que cambiar (o decírselo a Josu). Cuando todo esté bien, sb pone la fecha en `validated` y el pack pasa a usarse en los encargos. Los cambios de criterio (naming, precio) los decide Marc y quedan en la KB.

Archivo: `marcas/quadis-audi/brand_pack.json` · logos en `marcas/quadis-audi/kit_src/` · las fuentes con licencia no están en el repositorio (viven en Drive y en el kit de encargos).
