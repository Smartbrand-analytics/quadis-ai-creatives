# AI Creatives · cómo funciona hoy y qué falta para usarlo con QUADIS y con otros clientes

Escrito el 2-12-2026 a petición de Josu, tras revisar el plugin instalado (v0.6.2), el kit de encargos, el brand pack de VW y la última ejecución real.

## 1. Las piezas y dónde vive cada una

AI Creatives son **tres capas** y, para QUADIS, un **puente** que las conecta con la Mesa.

| Capa | Qué es | Dónde vive hoy |
| --- | --- | --- |
| **Núcleo** (plugin `ai-creatives`, una sola skill) | El método (ciclo de 4 semanas, hornadas, H0, cierre), las reglas siempre activas, el QA, los esquemas y el **motor de composición** (`motor.py`, `patterns.py`), más la capa de plataforma (lienzos y límites de Meta y Google) y el catálogo de 10 patrones de layout | Instalado en la cuenta de Claude de sb. Las sesiones de las tareas programadas **no lo tienen**: por eso el kit lleva una copia del motor en `motor/` |
| **Brand pack** (uno por cliente o por marca) | Un JSON de tokens: paleta, fuentes, logos (principal y secundario), temas claro/oscuro, tipografía, estilo de chip y precio, reglas y prohibiciones, fuente de verdad. Sin retículas propias salvo que el manual del cliente las imponga | Según el plugin, en el proyecto de Claude del cliente (`clientes/<cliente>/brand_pack.json`). **Para QUADIS no hay proyecto**: el de VW está en el repositorio (`marcas/quadis-vw/brand_pack.json` + logos en `kit_src/`) y copiado en el kit de encargos. Las fuentes At Hauss no van al repositorio (licencia de QUADIS): se leen del artefacto «QUADIS Design System» en cada sesión |
| **Campaña** (un JSON por versión) | Líneas, hornadas, cifras verificadas con fuente, escenas de Magnific, piezas (patrón + lienzo + escena + copy), copy por idioma, legal | En el flujo normal del plugin, en el proyecto del cliente. **En QUADIS lo fabrica `scripts/fondos/encargo.py`** a partir del encargo de la Mesa, en la carpeta temporal de la sesión; no se guarda |
| **Puente QUADIS** (`scripts/fondos/` + `docs/ENCARGOS_DISENO.md` + tarea programada) | Recorte y fondos en Magnific con el método «coche fijo» (lienzo con marco, reencuadre y verificación de color), prompts por escena, y la llamada al motor | Repositorio, publicado en el kit de encargos (artefacto privado). La tarea «QUADIS Mesa · encargos de diseño» corre cada 2 h en horario laboral y además se dispara desde la Mesa |

Lo que el motor ya sabe hacer (en el núcleo, para cualquier cliente):
- **5 lienzos**: feed 4:5, cuadrado 1:1, vertical 9:16, horizontal 1.91:1 y 4:5 de Google.
- **10 patrones**: `clean`, `hero_overlay`, `photo_band`, `split`, `product_card`, `text_only`, `data_point`, `quote`, `duo` y `carousel_card` (tarjeta 1:1, una escena por tarjeta o una panorámica partida en N tarjetas).
- **Vídeo**: escena animada con Kling 2.5 (sin texto) y capa estática de texto y logo encima, exportada a MP4.
- Google Performance Max: imágenes limpias, logos 1:1 y 4:1, textos validados.
- QA de maqueta: desbordes, solapes, zonas seguras, legal cortado y contraste real de cada texto.
- Lotes por producto (`products` + `for_each`) e idiomas.

Lo que el **puente de QUADIS usa hoy** de todo eso: un patrón (`hero_overlay`), dos lienzos (4:5 y 9:16), un idioma, dos temas (azul VW o blanco), cinco escenas fijas y una marca (VW). Es decir, una fracción pequeña del motor.

## 2. Cómo corre un encargo, paso a paso

