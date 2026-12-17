# Genera los brand packs borrador de la primera tanda (VW, BYD, Peugeot, Audi, Kia). Se ejecuta desde la raíz del repo.
import json, copy
FECHA = "2-12-2026"
FECHA_ENRIC = "3-12-2026"  # respuestas de Enric a las fichas (general, VW y BYD)
CONTACTS = {"validator": "Enric (diseño) · Marc (criterio)", "response_hours": 24}
SOT = ["Brief del ítem de Monday (tablero 255688713) y URL de la oferta en quadis.es"]
LOGO_CONC = ("Solo si el brief pide el logo de concesión o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails; Enric, 3-12). A la derecha del logo de marca, en la misma línea, centrado en vertical. "
             "Primero la marca, después la concesión (Enric, 2-12; patrón de los WOW Days Marzá VW). Medidas de la captura de Enric (WOW Days VW Motorsol, 3-12): "
             "logo de marca de unos 80 px de alto visible en 1080 de ancho (brand_height_w 0,074; si el del tema es mayor, el motor lo baja); "
             "concesión a 0,63 de ese alto (height_ratio); separación 0,47 × ese alto (gap_ratio). Enric lo había dado de palabra como 45 px y 30 px (0,67). "
             "El motor lo aplica (LOGO2_JS); sin logo de marca, la concesión ocupa su sitio")
MARCA_REGLAS = [  # prohibiciones comunes a todas las marcas (Mesa + método coche fijo)
    "El coche no se genera ni se cambia: sale de la foto oficial (configurador de la marca para VN, foto de la concesión o de quadis.es para VO) con posición, color, llantas, emblemas y matrícula fijos (método coche fijo)",
    "Ningún precio, cuota ni descuento que no esté en el brief y en la fuente de verdad (guardarraíl de cifras de la Mesa)",
    "Precio siempre visible: regla de diseño de QUADIS (sin versiones sin texto)",
    "Sin personas identificables, sin otros coches, sin rótulos ni texto generado por la IA",
    "El coche nunca en un carril de circulación: aparcado en mirador, explanada o aparcamiento",
    "Fotos de VO: no recortar el coche (sale entero, tal como lo da la concesión)",
]
def tipografia(fam_cuerpo, fam_titulo, w_titulo, w_dato, fam_dato=None, upper=False):
    fd = fam_dato or fam_titulo
    return {
        "body": {"family": fam_cuerpo, "weight": 400},
        "headline": {"family": fam_titulo, "weight": w_titulo, "uppercase": upper, "line_height": 1.04},
        "sub": {"family": fam_cuerpo, "weight": 400, "size_px": 38, "line_height": 1.25, "margin_top": 24},
        "data": {"family": fd, "weight": w_dato, "size_px": 140, "line_height": 1, "margin_top": 30},
        "bullets": {"size_px": 32, "line_height": 1.35, "margin_top": 36, "marker_width": 6, "indent": 22, "gap": 22},
        "chip": {"family": fam_titulo, "weight": w_titulo, "size_px": 30, "padding": [14, 26]},
        "legal": {"family": fam_cuerpo, "weight": 400, "size_px": 22, "line_height": 1.3},
        "price": {"family": fd, "weight": w_dato, "size_px": 96, "weight_unit": 400},
        "quote": {"family": fam_titulo, "weight": w_titulo, "size_px": 60, "line_height": 1.2},
    }
