"""Genera products/ikea-90301555/product.json (KALLAX estantería 77x41, 2x1 en horizontal: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-90301555.py products/ikea-90301555/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2731180-2. Un solo tutorial de 9 viñetas: se monta tumbada y se cuelga en la pared en horizontal
(escuadras, marcar entre dos, tornillos de pared, placas y tapas).
Sale del generador de la 2x2 (ikea-20275814.py): mismas tablas y herrajes, una sola fila (sin balda ni segunda divisoria),
sin fieltros ni martillo (el manual no los trae).
Coordenadas: la estantería de pie, x a lo ancho, y arriba, z hacia delante (trasera en z = −0,195).
"""
import json, re, sys
from sino import EX_Y, sino, wall_screw_sino, first_divider_sino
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
FELT, T, t, D, W, C = 0.0, 0.038, 0.015, 0.39, 0.765, 0.335
H = FELT + 2 * T + C                                # 0,411
ZB = -D / 2
XS = W / 2 - T / 2
XI = W / 2 - T
Y0, Y1 = FELT + T, H - T
DY = [r(Y0 + C / 2)]                                 # la divisoria
DZ = [0.1, -0.1]
SZ = [0.12, -0.12]
HANG = 0.9                                          # colgada: la cara de abajo a 90 cm del suelo

def board(id, pos, w, h, d):
    return node(id, "group", pos, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d})])

# ---------------- herrajes ----------------
DW = {}
DW["t"] = [node(f"dw-t{i+1}", "lib:ikea-101339", [0, Y1, z]) for i, z in enumerate(DZ)]     # techo -> divisoria
DW["b"] = [node(f"dw-b{i+1}", "lib:ikea-101339", [0, Y0, z]) for i, z in enumerate(DZ)]     # divisoria -> fondo
SC = {}
for corner, (sx, top) in {"tl": (-1, True), "tr": (1, True), "bl": (-1, False), "br": (1, False)}.items():
    SC[corner] = [node(f"sc-{corner}{i+1}", "lib:ikea-104321", [sx * XS, H if top else 0, z], rot=None if top else [180, 0, 0]) for i, z in enumerate(SZ)]
key = node("key-tool", "group", [-XS, H, SZ[0]], visible=False, children=[node("key", "lib:ikea-100001", rot=[0, 0, 90])])

BRY = r(Y1 - 0.0275 - 0.005)
def bracket(name, side):
    sx = 1 if side == "r" else -1
    pos = [sx * (XI - 0.002), BRY, ZB]
    rot = None if side == "r" else [0, 0, 180]
    screws = [node(f"bs-{name}{i+1}", "lib:ikea-100372", [sx * (XI - 0.002), BRY + y, ZB + 0.023], rot=[0, 0, 90 * sx]) for i, y in enumerate([0.018, -0.018])]
    return ([node(f"br-{name}", "lib:ikea-115753", pos, rot=rot)] + screws + [node(f"cov-{name}", "lib:ikea-115754", pos, rot=rot)],
            {"x": r(sx * (XI - 0.002 - 0.021)), "y": BRY})
BR, HOLE = {}, {}
for name, side in (("rt", "r"), ("lt", "l")):
    BR[name], HOLE[name] = bracket(name, side)

kallax_children = [
    board("bottom", [0, FELT + T / 2, 0], W, T, D),
    board("top", [0, H - T / 2, 0], W, T, D),
    board("side-l", [-XS, (Y0 + Y1) / 2, 0], T, Y1 - Y0, D),
    board("side-r", [XS, (Y0 + Y1) / 2, 0], T, Y1 - Y0, D),
    board("d1", [0, DY[0], 0], t, C, D),
    *sum(DW.values(), []), *sum(SC.values(), []), key,
    *sum(BR.values(), []),
]

