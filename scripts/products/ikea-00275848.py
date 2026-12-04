"""Genera products/ikea-00275848/product.json (KALLAX estantería 42x147: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-00275848.py products/ikea-00275848/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2702863-1. A diferencia de las KALLAX anchas, las baldas van con pernos (118331) y
excéntricas (119250), sin espigas. Se monta tumbada sobre el lateral izquierdo, que es justo la
postura en horizontal. Pasos 1–6 comunes y dos tutoriales (`tutorials`): de pie (7–11: fieltros
y levantarla, 2 escuadras, marcar, tornillos, placas y tapas) o en horizontal (7–10: fieltros en
el lateral de abajo, 3 escuadras, marcar, tornillos, placas y tapas).
Coordenadas: la estantería de pie, x a lo ancho, y arriba, z hacia delante (trasera en z = −0,195).
"""
import json, re, sys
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
FELT, T, t, D, W, C = 0.004, 0.038, 0.015, 0.39, 0.415, 0.335
H = FELT + 2 * T + 4 * C + 3 * t                    # 1,465
ZB = -D / 2
XS = W / 2 - T / 2
XI = W / 2 - T                                      # cara interior de los laterales (0,1695)
Y0, Y1 = FELT + T, H - T
SY = [r(Y0 + C + t / 2 + k * (C + t)) for k in range(3)]       # baldas s1..s3 (de abajo arriba)
BZ = [0.13, -0.13]                                  # pernos y excéntricas: delante y detrás
SZ = [0.12, -0.12]                                  # tornillos de unión
BOLT = 0.034                                        # del lateral al centro de la excéntrica

def board(id, pos, w, h, d):
    return node(id, "group", pos, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d})])

# ---------------- herrajes ----------------
BOLTS, CAMS = {}, {}
for k in range(3):
    for side, sx in (("l", -1), ("r", 1)):
        BOLTS[f"{side}{k+1}"] = [node(f"bo-{side}{k+1}{i+1}", "lib:ikea-118331", [sx * XI, SY[k], z], rot=[0, 0, 90 * sx]) for i, z in enumerate(BZ)]
        CAMS[f"{side}{k+1}"] = [node(f"cm-{side}{k+1}{i+1}", "lib:ikea-119250", [sx * (XI - BOLT), r(SY[k] - t / 2), z], rot=[180, 0, 0]) for i, z in enumerate(BZ)]
SC = {}
for corner, (sx, top) in {"tl": (-1, True), "tr": (1, True), "bl": (-1, False), "br": (1, False)}.items():
    SC[corner] = [node(f"sc-{corner}{i+1}", "lib:ikea-104321", [sx * XS, H if top else FELT, z], rot=None if top else [180, 0, 0]) for i, z in enumerate(SZ)]
key = node("key-tool", "group", [-XS, H, SZ[0]], visible=False, children=[node("key", "lib:ikea-100001", rot=[0, 0, 90])])
# destornillador de las excéntricas (punta en la tapa, mango hacia fuera de la balda)
csd = node("csd-tool", "group", [0, 0, 0], rot=[180, 0, 0], visible=False, children=[node("csd", "lib:screwdriver-cross")])

def bracket(name, y):
    """escuadra de pared en la cara interior del lateral derecho (de pie: lt la gemela en el izquierdo)"""
    side = "l" if name == "lt" else "r"
    sx = 1 if side == "r" else -1
    pos = [sx * (XI - 0.002), y, ZB]
    rot = None if side == "r" else [0, 0, 180]
    screws = [node(f"bs-{name}{i+1}", "lib:ikea-100372", [sx * (XI - 0.002), y + dy, ZB + 0.023], rot=[0, 0, 90 * sx]) for i, dy in enumerate([0.018, -0.018])]
    return ([node(f"br-{name}", "lib:ikea-115753", pos, rot=rot)] + screws + [node(f"cov-{name}", "lib:ikea-115754", pos, rot=rot)],
            {"x": r(sx * (XI - 0.002 - 0.021)), "y": y})
OFF = 0.0275 + 0.005
BRY = {"rt": r(Y1 - OFF), "lt": r(Y1 - OFF),                        # de pie: arriba, una en cada lateral
       "r0": r(Y0 + OFF), "r2": r(Y0 + 2 * (C + t) + OFF)}           # en horizontal (con rt): en 3 de los 4 huecos
BR, HOLE = {}, {}
for nm, y in BRY.items():
    BR[nm], HOLE[nm] = bracket(nm, y)
