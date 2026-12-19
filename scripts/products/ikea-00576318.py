"""Genera products/ikea-00576318/product.json (KNARREVIK mesita de noche 37x28x45: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-00576318.py products/ikea-00576318/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2547696-1 (6 viñetas). Mesa de chapa negra: un tablero de arriba y una balda, cada uno con un faldón de 3 cm
alrededor, y cuatro patas de tubo cuadrado. Cada pata se atornilla a dos lados del faldón del tablero (2 tornillos) y a
dos lados del faldón de la balda (otros 2): 16 tornillos 10118490 con la llave Allen 100006. Se monta boca abajo sobre
la manta (viñetas 1–5) y se le da la vuelta (viñeta 6).
Coordenadas: la mesa de pie, x a lo ancho, y arriba, z hacia delante. Todo cuelga del grupo `knarr`.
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
W, D, H, T = 0.37, 0.28, 0.45, 0.002           # mesa y grosor de la chapa
LIP = 0.03                                     # alto del faldón
LW = 0.025                                     # lado de la pata
FOOT = 0.006
Y_TOP, Y_SH = r(H - T / 2), r(0.28 - T / 2)    # centro de la chapa del tablero y de la balda (cara de arriba a 45 y 28 cm)
Y_SCR = {"t": 0.435, "s": 0.265}               # altura de los tornillos: centro del faldón
LX, LZ = r(W / 2 - LW / 2), r(D / 2 - LW / 2)       # las patas van por FUERA del faldón: su cara de fuera es el borde de la mesa
WT, DT = r(W - 2 * T), r(D - 2 * T)                   # chapa con faldón (cabe dentro de las patas)
LEGS = {"leg-1": (-1, 1), "leg-2": (1, 1), "leg-3": (1, -1), "leg-4": (-1, -1)}   # (signo de x, signo de z)
LEG_Y = r(FOOT + (H - T - FOOT) / 2)

def tray(id, y):
    """chapa con faldón de 3 cm alrededor; y = centro de la chapa"""
    lipy = -(T / 2 + LIP / 2)
    kids = [node(f"{id}-plate", "gen:box", params={"w": WT, "h": T, "d": DT}),
            node(f"{id}-lip-f", "gen:box", [0, lipy, r(DT / 2 - T / 2)], params={"w": WT, "h": LIP, "d": T}),
            node(f"{id}-lip-b", "gen:box", [0, lipy, r(-DT / 2 + T / 2)], params={"w": WT, "h": LIP, "d": T}),
            node(f"{id}-lip-l", "gen:box", [r(-WT / 2 + T / 2), lipy, 0], params={"w": T, "h": LIP, "d": r(DT - 2 * T)}),
            node(f"{id}-lip-r", "gen:box", [r(WT / 2 - T / 2), lipy, 0], params={"w": T, "h": LIP, "d": r(DT - 2 * T)})]
    return node(id, "group", [0, y, 0], children=kids)

def leg(id, sx, sz):
    """pata de ángulo (media tubo cuadrado): dos chapas en L, abierta hacia dentro de la mesa"""
    h = r(H - T)
    kids = [node(f"{id}-pa", "gen:box", [r(sx * (LW / 2 - T / 2)), r(h / 2), 0], params={"w": T, "h": h, "d": LW}),
            node(f"{id}-pb", "gen:box", [0, r(h / 2), r(sz * (LW / 2 - T / 2))], params={"w": LW, "h": h, "d": T})]
    # pie: un triángulo macizo (taco de plástico) que cierra el ángulo por abajo
    h2 = LW / 2
    kids.append(node(f"{id}-foot", "gen:prism", [0, 0.006, 0], params={"axis": "y", "w": 0.012, "tone": "dark",
        "pts": [[sx * h2, sz * h2], [-sx * h2, sz * h2], [sx * h2, -sz * h2]]}))
    # dos tornillos (uno por cada cara de fuera, hacia los dos faldones) en el tablero (t) y en la balda (s)
    for lv in ("t", "s"):
        y = Y_SCR[lv]
        kids.append(node(f"{id}-{lv}x", "lib:ikea-10118490", [sx * (LW / 2), y, 0], rot=[0, 0, -90 * sx], visible=True))
        kids.append(node(f"{id}-{lv}z", "lib:ikea-10118490", [0, y, sz * (LW / 2)], rot=[90 * sz, 0, 0], visible=True))
    return node(id, "group", [sx * LX, 0, sz * LZ], children=kids)

top = tray("top", Y_TOP)
shelf = tray("shelf", Y_SH)
legs = [leg(i, *s) for i, s in LEGS.items()]
# la y de los tornillos va respecto al suelo (el grupo de la pata está en y = 0), pero el tubo cuelga de LEG_Y:
knarr = node("knarr", "group", children=[top, shelf, *legs])

SHOW = [
    ("show-sc", "lib:ikea-10118490", [-0.12, 0.006, 0.42], [0, 0, 90]),
    ("show-key", "lib:ikea-100006", [0.1, 0.003, 0.42], [-90, 0, 0]),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.1], params={"w": 1.5, "h": 0.002, "d": 1.1, "outline": False}, material="soft", visible=False),
    knarr,
    *[node(i, u, p, rot=rt, visible=False) for i, u, p, rt in SHOW],
]

# ---------------- utilidades ----------------
def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
SCREWS = {i: [f"{i}-{lv}{a}" for lv in ("t", "s") for a in "xz"] for i in LEGS}
ALL_SC = sum(SCREWS.values(), [])
BOARDS = ["top", "shelf", *LEGS]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
states = {"bare": {"nodes": vis(ALL_SC, False)}}

def build(boards, extra=()):
    st = {b: {"visible": b in boards} for b in BOARDS}
    st.update(vis(extra)); return st

def axis_of(id_):
    rot = find(id_).get("rot") or [0, 0, 0]
    v = [0.0, 1.0, 0.0]
    for ax, ang in zip("xyz"[::-1], rot[::-1]):
        a = math.radians(ang); c, s = math.cos(a), math.sin(a); x, y, z = v
        if ax == "x": v = [x, y * c - z * s, y * s + z * c]
        elif ax == "y": v = [x * c + z * s, y, -x * s + z * c]
        else: v = [x * c - y * s, x * s + y * c, z]
    k = max(range(3), key=lambda i: abs(v[i]))
    return "xyz"[k], (1 if v[k] > 0 else -1)

def insert_from(id_, axis, dist, t0, dur=0.7, hl=True):
    p = list(find(id_).get("pos", [0, 0, 0])); q = list(p); q["xyz".index(axis)] = r(q["xyz".index(axis)] + dist)
    a = [{"do": "insert", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]}]
    if hl: a.append({"do": "highlight", "part": id_, "t": [r(max(0, t0 - 0.2)), r(t0 + dur + 0.3)]})
    return {id_: {"visible": True, "pos": q}}, a

def screw_in(ids_, t0, gap=0.5, dist=0.012, turns=3, dur=0.7):
    """tornillos que aparecen fuera de su faldón y entran girando"""
    st, acts = {}, []
    for k, i in enumerate(ids_):
        ax, sg = axis_of(i); p = find(i)["pos"]; q = list(p); q["xyz".index(ax)] = r(q["xyz".index(ax)] + sg * dist)
        st[i] = {"visible": False, "pos": q}
        a = t0 + k * gap
        acts.append({"do": "show", "part": i, "t": [r(a), r(a + 0.05)]})
        if ax == "z":     # con la orientación de los tornillos de las caras z el giro va en el eje del tornillo (y)
            acts += [{"do": "move", "part": i, "to": p, "t": [r(a), r(a + dur)]}, {"do": "screw", "part": i, "axis": "y", "turns": turns, "t": [r(a), r(a + dur)]}]
        else:
            acts.append({"do": "screw", "part": i, "axis": ax, "turns": turns, "advance": r(-sg * dist), "t": [r(a), r(a + dur)]})
        acts.append({"do": "highlight", "part": i, "t": [r(a), r(a + dur + 0.1)]})
    return st, acts

SIDE_L = {"knarr": {"pos": [r(H / 2), r(W / 2 + 0.002), 0], "rot": [0, 0, 90]}, "blanket": {"visible": True}}      # apoyada en el lado de la izquierda
SIDE_R = {"knarr": {"pos": [r(-H / 2), r(W / 2 + 0.002), 0], "rot": [0, 0, -90]}, "blanket": {"visible": True}}    # apoyada en el de la derecha
LYING_Z = {"knarr": {"pos": [0, r(D / 2 + 0.002), r(-H / 2)], "rot": [90, 0, 0]}, "blanket": {"visible": True}}   # apoyada en el lado de atrás (z+ abajo)
TURN_UP = {"pos": [0, 0.16, 0], "rot": [0, 0, 0]}   # a medio giro: derecha y levantada
UPRIGHT = {"knarr": {"pos": [0, 0, 0], "rot": [0, 0, 0]}}
FLIPPED = {"knarr": {"pos": [0, r(H + 0.002), 0], "rot": [180, 0, 0]}, "blanket": {"visible": True}}
steps = []

# --- comprobar piezas: todo tumbado sobre la manta
st = {"blanket": {"visible": True},
      "top": {"pos": [-0.3, 0.033, -0.2]}, "shelf": {"pos": [0.15, 0.033, -0.2]}}
for i, k in enumerate(LEGS):
    st[k] = {"pos": [0.15, 0.0145, r(0.05 + 0.045 * i)], "rot": [0, 0, 90]}
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 7, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": ["top", "shelf"], "t": [0.3, 1.5]},
        {"do": "highlight", "part": list(LEGS), "t": [1.5, 2.7]},
        {"do": "highlight", "part": ["show-sc", "show-key"], "t": [2.7, 4.0]},
    ],
    "parts": [{"part": "top", "qty": 1}, {"part": "shelf", "qty": 1}, {"part": "leg-1", "qty": 4}, {"part": "show-sc", "qty": 16}, {"part": "show-key", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

def leg_screws(legs_, lv):
    return [i for l in legs_ for i in SCREWS[l] if i.split("-")[-1][0] == lv]

# --- 1–3 primero la balda y las cuatro patas, por fuera y de una en una, girando el conjunto como en el manual
def flip_to(t0, pose):
    """el conjunto se levanta un poco y gira de una vez hasta la otra posición: velocidad de giro constante (sin parada a
    medio camino) y siempre por encima de la manta"""
    return [{"do": "lay", "part": "knarr", "to": TURN_UP, "t": [r(t0), r(t0 + 0.8)], "ease": "linear"},
            {"do": "lay", "part": "knarr", "to": pose["knarr"], "t": [r(t0 + 0.8), r(t0 + 1.6)], "ease": "linear"}]

def leg_step(sid, new, placed, screwed, pose, end_pose=None, boards=("shelf",), tray=None, level="s", hand=None):
    """new: patas que se atornillan en este paso; tray: tablero que entra por los extremos de las patas"""
    st = build(list(boards) + placed + list(new), screwed); st.update(pose); acts = []
    t0 = 0.4
    if tray:
        s_, a_ = insert_from(tray, "y", 0.3, t0, 1.2); st.update(s_); acts += a_; t0 += 1.5
    elif sid == "paso-1" or sid == "paso-2":
        pass
    for k, l in enumerate(new):
        if not tray:
            s_, a_ = insert_from(l, "y", -0.3, t0, 0.8); st.update(s_); acts += a_
        s_, a_ = screw_in(leg_screws([l], level), t0 + (1.0 if not tray else 0.0), gap=0.5); st.update(s_); acts += a_
        t0 += 2.6 if not tray else 1.6
    dur = r(t0 + 0.2)
    acts.append(tool("allen", [0.17, 0.42, 0.22], [1.3, None], tilt=-30, size=0.14))
    if end_pose:
        acts += flip_to(dur, end_pose); dur = r(dur + 1.6)
    return {"id": sid, "duration": dur, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
            "parts": [{"part": "leg-1", "qty": len(new)}, {"part": "show-sc", "qty": 2 * len(new)}, {"part": "show-key", "qty": 1}]}

S1 = leg_screws(["leg-2"], "s")
s_ = leg_step("paso-1", ["leg-2"], [], [], SIDE_L, SIDE_R)
s_["zoom"] = [{"in": "leg-2-sx", "at": [0, 0.002, 0], "radius": 0.025, "t": [1.6, 3.0], "view": [0.2, -1, -0.5]}]
steps.append(s_)
steps.append(leg_step("paso-2", ["leg-1"], ["leg-2"], S1, SIDE_R, LYING_Z))
SH_DONE = leg_screws(["leg-1", "leg-2"], "s")
steps.append(leg_step("paso-3", ["leg-3", "leg-4"], ["leg-1", "leg-2"], SH_DONE, LYING_Z, SIDE_L))
SH_DONE = leg_screws(list(LEGS), "s")

# --- 4–5 con las cuatro patas y la balda, entra el tablero de arriba por los extremos de las patas y se atornillan de dos en dos
a = leg_step("paso-4", ["leg-2", "leg-3"], list(LEGS), SH_DONE, SIDE_L, SIDE_R, boards=("shelf", "top"), tray="top", level="t")
steps.append(a)
T_DONE = leg_screws(["leg-2", "leg-3"], "t")
b = leg_step("paso-5", ["leg-1", "leg-4"], list(LEGS), SH_DONE + T_DONE, SIDE_R, None, boards=("shelf", "top"), level="t")
b["actions"] = [x for x in b["actions"] if x.get("do") != "insert"]
for l in ("leg-1", "leg-4"): b["state"][l] = {"visible": True, "pos": find(l)["pos"]}
b["state"]["top"] = {"visible": True}
d0 = b["duration"]
b["actions"] += [{"do": "lay", "part": "knarr", "to": {"pos": [-0.11, 0.16, 0], "rot": [0, 0, -45]}, "t": [r(d0), r(d0 + 0.7)], "ease": "linear"},
                 {"do": "lay", "part": "knarr", "to": UPRIGHT["knarr"], "t": [r(d0 + 0.7), r(d0 + 1.4)], "ease": "linear"}]
b["duration"] = r(d0 + 1.8)
steps.append(b)
ALL_DONE = ALL_SC

# --- 6 de pie: se aprietan los 16 tornillos
st = build(BOARDS, ALL_DONE); st.update(UPRIGHT)
acts = [{"do": "highlight", "part": ALL_SC, "t": [0.6, 3.2]}, tool("allen", [0.2, 0.33, 0.2], [0.6, None], tilt=-30, size=0.14)]
steps.append({"id": "paso-6", "duration": 4.0, "camera": "done-still", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-sc", "qty": 16}, {"part": "show-key", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.square"}]})

END = build(BOARDS, ALL_DONE)
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare"], "state": END, "actions": [],
    "notes": [{"type": "warning", "text": "notes.fragile"}]})

product = {
    "id": "ikea-00576318", "added": "2026-12-14T10:20:04Z", "brand": "IKEA", "name": "KNARREVIK", "reference": "00576318", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/knarrevik-mesita-noche-negro-00576318/",
    "manual": "AA-2547696-1",
    "dimensions": {"width_cm": 37, "depth_cm": 28, "height_cm": 45},
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 1},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.0, 1.3, 1.1], "target": [-0.05, 0, 0.1]},
        "work": {"pos": [0.75, 0.9, 1.0], "target": [0, 0.2, 0]},
        "work-back": {"pos": [-0.75, 0.9, -1.0], "target": [0, 0.2, 0]},
        "flip": {"pos": [1.0, 0.8, 1.3], "target": [0, 0.22, 0]},
        "done-still": {"pos": [0.9, 0.6, 1.1], "target": [0, 0.22, 0]},
        "done": {"pos": [0.9, 0.6, 1.1], "target": [0, 0.22, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