# pared: tornillos y placas (fuera del mueble); colgada, todo HANG más arriba
SLIDE = 0.005
WALL = {"p1": (HOLE["rt"]["x"], r(HOLE["rt"]["y"] + HANG), None), "p2": (HOLE["lt"]["x"], r(HOLE["lt"]["y"] + HANG), None)}
def screw_xy(k):
    x, y, rot = WALL[k]
    return (x, r(y + SLIDE))
wall_items = []
for k in WALL:
    x, y, rot = WALL[k]; sxp, syp = screw_xy(k)
    wall_items.append(node(f"ws-{k}", "lib:wall-screw", [sxp, syp, ZB + 0.003], rot=[90, 0, 0]))
    wall_items.append(node(f"pl-{k}", "lib:ikea-103693", [x, y, ZB + 0.002], rot=rot))

SHOW = [
    ("show-sc", "lib:ikea-104321", [-0.55, 0.012, 1.25], [0, 0, 90], 2.5),
    ("show-dw", "lib:ikea-101339", [-0.3, 0.008, 1.25], [0, 0, 90], 2.5),
    ("show-key", "lib:ikea-100001", [-0.05, 0.006, 1.3], [-90, 0, 0], 2.5),
    ("show-bs", "lib:ikea-100372", [0.15, 0.01, 1.25], [0, 0, 90], 2.5),
    ("show-pl", "lib:ikea-103693", [0.3, 0.004, 1.25], [-90, 0, 0], 2.5),
    ("show-br", "lib:ikea-115753", [0.5, 0.07, 1.25], None, 2.5),
    ("show-cov", "lib:ikea-115754", [0.75, 0.07, 1.25], None, 2.5),
]
# a escala real (proporcionales al mueble): la altura de apoyo se divide por la escala con la que se diseñó
SHOW = [(i, u, [p[0], round(p[1] / s, 4), p[2]], rt, None) for i, u, p, rt, s in SHOW]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.2], params={"w": 2.4, "h": 0.002, "d": 2.4, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, ZB - 0.0105], params={"w": 3.2, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    node("kallax", "group", children=kallax_children),
    *wall_items,
    *[node(i, u, p, rot=rt, scale=s, visible=False) for i, u, p, rt, s in SHOW],
]

# ---------------- visibilidad ----------------
BOARDS = ["top", "side-l", "d1", "side-r", "bottom"]
ALL_DW = [n["id"] for n in sum(DW.values(), [])]
ALL_SC = [n["id"] for n in sum(SC.values(), [])]
BRK = [n["id"] for n in BR["rt"] + BR["lt"]]
WALL_P = ["ws-p1", "ws-p2", "pl-p1", "pl-p2"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
ids = lambda key_: [n["id"] for n in DW[key_]]
for n in model:
    if n["id"] in WALL_P: n["visible"] = False

LYING = {"kallax": {"pos": [0, r(-ZB + 0.002), r(H / 2)], "rot": [-90, 0, 0]}, "blanket": {"visible": True}}
HUNG = [0, HANG, 0]
states = {
    "bare": {"nodes": vis(ALL_DW + ALL_SC + BRK + WALL_P, False)},
    "lying": {"nodes": LYING},
    "hung": {"nodes": {"kallax": {"pos": HUNG}}},
    "wall": {"nodes": {"wall": {"visible": True}}},
    "p-hw": {"nodes": vis(BRK + WALL_P)},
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
    # el manual no trae martillo: la espiga entra sola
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


# --- comprobar piezas
lie = lambda th: r(th / 2 + 0.002)
st = {"side-l": {"pos": [-0.25, lie(T), -0.55], "rot": [0, 0, 90]}, "side-r": {"pos": [0.25, lie(T), -0.55], "rot": [0, 0, 90]},
      "top": {"pos": [-0.43, lie(T), 0.1]}, "bottom": {"pos": [0.43, lie(T), 0.1]}, "blanket": {"visible": True},
      "d1": {"pos": [0, lie(t), 0.62], "rot": [0, 0, 90]}}
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 8, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": ["side-l", "side-r"], "t": [0.3, 1.3]},
        {"do": "highlight", "part": ["top", "bottom"], "t": [1.3, 2.3]},
        {"do": "highlight", "part": ["d1"], "t": [2.3, 3.3]},
        {"do": "highlight", "part": ["show-sc", "show-dw", "show-key"], "t": [3.5, 5.0]},
        {"do": "highlight", "part": ["show-bs", "show-pl", "show-br", "show-cov"], "t": [5.0, 6.5]},
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("side-l", 2), ("top", 2), ("d1", 1),
              ("show-sc", 8), ("show-dw", 4), ("show-key", 1), ("show-bs", 4), ("show-pl", 2), ("show-br", 2), ("show-cov", 2)]],
    "notes": [{"type": "warning", "text": "notes.two-people"}, {"type": "info", "text": "notes.need-tools"}]})

