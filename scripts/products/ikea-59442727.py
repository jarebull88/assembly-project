"""Genera products/ikea-59442727/product.json (LACK mesa nido j2 (55x55x45 y 35x35x35): modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-59442727.py products/ikea-59442727/product.json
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
TOP, LEGW = 0.05, 0.05
CORNERS = {"1": (-1, 1), "2": (1, 1), "3": (1, -1), "4": (-1, -1)}
SIZES = {"b": (0.55, 0.45), "s": (0.35, 0.35)}     # lado y alto: mesa grande y mesa pequeña
LAY = {"b": [-0.4, 0, 0], "s": [0.3, 0, 0]}        # dónde se montan, una al lado de la otra sobre la manta
DONE = {"b": [-0.32, 0, 0], "s": [-0.04, 0, 0]}    # la pequeña se desliza entre las patas de un lado de la grande y queda bajo ella
LEGL = {t: r(h - TOP) for t, (s, h) in SIZES.items()}
LXY = {t: r(s / 2 - LEGW / 2 - 0.003) for t, (s, h) in SIZES.items()}   # las patas quedan 3 mm metidas
SC_Y = r(-TOP / 2)

def table(t):
    s, h = SIZES[t]; lh, lx = LEGL[t], LXY[t]
    top = node(f"top-{t}", "group", [0, r(lh + TOP / 2), 0], children=[node(f"board-{t}", "gen:box", params={"w": s, "h": TOP, "d": s})]
               + [node(f"sc-{t}-{k}", "lib:ikea-115980", [sx * lx, SC_Y, sz * lx]) for k, (sx, sz) in CORNERS.items()])
    legs = [node(f"leg-{t}-{k}", "group", [sx * lx, lh, sz * lx], children=[node(f"leg-{t}-{k}-body", "gen:box", [0, r(-lh / 2), 0], params={"w": LEGW, "h": lh, "d": LEGW})])
            for k, (sx, sz) in CORNERS.items()]
    return node(f"lack-{t}", "group", LAY[t], children=[top, *legs])

model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.5, "h": 0.002, "d": 1.1, "outline": False}, material="soft", visible=False),
    table("b"), table("s"),
    node("show-sc", "lib:ikea-115980", [0.0, 0.006, 0.42], [0, 0, 90], visible=False),
]
T = ("b", "s")
SC = {t: [f"sc-{t}-{k}" for k in CORNERS] for t in T}; LG = {t: [f"leg-{t}-{k}" for k in CORNERS] for t in T}
ALL_SC = SC["b"] + SC["s"]; ALL_LG = LG["b"] + LG["s"]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
states = {"bare": {"nodes": vis(ALL_SC + ALL_LG, False)}}
def flipped(t): return {"pos": [LAY[t][0], r(SIZES[t][1] + 0.002), 0], "rot": [180, 0, 0]}
FLIPPED = {f"lack-{t}": flipped(t) for t in T}; FLIPPED["blanket"] = {"visible": True}
def upright(t, at=None): return {"pos": at or LAY[t], "rot": [0, 0, 0]}
steps = []

# --- comprobar piezas: los dos tableros y las ocho patas tumbados sobre la manta
st = {"blanket": {"visible": True}, "show-sc": {"visible": True}, "top-b": {"pos": [0, 0.027, -0.28]}, "top-s": {"pos": [0, 0.027, -0.18]}}
for t in T:
    for i, k in enumerate(CORNERS):
        st[f"leg-{t}-{k}"] = {"visible": True, "pos": [0.0, 0.027, r(0.1 + 0.07 * i)], "rot": [0, 0, 90]}
steps.append({"id": "piezas", "duration": 7, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [{"do": "highlight", "part": ["top-b", "top-s"], "t": [0.3, 1.5]}, {"do": "highlight", "part": ALL_LG, "t": [1.5, 2.7]},
                {"do": "highlight", "part": "show-sc", "t": [2.7, 4.0]}],
    "parts": [{"part": "top-b", "qty": 1}, {"part": "top-s", "qty": 1}, {"part": "leg-b-1", "qty": 4}, {"part": "leg-s-1", "qty": 4}, {"part": "show-sc", "qty": 8}],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 cuatro tornillos dobles en las esquinas de cada tablero (boca abajo): primero el grande y luego el pequeño
st = dict(FLIPPED); st.update(vis(ALL_SC, False)); acts = []
for n, sc in enumerate(ALL_SC):
    p = find(sc, find(f"lack-{sc.split('-')[1]}")["children"])["pos"]; a = 0.4 + n * 0.9
    st[sc] = {"visible": False, "pos": [p[0], r(p[1] - 0.04), p[2]]}
    acts += [{"do": "show", "part": sc, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": sc, "axis": "y", "turns": 6, "advance": 0.04, "t": [r(a), r(a + 0.8)]},
             {"do": "highlight", "part": sc, "t": [r(a), r(a + 0.9)]}]
steps.append({"id": "paso-1", "duration": r(0.4 + 8 * 0.9 + 0.4), "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-sc", "qty": 8}],
    "zoom": [{"in": "sc-b-1", "at": [0, 0.01, 0], "radius": 0.035, "t": [0.4, 2.0], "view": [-0.5, -0.5, -1]}]})

# --- 2 una pata en cada tornillo, girándola a mano hasta el fondo
st = dict(FLIPPED); st.update(vis(ALL_SC)); acts = []
for n, lg in enumerate(ALL_LG):
    t = lg.split("-")[1]; p = find(lg, find(f"lack-{t}")["children"])["pos"]; a = 0.4 + n * 1.2
    st[lg] = {"visible": False, "pos": [p[0], r(p[1] - 0.2), p[2]]}
    acts += [{"do": "show", "part": lg, "t": [r(a), r(a + 0.05)]},
             {"do": "move", "part": lg, "to": [p[0], r(p[1] - 0.035), p[2]], "t": [r(a), r(a + 0.4)]},
             {"do": "screw", "part": lg, "axis": "y", "turns": 6, "advance": 0.035, "t": [r(a + 0.4), r(a + 1.1)]},
             {"do": "highlight", "part": lg, "t": [r(a), r(a + 1.2)]}]
steps.append({"id": "paso-2", "duration": r(0.4 + 8 * 1.2 + 0.4), "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "leg-b-1", "qty": 4}, {"part": "leg-s-1", "qty": 4}],
    "zoom": [{"in": "leg-b-1", "at": [0, 0, 0], "radius": 0.04, "t": [0.4, 1.8], "view": [-0.5, -0.4, -1]}]})

# --- 3 se da la vuelta a las dos mesas (un solo giro continuo cada una) y se ponen de pie
st = dict(FLIPPED); st.update(vis(ALL_SC + ALL_LG)); acts = []
for t in T:
    s, h = SIZES[t]; x = LAY[t][0]
    acts += [{"do": "lay", "part": f"lack-{t}", "to": {"pos": [x, r(h * 0.63), r(-s / 2)], "rot": [90, 0, 0]}, "t": [0.5, 1.2], "ease": "linear"},
             {"do": "lay", "part": f"lack-{t}", "to": upright(t), "t": [1.2, 1.9], "ease": "linear"}]
steps.append({"id": "paso-3", "duration": 3.2, "camera": "work", "use": ["bare"], "state": st, "actions": acts})

# --- 4 la mesa pequeña se mete bajo la grande
st = {"blanket": {"visible": False}, f"lack-b": upright("b", DONE["b"]), "lack-s": upright("s")}; st.update(vis(ALL_SC + ALL_LG))
acts = [{"do": "lay", "part": "lack-s", "to": upright("s", DONE["s"]), "t": [0.5, 2.2], "ease": "inOut"},
        {"do": "highlight", "part": "lack-s", "t": [0.4, 2.4]}]
steps.append({"id": "paso-4", "duration": 3.4, "camera": "work", "use": ["bare"], "state": st, "actions": acts})

END = {"lack-b": upright("b", DONE["b"]), "lack-s": upright("s", DONE["s"]), "blanket": {"visible": False}}; END.update(vis(ALL_SC + ALL_LG))
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare"], "state": END, "actions": []})

product = {
    "id": "ikea-59442727", "added": "2026-12-14T13:45:00Z", "brand": "IKEA", "name": "LACK", "reference": "59442727", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "dimensions": {"width_cm": 55, "depth_cm": 55, "height_cm": 45},
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 1},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.0, 1.9, 1.15], "target": [-0.05, 0, -0.1]},
        "work": {"pos": [0.95, 0.85, 1.3], "target": [-0.05, 0.18, 0]},
        "done": {"pos": [0.9, 0.55, 1.0], "target": [-0.15, 0.2, 0.02], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
