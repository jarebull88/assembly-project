"""Genera products/ikea-40525275/product.json (BILLY altillo 40x28x35: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-40525275.py products/ikea-40525275/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2287627-4 (el mismo que el de los demás altillos; 12 viñetas). Dos laterales (con filas de agujeros y 3 pernos 118331 cada uno), el fondo (tablero de
40 × 35 con espigas 101351 y 4 excéntricas 119081 en la cara de atrás) y el tablero de arriba (espigas 101345 y 2
excéntricas de cruz 103114). Se monta tumbado sobre el lateral izquierdo (como la BILLY); un tornillo 114667; dos
escuadras 106989 con arandela y tornillo 109041 sobre el tablero de arriba; encima de la librería (40 × 28) con dos
pernos de unión 108001 y dos excéntricas 119081 en los laterales; las escuadras se fijan a la pared.
Coordenadas del altillo de pie: x a lo ancho, y arriba (base en y = 0), z hacia delante (trasera en z = −D/2).
Los herrajes cuelgan de la tabla en la que se ponen y viajan con ella.
"""
import json, re, sys
from flat_tools import tool, fit_tools, widen
r = lambda v: round(v, 4)

def node(id, use, pos=None, rot=None, params=None, material=None, visible=None, children=None):
    n = {"id": id, "use": use}
    if params: n["params"] = params
    if material: n["material"] = material
    if pos: n["pos"] = [r(x) for x in pos]
    if rot: n["rot"] = rot
    if visible is not None: n["visible"] = visible
    if children: n["children"] = children
    return n

# ---------------- medidas ----------------
W, D, H, T = 0.40, 0.28, 0.35, 0.018
XS, XI = r(W / 2 - T / 2), r(W / 2 - T)
WB = r(W - 2 * T)                                # tableros entre laterales
HB = r(H - T)                                    # alto del fondo (llega hasta el tablero de arriba)
Z_BK = r(-D / 2 + T / 2)                         # el fondo, al ras de atrás
Y_TOP = r(H - T / 2)
Y_BK = r(HB / 2)
BY = [r(Y_BK - 0.12), r(Y_BK + 0.12)]            # alturas de los pernos del fondo
DY = [-0.07, 0.07]                               # espigas del fondo (respecto a su centro)
DZ = [0.07, -0.07]                               # espigas del tablero de arriba
COLS = [0.098, -0.088]                           # columnas de agujeros de las baldas
HOLE_Y0, PITCH, NHOLES = 0.05, 0.032, 7
CAM_IN = 0.034
Z_WALL = r(-D / 2 - 0.003)                       # pared 3 mm detrás del altillo
BRK_X = [-0.1, 0.1]
Y_ARM = r(H + 0.002)                             # el brazo de la escuadra apoya sobre el tablero de arriba
ZU = 0.09                                        # pernos de unión y excéntricas del pie (z)

def box(id, pos, w, h, d, children=None, rot=None):
    return node(id, "group", pos, rot=rot, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d})] + (children or []))

def side(s):
    sx = -1 if s == "l" else 1
    inner = -sx * 0.0092
    holes = [node(f"side-{s}-holes-{k}", "gen:hole-row", [inner, HOLE_Y0, z], rot=[0, -90 * -sx, 0], params={"count": NHOLES, "pitch": PITCH, "r": 0.0025})
             for k, z in (("f", COLS[0]), ("b", COLS[1]))]
    bolts = [node(f"bo-{s}-t", "lib:ikea-118331", [-sx * T / 2, Y_TOP, 0], rot=[0, 0, 90 * sx])]                # tablero de arriba
    bolts += [node(f"bo-{s}-b{i+1}", "lib:ikea-118331", [-sx * T / 2, y, Z_BK], rot=[0, 0, 90 * sx]) for i, y in enumerate(BY)]  # fondo
    foot = [node(f"cs-{s}", "lib:ikea-119081", [-sx * T / 2, 0.035, ZU], rot=[0, 0, 90 * sx])]                 # excéntrica del pie
    scr = [node("sw", "lib:ikea-114667", [-T / 2, 0.035, 0.115], rot=[0, 0, 90 * sx])] if s == "l" else []     # tornillo suelto del paso 8
    return node(f"side-{s}", "group", [sx * XS, 0, 0],
                children=[node(f"side-{s}-board", "gen:box", [0, H / 2, 0], params={"w": T, "h": H, "d": D})] + holes + bolts + foot + scr)