# --- 1 techo y lateral izquierdo, 2 tornillos
st = build("side-l"); s1_, a1 = board_in("top", "y", 0.12, 0.3, 1.2); st.update(s1_)
s2_, a2 = screw_seq([n["id"] for n in SC["tl"]], 1.9); st.update(s2_)
steps.append({"id": "paso-1", "duration": 5.6, "camera": "corner-top", "use": LY, "state": st, "actions": a1 + a2,
    "parts": [{"part": "sc-tl1", "qty": 2}, {"part": "show-key", "qty": 1}], "notes": [{"type": "info", "text": "notes.holes-out"}]})

done_dw, done_sc = [], [n["id"] for n in SC["tl"]]
def dstep(sid, upto_prev, dowels, piece, cam, dur=None):
    """espigas (lista de (grupo, eje, signo)) y, si hay, la tabla que encaja"""
    global done_dw
    st = build(upto_prev, done_dw, done_sc); acts = []
    for k, (key_, ax, sg) in enumerate(dowels):
        s_, a_ = dowel_in(ids(key_), ax, sg, 0.4 + k * 0.5); st.update(s_); acts += a_
    if piece:
        p, ax, dist = piece
        s_, a_ = board_in(p, ax, dist, 0.6 + len(dowels) * 0.5); st.update(s_); acts += a_
    done_dw = done_dw + sum((ids(k_) for k_, _, _ in dowels), [])
    n_dw = 2 * len(dowels)
    steps.append({"id": sid, "duration": dur or r(1.2 + len(dowels) * 0.5 + (2.2 if piece else 0.6)), "camera": cam, "use": LY, "state": st, "actions": acts,
        "parts": ([{"part": ids(dowels[0][0])[0], "qty": n_dw}] if dowels else []) + ([{"part": piece[0], "qty": 1}] if piece else [])})

# 2 espigas en el techo y la divisoria
dstep("paso-2", "side-l", [("t", "y", -1)], ("d1", "y", -0.12), "build-top", dur=5.4)

# 3 el otro lateral y 2 tornillos (en el techo)
st = build("d1", done_dw, done_sc); s_, a_ = board_in("side-r", "x", 0.2, 0.3, 1.5); st.update(s_)
order = [n["id"] for n in SC["tr"]]
s2_, a2 = screw_seq(order, 2.1); st.update(s2_); a_ += a2
done_sc = done_sc + order
steps.append({"id": "paso-3", "duration": 5.4, "camera": "build-right", "use": LY, "state": st, "actions": a_,
    "parts": [{"part": "side-r", "qty": 1}, {"part": "sc-tr1", "qty": 2}], "notes": [{"type": "info", "text": "notes.holes-out"}]})

# 4 espigas en el otro extremo de la divisoria
dstep("paso-4", "side-r", [("b", "y", -1)], None, "build-mid")

# 5 tablero inferior y los 4 tornillos que faltan
st = build("side-r", done_dw, done_sc); s_, a_ = board_in("bottom", "y", -0.14, 0.3, 1.3); st.update(s_)
order = [n["id"] for n in SC["bl"] + SC["br"]]
s2_, a2 = screw_seq(order, 1.9, per=1.3); st.update(s2_)
done_sc = done_sc + order
steps.append({"id": "paso-5", "duration": r(2.3 + 4 * 1.3), "camera": "build-all", "use": LY, "state": st, "actions": a_ + a2,
    "parts": [{"part": "sc-tl1", "qty": 4}]})