1. En la Mesa, «Añadir anuncio» → «Las hace Claude»: foto del coche, fondos, textos (titular, subtítulo, precio, etiqueta, legal), estilo. La Mesa guarda `encargos/<pulse>` en su almacén y dispara la tarea.
2. La sesión de la tarea lee el manual del kit, baja los scripts, el brand pack y las fuentes del Design System, e instala Python.
3. Recorta el coche en Magnific, prepara el lienzo con marco rojo, genera un fondo por escena (NB2.1 4K para realistas, GPT 2.6 para abstractas) con el coche fijo como referencia.
4. `integrar_coche.py` verifica que el coche no se ha movido ni cambiado de color (desvío < 1,5 px, ΔE < 5); lo que no pasa se repite una vez o se descarta.
5. `encargo.py componer` escribe la campaña JSON y llama al motor: por escena, una pieza 4:5 y una 9:16 con el brand pack.
6. Sube los PNG a la Mesa y marca el encargo «listo» con informe y notas. La Mesa los importa como anuncios en revisión.

Prueba real del 24-11: Taigo, 2 escenas, 4 piezas, 5 minutos, 498 créditos (unos 25 céntimos). Es la única ejecución completa hasta hoy.

## 3. Qué falta, en tres bloques

### A. Para que sea operativo en QUADIS (semanas, no meses)

1. **Brand packs.** Solo VW, en borrador (pendiente: validar azul de fondo, chip ámbar, orden de logos, logo por concesión). Hacen falta los packs de las marcas que más piden (a decidir con Marc): cada uno exige logos en SVG, fuentes con licencia y 3 o 4 decisiones de diseño. Un pack bien hecho son 2 o 3 horas con Enric.
2. **Más formatos en el encargo.** El motor ya compone carrusel (`carousel_card`), cuadrado 1:1 y vídeo; el encargo solo pide feed + stories. Hay que: dejar elegir formato en el encargo (como ya se elige en «Añadir anuncio»), generar las escenas que pida cada patrón (`references/escenas.md`) y, para vídeo, añadir el paso de Kling y la capa estática.
3. **Elección de patrón.** Hoy todo es `hero_overlay`. Para precio y cuota manda `product_card` o `photo_band`; para claims sin foto, `text_only`. Mínimo: patrón por tipo de mensaje, decidido por el encargo.
4. **Fotos del coche.** El método exige una foto limpia del modelo. Falta un catálogo de fotos oficiales por modelo (una carpeta en Bunny o en el Design System) para no depender de lo que mande la concesión.
5. **Pruebas.** Tres encargos reales con los cinco fondos y una segunda ronda con comentarios. Medir piezas aprobadas sin tocar.
6. **Catalán.** El brand pack y el motor lo admiten; el encargo pasa un solo idioma.

### B. Para que la vía QUADIS sea sólida

1. **Dependencias de cada sesión**: kit en un artefacto, fuentes en otro artefacto, `pip install` cada vez, conector de Magnific en la tarea. Cualquier cambio rompe sin aviso. Solución: un entorno de Claude Code propio para la tarea con el repositorio y las fuentes ya dentro, o al menos un «encargo de prueba» semanal que avise si falla.
2. **Sincronía del kit**: cada cambio en `scripts/fondos/`, `marcas/`, `motor/` o el manual hay que republicarlo a mano. Hoy coincide archivo por archivo; mañana puede no.
3. **Copia del motor**: el kit lleva su propia copia de `motor.py` (v0.6). Cuando el plugin suba de versión, hay que copiarlo otra vez. Mejor que la tarea tenga el plugin.
4. **Aprendizaje**: el feedback del equipo y de la concesión (Design Approval, pedir cambios) no vuelve al brand pack. El plugin tiene el sitio (`learnings` → reglas del pack) pero nadie lo alimenta.

### C. Para otros clientes (producto)