back = box("back", [0, Y_BK, Z_BK], WB, HB, T, [
    *[node(f"dr-{s}{i+1}", "lib:ikea-101351", [e * WB / 2, y, 0], rot=[0, 0, 90]) for s, e in (("l", -1), ("r", 1)) for i, y in enumerate(DY)],
    *[node(f"cm-b{k+1}", "lib:ikea-119081", [e * r(WB / 2 - CAM_IN), y - Y_BK, -T / 2], rot=[-90, 0, 0])
      for k, (e, y) in enumerate([(-1, BY[0]), (-1, BY[1]), (1, BY[0]), (1, BY[1])])],
])
top = box("top", [0, Y_TOP, 0], WB, T, D, [
    *[node(f"dt-{s}{i+1}", "lib:ikea-101345", [e * WB / 2, 0, z], rot=[0, 0, 90]) for s, e in (("l", -1), ("r", 1)) for i, z in enumerate(DZ)],
    *[node(f"cm-t{k+1}", "lib:ikea-103114", [e * r(WB / 2 - CAM_IN), T / 2, 0], rot=None if e > 0 else [0, 180, 0]) for k, e in enumerate((-1, 1))],
])

# escuadras sobre el tablero de arriba, con arandela y tornillo 109041; tornillos de pared en la aleta
BRK, ARM_HW, WALL_HW = [], [], []
for i, x in enumerate(BRK_X):
    BRK.append(node(f"brk-{i+1}", "lib:ikea-106989", [x, Y_ARM, Z_WALL]))
    ARM_HW += [node(f"awa-{i+1}", "lib:ikea-100823", [x, r(Y_ARM + 0.0012), r(Z_WALL + 0.045)]),
               node(f"asc-{i+1}", "lib:ikea-109041", [x, r(Y_ARM + 0.0012), r(Z_WALL + 0.045)])]
    WALL_HW += [node(f"wwa-{i+1}", "lib:ikea-100823", [x, r(Y_ARM + 0.024), r(Z_WALL + 0.002)], rot=[90, 0, 0]),
                node(f"wsc-{i+1}", "lib:wall-screw", [x, r(Y_ARM + 0.024), r(Z_WALL + 0.0032)], rot=[90, 0, 0])]

alt = node("alt", "group", children=[side("l"), side("r"), back, top, *BRK, *ARM_HW, *WALL_HW])

# la librería de abajo (solo su parte de arriba) con los dos pernos de unión
UH = 0.45                                        # la librería de abajo, solo 45 cm de alto: el altillo se apoya en y = UH
unit = node("unit", "group", visible=False, children=[
    node("unit-sl", "gen:box", [-XS, UH / 2, 0], params={"w": T, "h": UH, "d": D}),
    node("unit-sr", "gen:box", [XS, UH / 2, 0], params={"w": T, "h": UH, "d": D}),
    node("unit-top", "gen:box", [0, UH - T / 2, 0], params={"w": WB, "h": T, "d": D}),
    *[node(f"ub-{s}", "lib:ikea-108001", [e * r(XI - 0.0065), UH, ZU]) for s, e in (("l", -1), ("r", 1))],
])

