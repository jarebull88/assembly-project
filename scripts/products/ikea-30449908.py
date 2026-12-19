"""Genera products/ikea-30449908/product.json (LACK mesa auxiliar 55x55x45: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-30449908.py products/ikea-30449908/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual de una sola hoja: cuatro tornillos dobles 115980 (sin cabeza, rosca en las dos mitades) que se enroscan a mano en las
esquinas de la cara de abajo del tablero, y las cuatro patas, que se enroscan en la otra mitad de cada tornillo. Se monta
con el tablero boca abajo sobre una superficie blanda y después se le da la vuelta.
Coordenadas: la mesa de pie, x a lo ancho, y arriba, z hacia delante. Todo cuelga del grupo `lack` (origen en el suelo, centro).
"""
import json, re, sys
from flat_tools import fit_tools
from sino import EX_Y
r = lambda v: round(v, 4)

def node(id, use, pos=None, rot=None, params=None, material=None, visible=None, children=None, scale=None):
    n = {"id": id, "use": use}
    if params: n["params"] = params
    if material: n["material"] = material
    if pos: n["pos"] = [r(x) for x in pos]
    if rot: n["rot"] = rot
    if scale: n["scale"] = scale
    if visible is not None: n["visible"] = visible
    if children: n["children"] = children
    return n

# ---------------- medidas ----------------
S, H, TOP, LEGW = 0.55, 0.45, 0.05, 0.05
LEG_H = r(H - TOP)                       # 40 cm; la pata cuelga del tablero
LX = r(S / 2 - LEGW / 2 - 0.003)         # las patas quedan 3 mm metidas
CORNERS = {"1": (-1, 1), "2": (1, 1), "3": (1, -1), "4": (-1, -1)}
HALF = 0.03                              # media longitud del tornillo doble
SC_Y = r(-TOP / 2)                       # el collar queda enrasado con la cara de abajo del tablero

top = node("top", "group", [0, r(LEG_H + TOP / 2), 0], children=[node("top-board", "gen:box", params={"w": S, "h": TOP, "d": S})]
           + [node(f"sc-{k}", "lib:ikea-115980", [sx * LX, SC_Y, sz * LX]) for k, (sx, sz) in CORNERS.items()])
legs = [node(f"leg-{k}", "group", [sx * LX, LEG_H, sz * LX], children=[node(f"leg-{k}-body", "gen:box", [0, r(-LEG_H / 2), 0], params={"w": LEGW, "h": LEG_H, "d": LEGW})])
        for k, (sx, sz) in CORNERS.items()]
lack = node("lack", "group", children=[top, *legs])

model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.4, "h": 0.002, "d": 1.1, "outline": False}, material="soft", visible=False),
    lack,
    node("show-sc", "lib:ikea-115980", [0.35, 0.006, 0.25], [0, 0, 90], visible=False),
]
SC = [f"sc-{k}" for k in CORNERS]; LG = [f"leg-{k}" for k in CORNERS]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
states = {"bare": {"nodes": vis(SC + LG, False)}}
FLIPPED = {"lack": {"pos": [0, r(H + 0.002), 0], "rot": [180, 0, 0]}, "blanket": {"visible": True}}
UPRIGHT = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
steps = []

# --- comprobar piezas: tablero y patas tumbados sobre la manta
st = {"blanket": {"visible": True}, "show-sc": {"visible": True}, "lack": {"pos": [0, 0, 0]},
      "top": {"pos": [-0.45, 0.027, -0.1]}}
for i, k in enumerate(CORNERS):
    st[f"leg-{k}"] = {"visible": True, "pos": [0.1, 0.027, r(-0.2 + 0.07 * i)], "rot": [0, 0, 90]}