FRAME = build("bottom", [], done_sc)       # montada: las espigas quedan dentro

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
        x, y, rot = WALL[k]; sx_, sy_ = screw_xy(k); a = t0 + i * 2.2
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

BRN = ["rt", "lt"]
covers_hidden = lambda names: {f"cov-{n}": {"visible": False} for n in names}

# ================= colgada en la pared =================
# 6 escuadras con la estantería de pie en el suelo
st = dict(FRAME); st.update(covers_hidden(BRN)); st["blanket"] = {"visible": True}
acts = [{"do": "lay", "part": "kallax", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [0.3, 2.3]}, {"do": "hide", "part": "blanket", "t": [2.3, 2.5]}]
s_, a_ = bracket_seq(BRN, 2.8); st.update(s_); acts += a_
steps.append({"id": "paso-6", "duration": r(3.1 + 2 * 2.6), "camera": "brackets-p0", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "br-rt", "qty": 2}, {"part": "bs-rt1", "qty": 4}], "notes": [{"type": "warning", "text": "notes.wall-hang"}]})
P_BR = dict(FRAME); P_BR.update(vis([f"br-{n}" for n in BRN] + [f"bs-{n}{j}" for n in BRN for j in (1, 2)]))
# 7 entre dos, a la altura elegida contra la pared: marcar
st = dict(P_BR)
acts = [{"do": "move", "part": "kallax", "to": HUNG, "t": [0.3, 2.0], "ease": "inOut"}] + show_people(pair("hold", -W / 2, W / 2, 0, HANG + 0.25), 0.1) + wall_mark(["p1", "p2"], 2.3, level=[0, H + HANG, 0])
steps.append({"id": "paso-7", "duration": 4.4, "camera": "hold-p", "use": ["bare", "wall"], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.two-people-hold"}, {"type": "info", "text": "notes.mark"}]})
# 8 tornillos de pared (la estantería apartada en el suelo)
st = dict(P_BR); st.update({f"ws-{k}": {"visible": True, "pos": [*screw_xy(k), r(ZB + 0.04)]} for k in ("p1", "p2")})
st["kallax"] = {"pos": [0, 0, 0.7]}
acts = []
for i, k in enumerate(("p1", "p2")):
    a = 0.5 + i * 1.2
    acts += [{"do": "screw", "part": f"ws-{k}", "axis": "y", "turns": 5, "t": [a, a + 1.0]}, {"do": "move", "part": f"ws-{k}", "to": [*screw_xy(k), r(ZB + 0.003)], "t": [a, a + 1.0]}, {"do": "highlight", "part": f"ws-{k}", "t": [a, a + 1.2]}]
steps.append({"id": "paso-8", "duration": 3.4, "camera": "wall-p", "use": ["bare", "wall"], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
# 9 colgarla: placas, apretar y tapas
st = dict(P_BR); st.update(vis(["ws-p1", "ws-p2"])); st["kallax"] = {"pos": HUNG}
s_, a_ = plates_covers(["p1", "p2"], BRN, 0.4); st.update(s_)
steps.append({"id": "paso-9", "duration": r(0.4 + 2 * 2.2 + 2 * 0.9 + 0.6), "camera": "plate-p", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "pl-p1", "qty": 2}, {"part": "cov-rt", "qty": 2}]})
steps.append({"id": "fin", "duration": 14, "camera": "done-p", "use": ["bare", "hung", "wall", "p-hw"], "state": {}, "actions": []})

ZOOM = {
    # el tornillo entra por la cara de fuera del tablero (detrás, con la estantería tumbada): el detalle se mira desde ahí
    "paso-1": [{"in": "sc-tl1", "at": [0, -0.004, 0], "radius": 0.05, "view": [0.3, -0.5, 1]}],
    "paso-2": [{"in": "dw-t1", "at": [0, 0, 0], "radius": 0.06, "t": [0, 1.1]}],
    "paso-3": [{"in": "sc-tr1", "at": [0, -0.004, 0], "radius": 0.05, "t": [2.1, 4.8], "view": [-0.3, -0.5, 1]}],
    "paso-4": [{"in": "dw-b1", "at": [0, 0, 0], "radius": 0.06}],
    "paso-5": [{"in": "sc-bl1", "at": [0, -0.004, 0], "radius": 0.05, "t": [1.9, 4.5]}],
    # la cámara del paso mira desde arriba: el detalle de la escuadra se mira de frente
    "paso-6": [{"in": "br-rt", "at": [-0.01, 0, 0.02], "radius": 0.06, "t": [2.8, 8.0], "view": [-0.05, -0.07, -1.2]}],
    "paso-9": [{"in": "br-rt", "at": [-0.021, 0, 0.004], "radius": 0.05, "t": [0, 2.4]}],
}
for st_ in steps:
    if st_["id"] in ZOOM: st_["zoom"] = ZOOM[st_["id"]]

# --- vistas de detalle «sí / no» del manual (tornillo de pared, pág. 18)
wall_screw_sino(steps, model, node)

product = {
    "id": "ikea-90301555", "added": "2026-12-10T12:02:49Z", "brand": "IKEA", "name": "KALLAX", "reference": "90301555", "category": "storage",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-blanco-90301555/",
    # otras referencias con el mismo manual (solo cambia el acabado); el 3D sigue blanco
    "variants": [
        {"reference": "40395877", "photo": "photo-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-efecto-roble-tinte-blanco-40395877/"},
        {"reference": "40311873", "photo": "photo-negro-marron.webp", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-negro-marron-40311873/"},
    ],
    # va con la estructura inferior de 76 (y sus acabados)
    "related": ["90495596"],
    "manual": "AA-2731180-2",
    "dimensions": {"width_cm": 76.5, "depth_cm": 39, "height_cm": 41, "compartment_cm": 33.5},
    "assembly": {"people": 2, "wallFix": True, "tools": ["tools.screwdriver", "tools.screwdriver-flat", "tools.pencil", "tools.level"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0, 2.9, 2.9], "target": [0, 0, 0.55]},
        "corner-top": {"pos": [0.95, 1.05, 0.65], "target": [-0.15, 0.15, -0.2]},
        "build-top": {"pos": [1.1, 1.3, 1.05], "target": [0, 0.15, -0.05]},
        "build-mid": {"pos": [1.15, 1.35, 1.25], "target": [0, 0.15, 0.05]},
        "build-right": {"pos": [1.4, 1.35, 1.25], "target": [0.05, 0.15, 0.1]},
        "build-all": {"pos": [1.35, 1.45, 1.6], "target": [0, 0.15, 0.15]},
        "brackets-p0": {"pos": [0.6, 0.75, 1.4], "target": [0, 0.3, -0.1]},
        "wall-p": {"pos": [1.2, 1.3, 2.2], "target": [0, 1.1, 0.1]},
        "plate-p": {"pos": [0.02, 1.13, 0.42], "target": [0.3, 1.25, -0.18]},
        "done-p": {"pos": [1.5, 1.3, 2.2], "target": [0, 1.1, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
product["cameras"]["hold-p"] = dict(product["cameras"]["wall-p"]); widen(product["cameras"], ["hold-p"], 1.6)
# piezas a escala real: la cámara baja un poco para que la fila de herrajes no quede bajo la tira de miniaturas
for _k in ("pos", "target"): product["cameras"]["parts"][_k][2] = round(product["cameras"]["parts"][_k][2] + 0.35, 4)
widen(product["cameras"], ["parts"], 1.12)
fit_tools(product["steps"] if "steps" in product else steps)
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