sd = node("sd-tool", "group", [XI - 0.002, BRY["rt"] + 0.018, ZB + 0.023], rot=[0, 0, 90], visible=False, children=[node("sd", "lib:screwdriver-cross")])

FV = [node(f"fv{i+1}", "lib:ikea-10002300", [x, FELT, z]) for i, (x, z) in enumerate([(-0.15, 0.16), (0.15, 0.16), (-0.15, -0.16), (0.15, -0.16)])]
FH = [node(f"fh{i+1}", "lib:ikea-10002300", [-W / 2, y, z], rot=[0, 0, -90]) for i, (y, z) in enumerate([(y, z) for y in (0.1, 0.55, 0.92, 1.37) for z in (0.16, -0.16)])]

kallax_children = [
    board("bottom", [0, FELT + T / 2, 0], W, T, D),
    board("top", [0, H - T / 2, 0], W, T, D),
    board("side-l", [-XS, (Y0 + Y1) / 2, 0], T, Y1 - Y0, D),
    board("side-r", [XS, (Y0 + Y1) / 2, 0], T, Y1 - Y0, D),
    *[board(f"s{k+1}", [0, SY[k], 0], W - 2 * T, t, D) for k in range(3)],
    *sum(BOLTS.values(), []), *sum(CAMS.values(), []), *sum(SC.values(), []), key, csd,
    *sum(BR.values(), []), sd, *FV, *FH,
]

HPOS, HROT = [r(H / 2), r(W / 2 + FELT), 0], [0, 0, 90]
def horiz(x, y):
    return r(-y + HPOS[0]), r(x + HPOS[1])
SLIDE = 0.005
WALL = {"v1": (HOLE["rt"]["x"], HOLE["rt"]["y"], None), "v2": (HOLE["lt"]["x"], HOLE["lt"]["y"], None)}
for k, nm in (("h1", "rt"), ("h2", "r2"), ("h3", "r0")):
    WALL[k] = (*horiz(HOLE[nm]["x"], HOLE[nm]["y"]), HROT)
def screw_xy(k):
    x, y, rot = WALL[k]
    return (x, r(y + SLIDE)) if rot is None else (r(x - SLIDE), y)
wall_items = []
for k in WALL:
    x, y, rot = WALL[k]; sxp, syp = screw_xy(k)
    wall_items.append(node(f"ws-{k}", "lib:wall-screw", [sxp, syp, ZB + 0.003], rot=[90, 0, 0]))
    wall_items.append(node(f"pl-{k}", "lib:ikea-103693", [x, y, ZB + 0.002], rot=rot))

SHOW = [
    ("show-sc", "lib:ikea-104321", [-0.5, 0.012, 1.0], [0, 0, 90], 2.5),
    ("show-bolt", "lib:ikea-118331", [-0.3, 0.014, 1.0], [0, 0, 90], 2.5),
    ("show-cam", "lib:ikea-119250", [-0.12, 0.03, 1.0], None, 2.5),
    ("show-key", "lib:ikea-100001", [0.02, 0.006, 1.05], [-90, 0, 0], 2.5),
    ("show-bs", "lib:ikea-100372", [0.18, 0.01, 1.0], [0, 0, 90], 2.5),
    ("show-pl", "lib:ikea-103693", [0.32, 0.004, 1.0], [-90, 0, 0], 2.5),
    ("show-br", "lib:ikea-115753", [0.5, 0.07, 1.0], None, 2.5),
    ("show-cov", "lib:ikea-115754", [0.72, 0.07, 1.0], None, 2.5),
    ("show-felt", "lib:ikea-10002300", [0.25, 0.009, 1.25], None, 2.5),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.25], params={"w": 2.4, "h": 0.002, "d": 2.2, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, ZB - 0.0105], params={"w": 3.2, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    node("kallax", "group", children=kallax_children),
    *wall_items,
    *[node(i, u, p, rot=rt, scale=s, visible=False, params={"count": 4} if i == "show-felt" else None) for i, u, p, rt, s in SHOW],
    node("pen-tool", "group", visible=False, children=[node("pen", "lib:pencil")]),
    node("lvl-tool", "group", visible=False, children=[node("lvl", "lib:level")]),
]