# ───────── Concesiones: logos comunes a todos los packs (marcas/concesiones/) ─────────
# clave → nombre, etiquetas de Monday («Concesión» del ítem) y cuentas de Meta que la usan; sin_logo = aún no hay SVG
CONCESIONES = {
    "motorsol":   {"nombre": "QUADIS Motorsol",   "monday": ["Motorsol VW", "Motorsol Audi", "Motorsol Global"], "cuentas": ["Motorsol"]},
    "marza":      {"nombre": "QUADIS Marzá",      "monday": ["Marzá"], "cuentas": ["Marzá Social Media"]},
    "dream":      {"nombre": "QUADIS Dream",      "monday": ["BYD CAT", "BYD Global"], "cuentas": ["BYD Quadis Dream"]},
    "auto95":     {"nombre": "QUADIS Auto 95",    "monday": ["Auto 95"], "cuentas": ["Auto 95 SM"]},
    "andreu":     {"nombre": "QUADIS Andreu",     "monday": ["QUADIS Andreu"], "cuentas": ["QUADIS Andreu"]},
    "armotors":   {"nombre": "QUADIS ARmotors",   "monday": ["ARmotors BCN", "ARmotors TGN", "ARmotors BCN + TGN"], "cuentas": ["AR Motors"]},
    "ibertecno":  {"nombre": "QUADIS Ibertecno",  "monday": ["Ibertecno BCN", "Ibertecno BCN + Valencia", "Ibertecno Valencia (Center Auto)"], "cuentas": ["Ibertecno", "Center Auto (SM)"]},
    "landmotors": {"nombre": "QUADIS Landmotors", "monday": ["Land Motors"], "cuentas": ["Land Motors"]},
    "llansa":     {"nombre": "QUADIS Llansá",     "monday": ["Motor Llansà"], "cuentas": ["Motor Llansà"]},
    "leonauto":   {"nombre": "QUADIS Leonauto",   "monday": ["Leonauto"], "cuentas": ["Leonauto"]},
    "autolica":   {"nombre": "QUADIS Autolica",   "monday": ["QUADIS Autolica"], "cuentas": ["Autolica"]},
    "ebro":       {"nombre": "QUADIS EBRO",       "monday": ["EBRO"], "cuentas": ["QUADIS Ebro"], "nota": "logo apilado (EBRO sobre QUADIS), no horizontal"},
    "gallery":    {"nombre": "QUADIS Gallery",    "monday": ["Cars Gallery", "Motorsol Gallery"], "cuentas": ["Cars Gallery Barcelona", "Motorsol Gallery SM", "QUADIS Gallery - Motorsol"]},
    "british":    {"nombre": "QUADIS British",    "monday": ["British Motors"], "cuentas": ["British Motors"]},
    "empresas":   {"nombre": "QUADIS Empresas",   "monday": ["QUADIS Empresas"], "cuentas": ["Quadis Empresas"], "nota": "el nombre va en naranja QUADIS en las dos versiones"},
    "rentacar":   {"nombre": "QUADIS Rent a Car", "monday": ["QUADIS Rent a Car"], "cuentas": ["Quadis Rent a Car"], "nota": "el nombre va en naranja QUADIS en las dos versiones"},
    "motostore":  {"nombre": "QUADIS Moto Store", "monday": ["VOGE"], "cuentas": ["QUADIS Voge"], "nota": "el nombre va en naranja; VOGE se vende en Moto Store (carpeta VOGE dentro de Moto Store en Drive), por confirmar"},
    "smart":      {"nombre": "QUADIS smart",      "monday": ["smart"], "cuentas": ["smart QUADIS"], "nota": "logo vertical (QUADIS / emblema smart / smart) del PDF de Drive; la versión blanca la ha derivado sb"},
    "mobikorea":  {"nombre": "QUADIS Mobikorea",  "monday": [], "cuentas": ["Mobikorea SA"]},
    "asian":      {"nombre": "QUADIS Asian",      "monday": [], "cuentas": []},
    "mitsubishi": {"nombre": "QUADIS Mitsubishi Motors", "monday": [], "cuentas": [], "nota": "lleva el emblema Mitsubishi en rojo; en Drive los archivos Pos/Neg venían cruzados"},
    "seguros":    {"nombre": "QUADIS Seguros",    "monday": [], "cuentas": [], "nota": "el nombre va en naranja"},
    "select":     {"nombre": "QUADIS Select",     "monday": [], "cuentas": [], "nota": "el nombre va en naranja"},
    "munich":     {"nombre": "QUADIS Munich (BMW, MINI, Motorrad)", "monday": ["BMW QUADIS Munich", "Mini QUADIS Munich", "Motorrad QUADIS Munich"], "cuentas": ["QUADIS Munich"],
                   "nota": "en Drive no hay vector, solo PNG (Enric, 3-12: si no hay vector, PNG): SVG con el PNG dentro (concesiones/png_a_svg.py) a partir de quadis-munich-blanco.png; la versión negra la ha derivado sb. Hay también PNG con BMW, MINI y Motorrad"},
    "ducati":     {"nombre": "Ducati Barcelona", "monday": ["Ducati Barcelona"], "cuentas": ["Ducati Barcelona"],
                   "nota": "en Drive no hay vector, solo PNG: SVG con el PNG dentro (concesiones/png_a_svg.py) a partir de Logo_Ducati-Barcelona-negro.png; la versión blanca la ha derivado sb. El logo principal es rojo (Logo_Ducati-Barcelona.png)"},
}
SIN_LOGO = {}  # concesiones de la Mesa sin logo: ninguna desde el 3-12 (Munich y Ducati, de PNG)
def logos_concesiones():
    """Archivos del kit y entradas de logos de todas las concesiones: quadis_<clave>_blanco / _negro."""
    files, logos = {}, {}
    for clave in CONCESIONES:
        for color in ("blanco", "negro"):
            n = f"quadis-{clave}-{color}.svg"
            files[n] = {"path": f"marcas/concesiones/{n}"}
            logos[f"quadis_{clave}_{color}"] = {"file": n, "min_width_px": 220}
    return files, logos
NOTA_CONC = ("Logo de concesión: por defecto los anuncios NO lo llevan (Enric, 3-12; Marc tiene que darlo por bueno, pero Enric dice que es un sí), por eso los temas no traen logo2. "
             "Solo si el brief lo pide o son WOW Days y peticiones globales parecidas (PMax, Social, landing, emails) la Mesa marca logo_concesion en el encargo y la sesión pone quadis_<concesion>_blanco en el tema oscuro "
             "y quadis_<concesion>_negro en el claro. Si esa concesión no tiene logo, la pieza sale sin él y se avisa en notas")
NOTA_MAQUETA = ("Maquetación, tamaños y distintivos (precio tachado, descuento, sellos DGT…) cambian según la campaña y el brief: los temas y patrones de este pack "
                "son la base, no una plantilla cerrada (Enric, 3-12)")
NOTA_DEGRADADO = ("Tema según la foto: oscuro si la foto es oscura, claro si es clara. Si aun así el texto no se lee, degradado del color del fondo a transparente "
                  "detrás del texto (negro o blanco, según el tema); el patrón hero_overlay ya lo pone (Enric, 3-12)")
def nota_logo_marca(client):
    if client == "quadis-peugeot":
        return ("Logo de marca: por defecto NO va. Casi nunca se añade el escudo Peugeot salvo que lo pida el brief o venga en la campaña de referencia, como en Auto 95 "
                "(Enric, 3-12). En la Mesa es una casilla del encargo, desmarcada para Peugeot (rules.brand_logo_default = false)")
    if client == "quadis-byd":
        return "Logo de marca: no siempre va; lo decide el brief (Enric, 3-12). Por defecto sí; en la Mesa se puede quitar en cada encargo"
    return "Logo de marca: normalmente sí va (Enric, 3-12); en la Mesa se puede quitar en cada encargo"
PEND_CONC = "Marc: confirmación formal de que los anuncios no llevan logo de concesión salvo brief, WOW Days o peticiones globales (Enric, 3-12: es un sí)"
def files(pack, nombres):
    return {n: {"path": f"marcas/{pack}/kit_src/{n}"} for n in nombres}
