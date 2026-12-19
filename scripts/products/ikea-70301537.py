"""Genera products/ikea-70301537/product.json (KALLAX estantería 182x182, 5x5: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-70301537.py products/ikea-70301537/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2730790-1. Sale del generador de la 4x4 (ikea-30275861.py): 5 filas y 5 columnas, es decir
4 divisorias por fila (20), 4 baldas y 64 espigas. Pasos 1–14 comunes (se monta tumbada boca arriba) y dos tutoriales
(`tutorials`) según la forma de fijarla a la pared (el manual trae las dos): con las escuadras de plástico 115753 en los
laterales (15–18) o con las escuadras de acero 10091413 sobre el tablero de arriba (15b–18b); el 14 (fieltros y ponerla de pie) es común.
Coordenadas: la estantería de pie, x a lo ancho, y arriba, z hacia delante (trasera en z = −0,195).
"""
import json, re, sys
from sino import wall_screw_sino, hang_sino
from flat_tools import tool, people, fit_tools, widen, POSES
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
FELT, T, t, D, W = 0.004, 0.038, 0.015, 0.39, 1.82
C = round((W - 2 * T - 4 * t) / 5, 4)               # hueco de un cubo (0,3373; el manual redondea a 33,5)
H = 1.82                                            # 182 cm
CV = (H - FELT - 2 * T - 4 * t) / 5                 # alto de un hueco (0,335)
ZB = -D / 2                                         # trasera
XS = W / 2 - T / 2                                  # eje de los laterales (0,3635)
XDS = [r(k * (C + t)) for k in (-1.5, -0.5, 0.5, 1.5)]  # ejes de las cuatro divisorias de una fila
XI = W / 2 - T                                      # cara interior de los laterales (0,3445)
Y0, Y1 = FELT + T, H - T                            # caras interiores del fondo y del techo
SY = [r(Y0 + CV + t / 2 + k * (CV + t)) for k in range(4)]       # baldas s1..s3 (de abajo arriba)
DY = [r(Y0 + CV / 2 + k * (CV + t)) for k in range(5)]           # divisorias d1..d4
DZ = [0.1, -0.1]                                    # espigas: delante y detrás
SZ = [0.12, -0.12]                                  # tornillos de unión

def board(id, pos, w, h, d):
    return node(id, "group", pos, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d})])

# ---------------- herrajes ----------------
hw = []
# espigas (eje Y salvo las de los laterales, que van en X)
DW = {}
DXZ = [(x, z) for x in XDS for z in DZ]                         # 8 espigas por fila de divisorias
DW["t"] = [node(f"dw-t{i+1}", "lib:ikea-101339", [x, Y1, z]) for i, (x, z) in enumerate(DXZ)]
for k in range(4):
    DW[f"l{k+1}"] = [node(f"dw-l{k+1}{i+1}", "lib:ikea-101339", [-XI, SY[k], z], rot=[0, 0, 90]) for i, z in enumerate(DZ)]
    DW[f"s{k+1}"] = [node(f"dw-s{k+1}{i+1}", "lib:ikea-101339", [x, SY[k], z]) for i, (x, z) in enumerate(DXZ)]
    DW[f"r{k+1}"] = [node(f"dw-r{k+1}{i+1}", "lib:ikea-101339", [XI, SY[k], z], rot=[0, 0, 90]) for i, z in enumerate(DZ)]
DW["b"] = [node(f"dw-b{i+1}", "lib:ikea-101339", [x, Y0, z]) for i, (x, z) in enumerate(DXZ)]
# tornillos de unión: por el techo y por el fondo hasta la testa de los laterales
SC = {}
for corner, (sx, top) in {"tl": (-1, True), "tr": (1, True), "bl": (-1, False), "br": (1, False)}.items():
    SC[corner] = [node(f"sc-{corner}{i+1}", "lib:ikea-104321", [sx * XS, H if top else FELT, z], rot=None if top else [180, 0, 0]) for i, z in enumerate(SZ)]
# llave en Z: punta en la cabeza del tornillo (el grupo toma la posición y el giro del tornillo)
key = node("key-tool", "group", [-XS, H, SZ[0]], visible=False, children=[node("key", "lib:ikea-100001", rot=[0, 0, 90])])

# escuadras de pared: pliegue junto a la cara interior de un lateral, arriba o abajo, en la trasera
BRY = {"top": r(Y1 - 0.0275 - 0.005), "bot": r(Y0 + 0.0275 + 0.005)}
def bracket(name, side, end):
    sx = 1 if side == "r" else -1
    pos = [sx * (XI - 0.002), BRY[end], ZB]
    rot = None if side == "r" else [0, 0, 180]
    screws = [node(f"bs-{name}{i+1}", "lib:ikea-100372", [sx * (XI - 0.002), BRY[end] + y, ZB + 0.023], rot=[0, 0, 90 * sx]) for i, y in enumerate([0.018, -0.018])]
    return ([node(f"br-{name}", "lib:ikea-115753", pos, rot=rot)] + screws + [node(f"cov-{name}", "lib:ikea-115754", pos, rot=rot)],
            {"x": r(sx * (XI - 0.002 - 0.021)), "y": BRY[end]})   # centro del agujero grande