# ---------------- visibilidad ----------------
BOARDS = ["side-l", "s1", "s2", "s3", "side-r", "top", "bottom"]
ALL_BO = [n["id"] for n in sum(BOLTS.values(), [])]
ALL_CM = [n["id"] for n in sum(CAMS.values(), [])]
ALL_SC = [n["id"] for n in sum(SC.values(), [])]
V_BR = [n["id"] for n in BR["rt"] + BR["lt"]]
H_BR = [n["id"] for n in BR["rt"] + BR["r2"] + BR["r0"]]
ALL_BR = sorted(set(V_BR + H_BR))
V_ONLY = [n["id"] for n in FV] + ["ws-v1", "ws-v2", "pl-v1", "pl-v2"]
H_ONLY = [n["id"] for n in FH] + ["ws-h1", "ws-h2", "ws-h3", "pl-h1", "pl-h2", "pl-h3"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
for n in model + kallax_children:
    if n["id"] in H_ONLY or n["id"] in [x["id"] for x in BR["r2"] + BR["r0"]]: n["visible"] = False

LYING = {"kallax": {"pos": HPOS, "rot": HROT}, "blanket": {"visible": True}}
states = {
    "bare": {"nodes": vis(ALL_BO + ALL_CM + ALL_SC + ALL_BR + V_ONLY + H_ONLY, False)},
    "lying": {"nodes": LYING},
    "horiz": {"nodes": {"kallax": {"pos": HPOS, "rot": HROT}}},
    "wall": {"nodes": {"wall": {"visible": True}}},
    "v-hw": {"nodes": vis(V_ONLY + V_BR)},
    "h-hw": {"nodes": vis(H_ONLY + H_BR)},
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
    return st, acts

def board_in(b, axis, dist, t0, dur=1.6):
    """una tabla que llega desde `dist` metros en su eje y encaja en su sitio"""
    n = next(x for x in model[2]["children"] if x["id"] == b)
    p = list(n["pos"]); q = list(p); q["xyz".index(axis)] = r(q["xyz".index(axis)] + dist)
    return {b: {"visible": True, "pos": q}}, [{"do": "insert", "part": b, "to": p, "t": [t0, t0 + dur]}, {"do": "highlight", "part": b, "t": [t0, t0 + dur + 0.4]}]

def screw_seq(ids_, t0, per=1.6):
    """tornillos de unión con la llave en Z: entran girando; la llave va de uno a otro"""
    st, acts = {"key-tool": {"visible": True}}, []
    for k, i in enumerate(ids_):
        n = next(x for x in model[2]["children"] if x["id"] == i)
        p = n["pos"]; down = n.get("rot") is None            # los del techo entran hacia −Y; los del fondo, hacia +Y
        adv = -0.04 if down else 0.04
        st[i] = {"visible": True, "pos": [p[0], r(p[1] - adv), p[2]]}
        a = t0 + k * per
        kp = [p[0], r(p[1] - adv), p[2]]
        acts += [
            {"do": "lay", "part": "key-tool", "to": {"pos": kp, "rot": n.get("rot", [0, 0, 0])}, "t": [a, a + 0.2]},
            {"do": "screw", "part": i, "axis": "y", "turns": 5, "advance": adv, "t": [a + 0.25, a + per - 0.15]},
            {"do": "screw", "part": "key-tool", "axis": "y", "turns": 5, "advance": adv, "t": [a + 0.25, a + per - 0.15]},
            {"do": "highlight", "part": i, "t": [a, a + per]},
        ]
    st["key-tool"].update({"pos": st[ids_[0]]["pos"], "rot": next(x for x in model[2]["children"] if x["id"] == ids_[0]).get("rot", [0, 0, 0])})
    acts.append({"do": "hide", "part": "key-tool", "t": [t0 + len(ids_) * per, t0 + len(ids_) * per + 0.3]})
    return st, acts

arrow = lambda at, rot, t, length=0.12: {"do": "arrow", "type": "straight", "in": "kallax", "at": at, "rot": rot, "length": length, "t": t}
steps = []
LY = ["bare", "lying"]


def find(id_):
    return next(x for x in kallax_children if x["id"] == id_)

# --- comprobar piezas
lie = lambda th: r(th / 2 + 0.002)
st = {"side-l": {"pos": [-0.25, lie(T), -0.45], "rot": [0, 0, 90]}, "side-r": {"pos": [0.25, lie(T), -0.45], "rot": [0, 0, 90]},
      "top": {"pos": [-0.25, lie(T), 0.45]}, "bottom": {"pos": [0.25, lie(T), 0.45]}, "blanket": {"visible": True}}
for k in range(3): st[f"s{k+1}"] = {"pos": [r(-0.55 + 0.55 * k), lie(t), 0.0]}
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 9, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": ["side-l", "side-r"], "t": [0.3, 1.3]},
        {"do": "highlight", "part": ["top", "bottom"], "t": [1.3, 2.3]},
        {"do": "highlight", "part": ["s1", "s2", "s3"], "t": [2.3, 3.3]},
        {"do": "highlight", "part": ["show-sc", "show-bolt", "show-cam", "show-key"], "t": [3.5, 5.0]},
        {"do": "highlight", "part": ["show-bs", "show-pl", "show-br", "show-cov", "show-felt"], "t": [5.0, 6.5]},
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("side-l", 2), ("top", 2), ("s1", 3), ("show-sc", 8), ("show-bolt", 12), ("show-cam", 12),
              ("show-key", 1), ("show-bs", 6), ("show-pl", 3), ("show-br", 3), ("show-cov", 3), ("show-felt", 2)]],
    "notes": [{"type": "info", "text": "notes.soft-surface"}]})