def pack(client, name, source_manual, kit_files, palette, palette_rules, fonts, logos, co_branding, themes, typo, rules, pending):
    return {
        "client": client, "name": name, "version": {"quadis-vw": "0.3"}.get(client, "0.2"), "validated": "",
        "source_manual": source_manual, "contacts": CONTACTS,
        "kit": {"storage": "sb", "files": {**files(client, [n for n in kit_files if not n.startswith("logo-quadis-")]), **logos_concesiones()[0]}},
        "palette": palette, "palette_rules": palette_rules, "fonts": fonts,
        "logos": {**{k: v for k, v in logos.items() if not k.startswith("quadis_")}, **logos_concesiones()[1]},
        "co_branding": [{**c, "file": c["file"].replace("logo-quadis-", "quadis-")} for c in co_branding],
        "themes": themes, "typography": typo, "rules": {**rules, "notes": rules["notes"] + [NOTA_CONC, NOTA_MAQUETA, NOTA_DEGRADADO, nota_logo_marca(client)],
                  **({"brand_logo_default": False} if client == "quadis-peugeot" else {})},
        "source_of_truth": SOT, "pending": pending + [PEND_CONC],
        "style": {"chip": {"radius": 999}, "price": {"shape": "none", "radius": 0}},
    }
def reglas(prohib_extra, naming, photo, notes, headline=None):
    return {"headline": headline or {"max_chars": 40, "max_words": 7, "max_lines": 3, "align": "left"},
            "prohibitions": MARCA_REGLAS + prohib_extra, "naming": naming, "photo_style": photo, "notes": notes,
            "legal_required": True, "legal_min_px": 20}
packs = {}

# ───────── Volkswagen (concesión de ejemplo: Motorsol) ─────────
packs["quadis-vw"] = pack(
    "quadis-vw", "QUADIS · Volkswagen (concesiones VW de QUADIS; concesión de ejemplo: Motorsol)",
    f"Borrador v0.3 de sb ({FECHA_ENRIC}; revisa el v0.2 del {FECHA} con las respuestas de Enric) con el material de Enric en Drive «Material cliente»: logos 2023 de Logos/Marcas/Volkswagen/02_Digital/01_Regular (SVG vector DarkBlue y White); tipografías VW Head y VW Text (Tipografias/Volkswagen); colores de la «Guía Volkswagen para el entorno digital» §2.7 (white000, black000, blue200, blue600) e «Identidad VW 2025» (ámbar como acento digital, sin código en el PDF); reglas de la guía digital §2.4–2.7 y de Learnings Volkswagen (Monday); convivencia marca+concesión según los WOW Days Marzá VW (Drive). Logo de concesión: Logos/Concesiones/Motorsol (SVG). Sustituye al v0.1 (que usaba At Hauss, la tipografía de QUADIS, por error).",
    ["VWHead-Regular.otf", "VWHead-Bold.otf", "VWText-Regular.otf", "VWText-Bold.otf", "logo-vw-blanco.svg", "logo-vw-azul.svg", "logo-quadis-motorsol-blanco.svg", "logo-quadis-motorsol-negro.svg"],
    {"blanco": {"hex": "#FFFFFF", "name": "white000"}, "negro": {"hex": "#000000", "name": "black000"},
     "azul_claro": {"hex": "#00B0F0", "name": "blue200 (azul claro VW)"}, "azul_oscuro": {"hex": "#001E50", "name": "blue600 (azul oscuro VW)"},
     "naranja": {"hex": "#EA7C00", "name": "Naranja de contraste (aprox.; Enric, 3-12) para un segundo destacado o el CTA"}},
    {"backgrounds": ["azul_oscuro", "blanco", "negro"],
     "accent": {"color": "azul_claro", "only_on": ["azul_oscuro", "blanco", "negro"],
                "use": "Solo para destacar (chip de oferta, marcador de viñeta, subrayado). Nunca de fondo ni en tramas (Learnings VW)"}},
    [{"family": "VW Head", "weight": 400, "file": "VWHead-Regular.otf"}, {"family": "VW Head", "weight": 700, "file": "VWHead-Bold.otf"},
     {"family": "VW Text", "weight": 400, "file": "VWText-Regular.otf"}, {"family": "VW Text", "weight": 700, "file": "VWText-Bold.otf"}],
    {"vw_blanco": {"file": "logo-vw-blanco.svg", "min_width_px": 90},
     "vw_azul": {"file": "logo-vw-azul.svg", "min_width_px": 90},
     "quadis_motorsol_blanco": {"file": "logo-quadis-motorsol-blanco.svg", "min_width_px": 220},
     "quadis_motorsol_negro": {"file": "logo-quadis-motorsol-negro.svg", "min_width_px": 220}},
    [{"brand": "QUADIS Motorsol (concesión)", "height_ratio": 0.63, "gap_ratio": 0.47, "brand_height_w": 0.074, "position": LOGO_CONC, "file": "logo-quadis-motorsol-blanco.svg"}],
    {"oscuro": {"background": "azul_oscuro", "text": "blanco", "headline": "blanco", "bullet_marker": "azul_claro", "chip_background": "azul_claro", "chip_text": "azul_oscuro", "logo": "vw_blanco"},
     "claro": {"background": "blanco", "text": "azul_oscuro", "headline": "azul_oscuro", "bullet_marker": "azul_claro", "chip_background": "azul_claro", "chip_text": "azul_oscuro", "logo": "vw_azul"}},
    tipografia("VW Text", "VW Head", 700, 700),
    reglas(
        ["El logo VW no va dentro de la foto tapando partes del coche; sobre imagen, siempre el logo blanco (guía digital §2.7)",
         "El azul claro solo destaca: nunca fondos ni tramas en azul claro (Learnings VW)",
         "Sin textos ni logos dibujados dentro de la imagen del coche (guía digital §2.5)"],
        ["Delante del precio: «desde» en vehículo nuevo (VN); en vehículo de ocasión (VO) normalmente «por». Lo marca el brief (Enric, 3-12); la Mesa deja elegir desde, por o nada", "Nombre del modelo tal como lo escribe Volkswagen (T-Roc, ID. Buzz, Taigo, Tiguan)", "Volkswagen entero en el texto; «VW» solo si el brief lo usa"],
        ["Fotos del configurador oficial de Volkswagen para VN (coche sin fondo, 360º); para VO la foto de la concesión, entera y sin retocar más que un escalado",
         "Imágenes limpias: pocos elementos, objetos nítidos, colores vivos, sin filtros (guía digital §2.5)",
         "Fondos realistas (mirador, ciudad, montaña) con AI MODIFIED; abstractos (estudio, degradado) sin etiqueta",
         "Tercio inferior oscuro y libre para el texto",
         "La foto manda: cuando llena la pieza, el color de fondo del tema solo se ve en la banda de texto o si no hay foto (Enric, 3-12)"],
        ["Logo principal: emblema VW (redondo, 2023); logo secundario: la concesión en el logotipo QUADIS + nombre (p. ej. QUADIS Motorsol). Primero la marca, después la concesión",
         "Validado por Enric (3-12): los temas oscuro y claro como concepto, VW Head Bold en titular y precio, el contraste del azul claro, el chip de color (azul claro con texto azul oscuro, lo habitual), el alto del logo VW y las fotos oficiales",
         "Color de contraste para un segundo destacado o el CTA: naranja #EA7C00 (aprox.; Enric, 3-12). El azul claro sigue siendo el destacado principal (chip); el naranja, solo cuando haga falta un segundo",
         "Datos YTD 2026 de QUADIS: el precio total rinde mejor que la cuota (−25 % CPL); fecha límite peor (+29 %)",
         "Legal de financiación VWFS: texto del brief; si falta, el de «Notas Legales VWFS» de Drive (Guidelines/Volkswagen)"]),
    ["Enric: código exacto del naranja de contraste (nos dio #EA7C00 aproximado)",
     "Enric: dar por buena la muestra con logo de concesión (medidas de su captura de WOW Days: emblema de unos 80 px en 1080, concesión a 0,63, separación 0,47). Sin concesión, el emblema VW sigue a unos 135 px, que él validó",
     "Marc: dejar en la KB las reglas de precio («desde» en VN, «por» en VO); Enric (3-12) confirma que son así"])