BR = {}
HOLE = {}
for name, side, end in [("rt", "r", "top"), ("lt", "l", "top")]:
    BR[name], HOLE[name] = bracket(name, side, end)

# escuadras de acero 10091413 (segundo tutorial): sobre el tablero de arriba, pegadas a la pared, a la altura de las divisorias
XB = XDS[3]                                          # ±0,527
ZBR = r(ZB - 0.0005)                                 # cara de pared de la escuadra
BRK = [node(f"br10-{i+1}", "lib:ikea-10091413", [x, H, ZBR]) for i, x in enumerate((-XB, XB))]
ZSC = r(ZBR + 0.036)                                 # el tornillo pasa por la ranura (a 36 mm de la pared)
SCB_Y, SCB_UP = r(H + 0.006), 0.0045                 # cabeza apretada contra la escuadra / pasada de rosca (4,5 mm más arriba)
SCB = [node(f"sc-b{i+1}", "lib:ikea-104321", [x, SCB_Y, ZSC]) for i, x in enumerate((-XB, XB))]
BBY = r(H - 0.011)                                   # agujero redondo de la aleta

# fieltros: 12 debajo, en dos filas de seis
FV = [node(f"fv{i+1}", "lib:ikea-10002300", [x, FELT, z]) for i, (x, z) in enumerate([(x, z) for z in (0.13, -0.13) for x in (-0.7, -0.42, -0.14, 0.14, 0.42, 0.7)])]

kallax_children = [
    board("bottom", [0, FELT + T / 2, 0], W, T, D),
    board("top", [0, H - T / 2, 0], W, T, D),
    board("side-l", [-XS, (Y0 + Y1) / 2, 0], T, Y1 - Y0, D),
    board("side-r", [XS, (Y0 + Y1) / 2, 0], T, Y1 - Y0, D),
    *[board(f"s{k+1}", [0, SY[k], 0], W - 2 * T, t, D) for k in range(4)],
    *[node(f"d{k+1}", "group", [0, DY[k], 0], children=[board(f"d{k+1}-{c}", [XDS[j], 0, 0], t, CV, D) for j, c in enumerate("lmnr")]) for k in range(5)],
    *sum(DW.values(), []), *sum(SC.values(), []), key,
    *sum(BR.values(), []), *FV, *SCB,
]

# tornillos de pared y placas: van en la pared (fuera del mueble, que se aparta en el paso 15 / 14b)
SLIDE = 0.005               # la placa baja 5 mm en la escuadra hasta que la ranura sujeta el tornillo
WALL = {}                   # nombre -> (x, y) del agujero de la escuadra en el mundo
WALL["v1"] = (HOLE["rt"]["x"], HOLE["rt"]["y"]); WALL["v2"] = (HOLE["lt"]["x"], HOLE["lt"]["y"])
WALL["b1"] = (-XB, BBY); WALL["b2"] = (XB, BBY)       # escuadras de acero: el tornillo va justo en el agujero
def screw_xy(k):            # con las escuadras de plástico el tornillo queda 5 mm "arriba" de la escuadra (en su eje y)
    x, y = WALL[k]
    return (x, y) if k.startswith("b") else (x, r(y + SLIDE))
wall_items = []
for k in WALL:
    x, y = WALL[k]
    sxp, syp = screw_xy(k)
    wall_items.append(node(f"ws-{k}", "lib:wall-screw", [sxp, syp, ZB + 0.003], rot=[90, 0, 0]))
    if k.startswith("v"): wall_items.append(node(f"pl-{k}", "lib:ikea-103693", [x, y, ZB + 0.002]))

SHOW = [  # herrajes de muestra para comprobar la caja (más grandes)
    ("show-sc", "lib:ikea-104321", [-0.55, 0.012, 2.4], [0, 0, 90], 2.5),
    ("show-dw", "lib:ikea-101339", [-0.3, 0.008, 2.4], [0, 0, 90], 2.5),
    ("show-key", "lib:ikea-100001", [-0.05, 0.006, 2.45], [-90, 0, 0], 2.5),
    ("show-bs", "lib:ikea-100372", [0.15, 0.01, 2.4], [0, 0, 90], 2.5),
    ("show-pl", "lib:ikea-103693", [0.3, 0.004, 2.4], [-90, 0, 0], 2.5),
    ("show-br", "lib:ikea-115753", [0.5, 0.07, 2.4], None, 2.5),
    ("show-cov", "lib:ikea-115754", [0.75, 0.07, 2.4], None, 2.5),
    ("show-felt", "lib:ikea-10002300", [0.25, 0.009, 2.63], None, 2.5),
    ("show-br10", "lib:ikea-10091413", [1.0, 0.07, 2.4], None, 2.5),
]
# a escala real (proporcionales al mueble): la altura de apoyo se divide por la escala con la que se diseñó
SHOW = [(i, u, [p[0], round(p[1] / s, 4), p[2]], rt, None) for i, u, p, rt, s in SHOW]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.2], params={"w": 3.4, "h": 0.002, "d": 3.4, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, ZB - 0.0105], params={"w": 3.2, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    node("kallax", "group", children=kallax_children),
    *wall_items, *BRK,
    *[node(i, u, p, rot=rt, scale=s, visible=False, params={"count": 4} if i == "show-felt" else None) for i, u, p, rt, s in SHOW],
]