# Todo el montaje en la postura tumbada sobre el lateral izquierdo (LYING). El lateral derecho, en el
# paso 1, está apartado delante (también tumbado, cara de dentro arriba) para poner sus pernos.
def bolts_in(ids_, t0, per=0.25):
    st, acts = {}, []
    for k, i in enumerate(ids_):
        n = find(i); p = n["pos"]; sx = 1 if p[0] > 0 else -1
        q = [r(p[0] - sx * 0.012), p[1], p[2]]
        st[i] = {"visible": True, "pos": q}
        a = t0 + k * per
        acts += [{"do": "show", "part": i, "t": [a, a + 0.05]},
                 {"do": "screw", "part": i, "axis": "x", "turns": 4, "advance": r(sx * 0.012), "t": [a, a + 0.8]}]
    acts.append({"do": "highlight", "part": ids_, "t": [t0, t0 + len(ids_) * per + 0.8]})
    for i in ids_: st[i]["visible"] = False
    return st, acts

# --- 1 pernos en el lateral de abajo y en el otro (que espera apartado)
L_BO = [n["id"] for k in range(3) for n in BOLTS[f"l{k+1}"]]
R_BO = [n["id"] for k in range(3) for n in BOLTS[f"r{k+1}"]]
st = build("side-l"); st.update(LYING)
s_, a_ = bolts_in(L_BO, 0.4); st.update(s_)
steps.append({"id": "paso-1", "duration": r(0.4 + 6 * 0.25 + 1.4), "camera": "lying", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-bolt", "qty": 12}], "notes": [{"type": "info", "text": "notes.bolts"}]})
done_bo = list(L_BO)

# --- 2 las 3 baldas sobre los pernos
st = build("side-l", done_bo); st.update(LYING); acts = []
for k in range(3):
    s_, a_ = board_in(f"s{k+1}", "x", 0.12, 0.4 + k * 0.7, 1.0); st.update(s_); acts += a_
steps.append({"id": "paso-2", "duration": 3.8, "camera": "lying", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "s1", "qty": 3}]})

# --- 3 el otro lateral (con sus pernos) encima
st = build("s3", done_bo + R_BO); st.update(LYING)
s_, a_ = board_in("side-r", "x", 0.2, 0.4, 1.6); st.update(s_)
for i in R_BO: st[i] = {"visible": True, "pos": [find(i)["pos"][0] + 0.2, find(i)["pos"][1], find(i)["pos"][2]]}
for i in R_BO: a_.append({"do": "insert", "part": i, "to": find(i)["pos"], "t": [0.4, 2.0]})
steps.append({"id": "paso-3", "duration": 2.8, "camera": "lying", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "side-r", "qty": 1}]})
done_bo += R_BO

# --- 4 las 12 excéntricas: entran por debajo de cada balda y se giran con el destornillador
def cams_seq(t0):
    st, acts = {"csd-tool": {"visible": True}}, []
    a = t0
    for k in range(3):
        grp = CAMS[f"l{k+1}"] + CAMS[f"r{k+1}"]
        for n in grp:
            p = n["pos"]; st[n["id"]] = {"visible": True, "pos": [p[0], r(p[1] - 0.03), p[2]]}
            acts.append({"do": "insert", "part": n["id"], "to": p, "t": [a, a + 0.4]})
        acts.append({"do": "highlight", "part": [n["id"] for n in grp], "t": [a, a + 0.5 + 4 * 0.55]})
        for j, n in enumerate(grp):
            b = a + 0.5 + j * 0.55; p = n["pos"]
            acts += [{"do": "lay", "part": "csd-tool", "to": {"pos": p, "rot": [180, 0, 0]}, "t": [b, b + 0.1]},
                     {"do": "screw", "part": n["id"], "axis": "y", "turns": 0.5, "t": [b + 0.1, b + 0.5]},
                     {"do": "screw", "part": "csd", "axis": "y", "turns": 0.5, "t": [b + 0.1, b + 0.5]}]
        a += 0.6 + 4 * 0.55
    first = CAMS["l1"][0]["pos"]
    st["csd-tool"].update({"pos": first, "rot": [180, 0, 0]})
    acts.append({"do": "hide", "part": "csd-tool", "t": [a, a + 0.3]})
    return st, acts, a + 0.3