# ───────── BYD (concesión: Dream) ─────────
packs["quadis-byd"] = pack(
    "quadis-byd", "QUADIS · BYD (concesión QUADIS Dream)",
    f"Borrador v0.2 de sb ({FECHA_ENRIC}; revisa el v0.1 del {FECHA} con las respuestas de Enric) con el material de Enric en Drive «Material cliente»: logo de Logos/Marcas/BYD (Logo.pdf vector: gris, rojo y blanco), colores y jerarquía del logo de «Guía identidad visual BYD» (BYD España 2026, circular DMK 41/2026) y del «Dealership Visual Identity 2022» (gris #686D71 Pantone Cool Gray 11 C, rojo #D70C19 Pantone 199 C); reglas de Learnings BYD (Monday). Tipografía: la guía 2026 pide DIN 2014 Bold (titulares y precios) y SF Pro Display (cuerpo). Enric nos pasó el 3-12 SF Pro Display Regular y Bold y varias DIN; de DIN 2014 solo trae la Extra Bold Italic, así que titulares, precio y chip van de momento en DIN Condensed Bold (DIN Black no tiene el signo €). Las licencias las tiene sb por DeA, no por BYD. Logo de concesión: Logos/Concesiones/Dream (SVG).",
    ["SFProDisplay-Regular.ttf", "SFProDisplay-Bold.ttf", "DINCondensed-Bold.ttf", "logo-byd-blanco.svg", "logo-byd-gris.svg", "logo-byd-rojo.svg", "logo-quadis-dream-blanco.svg", "logo-quadis-dream-negro.svg"],
    {"blanco": {"hex": "#FFFFFF"}, "gris_byd": {"hex": "#686D71", "pantone": "Cool Gray 11 C", "name": "Gris BYD (logo sobre fondo claro)"},
     "rojo_byd": {"hex": "#D70C19", "pantone": "199 C", "name": "Rojo BYD (solo contraste puntual o CTA, casi nunca se usa; logo rojo reservado al Grupo)"},
     "azul_noche": {"hex": "#18193F", "pantone": "2766 C"}, "azul_medio": {"hex": "#4F9EDD", "pantone": "2390 C"},
     "azul_claro": {"hex": "#80C9FF", "pantone": "2171 C"}, "azul_hielo": {"hex": "#B9F6FC", "pantone": "636 C"},
     "gris_oscuro": {"hex": "#4E5356", "pantone": "432 C"}, "gris_medio": {"hex": "#7A8080", "pantone": "Cool Gray 9 C"},
     "gris_claro": {"hex": "#D4D8DB", "pantone": "427 C"}, "gris_fondo": {"hex": "#EFEFEF", "pantone": "P 179-2 C"}},
    {"backgrounds": ["blanco", "gris_fondo", "azul_noche", "gris_oscuro"],
     "accent": {"color": "azul_claro", "only_on": ["azul_noche", "gris_oscuro"], "use": "Chip y marcadores sobre fondo oscuro. El rojo BYD solo como contraste puntual o en el CTA, nunca de fondo (Learnings BYD; Enric, 3-12: casi no se usa)"}},
    [{"family": "SF Pro Display", "weight": 400, "file": "SFProDisplay-Regular.ttf"}, {"family": "SF Pro Display", "weight": 700, "file": "SFProDisplay-Bold.ttf"},
     {"family": "DIN Condensed", "weight": 700, "file": "DINCondensed-Bold.ttf"}],
    {"byd_blanco": {"file": "logo-byd-blanco.svg", "min_width_px": 120},
     "byd_gris": {"file": "logo-byd-gris.svg", "min_width_px": 120},
     "byd_rojo": {"file": "logo-byd-rojo.svg", "min_width_px": 120},
     "quadis_dream_blanco": {"file": "logo-quadis-dream-blanco.svg", "min_width_px": 220},
     "quadis_dream_negro": {"file": "logo-quadis-dream-negro.svg", "min_width_px": 220}},
    [{"brand": "QUADIS Dream (concesión)", "height_ratio": 0.63, "gap_ratio": 0.47, "brand_height_w": 0.074, "position": LOGO_CONC + ". Con dos logotipos de texto, misma altura de mayúsculas; en el PNG antiguo «Logo-BYD-QuadisDream» van separados por una línea vertical", "file": "logo-quadis-dream-blanco.svg"}],
    {"oscuro": {"background": "azul_noche", "text": "blanco", "headline": "blanco", "bullet_marker": "azul_claro", "chip_background": "azul_claro", "chip_text": "azul_noche", "logo": "byd_blanco"},
     "claro": {"background": "blanco", "text": "gris_oscuro", "headline": "azul_noche", "bullet_marker": "azul_medio", "chip_background": "azul_medio", "chip_text": "blanco", "logo": "byd_gris"}},
    tipografia("SF Pro Display", "DIN Condensed", 700, 700),
    reglas(
        ["El logo BYD en rojo no se usa en comunicación comercial: blanco sobre fondo oscuro o imagen; gris solo sobre fondos muy claros (guía 2026)",
         "El rojo nunca de fondo ni como color dominante: solo contraste puntual o CTA (Learnings BYD; Enric, 3-12)",
         "Coches enteros en el encuadre (Learnings BYD)",
         "No escribir el nombre del modelo en texto corrido como titular: la marca exige su logotipo propio (guía 2026). Hasta tener los logotipos de modelo, el nombre va en el cuerpo de texto"],
        ["BYD en mayúsculas; modelos como los escribe BYD (Dolphin Surf, Seal U, Atto 2, Sealion 7)", "«Desde» delante de todo precio"],
        ["Fotos del portal oficial de imágenes de BYD (acceso en el doc Learnings BYD de Monday) o del configurador; para VO la foto de la concesión",
         "Fondos: urbanos reales minimalistas o abstractos geométricos en azules, verdes, violetas o grises (Learnings BYD)",
         "Exportar en sRGB a 72 ppp; PNG si hay texto pequeño o logos (guía 2026 §3)",
         "La foto manda: el color de fondo se elige según la foto y el color del coche (Enric, 3-12)"],
        ["Logo principal: BYD (blanco por defecto); secundario: QUADIS Dream. Primero la marca, después la concesión",
         "Estructura que pide BYD para vídeo/carrusel: 1) modelo y claim, 2) campaña de precio, 3) USP, 4) CTA, 5) cierre de concesionario (guía 2026 §2)",
         "Faldón de concesionario: dirección, web, sin promociones paralelas (guía 2026 §2)",
         "Fondo: lo normal es claro. El oscuro se usa poco; cuando haga falta, mejor azul noche que gris oscuro, según el color del coche (Enric, 3-12)",
         "Validado por Enric (3-12): colores, chip, tamaños (salvo el logo de concesión) y reglas de foto"]),
    ["Fuentes: se pueden usar las que pasó Enric (DIN y SF Pro, licencias de sb por DeA; Enric, 3-12: «que tire con esas»). Enric pedirá si BYD tiene más fuentes oficiales, también para el naming de los modelos. Marc: confirmación formal",
     "Titulares y precios en DIN Condensed Bold «por ahora» (Enric, 3-12). A veces usan también Montserrat; y la fuente que pasó el cliente (Drive › Tipografias › BYD) es Source Sans Pro, libre (OFL), que también podría valer. Si un día llega DIN 2014 Bold recta, se cambia",
     "Logotipos de modelo: sacarlos de la web o de la documentación de BYD, o pedirlos a BYD (Enric, 3-12). Hasta tenerlos, el nombre del modelo va en texto",
     "Logo de concesión junto al de BYD: alto 0,63 del de marca y separación 0,47 (captura de Enric de WOW Days, 3-12). Enric: revisarlo con una pieza",
     "Marc: validar reglas y naming"])