steps.append({"id": "piezas", "duration": 6, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [{"do": "highlight", "part": "top", "t": [0.3, 1.5]}, {"do": "highlight", "part": LG, "t": [1.5, 2.7]},
                {"do": "highlight", "part": "show-sc", "t": [2.7, 4.0]}],
    "parts": [{"part": "top", "qty": 1}, {"part": "leg-1", "qty": 4}, {"part": "show-sc", "qty": 4}],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 cuatro tornillos dobles en las esquinas de la cara de abajo del tablero (boca abajo)
st = {k: v for k, v in FLIPPED.items()}; st.update(vis(SC, False)); acts = []
for k, sc in enumerate(SC):
    p = find(sc)["pos"]; a = 0.4 + k * 1.3
    st[sc] = {"visible": False, "pos": [p[0], r(p[1] - 0.04), p[2]]}
    acts += [{"do": "show", "part": sc, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": sc, "axis": "y", "turns": 6, "advance": 0.04, "t": [r(a), r(a + 1.1)]},
             {"do": "highlight", "part": sc, "t": [r(a), r(a + 1.2)]}]
steps.append({"id": "paso-1", "duration": 6.0, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-sc", "qty": 4}],
    "zoom": [{"in": "sc-1", "at": [0, 0.01, 0], "radius": 0.035, "t": [0.4, 2.0], "view": [-0.5, -0.5, -1]}]})

# --- 2 una pata en cada tornillo, girándola a mano hasta el fondo
st = dict(FLIPPED); st.update(vis(SC)); acts = []
for k, lg in enumerate(LG):
    p = find(lg)["pos"]; a = 0.4 + k * 1.7
    st[lg] = {"visible": False, "pos": [p[0], r(p[1] - 0.2), p[2]]}
    acts += [{"do": "show", "part": lg, "t": [r(a), r(a + 0.05)]},
             {"do": "move", "part": lg, "to": [p[0], r(p[1] - 0.035), p[2]], "t": [r(a), r(a + 0.5)]},
             {"do": "screw", "part": lg, "axis": "y", "turns": 6, "advance": 0.035, "t": [r(a + 0.5), r(a + 1.5)]},
             {"do": "highlight", "part": lg, "t": [r(a), r(a + 1.6)]}]
steps.append({"id": "paso-2", "duration": r(0.4 + 4 * 1.7 + 0.4), "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "leg-1", "qty": 4}],
    "zoom": [{"in": "leg-1", "at": [0, 0, 0], "radius": 0.04, "t": [0.4, 2.2], "view": [-0.5, -0.4, -1]}]})

# --- 3 se le da la vuelta (un solo giro continuo) y se pone de pie
st = dict(FLIPPED); st.update(vis(SC + LG))
acts = [{"do": "lay", "part": "lack", "to": {"pos": [0, 0.28, -0.275], "rot": [90, 0, 0]}, "t": [0.5, 1.2], "ease": "linear"},
        {"do": "lay", "part": "lack", "to": UPRIGHT, "t": [1.2, 1.9], "ease": "linear"}]
steps.append({"id": "paso-3", "duration": 3.2, "camera": "work", "use": ["bare"], "state": st, "actions": acts})

END = {"lack": UPRIGHT}; END.update(vis(SC + LG))
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare"], "state": END, "actions": []})

product = {
    "id": "ikea-30449908", "added": "2026-12-14T15:40:00Z", "brand": "IKEA", "name": "LACK", "reference": "30449908", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/lack-mesa-auxiliar-blanco-30449908/",
    "variants": [
        {"reference": "70319028", "photo": "photo-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/lack-mesa-auxiliar-efecto-roble-tinte-blanco-70319028/"},
        {"reference": "80104268", "photo": "photo-negro-marron.webp", "officialUrl": "https://www.ikea.com/es/es/p/lack-mesa-auxiliar-negro-marron-80104268/"},
    ],
    "dimensions": {"width_cm": 55, "depth_cm": 55, "height_cm": 45},
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 1},
    "model": model,
    "cameras": {
        "parts": {"pos": [-0.1, 1.35, 0.85], "target": [-0.1, 0, -0.03]},
        "work": {"pos": [0.85, 0.85, 1.1], "target": [0, 0.2, 0]},
        "done": {"pos": [1.0, 0.7, 1.15], "target": [0, 0.22, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