# ---------------- visibilidad ----------------
BOARDS = ["top", "side-l", "d5", "s4", "d4", "s3", "d3", "s2", "d2", "s1", "d1", "side-r", "bottom"]
ALL_DW = [n["id"] for n in sum(DW.values(), [])]
ALL_SC = [n["id"] for n in sum(SC.values(), [])]
V_ONLY = [n["id"] for n in FV + BR["lt"] + BR["rt"]] + ["ws-v1", "ws-v2", "pl-v1", "pl-v2"]      # escuadras de plástico (tutorial «laterales»)
B_ONLY = [n["id"] for n in BRK + SCB] + ["ws-b1", "ws-b2"]                                          # escuadras de acero (tutorial «arriba»)
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
ids = lambda key_: [n["id"] for n in DW[key_]]

# por defecto (modelo en reposo = de pie, terminada con las escuadras de plástico): oculto lo del otro tutorial
for n in model:
    if n["id"] in B_ONLY: n["visible"] = False
for n in kallax_children:
    if n["id"] in B_ONLY: n["visible"] = False

LYING = {"kallax": {"pos": [0, r(-ZB + 0.002), r(H / 2)], "rot": [-90, 0, 0]}, "blanket": {"visible": True}}
states = {
    "bare": {"nodes": vis(ALL_DW + ALL_SC + V_ONLY + B_ONLY, False)},
    "lying": {"nodes": LYING},
    "wall": {"nodes": {"wall": {"visible": True}}},
    "v-hw": {"nodes": vis(V_ONLY)},
    "b-hw": {"nodes": vis(B_ONLY)},
}

def build(upto, dowels=(), screws=()):
    """estado de la obra: tablas hasta `upto` (incluida) y los herrajes ya puestos"""
    i = BOARDS.index(upto) if upto else -1
    st = {b: {"visible": k <= i} for k, b in enumerate(BOARDS)}
    st.update(vis(dowels)); st.update(vis(screws))
    return st

def dowel_in(ids_, axis, sign, t0, dur=0.7):
    """espigas que entran en su agujero: empiezan 5 cm fuera en el eje y entran"""
    st, acts = {}, []
    for i in ids_:
        n = next(x for x in model[2]["children"] if x["id"] == i)
        p = list(n["pos"]); q = list(p); q["xyz".index(axis)] = r(q["xyz".index(axis)] + sign * 0.05)
        st[i] = {"visible": True, "pos": q}
        acts.append({"do": "insert", "part": i, "to": p, "t": [t0, t0 + dur]})
    acts.append({"do": "highlight", "part": list(ids_), "t": [max(0, t0 - 0.2), t0 + dur + 0.3]})
    # martillo: ilustración plana junto a la primera espiga (la espiga entra sola)
    n = next(x for x in model[2]["children"] if x["id"] == ids_[0]); q = list(n["pos"]); ax = "xyz".index(axis)
    q[ax] = r(q[ax] + sign * 0.1); q[0 if ax == 1 else 1] = r(q[0 if ax == 1 else 1] + 0.05)
    acts.append(tool("hammer", q, [max(0, t0 - 0.3), t0 + dur + 0.3], in_="kallax", tilt=-30))
    return st, acts

def board_in(b, axis, dist, t0, dur=1.6):
    """una tabla que llega desde `dist` metros en su eje y encaja en su sitio"""
    n = next(x for x in model[2]["children"] if x["id"] == b)
    p = list(n["pos"]); q = list(p); q["xyz".index(axis)] = r(q["xyz".index(axis)] + dist)
    return {b: {"visible": True, "pos": q}}, [{"do": "insert", "part": b, "to": p, "t": [t0, t0 + dur]}, {"do": "highlight", "part": b, "t": [t0, t0 + dur + 0.4]}]

def screw_seq(ids_, t0, per=1.6):
    """tornillos de unión, cuando la tabla ya está en su sitio: cada uno aparece en su turno y entra girando solo; la llave en Z dibujada junto al primero"""
    st, acts = {}, []
    for k, i in enumerate(ids_):
        n = next(x for x in model[2]["children"] if x["id"] == i)
        p = n["pos"]; down = n.get("rot") is None            # los del techo entran hacia −Y; los del fondo, hacia +Y
        adv = -0.04 if down else 0.04
        # el tornillo aparece cuando le toca (con la tabla ya puesta), no antes: se presenta y se aprieta
        st[i] = {"visible": False, "pos": [p[0], r(p[1] - adv), p[2]]}
        a = t0 + k * per
        acts += [
            {"do": "show", "part": i, "t": [a, a + 0.25]},
            {"do": "screw", "part": i, "axis": "y", "turns": 5, "advance": adv, "t": [a + 0.25, a + per - 0.15]},
            {"do": "highlight", "part": i, "t": [a, a + per]},
        ]
    n = next(x for x in model[2]["children"] if x["id"] == ids_[0]); p = n["pos"]
    out = 1 if n.get("rot") is None else -1
    acts.append(tool("allen-z", [p[0] + (0.14 if p[0] < 0 else -0.14), r(p[1] + out * 0.03), p[2]], [t0, t0 + len(ids_) * per], in_="kallax"))
    return st, acts