# ───────── Peugeot (concesión: Auto 95) ─────────
packs["quadis-peugeot"] = pack(
    "quadis-peugeot", "QUADIS · Peugeot (concesión QUADIS Auto 95)",
    f"Borrador v0.2 de sb ({FECHA_ENRIC}; revisa el v0.1 del {FECHA} con las respuestas de Enric) con el material de Enric en Drive «Material cliente»: escudo 2021 de Logos/Marcas/Peugeot (peugeot-logo.svg), tipografía Peugeot New (Tipografias/Peugeot, OTF) y reglas de Learnings Peugeot (Monday). La única guía en Drive es «NORMAS GRÁFICAS RED» de 2012 (identidad anterior al escudo de 2021): de ahí solo tomamos negro, blanco y los grises; falta el manual de la identidad actual. Logo de concesión: Logos/Concesiones/Auto 95 (SVG).",
    ["PeugeotNew-Light.otf", "PeugeotNew-Regular.otf", "PeugeotNew-Bold.otf", "PeugeotNew-Black.otf", "logo-peugeot-escudo-negro.svg", "logo-peugeot-escudo-blanco.svg", "logo-quadis-auto95-blanco.svg", "logo-quadis-auto95-negro.svg"],
    {"negro": {"hex": "#000000"}, "blanco": {"hex": "#FFFFFF"},
     "gris_70": {"hex": "#4D4D4D", "name": "Gris 70 % (normas 2012)"}, "gris_40": {"hex": "#999999", "name": "Gris 40 %"},
     "gris_20": {"hex": "#CCCCCC", "name": "Gris 20 %"}, "gris_10": {"hex": "#E6E6E6", "name": "Gris 10 %"}},
    {"backgrounds": ["negro", "blanco", "gris_10"],
     "accent": {"color": "blanco", "only_on": ["negro", "gris_70"], "use": "Chip en blanco con texto negro sobre fondo oscuro; en fondo claro, chip negro con texto blanco. Sin color de acento hasta tener el manual 2021"}},
    [{"family": "Peugeot New", "weight": 300, "file": "PeugeotNew-Light.otf"}, {"family": "Peugeot New", "weight": 400, "file": "PeugeotNew-Regular.otf"},
     {"family": "Peugeot New", "weight": 700, "file": "PeugeotNew-Bold.otf"}, {"family": "Peugeot New", "weight": 900, "file": "PeugeotNew-Black.otf"}],
    {"peugeot_escudo_negro": {"file": "logo-peugeot-escudo-negro.svg", "min_width_px": 80},
     "peugeot_escudo_blanco": {"file": "logo-peugeot-escudo-blanco.svg", "min_width_px": 80},
     "quadis_auto95_blanco": {"file": "logo-quadis-auto95-blanco.svg", "min_width_px": 220},
     "quadis_auto95_negro": {"file": "logo-quadis-auto95-negro.svg", "min_width_px": 220}},
    [{"brand": "QUADIS Auto 95 (concesión)", "height_ratio": 0.63, "gap_ratio": 0.47, "brand_height_w": 0.074, "position": LOGO_CONC, "file": "logo-quadis-auto95-blanco.svg"}],
    {"oscuro": {"background": "negro", "text": "blanco", "headline": "blanco", "bullet_marker": "blanco", "chip_background": "blanco", "chip_text": "negro", "logo": "peugeot_escudo_blanco"},
     "claro": {"background": "blanco", "text": "negro", "headline": "negro", "bullet_marker": "negro", "chip_background": "negro", "chip_text": "blanco", "logo": "peugeot_escudo_negro"}},
    tipografia("Peugeot New", "Peugeot New", 700, 900),
    reglas(
        ["El escudo Peugeot es el de 2021 (león de perfil con PEUGEOT arriba): no usar el león antiguo de las normas 2012",
         "Coches enteros en el encuadre (Learnings Peugeot)"],
        ["PEUGEOT en mayúsculas en el escudo; en texto, Peugeot; modelos como los escribe Peugeot (208, 2008, 3008, E-3008)", "«Desde» delante de todo precio"],
        ["Fotos del configurador oficial (store.peugeot.es) para VN; para VO la foto de la concesión",
         "Fondos con libertad creativa: abstractos geométricos o ciudades minimalistas; se admite color (Learnings Peugeot)"],
        ["Escudo Peugeot (cuando el brief lo pida): negro con león blanco sobre fondo claro; blanco con león en el color del fondo sobre fondo oscuro, versión derivada por sb. Si viene en la referencia, se replica su tamaño manteniendo la proporción (Enric, 3-12)",
         "Validado por Enric (3-12): temas según la foto, Peugeot New, chip de oferta, tamaños (salvo el logo de concesión) y reglas de foto"]),
    ["Manual Peugeot 2021: no lo tenemos (Enric, 3-12). Pedirlo o buscarlo online; el de Drive es de 2012",
     "Color de acento por si hace falta: buscarlo en campañas oficiales de Peugeot (Enric, 3-12). Hoy el pack no tiene",
     "Marc: validar reglas y naming"])