SHOW = [  # herrajes de muestra para comprobar la caja, a escala real
    ("show-bolt", "lib:ikea-118331", [-0.44, 0.006, 0.95], [0, 0, 90]),
    ("show-dw", "lib:ikea-101351", [-0.34, 0.004, 0.95], [0, 0, 90]),
    ("show-sw", "lib:ikea-114667", [-0.25, 0.004, 0.95], [0, 0, 90]),
    ("show-dws", "lib:ikea-101345", [-0.17, 0.004, 0.95], [0, 0, 90]),
    ("show-ub", "lib:ikea-108001", [-0.08, 0.0, 0.95], [0, 0, 90]),
    ("show-cam", "lib:ikea-119081", [0.01, 0.012, 0.95], None),
    ("show-camc", "lib:ikea-103114", [0.1, 0.012, 0.95], None),
    ("show-asc", "lib:ikea-109041", [0.19, 0.0042, 0.95], [0, 0, 90]),
    ("show-wa", "lib:ikea-100823", [0.27, 0.0, 0.95], None),
    ("show-brk", "lib:ikea-106989", [0.4, 0.002, 0.95], [-90, 0, 0]),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.2], params={"w": 2.2, "h": 0.002, "d": 1.8, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.0, r(Z_WALL - 0.01)], params={"w": 3.0, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    unit,
    alt,
    *[node(i, u, p, rot=rt, visible=False) for i, u, p, rt in SHOW],
]

# ---------------- visibilidad ----------------
def ids_of(nodes): return [n["id"] for n in nodes]
def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
def kids(b, prefix): return [n["id"] for n in find(b)["children"] if n["id"].startswith(prefix)]
BO = {s: kids(f"side-{s}", "bo-") for s in ("l", "r")}
ALL_HW = (kids("back", "dr-") + kids("back", "cm-") + kids("top", "dt-") + kids("top", "cm-") + BO["l"] + BO["r"]
          + kids("side-l", "cs-") + kids("side-r", "cs-") + ["sw"] + ids_of(ARM_HW + WALL_HW) + [f"ub-{s}" for s in "lr"])
BOARDS = ["side-l", "side-r", "back", "top", "brk-1", "brk-2"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
states = {"bare": {"nodes": {**vis(ALL_HW, False)}}, "wall": {"nodes": {"wall": {"visible": True}}}}
def build(boards, hw=()):
    st = {b: {"visible": b in boards} for b in BOARDS}
    st.update(vis(hw)); return st

def insert_from(id_, axis, dist, t0, dur=0.7, hl=True):
    p = list(find(id_)["pos"]); q = list(p); q["xyz".index(axis)] = r(q["xyz".index(axis)] + dist)
    a = [{"do": "insert", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]}]
    if hl: a.append({"do": "highlight", "part": id_, "t": [r(max(0, t0 - 0.2)), r(t0 + dur + 0.3)]})
    return {id_: {"visible": True, "pos": q}}, a

def cams_seq(ids_, t0, tool_at, tool_name="screwdriver-flat", dist=0.03, axis="y"):
    """las excéntricas entran en su agujero y giran media vuelta"""
    st, acts = {}, []
    for j, i in enumerate(ids_):
        p = find(i)["pos"]; q = list(p)
        rot = find(i).get("rot")
        st[i] = {"visible": True}
        a = t0 + j * 0.5
        acts += [{"do": "screw", "part": i, "axis": "y", "turns": 0.5, "t": [r(a + 0.45), r(a + 0.85)]}]
    acts.append({"do": "highlight", "part": list(ids_), "t": [r(t0), r(t0 + len(ids_) * 0.5 + 0.5)]})
    acts.append(tool(tool_name, tool_at, [r(t0 + 0.3), r(t0 + len(ids_) * 0.5 + 0.5)], tilt=160 if tool_name == "screwdriver-flat" else -20, size=0.16))
    return st, acts

lie = lambda th: r(th / 2 + 0.002)
LYING = {"alt": {"pos": [r(H / 2), r(W / 2 + 0.002), 0], "rot": [0, 0, 90]}, "blanket": {"visible": True}}
steps = []
LY = ["bare"]