st = build("side-r", done_bo); st.update(LYING)
s_, a_, end = cams_seq(0.4); st.update(s_)
steps.append({"id": "paso-4", "duration": r(end + 0.4), "camera": "cams", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-cam", "qty": 12}], "notes": [{"type": "info", "text": "notes.cams"}]})
done_cm = ALL_CM

# --- 5 tableros de los extremos
st = build("side-r", done_bo + done_cm); st.update(LYING); acts = []
s_, a_ = board_in("top", "y", 0.14, 0.4, 1.2); st.update(s_); acts += a_
s_, a_ = board_in("bottom", "y", -0.14, 1.0, 1.2); st.update(s_); acts += a_
steps.append({"id": "paso-5", "duration": 3.0, "camera": "lying-all", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "top", "qty": 2}], "notes": [{"type": "info", "text": "notes.holes-out"}]})

# --- 6 los 8 tornillos de unión
st = build("bottom", done_bo + done_cm); st.update(LYING)
order = [n["id"] for n in SC["tl"] + SC["tr"] + SC["bl"] + SC["br"]]
s_, a_ = screw_seq(order, 0.4, per=1.2); st.update(s_)
steps.append({"id": "paso-6", "duration": r(0.8 + 8 * 1.2), "camera": "lying-all", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-sc", "qty": 8}, {"part": "show-key", "qty": 1}]})
FRAME = build("bottom", done_bo + done_cm, order)
LY = ["bare"]
def bracket_seq(names, t0, per=2.6):
    """escuadras: llegan a su sitio y se atornillan con 2 tornillos cada una"""
    st, acts = {"sd-tool": {"visible": True}}, []
    for k, nm in enumerate(names):
        a = t0 + k * per
        br = next(x for x in model[2]["children"] if x["id"] == f"br-{nm}")
        p = br["pos"]; sx = 1 if p[0] > 0 else -1
        st[f"br-{nm}"] = {"visible": True, "pos": [r(p[0] - sx * 0.08), p[1], p[2]]}
        acts += [{"do": "insert", "part": f"br-{nm}", "to": p, "t": [a, a + 0.6]}, {"do": "highlight", "part": f"br-{nm}", "t": [a, a + per]}]
        for j in (1, 2):
            sc = next(x for x in model[2]["children"] if x["id"] == f"bs-{nm}{j}")
            q = sc["pos"]; out = [r(q[0] - sx * 0.012), q[1], q[2]]
            st[sc["id"]] = {"visible": False, "pos": out}
            b = a + 0.7 + (j - 1) * 0.9
            acts += [{"do": "show", "part": sc["id"], "t": [b, b + 0.1]},
                     {"do": "lay", "part": "sd-tool", "to": {"pos": out, "rot": sc["rot"]}, "t": [b, b + 0.15]},
                     {"do": "screw", "part": sc["id"], "axis": "x", "turns": 4, "advance": r(sx * 0.012), "t": [b + 0.15, b + 0.85]},
                     {"do": "screw", "part": "sd-tool", "axis": "x", "turns": 4, "advance": r(sx * 0.012), "t": [b + 0.15, b + 0.85]}]
    first = next(x for x in model[2]["children"] if x["id"] == f"bs-{names[0]}1")
    st["sd-tool"].update({"pos": [r(first["pos"][0] - (1 if first["pos"][0] > 0 else -1) * 0.012), first["pos"][1], first["pos"][2]], "rot": first["rot"]})
    acts.append({"do": "hide", "part": "sd-tool", "t": [t0 + len(names) * per, t0 + len(names) * per + 0.3]})
    return st, acts

def wall_mark(keys_, t0, level=None):
    """marcar en la pared el centro del agujero de cada escuadra: el nivel encima del mueble y el lápiz en cada agujero"""
    acts = []
    if level:
        acts += [{"do": "lay", "part": "lvl-tool", "to": {"pos": [r(v) for v in level], "rot": [0, 0, 0]}, "t": [max(0, t0 - 0.4), max(0, t0 - 0.39)]},
                 {"do": "show", "part": "lvl-tool", "t": [max(0, t0 - 0.4), max(0, t0 - 0.3)]},
                 {"do": "highlight", "part": "lvl-tool", "t": [max(0, t0 - 0.3), t0 + 0.5]}]
    for i, k in enumerate(keys_):
        x, y = WALL[k][0], WALL[k][1]; a = t0 + i * 0.9
        acts += [{"do": "lay", "part": "pen-tool", "to": {"pos": [x, y, r(ZB + 0.08)], "rot": [90, 0, 0]}, "t": [a, a + 0.01]},
                 {"do": "move", "part": "pen-tool", "to": [x, y, r(ZB - 0.0005)], "t": [a + 0.05, a + 0.35]},
                 {"do": "move", "part": "pen-tool", "to": [x, y, r(ZB + 0.08)], "t": [a + 0.55, a + 0.8]},
                 {"do": "click", "at": [x, y, ZB - 0.001], "t": [a + 0.3, a + 0.9]}]
    acts += [{"do": "show", "part": "pen-tool", "t": [t0, t0 + 0.05]}, {"do": "hide", "part": "pen-tool", "t": [t0 + len(keys_) * 0.9, t0 + len(keys_) * 0.9 + 0.1]}]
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

V_BR = ["rt", "lt"]; V_KEYS = ["v1", "v2"]
covers_hidden = lambda names: {f"cov-{n}": {"visible": False} for n in names}
pl_hidden = lambda keys_: {f"pl-{k}": {"visible": False} for k in keys_}


covers_hidden = lambda names: {f"cov-{n}": {"visible": False} for n in names}

# ================= de pie =================
st = dict(FRAME); st.update(LYING); acts = []
acts.append({"do": "lay", "part": "kallax", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [0.3, 2.5]})
for k, f in enumerate(FV):
    p = f["pos"]
    acts.append({"do": "show", "part": f["id"], "t": [0.2, 0.25]})
st.update(vis([f["id"] for f in FV]))
acts += [{"do": "highlight", "part": [f["id"] for f in FV], "t": [0.2, 1.4]}, {"do": "hide", "part": "blanket", "t": [2.5, 2.7]}]
steps.append({"id": "paso-7", "duration": 3.4, "camera": "felts", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "show-felt", "qty": 1}], "notes": [{"type": "info", "text": "notes.felts-v"}]})
F_V = dict(FRAME); F_V.update(vis([f["id"] for f in FV]))
VB = ["rt", "lt"]
st = dict(F_V); st.update(covers_hidden(VB)); s_, a_ = bracket_seq(VB, 0.5); st.update(s_)
steps.append({"id": "paso-8", "duration": r(0.8 + 2 * 2.6), "camera": "brackets", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "br-rt", "qty": 2}, {"part": "bs-rt1", "qty": 4}], "notes": [{"type": "warning", "text": "notes.wall-fix"}]})
F_VB = dict(F_V); F_VB.update(vis([f"br-{n}" for n in VB] + [f"bs-{n}{j}" for n in VB for j in (1, 2)]))
steps.append({"id": "paso-9", "duration": 3.4, "camera": "brackets", "use": ["bare", "wall"], "state": dict(F_VB), "actions": wall_mark(["v1", "v2"], 0.5, level=[0, H, 0]),
    "notes": [{"type": "info", "text": "notes.mark"}]})
