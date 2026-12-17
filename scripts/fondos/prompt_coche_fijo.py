#!/usr/bin/env python3
"""Prompt JSON del método «coche fijo» (skill quadis-fondos-magnific-json, plantilla v2 + ajuste del 24-11).

Ajuste probado el 24-11 con el Taigo (NB2.1 4K, images_generate por MCP con el lienzo como referencia):
la plantilla v2 tal cual dejó que el modelo reencuadrara el coche (+18 % y más abajo, matrícula cambiada);
con «Edit the reference image in place … same distance from every edge … only fill the transparent area»
y salida 3072×5504 exacta, el coche quedó a 1 px y conservó la matrícula. Solo cambia `creative` entre variantes.

Uso como módulo: prompt(coche, escena) → texto JSON para images_generate.
Uso por línea de órdenes: python3 prompt_coche_fijo.py "Volkswagen Taigo" "blanco" mirador
"""
import json
import sys

# Modelo y salida por tipo de fondo (máxima calidad; tabla de la skill, medida el 20-11)
MODELOS = {
    "realista": {"mode": "imagen-nano-banana-2-1", "resolution": "4k", "width": 3072, "height": 5504,
                 "creditos": 145, "etiqueta_ia": "AI MODIFIED"},
    # GPT 2.6 en calidad «high» (175 cr); «medium» cuesta 135 y «max» 565 (simulado el 24-11)
    "abstracto": {"mode": "gpt-2-6", "resolution": "2k", "aspectRatio": "9:16", "extraSettings": {"quality": "high"},
                  "creditos": 175, "etiqueta_ia": None},
}

# Escenas por defecto: regla de campaña de la cuenta QUADIS (3 realistas + 2 abstractos)
ESCENAS = {
    "mirador": {
        "tipo": "realista",
        "location": "a Mediterranean coastal viewpoint on the Costa Brava at golden hour, pine trees and rocky cliffs, calm sea in the distance behind the car",
        "placement": "the car stands parked on a paved scenic viewpoint lay-by, not on a traffic lane, no road markings under the car",
        "atmosphere": "warm, calm, aspirational",
        "lighting": "low warm sun from the left behind the camera, soft natural fill, gentle highlights on the paint",
    },
    "ciudad": {
        "tipo": "realista",
        "location": "a modern Barcelona-style urban plaza at blue hour, contemporary architecture with warm window lights, wet-look pavement",
        "placement": "the car stands parked in a pedestrian-free plaza parking bay, not on a traffic lane, no road markings under the car",
        "atmosphere": "urban, elegant, calm",
        "lighting": "cool ambient blue-hour light with warm accents from the buildings, soft reflections on the paint",
    },
    "montana": {
        "tipo": "realista",
        "location": "a mountain road viewpoint in the Pyrenees in the morning, green valleys and soft mist in the distance",
        "placement": "the car stands parked on a gravel viewpoint area beside the road, not on a traffic lane, no road markings under the car",
        "atmosphere": "fresh, open, adventurous",
        "lighting": "clear morning sun from the right behind the camera, crisp natural light",
    },
    "estudio": {
        "tipo": "abstracto",
        "location": "a dark photo studio with a continuous polished floor and a soft graphite-to-black gradient backdrop",
        "placement": "the car stands on the polished studio floor",
        "atmosphere": "premium, minimal",
        "lighting": "large softbox from above and a subtle rim light, clean reflections of the car on the floor",
        "floor": "continuous floor without seams or horizontal bands, reflection of the car only, darker gradient towards the bottom",
    },
    "degradado": {
        "tipo": "abstracto",
        "location": "an abstract background: smooth deep-blue to teal gradient with soft out-of-focus bokeh lights",
        "placement": "the car stands on a dark glossy surface",
        "atmosphere": "modern, technological, calm",
        "lighting": "soft cool key light, gentle highlights on the paint",
        "floor": "continuous glossy floor without seams or horizontal bands, reflection of the car only, darker gradient towards the bottom",
    },
}

CAMARA = ("photorealistic automotive photography, same camera position, height and focal length as the reference, "
          "shallow depth of field on the background, sharp car, natural film grain")


def prompt(coche, color, escena):
    """coche: «Volkswagen Taigo»; color: «white»; escena: clave de ESCENAS o dict con los campos de creative."""
    e = dict(ESCENAS[escena]) if isinstance(escena, str) else dict(escena)
    tipo = e.pop("tipo", "realista")
    floor = e.pop("floor", None)
    creative = {**e, "camera": CAMARA,
                "composition": "keep the car exactly where it is; the ground below the car continues to the bottom edge, "
                               "darker in the lower third; no people, no other cars, no signs, no text"}
    if floor:
        creative["floor"] = floor
    datos = {
        "task": ("Edit the reference image in place. This is a background generation and lighting/reflection pass ONLY, "
                 f"not a re-render of the scene. The reference is a {coche} cut out on a transparent background inside "
                 "a thin red frame. The red frame marks the canvas edges: the output has exactly the same canvas, and "
                 "the car keeps exactly the same pixels, position, size and perspective as in the reference (same "
                 "distance from every edge of the frame). Do not zoom, do not move the car up or down, do not "
                 "recenter, do not crop. Only fill the transparent area around the car. Do not draw the red frame "
                 "in the output."),
        "creative": creative,
        "vehicle": (f"Position, silhouette, scale and perspective are locked exactly as in the reference. Keep the exact "
                    f"{color} paint, the same wheels, headlights, grille, emblems and number plate exactly as in the "
                    "reference, no colour shift. Body and glass act as mirrors of the new environment: soft specular "
                    "highlights on the paint, a realistic contact shadow under the tyres. Replace any reflections on "
                    "the windshield, side windows and mirrors with reflections of the new environment only."),
        "avoid": ("moving or resizing the car, zoom, extra vehicles, people, readable text or signs, changed car colour, "
                  "redrawn wheels, altered emblems or plate, floor seam or horizontal band, underexposed dark image, "
                  "vignette in the corners, watermark, ghost reflections, red frame"),
    }
    if tipo == "abstracto":
        datos["avoid"] += ", bubble reflections on the floor, overlapping bubbles"
    return json.dumps(datos, ensure_ascii=False), tipo


if __name__ == "__main__":
    if len(sys.argv) != 4:
        sys.exit(__doc__)
    texto, tipo = prompt(sys.argv[1], sys.argv[2], sys.argv[3])
    print(json.dumps({"tipo": tipo, "modelo": MODELOS[tipo], "prompt": texto}, ensure_ascii=False, indent=2))