# --- comprobar piezas: todo tumbado sobre la manta
st = {"blanket": {"visible": True}, "unit": {"visible": False},
      "alt": {"pos": [0, 0, 0]},
      "side-l": {"pos": [r(H / 2 - 0.0), lie(T), -0.35], "rot": [0, 0, 90]}, "side-r": {"pos": [r(H / 2), lie(T), 0.0], "rot": [0, 0, 90]},
      "back": {"pos": [0.0, lie(T), 0.35], "rot": [90, 0, 0]}, "top": {"pos": [0.0, lie(T), -0.7]}}
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 9, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": ["side-l", "side-r"], "t": [0.3, 1.3]},
        {"do": "highlight", "part": ["back", "top"], "t": [1.3, 2.3]},
        {"do": "highlight", "part": ["show-bolt", "show-dw", "show-dws", "show-sw", "show-ub"], "t": [2.5, 4.0]},
        {"do": "highlight", "part": ["show-cam", "show-camc", "show-asc", "show-wa", "show-brk"], "t": [4.0, 5.5]},
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("side-l", 2), ("back", 1), ("top", 1), ("show-bolt", 6), ("show-dw", 4), ("show-dws", 4),
              ("show-sw", 1), ("show-ub", 2), ("show-cam", 6), ("show-camc", 2), ("show-asc", 2), ("show-wa", 4), ("show-brk", 2)]],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 cuatro espigas 101351 (estriadas en hélice) en los extremos del fondo, tumbado sobre la manta
LAYB = {"back": {"pos": [0.0, lie(T), 0.0], "rot": [90, 0, 0]}}
st = build(["back"]); st.update(LAYB); st["blanket"] = {"visible": True}; acts = []
for k, i in enumerate(kids("back", "dr-")):
    ex = -1 if "-l" in i else 1
    s_, a_ = insert_from(i, "x", ex * 0.04, 0.4 + k * 0.4, 0.45, hl=False); st.update(s_); acts += a_
acts += [{"do": "highlight", "part": kids("back", "dr-"), "t": [0.3, 2.2]}, tool("hammer", [0.5, 0.08, 0.15], [0.3, 2.2], tilt=-30)]
steps.append({"id": "paso-1", "duration": 3.0, "camera": "flat", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-dw", "qty": 4}],
    "notes": [{"type": "info", "text": "notes.dowels"}]})
DONE = kids("back", "dr-")

# --- 2 cuatro espigas 101345 (rectas) en los extremos del tablero de arriba
st = build(["top"]); st.update({"top": {"visible": True, "pos": [0.0, lie(T), 0.0]}}); st["blanket"] = {"visible": True}; acts = []
for k, i in enumerate(kids("top", "dt-")):
    ex = -1 if "-l" in i else 1
    s_, a_ = insert_from(i, "x", ex * 0.04, 0.4 + k * 0.4, 0.45, hl=False); st.update(s_); acts += a_
