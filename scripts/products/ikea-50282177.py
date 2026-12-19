"""Genera products/ikea-50282177/product.json (LACK estante de pared 30x26: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-50282177.py products/ikea-50282177/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-200208-15: con un nivel se marcan dos puntos a 225 mm a la misma altura, se atornillan dos tornillos de pared
(no incluidos) dejando la cabeza fuera y el estante se cuelga de ellos por las ranuras de ojo de cerradura de atrás.
Coordenadas: la pared es el plano z = 0 (el cuarto delante, z > 0), y arriba. El estante cuelga a 1,30 m.
"""
import json, re, sys
from flat_tools import tool, fit_tools
from sino import sino, wall_screw_sino, EX_Y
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
W, H, D = 0.30, 0.05, 0.26
PX = 0.1125                      # los dos tornillos, a 225 mm
Y0 = 1.30                        # altura de los tornillos
UP, DOWN = 0.010, 0.008          # el tornillo acaba 10 mm por encima del centro de la placa (extremo de la ranura); entra por el agujero grande, 8 mm por debajo
SHELF_Z = D / 2
HUNG = [0, r(Y0 - UP), SHELF_Z]; ENTER = [0, r(Y0 + DOWN), SHELF_Z]
SCREW_Z = 0.0035                 # la cabeza queda dentro del hueco, detrás de la placa

