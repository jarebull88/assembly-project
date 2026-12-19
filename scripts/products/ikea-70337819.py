"""Genera products/ikea-70337819/product.json (GLADOM mesa/bandeja 45x53: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-70337819.py products/ikea-70337819/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2544923-1 (4 pasos): dos bastidores (dos patas soldadas a una barra arriba y otra abajo) que vienen plegados y se
abren en cruz como una tijera; el cruce de las barras de arriba se fija con el tornillo 123451 (más largo) y el de abajo con
un 122202 (más corto), con la llave Allen 100006. El aro se apoya en las muescas de los extremos de las barras de arriba, por
dentro de las patas, y se atornilla por sus dos orejetas con dos 122202. La bandeja se encaja encima, sin tornillos.
Coordenadas: x/z horizontales, y hacia arriba; todo centrado en el eje vertical de la mesa (x = 0, z = 0).
"""
import json, math, re, sys
from flat_tools import tool, fit_tools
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
LEG_R, LEG_RAD, LEG_H = 0.215, 0.006, 0.53     # patas en un círculo de 43 cm; la bandeja va por dentro de ellas
BAR_RAD, BOSS_RAD, BOSS_H = 0.005, 0.009, 0.014
TOP_Y, BOT_Y = 0.49, 0.07                       # barras de arriba (con las muescas del aro) y de abajo
RING_R, RING_T = 0.2, 0.005
RING_Y = r(TOP_Y + BAR_RAD + RING_T)            # el aro se apoya encima de las barras
TRAY_R = 0.205
TRAY_Y = r(RING_Y + RING_T)                     # la bandeja se apoya en el aro
ANGLES = {"ne": 45, "nw": 135, "sw": 225, "se": 315}
LEGXZ = {k: (r(LEG_R * math.cos(math.radians(a))), r(LEG_R * math.sin(math.radians(a)))) for k, a in ANGLES.items()}
FOLD = 90                                       # en la caja los dos bastidores vienen plegados, uno sobre otro

def frame(tag, l0, l1, rot):
    """bastidor de dos patas soldadas a su barra de arriba y a la de abajo (la barra va de la pata l0 a la l1)"""
    x, z = LEGXZ[l0]; kids = []
    for k in (l0, l1):
        lx, lz = LEGXZ[k]
        kids.append(node(f"leg-{k}", "gen:cylinder", [lx, 0, lz], params={"r": LEG_RAD, "h": LEG_H}))
    for lvl, y in (("t", TOP_Y), ("b", BOT_Y)):
        kids.append(node(f"bar-{lvl}-{tag}", "gen:cylinder", [x, y, z], rot=[0, rot, 0], params={"r": BAR_RAD, "h": r(2 * LEG_R), "axis": "x"}))
    if tag == "a":
        kids += [node(f"boss-{lvl}", "gen:cylinder", [0, r(y - BOSS_H / 2), 0], params={"r": BOSS_RAD, "h": BOSS_H}) for lvl, y in (("t", TOP_Y), ("b", BOT_Y))]
    return node(f"frame-{tag}", "group", children=kids)
fa = frame("a", "ne", "sw", 135); fb = frame("b", "nw", "se", 45)
sx_t = node("sx-t", "lib:ikea-123451", [0, r(TOP_Y + BOSS_H / 2), 0])
sx_b = node("sx-b", "lib:ikea-122202", [0, r(BOT_Y + BOSS_H / 2), 0])
ring = node("ring", "lib:gladom-ring", [0, RING_Y, 0], rot=[0, -45, 0], params={"r": RING_R, "tube": RING_T})
SR = ["ne", "sw"]                                # las dos orejetas del aro, sobre los extremos de la misma barra
srx = {k: (r(RING_R * math.cos(math.radians(ANGLES[k]))), r(RING_R * math.sin(math.radians(ANGLES[k])))) for k in SR}
sring = [node(f"sr-{k}", "lib:ikea-122202", [srx[k][0], r(RING_Y + 0.002), srx[k][1]]) for k in SR]
TRAY_PROFILE = [[0, 0], [r(TRAY_R - 0.004), 0], [TRAY_R, 0.004], [TRAY_R, 0.03], [r(TRAY_R - 0.0012), 0.03],
                [r(TRAY_R - 0.0012), 0.005], [r(TRAY_R - 0.005), 0.0012], [0, 0.0012]]