1. **Puente genérico.** Lo que hace `encargo.py` para QUADIS (de un «encargo» a una campaña del motor) es específico de coches y de la Mesa. Para otro cliente hace falta la misma función con su fuente de peticiones (Monday de ese cliente, un formulario, el proyecto de Claude) y su método de escena (el «coche fijo» no aplica a una clínica o a una tienda).
2. **Un brand pack por cliente, en su proyecto de Claude**, como manda el plugin. QUADIS es hoy la excepción (en el repositorio) porque la tarea no ve los proyectos.
3. **Dónde corre.** El plugin está pensado para trabajar en una conversación de Claude con el proyecto del cliente abierto. La automatización (tarea programada que atiende encargos) solo existe para QUADIS. Para generalizar: una tarea por cliente o una sola que reciba `cliente` + `encargo`, con un kit por cliente.
4. **Validación con el cliente.** La KB §13 define dos validadores (propuestas y creatividades) sobre n8n; para QUADIS no están construidos y la Mesa usa las previsualizaciones de Meta en el hilo del pulse. Otro cliente sin Monday necesita su propio canal.
5. **Catálogo de patrones y lienzos**: está cerrado a propósito (10 patrones, 5 lienzos). Los 5 formatos fijos de Auto 95 (landing, slider) siguen sin definir; cada formato nuevo es una decisión de producto, no de cliente.
6. **Costes y cuenta de Magnific**: una cuenta compartida sin historial por acción; el plugin pide apuntar créditos por hornada a mano. Para facturar por cliente hace falta un contador propio (el encargo ya guarda `creditos`).

## 4. Orden propuesto

1. Cerrar el brand pack VW con Enric y Marc y elegir 2 marcas más (una semana).
2. Encargo con elección de formato y patrón: feed + stories, carrusel 3 tarjetas, cuadrado. Vídeo después (una semana).
3. Tres encargos reales + una ronda de cambios; catálogo de fotos por modelo (en paralelo).
4. Entorno propio para la tarea con el repositorio y el plugin dentro, y encargo de prueba semanal.
5. Solo entonces, segundo cliente: brand pack en su proyecto, puente de peticiones propio, tarea por cliente.

## 5. El material de Enric: qué cubre del brand pack y qué falta (2-12-2026)

Enric señala dos fuentes: el Holy Grail de concesiones (doc de Monday 8773837972, apartado «3. Recursos y Herramientas») y la carpeta de Drive «Material cliente» (`1ZxNUqdtcn6wb0kCjh8lgz7_ViHLGAOiy`). Revisadas las dos con el doc de Learnings de Motorsol (9148744629) como muestra.

### Qué hay