st = dict(F_VB); s_, a_ = wall_screws(["v1", "v2"], [0, 0, 0.6], 0.3); st.update(s_)
a_.append({"do": "move", "part": "kallax", "to": [0, 0, 0], "t": [4.0, 5.0]})
steps.append({"id": "paso-10", "duration": 5.4, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": a_,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
F_VW = dict(F_VB); F_VW.update(vis(["ws-v1", "ws-v2"]))
st = dict(F_VW); s_, a_ = plates_covers(["v1", "v2"], VB, 0.4); st.update(s_)
steps.append({"id": "paso-11", "duration": r(0.4 + 2 * 2.2 + 2 * 0.9 + 0.6), "camera": "plate", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "pl-v1", "qty": 2}, {"part": "cov-rt", "qty": 2}]})
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare", "v-hw"], "state": {}, "actions": [],
    "notes": [{"type": "info", "text": "notes.other-way"}]})

# ================= en horizontal =================
st = dict(FRAME); st.update(LYING); acts = []
up = [HPOS[0], r(HPOS[1] + 0.08), 0]
acts.append({"do": "move", "part": "kallax", "to": up, "t": [0.3, 0.9]})
for k, f in enumerate(FH):
    p = f["pos"]; st[f["id"]] = {"visible": True, "pos": [r(p[0] - 0.06), p[1], p[2]]}
    acts.append({"do": "insert", "part": f["id"], "to": p, "t": [1.0 + k * 0.2, 1.5 + k * 0.2]})