arrow = lambda at, rot, t, length=0.12: {"do": "arrow", "type": "straight", "in": "kallax", "at": at, "rot": rot, "length": length, "t": t}
# personas (pasos que el manual dibuja con dos): dos figuras planas, una a cada lado del mueble
def pair(name, x0, x1, z, hand):
    return (x0, x1, z, hand, name)
def show_people(spec, t0, t1=None):
    x0, x1, z, hand, name = spec
    return people(x0, x1, z, hand, t0, t1, pose=POSES[name])

steps = []
LY = ["bare", "lying"]

# --- comprobar piezas (despiece tumbado sobre la manta)
# tablas tumbadas sobre la manta, en dos columnas (la estantería en su sitio, sin tumbar)
lie = lambda th: r(th / 2 + 0.002)
CX = 1.0
st = {"top": {"pos": [-CX, lie(T), -0.92]}, "side-l": {"pos": [-CX, lie(T), -0.46], "rot": [0, 0, 90]},
      "s1": {"pos": [-CX, lie(t), 0.0]}, "s2": {"pos": [-CX, lie(t), 0.46]}, "s3": {"pos": [-CX, lie(t), 0.92]},
      "bottom": {"pos": [CX, lie(T), -0.92]}, "side-r": {"pos": [CX, lie(T), -0.46], "rot": [0, 0, 90]},
      "s4": {"pos": [CX, lie(t), 0.0]}, "blanket": {"visible": True}}
DPOS = [(x, z) for z in (1.45, 1.87) for x in (-1.6, -1.25, -0.9, -0.55, -0.2, 0.2, 0.55, 0.9, 1.25, 1.6)]
for k in range(5):
    st[f"d{k+1}"] = {"pos": [0, 0, 0]}
    for j, side in enumerate("lmnr"):
        x, z = DPOS[4 * k + j]; st[f"d{k+1}-{side}"] = {"pos": [x, lie(t), z], "rot": [0, 0, 90]}
st.update(vis([s[0] for s in SHOW]))
lab = lambda text, at: {"do": "label", "text": text, "at": at, "t": [0, 10]}
steps.append({"id": "piezas", "duration": 10, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": ["side-l", "side-r"], "t": [0.3, 1.3]},
        {"do": "highlight", "part": ["top", "bottom"], "t": [1.3, 2.3]},
        {"do": "highlight", "part": ["s1", "s2", "s3", "s4"], "t": [2.3, 3.3]},
        {"do": "highlight", "part": [f"d{k}-{c}" for k in range(1, 6) for c in "lmnr"], "t": [3.3, 4.3]},
        {"do": "highlight", "part": ["show-sc", "show-dw", "show-key"], "t": [4.5, 6.0]},
        {"do": "highlight", "part": ["show-bs", "show-pl", "show-br", "show-cov", "show-felt", "show-br10"], "t": [6.0, 7.5]},
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("side-l", 2), ("top", 2), ("s1", 4), ("d1-l", 20),
              ("show-sc", 8), ("show-dw", 64), ("show-key", 1), ("show-bs", 4), ("show-pl", 2), ("show-br", 2), ("show-cov", 2), ("show-felt", 3), ("show-br10", 2)]],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 techo y lateral izquierdo, 2 tornillos
st = build("side-l"); s1_, a1 = board_in("top", "y", 0.12, 0.3, 1.2); st.update(s1_)
s2_, a2 = screw_seq(ids_ := [n["id"] for n in SC["tl"]], 1.9); st.update(s2_)
steps.append({"id": "paso-1", "duration": 5.6, "camera": "corner-top", "use": LY, "state": st, "actions": a1 + a2,
    "parts": [{"part": "sc-tl1", "qty": 2}, {"part": "show-key", "qty": 1}], "notes": [{"type": "info", "text": "notes.holes-out"}]})

# pasos 2–10: divisoria y balda alternas (espigas en el techo o en la balda, y en el lateral)
done_dw, done_sc = [], ids("t")[:0] + [n["id"] for n in SC["tl"]]
def seq_step(sid, upto_prev, dw_key, dw_axis, dw_sign, piece, p_axis, p_dist, cam, arrow_spec=None):
    global done_dw
    st = build(upto_prev, done_dw, done_sc)
    acts = []
    if dw_key:
        s_, a_ = dowel_in(ids(dw_key), dw_axis, dw_sign, 0.4); st.update(s_); acts += a_
    if piece:
        t0 = 1.6 if dw_key else 0.5
        s_, a_ = board_in(piece, p_axis, p_dist, t0); st.update(s_); acts += a_
    if dw_key: done_dw = done_dw + ids(dw_key)
    stp = {"id": sid, "duration": 4.2 if (dw_key and piece) else 3.4, "camera": cam, "use": LY, "state": st, "actions": acts,
           "parts": ([{"part": ids(dw_key)[0], "qty": len(ids(dw_key))}] if dw_key else []) + ([{"part": piece, "qty": 1}] if piece else [])}
    steps.append(stp)
