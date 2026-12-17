# QUADIS AI Creatives · diseño automático de piezas para los anuncios de QUADIS

Proyecto interno de Smartbrand (sb). Criterios de diseño: Enric (Head of Experience Design); criterio de paid: Marc. Desarrollo: Josu. Cliente: Quadis.

## Qué es
Las piezas que encarga la **Mesa de montaje** (repositorio `quadis-social-ads`) con «Las hace Claude»: fondos con el coche fijo en Magnific (`scripts/fondos/`), brand packs por marca (`marcas/`) y el motor de composición de ai-creatives (`motor/`, copia del plugin). Los atiende la tarea programada «QUADIS Mesa · encargos de diseño», que no usa este repositorio: lee el **kit de encargos** (artefacto privado https://claude.ai/artifact/2jH3qoHLntGP8xEtczQAYj), que se publica desde aquí.

## Al empezar una sesión
1. Leer `docs/ESTADO.md` y la última entrada de `docs/BITACORA.md`. Trabajar en una rama de la sesión y juntarla a `main` al cerrar.
2. Quien escribe suele ser Josu. Enric valida diseño; Marc, criterio.
3. Al terminar: actualizar `docs/ESTADO.md` (fecha real en la cabecera), la bitácora, el ítem de Monday «AI Creatives (diseño automático desde la Mesa) // QUADIS» (Portfolio 18402480506, ítem 13819493065) si cambia algún módulo, commit y juntar a `main`.

## Reglas
- **El contrato con la Mesa es `docs/CONTRATO_ENCARGOS.md`** (copia idéntica en `quadis-social-ads`). Si cambia, cambia en los dos repositorios y se apunta la fecha.
- **Cada cambio en `scripts/fondos/`, `marcas/`, `motor/` o `docs/ENCARGOS_DISENO.md` se republica en el kit de encargos** (artefacto). Si no, la tarea sigue con la versión vieja.
- La tarea no escribe en Monday ni toca Meta. Solo Magnific, el almacén y los assets de la Mesa y la carpeta de lienzos de Bunny.
- El coche no se inventa (método coche fijo). Ningún texto lo dibuja la IA.
- Un brand pack solo se usa como validado cuando `validated` lleva fecha (Enric). Las fuentes con licencia no van al repositorio: van en el kit.
- Secretos: nunca en el repo. Bunny como secretos de red (`storage.bunnycdn.com`, `api.bunny.net`).
- Pruebas: `python3 tests/test_integrar_coche.py`.
- Idioma de todo: castellano.

## Estructura
- `scripts/fondos/` encargo, lienzo, prompts, integración y verificación del coche, plantilla fija de Kia · `marcas/` brand packs, logos de concesión, fichas de validación y generadores · `motor/` motor de composición (copia del plugin ai-creatives) · `docs/` estado, bitácora, manual de la tarea (`ENCARGOS_DISENO.md`), contrato, mapa (`AI_CREATIVES_MAPA.md`), entradas de diseño · `tests/`.