# ───────── Audi (concesión: Motorsol) ─────────
packs["quadis-audi"] = pack(
    "quadis-audi", "QUADIS · Audi (concesión QUADIS Motorsol)",
    f"Borrador v0.2 de sb ({FECHA_ENRIC}; revisa el v0.1 del {FECHA} con las respuestas de Enric) con el material de Enric en Drive «Material cliente»: anillos de Logos/Marcas/Audi (Audi.ai, vector), tipografía Audi Type (Tipografias/Audi, TTF 4.03) y colores, tipografía y reglas de las «Audi Guidelines» de septiembre de 2023 (§1.3 color, §1.4 tipografía, §imagen) y de Learnings Audi (Monday). Logo de concesión: Logos/Concesiones/Motorsol (SVG).",
    ["AudiType-Normal.ttf", "AudiType-Bold.ttf", "AudiType-ExtendedNormal.ttf", "AudiType-ExtendedBold.ttf", "logo-audi-anillos-blanco.svg", "logo-audi-anillos-negro.svg", "logo-quadis-motorsol-blanco.svg", "logo-quadis-motorsol-negro.svg"],
    {"blanco": {"hex": "#FFFFFF"}, "negro": {"hex": "#000000"},
     "gris_90": {"hex": "#1A1A1A"}, "gris_80": {"hex": "#333333"}, "gris_70": {"hex": "#4C4C4C"}, "gris_60": {"hex": "#666666"},
     "rojo_progresivo": {"hex": "#F50537", "pantone": "032 C", "name": "Rojo progresivo (acento de Audi; por norma no se usa, solo si aplica en algún caso. Learnings Audi; Enric, 3-12)"}},
    {"backgrounds": ["negro", "blanco", "gris_90"],
     "accent": {"color": "blanco", "only_on": ["negro", "gris_90"], "use": "Chip blanco con texto negro sobre oscuro; negro con texto blanco sobre claro. Sin color en los elementos: blanco, negro y grises (Learnings Audi)"}},
    [{"family": "Audi Type", "weight": 400, "file": "AudiType-Normal.ttf"}, {"family": "Audi Type", "weight": 700, "file": "AudiType-Bold.ttf"},
     {"family": "Audi Type Extended", "weight": 400, "file": "AudiType-ExtendedNormal.ttf"}, {"family": "Audi Type Extended", "weight": 700, "file": "AudiType-ExtendedBold.ttf"}],
    {"anillos_blanco": {"file": "logo-audi-anillos-blanco.svg", "min_width_px": 160},
     "anillos_negro": {"file": "logo-audi-anillos-negro.svg", "min_width_px": 160},
     "quadis_motorsol_blanco": {"file": "logo-quadis-motorsol-blanco.svg", "min_width_px": 220},
     "quadis_motorsol_negro": {"file": "logo-quadis-motorsol-negro.svg", "min_width_px": 220}},
    [{"brand": "QUADIS Motorsol (concesión)", "height_ratio": 0.63, "gap_ratio": 0.47, "brand_height_w": 0.074, "position": LOGO_CONC, "file": "logo-quadis-motorsol-blanco.svg"}],
    {"oscuro": {"background": "negro", "text": "blanco", "headline": "blanco", "bullet_marker": "blanco", "chip_background": "blanco", "chip_text": "negro", "logo": "anillos_blanco"},
     "claro": {"background": "blanco", "text": "negro", "headline": "negro", "bullet_marker": "negro", "chip_background": "negro", "chip_text": "blanco", "logo": "anillos_negro"}},
    tipografia("Audi Type", "Audi Type Extended", 700, 700),
    reglas(
        ["Los anillos no se recortan más de la mitad del primer anillo y no se hacen enormes (Learnings Audi); nunca con relleno, contorno ni efectos",
         "Sin color en los elementos de la pieza: solo blanco, negro y grises (Learnings Audi). El rojo progresivo, solo si lo pide el brief",
         "Fondos reales nunca de noche (Learnings Audi)",
         "Tipografía sin justificar, sin rellenos, contornos ni efectos (guidelines §1.4)"],
        ["Modelos como los escribe Audi (A3 Sportback, Q4 e-tron, A6 Avant); «e-tron» en minúscula", "«Desde» delante de todo precio"],
        ["Fotos del configurador oficial de Audi para VN; para VO la foto de la concesión",
         "Fondos con pocos elementos, algo desaturados, sofisticados; la perspectiva del fondo coincide con la del coche (guidelines §imagen)",
         "Titulares en Audi Type Extended; cuerpo en Audi Type Normal; alineado a la izquierda (guidelines §1.4)"],
        ["Logo principal: anillos Audi (blanco sobre oscuro, negro sobre claro); secundario: QUADIS Motorsol. Primero la marca, después la concesión",
         "Tamaños mínimos de las guidelines (impresión): titular 17 pt, subtítulo 12 pt, cuerpo 8,5 pt",
         "Audi suele ser bastante restrictivo con sus guidelines: ante la duda, lo que digan ellas (Enric, 3-12)",
         "Anillos: la colocación de la muestra (arriba a la izquierda, enteros) es habitual en sus campañas oficiales. Hay un documento de Audi que fija su posición y cuándo pueden ir cortados (Enric, 3-12)",
         "Validado por Enric (3-12): colores según el fondo, Audi Type según las guidelines, tamaños (salvo el logo de concesión) y reglas de foto"]),
    ["Buscar en los documentos compartidos de Audi (Drive › Guidelines › Audi) el que fija la posición de los anillos y cuándo se pueden cortar, y aplicarlo al pack",
     "Espacio de protección de los anillos: si lo hay, está en esos documentos; probablemente igual al tamaño de los propios aros (Enric, 3-12). Confirmarlo",
     "Marc: validar reglas y naming"])

