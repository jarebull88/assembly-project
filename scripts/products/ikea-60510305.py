"""Genera products/ikea-60510305/product.json (NÄMMARÖ respaldo de sofá exterior estrecho, para el módulo de 63).

Uso: python3 scripts/products/ikea-60510305.py products/ikea-60510305/product.json
Editar este script (o nammaro_back.py, donde están el modelo y los pasos) y regenerar; no editar el JSON a mano.
"""
import sys
import nammaro_back as b

# ancho estimado (falta el plano): 4 cm menos que el módulo, como el de 77 con la mesa de 81
states = b.build(0.59, mid=False)
b.m.write({
    "id": "ikea-60510305", "added": "2026-12-22T15:30:00Z", "addon": True, "brand": "IKEA", "name": "NÄMMARÖ", "reference": "60510305", "category": "furniture",
    "media": {"photo": "photo.webp"},
    "manual": "AA-2317113-1",
    "related": ["10510299"],
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 1},
    "model": b.m.model, "cameras": b.CAMERAS, "states": states, "steps": b.m.steps,
}, sys.argv[1])