acts += [{"do": "highlight", "part": kids("top", "dt-"), "t": [0.3, 2.2]}, tool("hammer", [0.5, 0.08, 0.15], [0.3, 2.2], tilt=-30)]
steps.append({"id": "paso-2", "duration": 3.0, "camera": "flat", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-dws", "qty": 4}]})
DONE += kids("top", "dt-")

# --- 3 seis pernos 118331 en los dos laterales, tumbados (tres en cada uno)
LAYS = {"side-l": {"pos": [r(H / 2), lie(T), -0.2], "rot": [0, 0, 90]}, "side-r": {"pos": [r(-H / 2), lie(T), 0.2], "rot": [0, 0, -90]}}
st = build(["side-l", "side-r"]); st.update(LAYS); st["blanket"] = {"visible": True}; acts = []
for k, i in enumerate(BO["l"] + BO["r"]):
    n = find(i); sx = -1 if "-l-" in i else 1; p = n["pos"]
    st[i] = {"visible": False, "pos": [r(p[0] - sx * 0.012), p[1], p[2]]}
    a = 0.4 + k * 0.45
    acts += [{"do": "show", "part": i, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": i, "axis": "x", "turns": 4, "advance": r(sx * 0.012), "t": [r(a), r(a + 0.8)]},
             {"do": "highlight", "part": i, "t": [r(a), r(a + 0.9)]}]
acts.append(tool("screwdriver-cross", [0.2, 0.18, 0.0], [0.3, r(0.4 + 6 * 0.45 + 0.6)], tilt=-20))
steps.append({"id": "paso-3", "duration": r(0.4 + 6 * 0.45 + 1.0), "camera": "flat", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-bolt", "qty": 6}], "notes": [{"type": "info", "text": "notes.bolts"}]})
DONE += BO["l"] + BO["r"]

# --- 4 el fondo y el tablero de arriba sobre el lateral tumbado
st = build(["side-l", "back", "top"], DONE); st.update(LYING); acts = []
s_, a_ = insert_from("back", "x", 0.14, 0.4, 1.0); st.update(s_); acts += a_
s_, a_ = insert_from("top", "x", 0.14, 1.2, 1.0); st.update(s_); acts += a_
steps.append({"id": "paso-4", "duration": 3.4, "camera": "lying", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "back", "qty": 1}, {"part": "top", "qty": 1}]})

# --- 5 el otro lateral encima
st = build(["side-l", "back", "top", "side-r"], DONE); st.update(LYING)
s_, a_ = insert_from("side-r", "x", 0.2, 0.4, 1.4); st.update(s_)
steps.append({"id": "paso-5", "duration": 2.6, "camera": "lying", "use": LY, "state": st, "actions": a_,
    "parts": [{"part": "side-l", "qty": 1}]})

# --- 6 dos excéntricas de cruz 103114 en la cara de arriba del tablero
FRAME = ["side-l", "back", "top", "side-r"]
CT = kids("top", "cm-")
st = build(FRAME, DONE); st.update(LYING)
for i in CT:
    p = find(i)["pos"]; st[i] = {"visible": True, "pos": [p[0], r(p[1] + 0.03), p[2]]}
acts = []
for j, i in enumerate(CT):
    p = find(i)["pos"]; a = 0.4 + j * 0.6
    acts += [{"do": "insert", "part": i, "to": p, "t": [r(a), r(a + 0.4)]}, {"do": "screw", "part": i, "axis": "y", "turns": 0.5, "t": [r(a + 0.45), r(a + 0.95)]}]
acts += [{"do": "highlight", "part": CT, "t": [0.3, 2.0]}, tool("screwdriver-cross", [-0.3, 0.5, 0.3], [0.5, 2.0], tilt=-20)]
steps.append({"id": "paso-6", "duration": 3.0, "camera": "lying", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "show-camc", "qty": 2}],
    "zoom": [{"in": "cm-t1", "at": [0, 0, 0], "radius": 0.03, "t": [0.3, 3.0], "view": [-1, 0.2, -0.3]}]})
DONE += CT

# --- 7 cuatro excéntricas 119081 en la cara de atrás del fondo
CB = kids("back", "cm-")
st = build(FRAME, DONE); st.update(LYING); acts = []
for j, i in enumerate(CB):
    p = find(i)["pos"]; st[i] = {"visible": True, "pos": [p[0], p[1], r(p[2] - 0.03)]}
    a = 0.4 + j * 0.5
    acts += [{"do": "insert", "part": i, "to": p, "t": [r(a), r(a + 0.4)]}, {"do": "screw", "part": i, "axis": "z", "turns": 0.5, "t": [r(a + 0.45), r(a + 0.85)]}]
acts += [{"do": "highlight", "part": CB, "t": [0.3, 2.8]}, tool("screwdriver-flat", [0.3, 0.4, -0.4], [0.5, 2.8], tilt=160, size=0.16)]
steps.append({"id": "paso-7", "duration": 3.4, "camera": "back", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "show-cam", "qty": 4}],
    "zoom": [{"in": "cm-b1", "at": [0, 0, 0], "radius": 0.03, "t": [0.3, 3.4], "view": [-0.4, 0.2, 1]}]})
DONE += CB

# --- 8 un tornillo 114667 en el lateral y el altillo se pone de pie
st = build(FRAME, DONE); st.update(LYING); acts = []
p = find("sw")["pos"]
st["sw"] = {"visible": True, "pos": [r(p[0] - 0.03), p[1], p[2]]}
acts += [{"do": "move", "part": "sw", "to": p, "t": [0.4, 1.3]}, {"do": "screw", "part": "sw", "axis": "x", "turns": 5, "t": [0.4, 1.3]},
         {"do": "highlight", "part": "sw", "t": [0.3, 1.5]}, tool("screwdriver-cross", [0.2, 0.15, 0.25], [0.3, 1.5], tilt=-20),
         {"do": "lay", "part": "alt", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [2.0, 3.6]}, {"do": "hide", "part": "blanket", "t": [3.6, 3.8]}]