tray = node("tray", "group", [0, TRAY_Y, 0], children=[node("tray-dish", "gen:lathe", params={"pts": TRAY_PROFILE})])

model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.3, "h": 0.002, "d": 1.1, "outline": False}, material="soft", visible=False),
    fa, fb, sx_t, sx_b, ring, *sring, tray,
    node("show-key", "lib:ikea-100006", [0.15, 0.003, -0.3], [-90, 0, 0], visible=False),
]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
HW = ["sx-t", "sx-b"] + [f"sr-{k}" for k in SR]
states = {"bare": {"nodes": vis(HW, False)}}
OPEN = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
FOLDED = {"pos": [0, 0, 0], "rot": [0, FOLD, 0]}

def screw_in(id_, t0, dur=0.9, turns=5, dist=0.03):
    p = find(id_)["pos"]; q = [p[0], r(p[1] + dist), p[2]]
    st = {id_: {"visible": False, "pos": q}}
    acts = [{"do": "show", "part": id_, "t": [r(t0), r(t0 + 0.05)]}, {"do": "move", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]},
            {"do": "screw", "part": id_, "axis": "y", "turns": turns, "t": [r(t0), r(t0 + dur)]}, {"do": "highlight", "part": id_, "t": [r(t0), r(t0 + dur + 0.1)]}]
    return st, acts

steps = []
# --- comprobar piezas: los dos bastidores plegados, el aro y la bandeja sobre la manta
st = {"blanket": {"visible": True}, "frame-b": dict(FOLDED), "ring": {"pos": [-0.45, 0.006, 0.3], "rot": [0, -45, 0]},
      "tray": {"pos": [0.42, 0.001, 0.25]}, "show-key": {"visible": True}}
steps.append({"id": "piezas", "duration": 8, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [{"do": "highlight", "part": ["frame-a", "frame-b"], "t": [0.3, 1.5]}, {"do": "highlight", "part": "ring", "t": [1.5, 2.5]},
                {"do": "highlight", "part": "tray", "t": [2.5, 3.5]}, {"do": "highlight", "part": "show-key", "t": [3.5, 4.4]}],
    "parts": [{"part": "frame-a", "qty": 2}, {"part": "ring", "qty": 1}, {"part": "tray", "qty": 1},
              {"part": "sx-t", "qty": 1}, {"part": "sx-b", "qty": 3}, {"part": "show-key", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 se abren los dos bastidores en cruz y se atornilla el tornillo largo en el centro de las barras de arriba
st = {"frame-b": dict(FOLDED), "ring": {"visible": False}, "tray": {"visible": False}}
acts = [{"do": "lay", "part": "frame-b", "to": OPEN, "t": [0.4, 1.8], "ease": "inOut"}, {"do": "highlight", "part": "frame-b", "t": [0.4, 2.0]}]
s_, a_ = screw_in("sx-t", 2.3, dur=1.1, turns=6); st.update(s_); acts += a_
acts.append(tool("allen", [0.12, r(TOP_Y + 0.12), 0.1], [2.1, None], tilt=-30, size=0.14))
steps.append({"id": "paso-1", "duration": 4.0, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "sx-t", "qty": 1}, {"part": "show-key", "qty": 1}],
    "zoom": [{"in": "boss-t", "at": [0, 0.012, 0], "radius": 0.035, "t": [2.1, 4.0], "view": [-0.4, -0.6, -0.7]}]})

# --- 2 el tornillo corto en el centro de las barras de abajo
st = {"sx-t": {"visible": True}, "ring": {"visible": False}, "tray": {"visible": False}}
s_, a_ = screw_in("sx-b", 0.4, dur=1.1, turns=6); st.update(s_); acts = a_
acts.append(tool("allen", [0.12, r(BOT_Y + 0.12), 0.1], [0.2, None], tilt=-30, size=0.14))
steps.append({"id": "paso-2", "duration": 2.2, "camera": "low", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "sx-b", "qty": 1}],
    "zoom": [{"in": "boss-b", "at": [0, 0.012, 0], "radius": 0.035, "t": [0.2, 2.2], "view": [-0.4, -0.6, -0.7]}]})