seq_step("paso-2", "side-l", "t", "y", -1, "d5", "y", -0.12, "build-top")
seq_step("paso-3", "d5", "l4", "x", 1, "s4", "x", 0.14, "build-top")
seq_step("paso-4", "s4", "s4", "y", -1, "d4", "y", -0.12, "build-mid")
seq_step("paso-5", "d4", "l3", "x", 1, "s3", "x", 0.14, "build-mid")
seq_step("paso-6", "s3", "s3", "y", -1, "d3", "y", -0.12, "build-mid")
seq_step("paso-7", "d3", "l2", "x", 1, "s2", "x", 0.14, "build-mid")
seq_step("paso-8", "s2", "s2", "y", -1, "d2", "y", -0.12, "build-low")
seq_step("paso-9", "d2", "l1", "x", 1, "s1", "x", 0.14, "build-low")
seq_step("paso-10", "s1", "s1", "y", -1, "d1", "y", -0.12, "build-low")

# --- 11 espigas en los extremos de las baldas y en las últimas divisorias
st = build("d1", done_dw, done_sc); acts = []
for k, key_ in enumerate(["r4", "r3", "r2", "r1"]):
    s_, a_ = dowel_in(ids(key_), "x", 1, 0.4 + k * 0.5); st.update(s_); acts += a_
s_, a_ = dowel_in(ids("b"), "y", -1, 2.4); st.update(s_); acts += a_
done_dw += ids("r1") + ids("r2") + ids("r3") + ids("r4") + ids("b")
steps.append({"id": "paso-11", "duration": 4.2, "camera": "build-right", "use": LY, "state": st, "actions": acts, "parts": [{"part": "dw-r11", "qty": 16}]})

# --- 12 lateral derecho
st = build("d1", done_dw, done_sc); s_, a_ = board_in("side-r", "x", 0.2, 0.6, 1.8); st.update(s_)
steps.append({"id": "paso-12", "duration": 3.8, "camera": "build-right", "use": LY, "state": st, "actions": a_ + [arrow([1.1, 0.73, 0.25], [0, 0, 90], [0.3, 2.4])],
    "parts": [{"part": "side-r", "qty": 1}], "notes": [{"type": "info", "text": "notes.holes-out"}]})

# --- 13 fondo y los 6 tornillos que faltan
st = build("side-r", done_dw, done_sc); s_, a_ = board_in("bottom", "y", -0.14, 0.3, 1.3); st.update(s_)
order = [n["id"] for n in SC["bl"] + SC["br"] + SC["tr"]]
s2_, a2 = screw_seq(order, 1.9, per=1.3); st.update(s2_)
done_sc = done_sc + order
steps.append({"id": "paso-13", "duration": r(2.3 + 6 * 1.3), "camera": "build-all", "use": LY, "state": st, "actions": a_ + a2,
    "parts": [{"part": "sc-tl1", "qty": 6}]})
FRAME = build("bottom", [], done_sc)       # montada: las espigas quedan dentro y no se ven (sus aristas asomarían por las caras)

# ================= de pie =================
# --- 12 fieltros debajo y levantarla
st = dict(FRAME); acts = []
for k, f in enumerate(FV):
    p = f["pos"]; st[f["id"]] = {"visible": True, "pos": [p[0], r(p[1] - 0.06), p[2]]}
    acts.append({"do": "insert", "part": f["id"], "to": p, "t": [0.4 + k * 0.35, 0.9 + k * 0.35]})
acts += [{"do": "highlight", "part": [f["id"] for f in FV], "t": [0.3, 2.3]},
         {"do": "lay", "part": "kallax", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [2.8, 4.8]},
         {"do": "hide", "part": "blanket", "t": [4.8, 5.0]}, *show_people(pair("up", -W / 2, W / 2, 0, H * 0.62), 2.4)]
steps.append({"id": "paso-14", "duration": 6.6, "camera": "felts", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "show-felt", "qty": 1}], "notes": [{"type": "info", "text": "notes.felts-v"}]})
FRAME_V = dict(FRAME); FRAME_V.update(vis([f["id"] for f in FV]))

def bracket_seq(names, t0, per=2.6):
    """escuadras: llegan a su sitio y se atornillan con 2 tornillos cada una (el destornillador, dibujado dentro del mueble)"""
    st, acts = {}, []
    for k, nm in enumerate(names):
        a = t0 + k * per
        br = next(x for x in model[2]["children"] if x["id"] == f"br-{nm}")
        p = br["pos"]; sx = 1 if p[0] > 0 else -1
        st[f"br-{nm}"] = {"visible": True, "pos": [r(p[0] - sx * 0.08), p[1], p[2]]}
        acts += [{"do": "insert", "part": f"br-{nm}", "to": p, "t": [a, a + 0.6]}, {"do": "highlight", "part": f"br-{nm}", "t": [a, a + per]}]
        acts.append(tool("screwdriver-cross", [r(p[0] - sx * 0.09), r(p[1] - 0.02), r(p[2] + 0.07)], [a + 0.5, a + per - 0.1], in_="kallax", tilt=sx * 60))
        for j in (1, 2):
            sc = next(x for x in model[2]["children"] if x["id"] == f"bs-{nm}{j}")
            q = sc["pos"]; out = [r(q[0] - sx * 0.012), q[1], q[2]]
            st[sc["id"]] = {"visible": False, "pos": out}
            b = a + 0.7 + (j - 1) * 0.9
            acts += [{"do": "show", "part": sc["id"], "t": [b, b + 0.1]},
                     {"do": "screw", "part": sc["id"], "axis": "x", "turns": 4, "advance": r(sx * 0.012), "t": [b + 0.15, b + 0.85]}]
    return st, acts