# ───────── Kia (concesión: ARmotors) ─────────
packs["quadis-kia"] = pack(
    "quadis-kia", "QUADIS · Kia (concesión QUADIS ARmotors)",
    f"Borrador v0.2 de sb ({FECHA_ENRIC}; revisa el v0.1 del {FECHA} con las respuestas de Enric) con el material de Enric en Drive «Material cliente»: logotipo 2021 de Logos/Marcas/Kia (Kia Motors New 2021.ai, vector), tipografía Kia Signature (Tipografias/Kia, OTF). La única guía en Drive es «Kia dealer advertising guidelines» de 2019 (identidad anterior al logotipo de 2021) y no trae colores ni tipografía: remite al Global Communication Manual de Kia. No hay doc de Learnings Kia en Monday. Colores: negro medianoche y blanco de la identidad 2021 (código habitual #05141F, por confirmar). Logo de concesión: Logos/Concesiones/ARmotors (SVG).",
    ["KiaSignature-Light.otf", "KiaSignature-Regular.otf", "KiaSignature-Bold.otf", "logo-kia-blanco.svg", "logo-kia-negro.svg", "logo-quadis-armotors-blanco.svg", "logo-quadis-armotors-negro.svg"],
    {"negro_medianoche": {"hex": "#05141F", "name": "Midnight Black (por confirmar con el manual Kia 2021)"}, "blanco": {"hex": "#FFFFFF", "name": "Polar White"},
     "gris_oscuro": {"hex": "#37434F", "name": "Gris oscuro Kia (aprox.; por confirmar)"}, "gris_claro": {"hex": "#E4E6E8", "name": "Gris claro (aprox.; por confirmar)"}},
    {"backgrounds": ["negro_medianoche", "blanco", "gris_claro"],
     "accent": {"color": "blanco", "only_on": ["negro_medianoche", "gris_oscuro"], "use": "Chip blanco con texto negro medianoche sobre oscuro; negro medianoche con texto blanco sobre claro. Sin rojo hasta confirmar el código 2021"}},
    [{"family": "Kia Signature", "weight": 300, "file": "KiaSignature-Light.otf"}, {"family": "Kia Signature", "weight": 400, "file": "KiaSignature-Regular.otf"},
     {"family": "Kia Signature", "weight": 700, "file": "KiaSignature-Bold.otf", "force_bold": True}],
    {"kia_blanco": {"file": "logo-kia-blanco.svg", "min_width_px": 110},
     "kia_negro": {"file": "logo-kia-negro.svg", "min_width_px": 110},
     "quadis_armotors_blanco": {"file": "logo-quadis-armotors-blanco.svg", "min_width_px": 220},
     "quadis_armotors_negro": {"file": "logo-quadis-armotors-negro.svg", "min_width_px": 220}},
    [{"brand": "QUADIS ARmotors (concesión)", "height_ratio": 0.63, "gap_ratio": 0.47, "brand_height_w": 0.074, "position": LOGO_CONC + ". Dos logotipos de texto: misma altura de mayúsculas", "file": "logo-quadis-armotors-blanco.svg"}],
    {"oscuro": {"background": "negro_medianoche", "text": "blanco", "headline": "blanco", "bullet_marker": "blanco", "chip_background": "blanco", "chip_text": "negro_medianoche", "logo": "kia_blanco"},
     "claro": {"background": "blanco", "text": "negro_medianoche", "headline": "negro_medianoche", "bullet_marker": "negro_medianoche", "chip_background": "negro_medianoche", "chip_text": "blanco", "logo": "kia_negro"}},
    tipografia("Kia Signature", "Kia Signature", 700, 700),
    reglas(
        ["El logotipo Kia es el de 2021 (letras unidas, sin óvalo): no usar el óvalo «KIA» antiguo de la guía 2019",
         "Coches enteros en el encuadre"],
        ["Kia (no KIA ni Kia Motors) en texto; modelos como los escribe Kia (Sportage, EV3, Picanto, Niro)", "«Desde» delante de todo precio"],
        ["Fotos del configurador oficial de Kia para VN; para VO la foto de la concesión",
         "Fondos limpios, reales o de estudio; sin manual 2021 no aplicamos estilo de fondo propio de la marca"],
        ["NO VALE EL PATRÓN COMÚN (Enric, 3-12): Kia tiene zonas fijas que se replican siempre, sin margen para proponer otra cosa: misma ubicación de H1, H2, H3, H4, precio y legal (sus PSD en Drive, carpeta de PSD de ARmotors). Por eso Kia no pasa por el motor de ai-creatives: se compone con su plantilla fija, scripts/fondos/plantilla_kia.py (sb, 3-12), medida píxel a píxel en las piezas reales del Sportage (noviembre 2026, 1:1 y Reel) y del Seltos (agosto 2026); coincide con ellas a 2-3 px. Formatos de las piezas Kia: 1:1 y 9:16. Los temas, la tipografía y la maqueta de este pack solo los usa la ficha; el encargo usa la plantilla",
         "Plantilla Kia (medidas a 1080 px de ancho): título a 62 px del borde, «Nuevo» en fino y el modelo en negrita con punto final, 86 px en dos líneas (Sportage) o 92 px si cabe en una (Seltos); versión en fino a 44 px debajo; etiqueta AI arriba a la derecha a la altura del título. Abajo, apoyado en el borde: legal justificado a 20 px (interlínea 25; si es largo baja hasta 14 px y, si aun así pisa el título, se avisa para hacer pieza de legal aparte, como en el Stonic), raya blanca 28 px por encima, logotipo Kia blanco de 350 px con «Movement that inspires» debajo (fino, mismo ancho) y a la derecha el bloque del precio centrado con el logo: texto antes en fino («Condúcelo desde:» a 22 px; «Desde» o «Por» a 32 px), precio a 78 px en negrita (o fino si el encargo lo pide, como en el Seltos) con «€/mes.» más pequeño, y una línea debajo opcional («En 48 meses.»). Degradado oscuro abajo. En 9:16 es la misma composición 181 px más abajo, y la foto se oscurece hasta casi negro por debajo (como el Reel del Sportage). En 4:5 el título va arriba y el bloque se apoya abajo. La foto se encuadra para que el coche (unos 780 px de ancho) quede entre la versión y el logo",
         "Manual: el de Drive (guía de publicidad de concesionarios 2019) es el último que hay, así que vale ese (Enric, 3-12)",
         "Kia Signature es la tipografía corporativa de todos los textos: unos en negrita y otros no (Enric, 3-12)",
         "Logo principal: logotipo Kia (blanco sobre oscuro, negro sobre claro). Logo de concesión, solo si lo pide el brief",
         "La guía 2019 pedía el precio en una caja (gris oscuro, blanca o roja); las piezas actuales ya no la usan y la plantilla sigue a las piezas",
         "Distintivo DGT (pegatina ECO, CERO…): la plantilla lo admite debajo de la etiqueta AI si el encargo trae la imagen; aún no lo pide la Mesa",
         "Logo de concesión: la plantilla aún no lo lleva. Si el brief lo pide (WOW Days), pieza de diseño",
         "KiaSignature-Bold.otf declara peso 600: se fuerza a 700 al convertir (force_bold)"]),
    ["Enric: revisar la plantilla de Kia con un encargo real (muestras en marcas/quadis-kia/muestra_1x1.png y muestra_9x16.png). Tomamos el Sportage de noviembre como referencia; el Seltos de agosto tenía el precio en fino y «Desde» más grande, y la plantilla lo admite",
     "Enric: ¿dónde va el logo de concesión en Kia cuando el brief lo pida (WOW Days)? La plantilla aún no lo lleva",
     "Enric: distintivo DGT (ECO, CERO…): ¿va siempre que el coche lo tenga? Si es así, la Mesa tiene que pedirlo en el encargo",
     "Colores: la plantilla solo usa blanco y degradado negro; los grises de este pack (aproximados) solo salen en la ficha",
     "Marc: validar reglas y naming; no hay Learnings Kia en Monday"])

