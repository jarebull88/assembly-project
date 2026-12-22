"""Genera products/ikea-00594930/product.json (NÄMMARÖ respaldo de sofá exterior de 77 cm, para la mesa modular de 81).

Uso: python3 scripts/products/ikea-00594930.py products/ikea-00594930/product.json
Editar este script (o nammaro_back.py, donde están el modelo y los pasos) y regenerar; no editar el JSON a mano.
"""
import sys
import nammaro_back as b

states = b.build(0.77, mid=True)
b.m.write({
    "id": "ikea-00594930", "added": "2026-12-22T13:30:00Z", "addon": True, "brand": "IKEA", "name": "NÄMMARÖ", "reference": "00594930", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "manual": "AA-2317113-1",
    "related": ["60594932"],
    "dimensions": {"width_cm": 77, "depth_cm": 12, "height_cm": 56},
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 1},
    "model": b.m.model, "cameras": b.CAMERAS, "states": states, "steps": b.m.steps,
}, sys.argv[1])