acts += [{"do": "highlight", "part": [f["id"] for f in FH], "t": [1.0, 3.2]},
         {"do": "move", "part": "kallax", "to": HPOS, "t": [3.3, 3.9]}, {"do": "hide", "part": "blanket", "t": [3.9, 4.1]}]
steps.append({"id": "paso-7h", "duration": 4.6, "camera": "felts-h", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "show-felt", "qty": 2}], "notes": [{"type": "info", "text": "notes.felts-h"}]})
F_H = dict(FRAME); F_H.update(vis([f["id"] for f in FH]))
HB = ["rt", "r2", "r0"]
st = dict(F_H); st.update(covers_hidden(HB)); s_, a_ = bracket_seq(HB, 0.5); st.update(s_)
steps.append({"id": "paso-8h", "duration": r(0.8 + 3 * 2.6), "camera": "brackets-h", "use": ["bare", "horiz", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "br-rt", "qty": 3}, {"part": "bs-rt1", "qty": 6}], "notes": [{"type": "warning", "text": "notes.wall-fix"}]})
F_HB = dict(F_H); F_HB.update(vis([f"br-{n}" for n in HB] + [f"bs-{n}{j}" for n in HB for j in (1, 2)]))
HK = ["h1", "h2", "h3"]
steps.append({"id": "paso-9h", "duration": 3.6, "camera": "brackets-h", "use": ["bare", "horiz", "wall"], "state": dict(F_HB), "actions": wall_mark(HK, 0.4, level=[0, W + FELT, 0]),
    "notes": [{"type": "info", "text": "notes.mark"}]})