for c, p in packs.items():
    json.dump(p, open(f"marcas/{c}/brand_pack.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
    print("escrito", c)
# índice de concesiones (lo leen la sesión de encargos y quien mantenga la Mesa)
idx = {"_que_es": "Logos de concesión comunes a todos los packs (marcas/concesiones/quadis-<clave>-blanco|negro.svg, de Drive Material cliente › Logos › Concesiones › RGB › SVG, horizontal Pos/Neg). "
                  "La Mesa escribe la clave en el encargo (campo concesion) a partir de la etiqueta de Monday o de la cuenta; solo si el encargo pide el logo de concesión (logo_concesion; por defecto no), la sesión de encargos pone logo2 = quadis_<clave>_blanco (tema oscuro) o _negro (tema claro).",
       "concesiones": {k: {**v, "blanco": f"quadis-{k}-blanco.svg", "negro": f"quadis-{k}-negro.svg"} for k, v in CONCESIONES.items()},
       "sin_logo": SIN_LOGO}
json.dump(idx, open("marcas/concesiones/concesiones.json", "w", encoding="utf-8"), ensure_ascii=False, indent=2)
# mapa para la Mesa (CONCESIONES en panel/index.html): etiqueta de Monday o cuenta → clave
mapa = {}
for k, v in {**CONCESIONES, **SIN_LOGO}.items():
    for e in v["monday"] + v["cuentas"]: mapa.setdefault(e, k)
print("const CONCESIONES = " + json.dumps(mapa, ensure_ascii=False) + ";")
