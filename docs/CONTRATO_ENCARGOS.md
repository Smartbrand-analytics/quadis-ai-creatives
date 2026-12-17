# Contrato de encargos · Mesa de montaje ↔ AI Creatives

Escrito el 17-12-2026. Es lo único que une el repositorio del Ads Builder (`quadis-social-ads`, la Mesa) con el de AI Creatives (`quadis-ai-creatives`, la tarea que atiende los encargos). **Una copia en cada repositorio; si cambia, cambia en los dos y se apunta aquí la fecha.** Un cambio en un lado sin tocar el otro rompe los encargos.

## Dónde vive el encargo
- Almacén de la Mesa (artefacto https://claude.ai/artifact/PRyPJ2N8KxP41H8HFoknZV), colección `encargos`, documento `<item_id>` (el ítem de Monday). La Mesa lo escribe; la tarea lo lee y lo actualiza.
- La Mesa avisa a la tarea programada «QUADIS Mesa · encargos de diseño» (`trig_01CVECyV67c7ZLokyt1z6Ba9`) con `fire_trigger` y el texto `item_id: <id>`. Si no puede avisar, la tarea lo recoge en su pasada (cada 2 h laborables, de 10 a 18, lunes a viernes).
- La tarea no necesita ningún repositorio: lee el **kit de encargos** (artefacto privado https://claude.ai/artifact/2jH3qoHLntGP8xEtczQAYj), que se publica desde `quadis-ai-creatives`. Cada cambio en `scripts/fondos/`, `marcas/`, `motor/` o en el manual `docs/ENCARGOS_DISENO.md` se republica en el kit.

## Lo que escribe la Mesa (estado `pedido`)
```
item_id          string   ítem de Monday
ronda            número   1 la primera vez; +1 en cada repetición
estado           "pedido"
fecha, autor     ISO y quién lo pide
solicitud        nombre del ítem
coche            { asset (foto en la Mesa), modelo, color, color_en }
brand_pack       "quadis-vw" | "quadis-byd" | "quadis-peugeot" | "quadis-audi" | "quadis-kia"
concesion        clave de marcas/concesiones/concesiones.json (o vacío)
concesion_nombre etiqueta de Monday
logo_marca       bool (por defecto según el pack; Peugeot y BYD, no)
logo_concesion   bool (apagado salvo WOW Days o peticiones globales)
tema             "oscuro" | "claro" (no en Kia)
escenas          [ { clave, ... } ]  un fondo por anuncio; una pieza 4:5 y una 9:16 por escena (Kia: 1:1 y 9:16)
textos           { titular (≤40), subtitulo, precio_prefijo ("desde" | "por" | ""), precio, precio_unidad, chip, legal }
                 Kia: antetitulo, modelo, version, antes_precio, precio, linea_debajo (plantilla fija)
idioma           "es" | "ca"
comentarios      qué cambiar respecto a la ronda anterior
tope_creditos    número (1000 por defecto)
```
Las cifras de `textos` ya vienen comprobadas por la Mesa contra el brief. **Ningún texto lo dibuja la IA**: el motor compone los textos del encargo con la tipografía del pack.

## Lo que devuelve la tarea
Al terminar bien (`estado: "listo"`):
```
fin        ISO
creditos   créditos de Magnific gastados
piezas     [ { nombre, asset, formato, n, idioma, lienzo, escena, etiqueta_ia } ]   PNG subidos como assets de la Mesa
informe    { <escena>: { ok, fallos, desvio_px, delta_e, magnific_id } }
notas      una o dos frases en castellano llano (qué salió, qué se descartó y por qué; «brand pack sin validar por diseño» si procede)
```
Si no puede seguir (`estado: "error"`): `error` (en castellano llano) y `creditos` gastados. **Nunca queda en `en_curso`.**

La Mesa importa las `piezas` como anuncios «en revisión»; el equipo las aprueba o pide cambios allí (nueva ronda).

## Reglas que no cambian sin acuerdo de los dos lados
- Solo Magnific, el almacén y los assets de la Mesa y la carpeta de lienzos de Bunny (`Quadis Social Ads Builder/fondos/lienzos`). No se escribe en Monday ni se toca Meta.
- El coche no se inventa (método coche fijo: desvío < 1,5 px y ΔE < 5; lo que no pasa se repite una vez o se descarta).
- Tope de créditos por encargo.
- Nombres de pieza con la convención de la KB §13 (`{item_id}_...`), que es lo que espera el montaje.

## Historial
- 17-12-2026: primera versión escrita, a partir de `panel/index.html` (función `encargar`) y `docs/ENCARGOS_DISENO.md` §7.