st = dict(F_HB); s_, a_ = wall_screws(HK, [HPOS[0], HPOS[1], 0.6], 0.3); st.update(s_)
a_.append({"do": "move", "part": "kallax", "to": HPOS, "t": [5.0, 6.0]})
steps.append({"id": "paso-10h", "duration": 6.4, "camera": "wall-h", "use": ["bare", "horiz", "wall"], "state": st, "actions": a_,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
F_HW = dict(F_HB); F_HW.update(vis(["ws-" + k for k in HK]))
st = dict(F_HW); s_, a_ = plates_covers(HK, HB, 0.4); st.update(s_)
steps.append({"id": "paso-11h", "duration": r(0.4 + 3 * 2.2 + 3 * 0.9 + 0.6), "camera": "plate-h", "use": ["bare", "horiz", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "pl-h1", "qty": 3}, {"part": "cov-rt", "qty": 3}]})
steps.append({"id": "fin-h", "duration": 14, "camera": "done-h", "use": ["bare", "horiz", "h-hw"], "state": {}, "actions": [],
    "notes": [{"type": "info", "text": "notes.other-way"}]})

ZOOM = {
    "paso-1": [{"in": "bo-l11", "at": [0, 0.017, 0], "radius": 0.05}],
    "paso-4": [{"in": "cm-l11", "at": [0, -0.004, 0], "radius": 0.045, "t": [0.4, 3.2]}],
    "paso-6": [{"in": "sc-tl1", "at": [0, -0.004, 0], "radius": 0.05, "t": [0.4, 2.8]}],
    "paso-8": [{"in": "br-rt", "at": [-0.01, 0, 0.02], "radius": 0.06}],
    "paso-11": [{"in": "br-rt", "at": [-0.021, 0, 0.004], "radius": 0.05, "t": [0, 2.4]}],
    "paso-8h": [{"in": "br-rt", "at": [-0.01, 0, 0.02], "radius": 0.06}],
    "paso-11h": [{"in": "br-rt", "at": [-0.021, 0, 0.004], "radius": 0.05, "t": [0, 2.4]}],
}
for st_ in steps:
    if st_["id"] in ZOOM: st_["zoom"] = ZOOM[st_["id"]]

COMMON = ["piezas"] + [f"paso-{k}" for k in range(1, 7)]
# --- vistas de detalle «sí / no» del manual (ejemplos sueltos, lejos de la escena, que solo se ven en el círculo)
EX_Y = -50.0
def example(name, x, screw, out):
    """trozo de pared con un tornillo: `out` = cuánto sobresale la cabeza"""
    return node(name, "group", [x, EX_Y, 0], visible=False, children=[
        node(f"{name}-wall", "gen:box", [0, 0, -0.01], params={"w": 0.07, "h": 0.07, "d": 0.02}, material="soft"),
        node(f"{name}-screw", screw, [0, 0, out], rot=[90, 0, 0])])
EXAMPLES = [example("ex-ws-ok", -0.3, "lib:wall-screw", 0.004), example("ex-ws-no", 0.3, "lib:wall-screw-countersunk", 0.0)]
EX_VIEW = [-1, -0.3, -0.45]
for st_ in steps:
    if any(n.get("text") == "notes.wall-screws" for n in st_.get("notes", [])):
        st_["state"] = {**st_.get("state", {}), "ex-ws-ok": {"visible": True}, "ex-ws-no": {"visible": True}}
        st_["zoom"] = [{"in": "ex-ws-ok", "at": [0, 0, 0.004], "radius": 0.028, "only": ["ex-ws-ok"], "view": EX_VIEW},
                       {"in": "ex-ws-no", "at": [0, 0, 0.002], "radius": 0.028, "only": ["ex-ws-no"], "view": EX_VIEW, "mark": "no"}] + st_.get("zoom", [])
model.extend(EXAMPLES)

product = {
    "id": "ikea-00275848", "brand": "IKEA", "name": "KALLAX", "reference": "00275848", "category": "storage",
    "media": {"photo": "photo.png", "dimensions": "dimensions.png"},
    "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-blanco-00275848/",
    # va con la estructura inferior de 146 (y sus acabados): en horizontal mide 147 de ancho, como la base
    "related": ["40501892"],
    # otras referencias con el mismo manual (solo cambia el acabado); el 3D sigue blanco
    "variants": [
        {"reference": "40324516", "photo": "photo-roble.jpg", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-efecto-roble-tinte-blanco-40324516/"},
        {"reference": "80653322", "photo": "photo-nogal.jpg", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-marron-efecto-nogal-80653322/"},
        {"reference": "40275846", "photo": "photo-negro-marron.jpg", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-negro-marron-40275846/"},
    ],
    "manual": "AA-2702863-1",
    "dimensions": {"width_cm": 41.5, "depth_cm": 39, "height_cm": 146.5, "compartment_cm": 33.5},
    "assembly": {"people": 1, "wallFix": True, "tools": ["tools.screwdriver", "tools.pencil", "tools.level"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0, 2.4, 2.2], "target": [0, 0, 0.35]},
        "lying": {"pos": [0.9, 1.5, 1.6], "target": [0, 0.1, 0]},
        "cams": {"pos": [0.55, 0.75, 1.25], "target": [0.15, 0.2, 0]},
        "lying-all": {"pos": [1.0, 1.4, 1.8], "target": [0, 0.15, 0]},
        "felts": {"pos": [1.6, 1.3, 2.4], "target": [0, 0.5, 0.1]},
        "brackets": {"pos": [0.02, 1.3, 0.9], "target": [0, 1.38, -0.15]},
        "wall": {"pos": [1.4, 1.6, 2.6], "target": [0, 0.9, 0.2]},
        "plate": {"pos": [0.02, 1.32, 0.42], "target": [0.12, 1.42, -0.18]},
        "done": {"pos": [1.6, 1.4, 2.6], "target": [0, 0.72, 0], "autoRotate": 12},
        "felts-h": {"pos": [-1.4, 0.8, 1.2], "target": [-0.2, 0.2, 0.1]},
        "brackets-h": {"pos": [0, 0.3, 1.7], "target": [0, 0.4, -0.15]},
        "wall-h": {"pos": [1.5, 1.3, 2.6], "target": [0, 0.35, 0.2]},
        "plate-h": {"pos": [0.35, 0.3, 0.45], "target": [0.66, 0.43, -0.18]},
        "done-h": {"pos": [1.9, 1.2, 2.6], "target": [0, 0.22, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
    "tutorials": [
        {"id": "de-pie", "steps": COMMON + ["paso-7", "paso-8", "paso-9", "paso-10", "paso-11", "fin"]},
        {"id": "horizontal", "steps": COMMON + ["paso-7h", "paso-8h", "paso-9h", "paso-10h", "paso-11h", "fin-h"]},
    ],
}
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