steps.append({"id": "paso-8", "duration": 4.2, "camera": "lying", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "show-sw", "qty": 1}]})
DONE += ["sw"]
STAND = build(FRAME, DONE)

# --- 9 dos escuadras con arandela y tornillo 109041 sobre el tablero de arriba
AW, AS = [i for i in ids_of(ARM_HW) if i.startswith("awa")], [i for i in ids_of(ARM_HW) if i.startswith("asc")]
st = dict(STAND); acts = []
for k in range(2):
    a = 0.4 + k * 1.6
    s_, a_ = insert_from(f"brk-{k+1}", "y", 0.06, a, 0.5); st.update(s_); acts += a_
    s_, a_ = insert_from(AW[k], "y", 0.04, a + 0.5, 0.3, hl=False); st.update(s_); acts += a_
    p = find(AS[k])["pos"]
    st[AS[k]] = {"visible": True, "pos": [p[0], r(p[1] + 0.035), p[2]]}
    acts += [{"do": "move", "part": AS[k], "to": p, "t": [r(a + 0.8), r(a + 1.5)]}, {"do": "screw", "part": AS[k], "axis": "y", "turns": 4, "t": [r(a + 0.8), r(a + 1.5)]},
             {"do": "highlight", "part": [AW[k], AS[k]], "t": [r(a + 0.5), r(a + 1.6)]}]
acts.append(tool("screwdriver-cross", [0.0, r(H + 0.1), -0.02], [0.4, None], tilt=-20, size=0.16))
steps.append({"id": "paso-9", "duration": 4.0, "camera": "top", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-brk", "qty": 2}, {"part": "show-asc", "qty": 2}, {"part": "show-wa", "qty": 2}],
    "zoom": [{"in": "asc-2", "at": [0, 0.0, 0], "radius": 0.035, "t": [1.9, 3.8], "view": [-0.3, -1, 0.5]}]})
DONE += ["brk-1", "brk-2"] + ids_of(ARM_HW)
FIXED = build(FRAME + ["brk-1", "brk-2"], DONE)

# --- 10 la librería de abajo y dos pernos 108001 en su tablero de arriba; el altillo espera encima
UB = [f"ub-{s}" for s in "lr"]
st = dict(FIXED); st["unit"] = {"visible": True}; st["alt"] = {"pos": [0, r(UH + 0.3), 0]}; acts = []
for k, i in enumerate(UB):
    s_, a_ = insert_from(i, "y", 0.05, 0.4 + k * 0.8, 0.6); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0.0, r(UH + 0.2), 0.2], [0.3, None], tilt=-20, size=0.16))