def wall_mark(keys_, t0, level=None):
    """marcar en la pared el centro del agujero de cada escuadra: el nivel encima del mueble y el lápiz en cada agujero (dibujados)"""
    acts = []
    if level:
        acts.append(tool("level", [level[0], level[1] + 0.03, 0.12], [max(0, t0 - 0.4), t0 + len(keys_) * 0.9], size=0.32))
    for i, k in enumerate(keys_):
        x, y = WALL[k][0], WALL[k][1]; a = t0 + i * 0.9
        acts += [tool("pencil", [x - (0.06 if x > 0 else -0.06), y - 0.07, ZB + 0.05], [a, a + 0.85], tilt=(150 if x > 0 else 210)),
                 {"do": "click", "at": [x, y, ZB - 0.001], "t": [a + 0.3, a + 0.9]}]
    return acts

def wall_screws(keys_, away, t0):
    """se aparta el mueble, se atornillan los tornillos de pared (la cabeza fuera) y vuelve"""
    st = {f"ws-{k}": {"visible": True, "pos": [*screw_xy(k), r(ZB + 0.04)]} for k in keys_}
    acts = [{"do": "move", "part": "kallax", "to": away, "t": [t0, t0 + 1.0]}]
    for i, k in enumerate(keys_):
        a = t0 + 1.2 + i * 1.1
        acts += [{"do": "screw", "part": f"ws-{k}", "axis": "y", "turns": 5, "t": [a, a + 1.0]}, {"do": "move", "part": f"ws-{k}", "to": [*screw_xy(k), r(ZB + 0.003)], "t": [a, a + 1.0]}, {"do": "highlight", "part": f"ws-{k}", "t": [a, a + 1.2]}]
    return st, acts

def plates_covers(keys_, covers, t0):
    """placa sobre la cabeza del tornillo, baja por las guías de la escuadra, se aprieta y se pone la tapa"""
    st, acts = {}, []
    for i, k in enumerate(keys_):
        x, y = WALL[k]; sx_, sy_ = screw_xy(k); a = t0 + i * 2.2
        st[f"pl-{k}"] = {"visible": True, "pos": [sx_, sy_, r(ZB + 0.06)]}
        acts += [{"do": "insert", "part": f"pl-{k}", "to": [sx_, sy_, r(ZB + 0.002)], "t": [a, a + 0.6]},
                 {"do": "move", "part": f"pl-{k}", "to": [x, y, r(ZB + 0.002)], "t": [a + 0.7, a + 1.1]},
                 {"do": "highlight", "part": [f"pl-{k}", f"ws-{k}"], "t": [a, a + 2.0]}]
    c0 = t0 + len(keys_) * 2.2
    for i, nm in enumerate(covers):
        cv = next(x for x in model[2]["children"] if x["id"] == f"cov-{nm}")
        p = cv["pos"]
        st[f"cov-{nm}"] = {"visible": True, "pos": [p[0], p[1], r(p[2] + 0.12)]}
        acts += [{"do": "insert", "part": f"cov-{nm}", "to": p, "t": [c0 + i * 0.9, c0 + i * 0.9 + 0.7]},
                 {"do": "click", "in": "kallax", "at": [r(p[0] - (1 if p[0] > 0 else -1) * 0.02), r(p[1] + 0.03), r(p[2] + 0.02)], "t": [c0 + i * 0.9 + 0.6, c0 + i * 0.9 + 1.2]}]
    return st, acts

V_BR = ["rt", "lt"]; V_KEYS = ["v1", "v2"]
covers_hidden = lambda names: {f"cov-{n}": {"visible": False} for n in names}
pl_hidden = lambda keys_: {f"pl-{k}": {"visible": False} for k in keys_}

# --- 13 escuadras
st = dict(FRAME_V); s_, a_ = bracket_seq(V_BR, 0.5); st.update(s_)
steps.append({"id": "paso-15", "duration": r(0.8 + 2 * 2.6), "camera": "brackets", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "br-rt", "qty": 2}, {"part": "bs-rt1", "qty": 4}], "notes": [{"type": "warning", "text": "notes.wall-fix"}]})
FRAME_V_BR = dict(FRAME_V); FRAME_V_BR.update(vis([f"br-{n}" for n in V_BR] + [f"bs-{n}{j}" for n in V_BR for j in (1, 2)]))
# --- 14 marcar
steps.append({"id": "paso-16", "duration": 3.4, "camera": "brackets", "use": ["bare", "wall"], "state": dict(FRAME_V_BR), "actions": wall_mark(V_KEYS, 0.5, level=[0, H, 0]),
    "notes": [{"type": "info", "text": "notes.mark"}]})
