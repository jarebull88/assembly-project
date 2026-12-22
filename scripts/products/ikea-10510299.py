"""Genera products/ikea-10510299/product.json (NÄMMARÖ módulo sofá exterior 63x63, tinte marrón claro).

Uso: python3 scripts/products/ikea-10510299.py products/ikea-10510299/product.json
Editar este script (o nammaro_module.py, donde están el modelo y los pasos) y regenerar; no editar el JSON a mano.
En la caja vienen también 2 escuadras en U y 4 tornillos pequeños para unir módulos (no se usan aquí).
"""
import sys
import nammaro_module as m

hardware = m.build()
END = {"blanket": {"visible": False}, "body": dict(m.UP)}; m.merge(END, m.vis(m.PARTS + hardware))
m.step("fin", 14, "done", END, [])
m.write({
    "id": "ikea-10510299", "added": "2026-12-21T09:30:00Z", "brand": "IKEA", "name": "NÄMMARÖ", "reference": "10510299", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/nammaro-modulo-sofa-exterior-tinte-marron-claro-10510299/",
    "manual": "AA-2317128-6",
    "dimensions": {"width_cm": 63, "depth_cm": 63, "height_cm": 30},
    "assembly": {"people": 1, "wallFix": False, "tools": ["tools.screwdriver-flat"], "difficulty": 2},
    "model": m.model, "cameras": m.CAMERAS, "states": m.states, "steps": m.steps,
}, sys.argv[1])