| Pieza del brand pack | Dónde está | Estado |
| --- | --- | --- |
| Manual o guidelines de la marca | Drive › Guidelines › una carpeta por marca (VW: «Nueva Identidad Corporativa Volkswagen 2025.pdf» y «Guía Volkswagen para el entorno digital.pdf»; también Audi, Skoda, Mercedes, Kia, MG, BMW, MINI, EBRO, Denza, Ducati, Peugeot, Smart, Maxus, Bentley, Aston Martin, Lamborghini, INEOS, Fuso, MOW, BYD…) | **Cubierto** para las marcas principales. Es la fuente vigente según Enric (los Learnings pueden estar desactualizados) |
| Logo de la marca en vector, claro y oscuro | Drive › Logos › Marcas › una carpeta por marca (35). VW: kit completo (`02_Digital/01_Regular/{DarkBlue, LightBlue, Black, White}/01_Vector`), más «VW Approved» (solo PNG) y VW Comerciales (solo PNG). BYD: AI, EPS, PDF, PNG | **Cubierto** para VW y BYD (comprobado); el resto, misma estructura, sin comprobar formato uno a uno |
| Logo de la concesión en vector, positivo y negativo | Drive › Logos › Concesiones › una carpeta por concesión (35). Motorsol y Dream: `RGB/{AI, SVG, PNG}` con horizontal y vertical, Pos y Neg, más CMYK | **Cubierto** (todas se crearon el mismo día con la misma estructura) |
| Fuentes de la marca | Drive › Tipografias › una carpeta por marca. VW: VW Head y VW Text (Regular y Bold, OTF) y VW Head Light | **Cubierto**. Falta la confirmación de licencia: en Drive no consta quién la tiene |
| Fuente de QUADIS | Drive › Tipografias › «Tipografia Quadis»: At Hauss Std completa (18 pesos, TTF) y At Hauss Aero | **Cubierto**; coincide con la del Design System. Misma duda de licencia |
| Reglas y prohibiciones | Learnings de cada concesión (Monday), apartado 0: p. ej. Audi sin color en los elementos y sin fondos de noche, anillos recortables solo hasta la mitad; VW con el azul claro solo para resaltar; VO sin recortar el coche; nada de tramas | **Cubierto en parte**: son 2 o 3 reglas por marca, escritas para diseñadores. Van tal cual al campo `rules` del pack |
| Legal de financiación (formato de cuota, legal completo) | PDF «VWFS-IndicacionesPublicidadFinanciera» enlazado desde los Learnings de VW | **Cubierto** para VW. Sirve también para los copies de la Mesa |
| Fotos de producto por modelo | Learnings: configuradores oficiales (audi.es, volkswagen.es) y netcarshow.com como truco | **No cubierto**: hay de dónde sacarlas a mano, pero no un catálogo. Drive › Imagenes son fotos de concesionarios de 2019 |
| Referencias de piezas aprobadas | Learnings, apartado 2 (capturas) y carpetas Entregables por concesión | **Cubierto** como referencia visual; útil para validar el pack con Enric |
| Decisiones de diseño (tema por defecto, chip, tamaños, orden de logos) | Ninguna fuente las fija | **No cubierto**: son las 2 o 3 horas con Enric de cada pack |

Cosas vistas de paso: en los Learnings de Motorsol el enlace de guidelines de VW está etiquetado con la carpeta de Audi (lleva a VW, pero despista) y el Learnings de QUADIS Munich del Holy Grail apunta al doc de Ducati (9149222216).

### Conclusión

**Sí es suficiente para hacer los brand packs de las marcas principales**, y en concreto el de VW ya mismo. El borrador actual (`marcas/quadis-vw/brand_pack.json` v0.1) se hizo sin este material; hay que rehacerlo con él, y cambia una cosa importante: **el borrador usa At Hauss en todo y los Learnings dicen que en VW se usan las tipografías de VW** (VW Head para titulares, VW Text para texto). La fuente de QUADIS quedaría, como mucho, para el logo de la concesión y nada más. Esa decisión es de Enric.

Lo que sigue faltando y hay que pedir a Enric (una lista corta):
1. Confirmar que el kit de logos VW de 2019 sigue valiendo con la «Nueva Identidad 2025» (y pasar VW Comerciales en vector; solo hay PNG).
2. Tipografías en el pack: VW Head/Text para la marca, ¿At Hauss para algo? Y confirmar que las licencias (VW y At Hauss) cubren este uso.
3. Orden y tamaño de los logos cuando van marca y concesión juntos (el pack necesita un «logo» y un «logo2»).
4. Qué 2 marcas van después de VW (las que más piden; candidatas por material completo: Audi, Skoda, BYD, MG, Mercedes).
5. De dónde salen las fotos de modelo para el método «coche fijo»: configurador oficial, carpeta en Bunny o lo que mande la concesión.

Con las respuestas, el pack de VW se cierra en una sesión: logos vector del kit, fuentes de Drive, paleta y reglas del PDF de 2025, reglas de los Learnings, legal de VWFS.

**Actualización 2-12 (tarde):** Enric contestó las cinco preguntas y la primera tanda está hecha: VW v0.2 y borradores de BYD, Peugeot, Audi y Kia en `marcas/` (índice y método en `marcas/README.md`; ficha de validación en https://claude.ai/artifact/96uHDruimyvUYCmHLkercv). Pendiente: que Enric valide.