D2 = ["sx-t", "sx-b"]

# --- 3 el aro baja hasta las muescas de las barras y se atornilla por sus dos orejetas
st = dict(vis(D2)); st["tray"] = {"visible": False}; st["ring"] = {"pos": [0, r(RING_Y + 0.2), 0], "rot": [0, -45, 0]}
acts = [{"do": "move", "part": "ring", "to": [0, RING_Y, 0], "t": [0.3, 1.3]}, {"do": "highlight", "part": "ring", "t": [0.3, 1.5]}]
a = 1.6
for k in SR:
    s_, a_ = screw_in(f"sr-{k}", a, dur=0.9, turns=5); st.update(s_); acts += a_; a += 1.2
acts.append(tool("allen", [r(srx["ne"][0] + 0.1), r(RING_Y + 0.12), r(srx["ne"][1] + 0.05)], [1.5, None], tilt=-30, size=0.14))
steps.append({"id": "paso-3", "duration": r(a + 0.3), "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "ring", "qty": 1}, {"part": "sx-b", "qty": 2}],
    "zoom": [{"in": "sr-ne", "at": [0, -0.004, 0], "radius": 0.04, "t": [1.5, 2.8], "view": [0.35, -0.85, 0.35]},
             {"in": "sr-sw", "at": [0, -0.004, 0], "radius": 0.04, "t": [2.8, 4.0], "view": [-0.35, -0.85, -0.35]}]})
D3 = D2 + [f"sr-{k}" for k in SR]

# --- 4 la bandeja se encaja encima, dentro de las patas
st = dict(vis(D3)); st["tray"] = {"pos": [0, r(TRAY_Y + 0.25), 0]}
acts = [{"do": "move", "part": "tray", "to": [0, TRAY_Y, 0], "t": [0.4, 1.6]}, {"do": "highlight", "part": "tray", "t": [0.4, 1.8]}]
steps.append({"id": "paso-4", "duration": 2.4, "camera": "work", "use": ["bare"], "state": st, "actions": acts})

steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare"], "state": dict(vis(D3)), "actions": [],
              "notes": [{"type": "warning", "text": "notes.fragile"}]})

product = {
    "id": "ikea-70337819", "added": "2026-12-16T12:00:00Z", "brand": "IKEA", "name": "GLADOM", "reference": "70337819", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/gladom-mesa-bandeja-blanco-70337819/",
    "variants": [
        {"reference": "10534002", "photo": "photo-azul.webp"},
        {"reference": "70578451", "photo": "photo-gris-verdoso.webp"},
        {"reference": "50411990", "photo": "photo-negro.webp"},
    ],
    "manual": "AA-2544923-1",
    "dimensions": {"width_cm": 45, "depth_cm": 45, "height_cm": 53},
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 1},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.2, 1.3, 1.6], "target": [0.0, 0.2, 0.0]},
        "work": {"pos": [0.8, 1.15, 1.0], "target": [0, 0.4, 0]},
        "low": {"pos": [0.75, 0.5, 0.95], "target": [0, 0.15, 0]},
        "done": {"pos": [1.05, 0.7, 1.0], "target": [0, 0.3, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
