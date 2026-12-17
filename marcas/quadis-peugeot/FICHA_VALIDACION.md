# Ficha de validación · brand pack Peugeot (QUADIS) · v0.2 · 3-12-2026

**Para:** Enric (diseño) y Marc (criterio). **Logo de concesión:** por defecto los anuncios no lo llevan (Enric, 3-12; Marc solo tiene que darlo por bueno). Si el brief lo pide o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails), la Mesa lo activa en el encargo y sale el de la concesión real (los 25 logos están en `marcas/concesiones/`).

Este brand pack es lo que usa el motor de AI Creatives para montar las piezas de los encargos de la Mesa (tipografía, colores, logos y reglas). Lo ha montado sb a partir del material de Drive «Material cliente» y de los Learnings de Monday, y el 3-12 se ha revisado con las respuestas de Enric. **No se usa en producción hasta que Enric lo valide** (campo `validated` del JSON vacío). Las muestras de abajo son un montaje de estilo con cifras inventadas y un coche de mentira: lo que hay que mirar es logos, tipografía, colores y chip.

## Muestras del motor

| Tema oscuro | Tema claro |
|---|---|
| ![oscuro](muestra_oscuro.png) | ![claro](muestra_claro.png) |

## De dónde sale cada cosa

- Logo: Drive › Logos › Marcas › Peugeot › peugeot-logo.svg (escudo 2021). La versión para fondo oscuro la ha derivado sb invirtiendo el SVG
- Tipografías: Drive › Tipografias › Peugeot (Peugeot New Light/Regular/Bold/Black, OTF)
- Colores: solo negro, blanco y grises; la única guía en Drive es «NORMAS GRÁFICAS RED» de 2012 (identidad anterior): no sirve para colores ni logo
- Reglas: Learnings Peugeot (Monday)
- Logos de concesión: Drive › Logos › Concesiones (SVG), solo para los briefs que lo pidan

## Respuestas de Enric (3-12)

- [x] Temas según la foto: oscuro si la foto es oscura, claro si es clara. Si aun así el texto no se lee, degradado negro o blanco a transparente detrás del texto (el motor ya lo pone)
- [x] Tipografías: bien
- [x] Chip de oferta: bien
- [x] Tamaños: bien, salvo el logo de concesión, como en las demás
- [x] Regla de foto: bien
- [x] Logo de marca: casi nunca se añade el escudo Peugeot, salvo que lo pida el brief o venga en la campaña de referencia (como en Auto 95). Mejor quitarlo por defecto. Hecho: las muestras salen sin escudo y la Mesa lo deja como casilla desmarcada
- [x] Escudo blanco: se usa poco; si viene en el brief o en la referencia, se replica su tamaño manteniendo la proporción
- [x] Manual 2021: no lo tenemos

## Decisiones tomadas por sb (a confirmar)

- [ ] Tema oscuro: fondo negro, texto blanco, chip blanco con texto negro; escudo blanco (derivado por sb) solo cuando se pida
- [ ] Tema claro: fondo blanco, texto negro, chip negro con texto blanco; escudo negro solo cuando se pida
- [ ] Titulares en Peugeot New Bold; precio en Peugeot New Black
- [x] «Desde» delante del precio en VN y «por» en VO (Enric, 3-12). Naming: Marc

## Preguntas abiertas

- [ ] Manual Peugeot 2021: pedirlo o buscarlo online
- [ ] Color de acento por si hace falta: buscarlo en campañas oficiales de Peugeot
- [x] Logo de concesión solo si lo pide el brief o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails). Enric (3-12): «es un sí a todo»; Marc lo confirma formalmente
- [ ] Marc: validar reglas y naming

## Cómo validar

Marcar las casillas que estén bien y anotar al lado lo que haya que cambiar (o decírselo a Josu). Cuando todo esté bien, sb pone la fecha en `validated` y el pack pasa a usarse en los encargos. Los cambios de criterio (naming, precio) los decide Marc y quedan en la KB.

Archivo: `marcas/quadis-peugeot/brand_pack.json` · logos en `marcas/quadis-peugeot/kit_src/` · las fuentes con licencia no están en el repositorio (viven en Drive y en el kit de encargos).