# --- 15 tornillos de pared
st = dict(FRAME_V_BR); s_, a_ = wall_screws(V_KEYS, [0, 0, 0.6], 0.3); st.update(s_)
a_.append({"do": "move", "part": "kallax", "to": [0, 0, 0], "t": [4.0, 5.0]})
steps.append({"id": "paso-17", "duration": 5.4, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": a_,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
FRAME_V_WS = dict(FRAME_V_BR); FRAME_V_WS.update(vis([f"ws-{k}" for k in V_KEYS]))
# --- 16 placas y tapas
st = dict(FRAME_V_WS); s_, a_ = plates_covers(V_KEYS, V_BR, 0.4); st.update(s_)
steps.append({"id": "paso-18", "duration": r(0.4 + 2 * 2.2 + 2 * 0.9 + 0.6), "camera": "plate", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "pl-v1", "qty": 2}, {"part": "cov-rt", "qty": 2}]})
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare", "v-hw"], "state": dict(FRAME_V), "actions": [],
    "notes": [{"type": "info", "text": "notes.other-way"}]})

# ================= tutorial «arriba»: escuadras de acero 10091413 sobre el tablero superior =================
# --- 13b poner las escuadras y marcar
st = dict(FRAME_V); acts = []
for k, br in enumerate(BRK):
    p = br["pos"]; st[br["id"]] = {"visible": True, "pos": [p[0], r(p[1] + 0.12), p[2]]}
    a = 0.4 + k * 0.7
    acts += [{"do": "insert", "part": br["id"], "to": p, "t": [a, a + 0.7]}, {"do": "highlight", "part": br["id"], "t": [a, a + 1.6]}]