model = [
    node("blanket", "gen:box", [0, 0.001, 0.1], params={"w": 0.9, "h": 0.002, "d": 0.7, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, -0.01], params={"w": 3.0, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    node("shelf", "lib:lack-wall-shelf", HUNG, visible=False),
    *[node(f"ws-{k}", "lib:wall-screw", [sx * PX, Y0, SCREW_Z], rot=[90, 0, 0], visible=False) for k, sx in ((1, -1), (2, 1))],
    *[node(f"mk-{k}", "gen:disc", [sx * PX, Y0, 0.0004], params={"r": 0.003}, visible=False) for k, sx in ((1, -1), (2, 1))],
    # detalle de las ranuras de atrás, visto desde la pared: el estante baja y el tornillo queda en el extremo de arriba de la ranura
    node("ex-shelf", "lib:lack-wall-shelf", [-0.3, r(EX_Y + DOWN), SHELF_Z], visible=False),
    node("ex-ws", "lib:wall-screw", [r(-0.3 + PX), EX_Y, SCREW_Z], rot=[90, 0, 0], visible=False),
]
# nivel: el estante recto (sí) / torcido (no)
def level_example(name, x, tilt):
    return node(name, "group", [x, EX_Y, 0], visible=False, children=[
        node(f"{name}-wall", "gen:box", [0, 0, -0.01], params={"w": 0.3, "h": 0.2, "d": 0.02}, material="soft"),
        node(f"{name}-shelf", "gen:box", [0, 0, 0.03], rot=[0, 0, tilt], params={"w": 0.16, "h": 0.025, "d": 0.06})])
model += [level_example("ex-lv-ok", 0.7, 0), level_example("ex-lv-no", 1.1, 8)]

MARKS = ["mk-1", "mk-2"]; WS = ["ws-1", "ws-2"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
states = {"bare": {"nodes": vis(["shelf", *WS, *MARKS], False)}, "wall": {"nodes": {"wall": {"visible": True}}}}
steps = []

# --- comprobar piezas: el estante tumbado sobre la manta (la cara de atrás hacia arriba, para ver las dos ranuras)
st = {"blanket": {"visible": True}, "shelf": {"visible": True, "pos": [0, 0.026, 0.1], "rot": [90, 0, 0]}}
steps.append({"id": "piezas", "duration": 6, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [{"do": "highlight", "part": "shelf", "t": [0.3, 2.0]}],
    "parts": [{"part": "shelf", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.need-tools"}, {"type": "warning", "text": "notes.wall-load"}]})

# --- 1 dos marcas a la misma altura, a 22,5 cm
st = {**vis(["shelf", *WS, *MARKS], False)}
acts = [tool("level", [0, r(Y0 + 0.06), 0.1], [0.3, 1.8], size=0.26),
        {"do": "show", "part": "mk-1", "t": [1.0, 1.05]}, {"do": "click", "at": [-PX, Y0, 0.001], "t": [1.0, 1.7]},
        {"do": "show", "part": "mk-2", "t": [2.0, 2.05]}, {"do": "click", "at": [PX, Y0, 0.001], "t": [2.0, 2.7]},
        tool("pencil", [-PX + 0.05, r(Y0 - 0.04), 0.1], [0.8, 1.8], tilt=150, size=0.14),
        tool("pencil", [PX + 0.05, r(Y0 - 0.04), 0.1], [1.9, 2.9], tilt=150, size=0.14)]
s1 = {"id": "paso-1", "duration": 3.4, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": acts}
sino(s1, "ex-lv-ok", "ex-lv-no", [0, 0, 0.03], 0.1, [0.15, -0.25, -1])
steps.append(s1)

# --- 2 un tornillo de pared en cada marca, con la cabeza fuera
st = {**vis(["shelf"], False), **vis(MARKS)}; acts = []
for k, ws in enumerate(WS):
    p = find_p = [(-1, 1)[k] * PX, Y0, SCREW_Z]; a = 0.4 + k * 1.6
    st[ws] = {"visible": False, "pos": [p[0], p[1], r(p[2] + 0.04)]}
    acts += [{"do": "show", "part": ws, "t": [r(a), r(a + 0.05)]},
             {"do": "move", "part": ws, "to": p, "t": [r(a), r(a + 1.2)]},
             {"do": "screw", "part": ws, "axis": "y", "turns": 4, "t": [r(a), r(a + 1.2)]},
             {"do": "highlight", "part": ws, "t": [r(a), r(a + 1.3)]}]
acts.append(tool("screwdriver-flat", [0, r(Y0 + 0.06), 0.14], [0.4, None], tilt=60, size=0.16))
steps.append({"id": "paso-2", "duration": 3.8, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})

# --- 3 se cuelga: las cabezas entran por los agujeros grandes de atrás y el estante baja
st = {**vis(WS), "shelf": {"visible": True, "pos": [0, ENTER[1], r(SHELF_Z + 0.3)]}}
acts = [{"do": "move", "part": "shelf", "to": ENTER, "t": [0.4, 1.7]},
        {"do": "move", "part": "shelf", "to": HUNG, "t": [2.0, 2.8]},
        {"do": "highlight", "part": "shelf", "t": [0.3, 3.0]},
        # detalle desde atrás: la misma bajada
        {"do": "show", "part": "ex-shelf", "t": [0, 0.05]}, {"do": "show", "part": "ex-ws", "t": [0, 0.05]},
        {"do": "move", "part": "ex-shelf", "to": [-0.3, r(EX_Y - UP), SHELF_Z], "t": [2.0, 2.8]}]
steps.append({"id": "paso-3", "duration": 4.2, "camera": "wall", "use": ["bare", "wall"], "state": {**st, "ex-shelf": {"visible": True, "pos": [-0.3, r(EX_Y + DOWN), SHELF_Z]}, "ex-ws": {"visible": True}},
    "actions": acts[:-3] + [acts[-1]],
    "zoom": [{"in": "ex-shelf", "at": [PX, 0, r(-SHELF_Z)], "radius": 0.03, "only": ["ex-shelf", "ex-ws"], "view": [0.25, 0.2, 1], "t": [1.6, 4.2]}]})

steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare", "wall"], "state": {**vis(WS), "shelf": {"visible": True}}, "actions": []})

product = {
    "id": "ikea-50282177", "added": "2026-12-14T13:55:00Z", "brand": "IKEA", "name": "LACK", "reference": "50282177", "category": "furniture",
    "media": {"photo": "photo.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/lack-estante-pared-blanco-50282177/",
    "variants": [
        {"reference": "60431073", "photo": "photo-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/lack-estante-pared-efecto-roble-tinte-blanco-60431073/"},
        {"reference": "40430588", "photo": "photo-negro-marron.webp", "officialUrl": "https://www.ikea.com/es/es/p/lack-estante-pared-negro-marron-40430588/"},
        {"reference": "70595417", "photo": "photo-rojo.webp"},
    ],
    "manual": "AA-200208-15",
    "dimensions": {"width_cm": 30, "depth_cm": 26, "height_cm": 5},
    "assembly": {"people": 1, "wallFix": True, "tools": ["tools.screwdriver-flat", "tools.pencil", "tools.level"], "difficulty": 1},
    "model": model,
    "cameras": {
        "parts": {"pos": [0, 0.75, 0.75], "target": [0, 0, 0.05]},
        "wall": {"pos": [0.4, 1.42, 0.95], "target": [0, 1.3, 0.05]},
        "done": {"pos": [0.7, 1.5, 1.1], "target": [0, 1.3, 0.1], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
wall_screw_sino(product["steps"], model, node)
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