steps.append({"id": "paso-10", "duration": 3.0, "camera": "unit", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-ub", "qty": 2}]})
DONE += UB

# --- 11 el altillo baja sobre la librería y dos excéntricas 119081 en los laterales
CS = ["cs-l", "cs-r"]
st = dict(FIXED); st["unit"] = {"visible": True}; st["alt"] = {"pos": [0, r(UH + 0.3), 0]}; st.update(vis(UB)); acts = []
acts.append({"do": "move", "part": "alt", "to": [0, UH, 0], "t": [0.3, 1.6], "ease": "inOut"})
for j, i in enumerate(CS):
    p = find(i)["pos"]; sx = -1 if i.endswith("l") else 1
    st[i] = {"visible": True, "pos": [r(p[0] + sx * 0.03), p[1], p[2]]}
    a = 1.9 + j * 0.6
    acts += [{"do": "insert", "part": i, "to": p, "t": [r(a), r(a + 0.4)]}, {"do": "screw", "part": i, "axis": "x", "turns": 0.5, "t": [r(a + 0.45), r(a + 0.9)]}]
acts += [{"do": "highlight", "part": CS, "t": [1.8, 3.4]}, tool("screwdriver-flat", [0.0, r(UH + 0.2), 0.3], [1.8, 3.6], tilt=160, size=0.16)]
steps.append({"id": "paso-11", "duration": 4.2, "camera": "unit", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-cam", "qty": 2}], "notes": [{"type": "info", "text": "notes.manual-cams"}],
    "zoom": [{"in": "cs-r", "at": [0, 0, 0], "radius": 0.035, "t": [1.8, 4.2], "view": [-1, 0.1, -0.3]}]})
DONE += CS
UNIT = dict(FIXED); UNIT["unit"] = {"visible": True}; UNIT["alt"] = {"pos": [0, UH, 0]}; UNIT.update(vis(UB + CS))

# --- 12 las escuadras a la pared con tornillos de pared (arandela y tornillo)
WW, WS = [i for i in ids_of(WALL_HW) if i.startswith("wwa")], [i for i in ids_of(WALL_HW) if i.startswith("wsc")]
st = dict(UNIT); st["wall"] = {"visible": True}; acts = []
for k in range(2):
    a = 0.4 + k * 1.6
    s_, a_ = insert_from(WW[k], "z", 0.04, a, 0.4, hl=False); st.update(s_); acts += a_
    p = find(WS[k])["pos"]
    st[WS[k]] = {"visible": True, "pos": [p[0], p[1], r(p[2] + 0.035)]}
    acts += [{"do": "move", "part": WS[k], "to": p, "t": [r(a + 0.5), r(a + 1.2)]}, {"do": "screw", "part": WS[k], "axis": "y", "turns": 4, "t": [r(a + 0.5), r(a + 1.2)]},
             {"do": "highlight", "part": [WW[k], WS[k]], "t": [r(a), r(a + 1.3)]}]
acts.append(tool("screwdriver-flat", [-0.05, r(UH + H + 0.05), r(Z_WALL + 0.1)], [0.5, None], tilt=60, size=0.16))
steps.append({"id": "paso-12", "duration": 4.0, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "show-wa", "qty": 2}],
    "notes": [{"type": "warning", "text": "notes.wall-fix"}, {"type": "warning", "text": "notes.wall-screws"}]})
DONE += ids_of(WALL_HW)
END = build(FRAME + ["brk-1", "brk-2"], DONE); END["unit"] = {"visible": True}; END["alt"] = {"pos": [0, UH, 0]}; END.update(vis(UB + CS))
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare"], "state": END, "actions": []})

product = {
    "id": "ikea-40525275", "added": "2026-12-13T22:58:19Z", "addon": True, "brand": "IKEA", "name": "BILLY", "reference": "40525275", "category": "storage",
    "media": {"photo": "photo.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/billy-altillo-blanco-40525275/",
    "variants": [
        {"reference": "80477395", "photo": "photo-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/billy-altillo-efecto-roble-80477395/"},
        {"reference": "00508664", "photo": "photo-nogal.webp", "officialUrl": "https://www.ikea.com/es/es/p/billy-altillo-marron-efecto-nogal-00508664/"},
        {"reference": "60477358", "photo": "photo-negro-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/billy-altillo-negro-efecto-roble-60477358/"},
    ],
    # va encima de las BILLY de 40 cm de ancho y 28 de fondo (40x28x106 y 40x28x202)
    "related": ["10522037", "50522040"],
    "manual": "AA-2287627-4",
    "dimensions": {"width_cm": 40, "depth_cm": 28, "height_cm": 35},
    "assembly": {"people": 1, "wallFix": True, "tools": ["tools.screwdriver-flat", "tools.screwdriver", "tools.hammer"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.1, 2.1, 1.8], "target": [0, 0, -0.15]},
        "flat": {"pos": [0.3, 0.9, 0.8], "target": [0, 0, 0]},
        "lying": {"pos": [1.0, 1.0, 1.4], "target": [0, 0.2, 0]},
        "back": {"pos": [0.9, 0.8, -1.3], "target": [0, 0.2, 0]},
        "top": {"pos": [0.7, 0.9, 0.8], "target": [0, 0.3, -0.05]},
        "unit": {"pos": [0.8, 0.8, 1.2], "target": [0, 0.45, 0]},
        "wall": {"pos": [0.8, 0.9, 1.2], "target": [0, 0.45, -0.1]},
        "done": {"pos": [1.2, 0.9, 1.6], "target": [0, 0.4, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