acts += wall_mark(["b1", "b2"], 2.4, level=[0, H, 0])
steps.append({"id": "paso-15b", "duration": r(2.4 + 2 * 0.9 + 0.6), "camera": "top-b", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "br10-1", "qty": 2}], "notes": [{"type": "warning", "text": "notes.wall-fix"}]})
FRAME_B = dict(FRAME_V); FRAME_B.update(vis([n["id"] for n in BRK]))
# --- 14b tornillos de pared a través de la aleta
st = dict(FRAME_B); s_, a_ = wall_screws(["b1", "b2"], [0, 0, 0.6], 0.3); st.update(s_)
a_.append({"do": "move", "part": "kallax", "to": [0, 0, 0], "t": [4.0, 5.0]})
steps.append({"id": "paso-16b", "duration": 5.4, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": a_,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
FRAME_B_WS = dict(FRAME_B); FRAME_B_WS.update(vis(["ws-b1", "ws-b2"]))
# --- 15b tornillos de unión en el tablero superior (con la estantería apartada de la pared)
AWAY_B = [0, 0, 0.14]
st = dict(FRAME_B_WS); st["kallax"] = {"pos": AWAY_B}; acts = []
for k, sc in enumerate(SCB):
    p = sc["pos"]; a = 0.5 + k * 1.8
    st[sc["id"]] = {"visible": False, "pos": [p[0], r(p[1] + SCB_UP + 0.04), p[2]]}
    acts += [{"do": "show", "part": sc["id"], "t": [a, a + 0.25]},
             {"do": "screw", "part": sc["id"], "axis": "y", "turns": 5, "advance": -0.04, "t": [a + 0.25, a + 1.65]},
             {"do": "highlight", "part": sc["id"], "t": [a, a + 1.8]}]
acts.append(tool("allen-z", [r(-XB - 0.14), r(H + SCB_UP + 0.03), r(ZSC + AWAY_B[2])], [0.4, 3.8], in_=None))
steps.append({"id": "paso-17b", "duration": 4.2, "camera": "top-b", "use": ["bare", "wall"], "state": st, "actions": acts, "parts": [{"part": "sc-b1", "qty": 2}, {"part": "show-key", "qty": 1}]})
FRAME_B_SC = dict(FRAME_B_WS); FRAME_B_SC.update({"kallax": {"pos": AWAY_B}}); FRAME_B_SC.update({sc["id"]: {"visible": True, "pos": [sc["pos"][0], r(sc["pos"][1] + SCB_UP), sc["pos"][2]]} for sc in SCB})
# --- 16b acercar la estantería a la pared (la escuadra entra por la ranura abierta) y apretar
st = dict(FRAME_B_SC); acts = [{"do": "move", "part": "kallax", "to": [0, 0, 0], "t": [0.4, 1.8]}]
for k, sc in enumerate(SCB):
    a = 2.2 + k * 1.3
    acts += [{"do": "screw", "part": sc["id"], "axis": "y", "turns": 3, "advance": -SCB_UP, "t": [a, a + 1.1]}, {"do": "highlight", "part": [sc["id"], f"br10-{k+1}"], "t": [a, a + 1.2]}]
steps.append({"id": "paso-18b", "duration": 5.2, "camera": "top-b", "use": ["bare", "wall"], "state": st, "actions": acts, "parts": [{"part": "br10-1", "qty": 2}]})
steps.append({"id": "fin-b", "duration": 14, "camera": "done", "use": ["bare", "b-hw"], "state": dict(FRAME_V), "actions": [],
    "notes": [{"type": "info", "text": "notes.other-way"}]})

# vistas de detalle
ZOOM = {
    # el tornillo entra por la cara de fuera del tablero (detrás, con la estantería tumbada): el detalle se mira desde ahí
    "paso-1": [{"in": "sc-tl1", "at": [0, -0.004, 0], "radius": 0.05, "view": [0.3, -0.5, 1]}],
    "paso-2": [{"in": "dw-t1", "at": [0, 0, 0], "radius": 0.06}],
    "paso-4": [{"in": "dw-s41", "at": [0, -0.015, 0], "radius": 0.06}],
    "paso-13": [{"in": "sc-bl1", "at": [0, -0.004, 0], "radius": 0.05, "t": [1.9, 4.5]}],
    "paso-15": [{"in": "br-rt", "at": [-0.01, 0, 0.02], "radius": 0.06}],
    "paso-18": [{"in": "br-rt", "at": [-0.021, 0, 0.004], "radius": 0.05, "t": [0, 2.4]}],
    "paso-15b": [{"in": "br10-2", "at": [0, 0.002, 0.03], "radius": 0.06}],
    "paso-17b": [{"in": "sc-b2", "at": [0, -0.004, 0], "radius": 0.04, "t": [2.4, 4.2]}],
    "paso-18b": [{"in": "br10-2", "at": [0, 0.004, 0.036], "radius": 0.05, "t": [2.2, 5.2]}],
}
for st_ in steps:
    if st_["id"] in ZOOM: st_["zoom"] = ZOOM[st_["id"]]

COMMON = ["piezas"] + [f"paso-{k}" for k in range(1, 14)]
# --- vistas de detalle «sí / no» del manual (ejemplos sueltos, lejos de la escena, que solo se ven en el círculo)
wall_screw_sino(steps, model, node)
# «no la cuelgues» (pág. 28 del manual): de pie en el suelo (sí) / colgada sin tocar el suelo (no)
hang_sino(steps, model, node, (W, H, T, t, D), rows=5, cols=5, step_ids=("paso-15", "paso-15-none"))

product = {
    "id": "ikea-70301537", "added": "2026-12-11T11:47:56Z", "brand": "IKEA", "name": "KALLAX", "reference": "70301537", "category": "storage",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-blanco-70301537/",
    # otras referencias con el mismo manual (solo cambia el acabado); el 3D sigue blanco
    "variants": [
        {"reference": "90324509", "photo": "photo-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-efecto-roble-tinte-blanco-90324509/"},
        {"reference": "70301542", "photo": "photo-negro-marron.webp", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-negro-marron-70301542/"},
    ],
    # va con la estructura inferior de 146 (y sus acabados): 147 de ancho sobre 146
    "related": ["40501892"],
    "manual": "AA-2730790-1",
    "dimensions": {"width_cm": 182, "depth_cm": 39, "height_cm": 182, "compartment_cm": 33.5},
    "assembly": {"people": 2, "wallFix": True, "tools": ["tools.hammer", "tools.screwdriver", "tools.pencil", "tools.level"], "difficulty": 4},
    "model": model,
    "cameras": {
        "parts": {"pos": [0, 6.4, 4.5], "target": [0, 0, 0.62]},
        "corner-top": {"pos": [1.8, 1.8, 0.5], "target": [-0.3, 0.15, -0.5]},
        "build-top": {"pos": [2.2, 2.4, 1.3], "target": [0, 0.15, -0.38]},
        "build-mid": {"pos": [2.4, 2.7, 2.0], "target": [0, 0.15, -0.1]},
        "build-low": {"pos": [2.4, 2.7, 2.6], "target": [0, 0.15, 0.15]},
        "build-right": {"pos": [3.2, 2.8, 2.1], "target": [0.05, 0.15, 0]},
        "build-all": {"pos": [2.6, 3.1, 3.4], "target": [0, 0.15, 0.1]},
        "felts": {"pos": [3.1, 2.2, 4.8], "target": [0, 0.9, 0.3]},
        "brackets": {"pos": [0.0, 1.9, 3.8], "target": [0, 1.55, -0.15]},
        "top-b": {"pos": [0.0, 3.1, 2.4], "target": [0, 1.77, -0.12]},
        "wall": {"pos": [2.0, 2.4, 4.6], "target": [0, 1.4, 0.1]},
        "plate": {"pos": [0.58, 1.65, 0.5], "target": [0.87, 1.74, -0.18]},
        "done": {"pos": [2.7, 2.0, 4.6], "target": [0, 0.9, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
    "tutorials": [
        {"id": "laterales", "steps": COMMON + ["paso-14", "paso-15", "paso-16", "paso-17", "paso-18", "fin"]},
        {"id": "arriba", "steps": COMMON + ["paso-14", "paso-15b", "paso-16b", "paso-17b", "paso-18b", "fin-b"]},
    ],
}
widen(product["cameras"], ['felts'])
# piezas a escala real: la cámara baja un poco para que la fila de herrajes no quede bajo la tira de miniaturas
widen(product["cameras"], ["parts"], 1.0)
fit_tools(product["steps"] if "steps" in product else steps)
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
