"""Genera products/ikea-20275814/product.json (KALLAX estantería 77x77: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-20275814.py products/ikea-20275814/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-1009450-15. Pasos 1–9 comunes (se monta tumbada boca arriba) y dos tutoriales
(`tutorials`): en el suelo (pasos 10–14: fieltros, escuadras, marcar, tornillos, placas y tapas)
o colgada en la pared (pasos 10–13: escuadras, marcar sujetándola entre dos, tornillos y colgarla).
Sale del generador de la 2x4 (ikea-80275887.py): mismas tablas y herrajes, 2 filas en vez de 4.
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
FELT, T, t, D, W, C = 0.004, 0.038, 0.015, 0.39, 0.765, 0.335
H = FELT + 2 * T + 2 * C + t                        # 0,765
ZB = -D / 2
XS = W / 2 - T / 2
XI = W / 2 - T
Y0, Y1 = FELT + T, H - T
SY = [r(Y0 + C + t / 2)]                            # la balda
DY = [r(Y0 + C / 2), r(Y0 + C + t + C / 2)]         # divisorias d1 (abajo) y d2 (arriba)
DZ = [0.1, -0.1]
SZ = [0.12, -0.12]
HANG = 0.9                                          # colgada: la cara de abajo a 90 cm del suelo

def board(id, pos, w, h, d):
    return node(id, "group", pos, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d})])

# ---------------- herrajes ----------------
DW = {}
DW["t"] = [node(f"dw-t{i+1}", "lib:ikea-101339", [0, Y1, z]) for i, z in enumerate(DZ)]                         # techo -> d2
DW["du"] = [node(f"dw-du{i+1}", "lib:ikea-101339", [0, r(SY[0] + t / 2), z]) for i, z in enumerate(DZ)]          # d2 -> balda
DW["l1"] = [node(f"dw-l1{i+1}", "lib:ikea-101339", [-XI, SY[0], z], rot=[0, 0, 90]) for i, z in enumerate(DZ)]  # lateral izq. -> balda
DW["s1"] = [node(f"dw-s1{i+1}", "lib:ikea-101339", [0, r(SY[0] - t / 2), z]) for i, z in enumerate(DZ)]         # balda -> d1
DW["r1"] = [node(f"dw-r1{i+1}", "lib:ikea-101339", [XI, SY[0], z], rot=[0, 0, 90]) for i, z in enumerate(DZ)]   # balda -> lateral der.
DW["b"] = [node(f"dw-b{i+1}", "lib:ikea-101339", [0, Y0, z]) for i, z in enumerate(DZ)]                         # d1 -> fondo
DW["tr"] = [node(f"dw-tr{i+1}", "lib:ikea-101339", [XS, Y1, z]) for i, z in enumerate([0.16, -0.16])]           # techo -> lateral der.
SC = {}
for corner, (sx, top) in {"tl": (-1, True), "tr": (1, True), "bl": (-1, False), "br": (1, False)}.items():
    SC[corner] = [node(f"sc-{corner}{i+1}", "lib:ikea-104321", [sx * XS, H if top else FELT, z], rot=None if top else [180, 0, 0]) for i, z in enumerate(SZ)]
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
sd = node("sd-tool", "group", [XI - 0.002, BRY + 0.018, ZB + 0.023], rot=[0, 0, 90], visible=False, children=[node("sd", "lib:screwdriver-cross")])
FV = [node(f"fv{i+1}", "lib:ikea-10002300", [x, FELT, z]) for i, (x, z) in enumerate([(-0.3, 0.16), (0.3, 0.16), (-0.3, -0.16), (0.3, -0.16)])]

kallax_children = [
    board("bottom", [0, FELT + T / 2, 0], W, T, D),
    board("top", [0, H - T / 2, 0], W, T, D),
    board("side-l", [-XS, (Y0 + Y1) / 2, 0], T, Y1 - Y0, D),
    board("side-r", [XS, (Y0 + Y1) / 2, 0], T, Y1 - Y0, D),
    board("s1", [0, SY[0], 0], W - 2 * T, t, D),
    *[board(f"d{k+1}", [0, DY[k], 0], t, C, D) for k in range(2)],
    *sum(DW.values(), []), *sum(SC.values(), []), key,
    node("hm-tool", "group", visible=False, children=[node("hm", "lib:hammer")]),
    *sum(BR.values(), []), sd, *FV,
]

# pared: tornillos y placas (fuera del mueble). v = en el suelo; p = colgada (todo HANG más arriba)
SLIDE = 0.005
WALL = {"v1": (HOLE["rt"]["x"], HOLE["rt"]["y"], None), "v2": (HOLE["lt"]["x"], HOLE["lt"]["y"], None),
        "p1": (HOLE["rt"]["x"], r(HOLE["rt"]["y"] + HANG), None), "p2": (HOLE["lt"]["x"], r(HOLE["lt"]["y"] + HANG), None)}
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
    ("show-felt", "lib:ikea-10002300", [0.25, 0.009, 1.48], None, 2.5),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.2], params={"w": 2.4, "h": 0.002, "d": 2.4, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, ZB - 0.0105], params={"w": 3.2, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    node("kallax", "group", children=kallax_children),
    *wall_items,
    *[node(i, u, p, rot=rt, scale=s, visible=False, params={"count": 4} if i == "show-felt" else None) for i, u, p, rt, s in SHOW],
    node("pen-tool", "group", visible=False, children=[node("pen", "lib:pencil")]),
    node("lvl-tool", "group", visible=False, children=[node("lvl", "lib:level")]),
]

# ---------------- visibilidad ----------------
BOARDS = ["top", "side-l", "d2", "s1", "d1", "side-r", "bottom"]
ALL_DW = [n["id"] for n in sum(DW.values(), [])]
ALL_SC = [n["id"] for n in sum(SC.values(), [])]
BRK = [n["id"] for n in BR["rt"] + BR["lt"]]
FELTS = [n["id"] for n in FV]
WALL_V = ["ws-v1", "ws-v2", "pl-v1", "pl-v2"]
WALL_P = ["ws-p1", "ws-p2", "pl-p1", "pl-p2"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
ids = lambda key_: [n["id"] for n in DW[key_]]
for n in model:
    if n["id"] in WALL_P: n["visible"] = False

LYING = {"kallax": {"pos": [0, r(-ZB + 0.002), r(H / 2)], "rot": [-90, 0, 0]}, "blanket": {"visible": True}}
HUNG = [0, HANG, 0]
states = {
    "bare": {"nodes": vis(ALL_DW + ALL_SC + BRK + FELTS + WALL_V + WALL_P, False)},
    "lying": {"nodes": LYING},
    "hung": {"nodes": {"kallax": {"pos": HUNG}}},
    "wall": {"nodes": {"wall": {"visible": True}}},
    "v-hw": {"nodes": vis(FELTS + BRK + WALL_V)},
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
    # el martillo empuja la primera espiga: la cara de golpe sigue su extremo (la espiga mide 50 mm)
    n = next(x for x in model[2]["children"] if x["id"] == ids_[0]); p = list(n["pos"]); ax = "xyz".index(axis)
    d = -sign                                    # sentido en que entra la espiga
    rot = {("y", 1): [180, 0, 0], ("y", -1): [0, 0, 0], ("x", 1): [0, 0, 90], ("x", -1): [0, 0, -90]}[(axis, d)]
    end = lambda c: [r(v - (d * 0.025 if k == ax else 0)) for k, v in enumerate(c)]
    q = list(p); q[ax] = r(q[ax] + sign * 0.05)
    acts += [{"do": "lay", "part": "hm-tool", "to": {"pos": end(q), "rot": rot}, "t": [t0, t0 + 0.01]},
             {"do": "show", "part": "hm-tool", "t": [t0, t0 + 0.05]},
             {"do": "move", "part": "hm-tool", "to": end(p), "t": [t0, t0 + dur]},
             {"do": "hide", "part": "hm-tool", "t": [t0 + dur + 0.1, t0 + dur + 0.2]}]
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
# personas (pasos que el manual dibuja con dos): una a cada lado, mirando al mueble
PEOPLE = []
def pair(name, x0, x1, z, hand, reach=0.22, spread=0.14):
    """dos personas en los costados x0 (izquierda) y x1 (derecha) del mueble, con las manos a `hand` de altura"""
    pa = node(f"pp-{name}-a", "lib:person", [x0 - reach, 0, z], rot=[0, 90, 0], params={"hand": r(hand), "reach": reach, "spread": spread}, visible=False)
    pb = node(f"pp-{name}-b", "lib:person", [x1 + reach, 0, z], rot=[0, -90, 0], params={"hand": r(hand), "reach": reach, "spread": spread}, visible=False)
    PEOPLE.extend([pa, pb])
    return [pa["id"], pb["id"]]
def show_people(ids_, t0, t1=None):
    acts = [{"do": "show", "part": i, "t": [t0, t0 + 0.3]} for i in ids_]
    if t1 is not None: acts += [{"do": "hide", "part": i, "t": [t1, t1 + 0.3]} for i in ids_]
    return acts

steps = []
LY = ["bare", "lying"]


# --- comprobar piezas
lie = lambda th: r(th / 2 + 0.002)
st = {"side-l": {"pos": [-0.25, lie(T), -0.55], "rot": [0, 0, 90]}, "side-r": {"pos": [0.25, lie(T), -0.55], "rot": [0, 0, 90]},
      "top": {"pos": [-0.43, lie(T), 0.1]}, "bottom": {"pos": [0.43, lie(T), 0.1]}, "blanket": {"visible": True},
      "s1": {"pos": [0, lie(t), 0.55]}, "d1": {"pos": [-0.2, lie(t), 0.92], "rot": [0, 0, 90]}, "d2": {"pos": [0.2, lie(t), 0.92], "rot": [0, 0, 90]}}
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 9, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": ["side-l", "side-r"], "t": [0.3, 1.3]},
        {"do": "highlight", "part": ["top", "bottom"], "t": [1.3, 2.3]},
        {"do": "highlight", "part": ["s1"], "t": [2.3, 3.3]},
        {"do": "highlight", "part": ["d1", "d2"], "t": [3.3, 4.3]},
        {"do": "highlight", "part": ["show-sc", "show-dw", "show-key"], "t": [4.5, 6.0]},
        {"do": "highlight", "part": ["show-bs", "show-pl", "show-br", "show-cov", "show-felt"], "t": [6.0, 7.5]},
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("side-l", 2), ("top", 2), ("s1", 1), ("d1", 2),
              ("show-sc", 8), ("show-dw", 14), ("show-key", 1), ("show-bs", 4), ("show-pl", 2), ("show-br", 2), ("show-cov", 2), ("show-felt", 1)]],
    "notes": [{"type": "warning", "text": "notes.two-people"}, {"type": "info", "text": "notes.soft-surface"}]})

# --- 1 techo y lateral izquierdo, 2 tornillos
st = build("side-l"); s1_, a1 = board_in("top", "y", 0.12, 0.3, 1.2); st.update(s1_)
s2_, a2 = screw_seq([n["id"] for n in SC["tl"]], 1.9); st.update(s2_)
steps.append({"id": "paso-1", "duration": 5.6, "camera": "corner-top", "use": LY, "state": st, "actions": a1 + a2,
    "parts": [{"part": "sc-tl1", "qty": 2}, {"part": "show-key", "qty": 1}], "notes": [{"type": "info", "text": "notes.holes-out"}]})

done_dw, done_sc = [], [n["id"] for n in SC["tl"]]
def dstep(sid, upto_prev, dowels, piece, cam, dur=None, parts_q=None):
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

dstep("paso-2", "side-l", [("t", "y", -1)], ("d2", "y", -0.12), "build-top")
dstep("paso-3", "d2", [("l1", "x", 1), ("du", "y", -1)], ("s1", "x", 0.14), "build-top")
dstep("paso-4", "s1", [("s1", "y", -1)], None, "build-mid")
dstep("paso-5", "s1", [], ("d1", "y", -0.12), "build-mid")
dstep("paso-6", "d1", [("r1", "x", 1), ("b", "y", -1), ("tr", "y", -1)], None, "build-right")

# --- 7 lateral derecho
st = build("d1", done_dw, done_sc); s_, a_ = board_in("side-r", "x", 0.2, 0.6, 1.8); st.update(s_)
steps.append({"id": "paso-7", "duration": 3.8, "camera": "build-right", "use": LY, "state": st, "actions": a_,
    "parts": [{"part": "side-r", "qty": 1}], "notes": [{"type": "info", "text": "notes.holes-out"}]})

# --- 8 fondo y los 6 tornillos que faltan
st = build("side-r", done_dw, done_sc); s_, a_ = board_in("bottom", "y", -0.14, 0.3, 1.3); st.update(s_)
order = [n["id"] for n in SC["bl"] + SC["br"] + SC["tr"]]
s2_, a2 = screw_seq(order, 1.9, per=1.3); st.update(s2_)
done_sc = done_sc + order
steps.append({"id": "paso-8", "duration": r(2.3 + 6 * 1.3), "camera": "build-all", "use": LY, "state": st, "actions": a_ + a2,
    "parts": [{"part": "sc-tl1", "qty": 6}]})
FRAME = build("bottom", [], done_sc)       # montada: las espigas quedan dentro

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
BRN = ["rt", "lt"]

# ================= en el suelo =================
st = dict(FRAME); acts = []
for k, f in enumerate(FV):
    p = f["pos"]; st[f["id"]] = {"visible": True, "pos": [p[0], r(p[1] - 0.06), p[2]]}
    acts.append({"do": "insert", "part": f["id"], "to": p, "t": [0.4 + k * 0.35, 0.9 + k * 0.35]})
acts += [{"do": "highlight", "part": FELTS, "t": [0.3, 2.3]},
         {"do": "lay", "part": "kallax", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [2.8, 4.8]},
         {"do": "hide", "part": "blanket", "t": [4.8, 5.0]}]
steps.append({"id": "paso-9", "duration": 6, "camera": "felts", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "show-felt", "qty": 1}], "notes": [{"type": "info", "text": "notes.felts"}]})
F_V = dict(FRAME); F_V.update(vis(FELTS))
st = dict(F_V); st.update(covers_hidden(BRN)); s_, a_ = bracket_seq(BRN, 0.5); st.update(s_)
steps.append({"id": "paso-10", "duration": r(0.8 + 2 * 2.6), "camera": "brackets", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "br-rt", "qty": 2}, {"part": "bs-rt1", "qty": 4}], "notes": [{"type": "warning", "text": "notes.wall-fix"}]})
F_V_BR = dict(F_V); F_V_BR.update(vis([f"br-{n}" for n in BRN] + [f"bs-{n}{j}" for n in BRN for j in (1, 2)]))
steps.append({"id": "paso-11", "duration": 3.4, "camera": "brackets", "use": ["bare", "wall"], "state": dict(F_V_BR), "actions": wall_mark(["v1", "v2"], 0.5, level=[0, H, 0]),
    "notes": [{"type": "info", "text": "notes.mark"}]})
st = dict(F_V_BR); s_, a_ = wall_screws(["v1", "v2"], [0, 0, 0.6], 0.3); st.update(s_)
a_.append({"do": "move", "part": "kallax", "to": [0, 0, 0], "t": [4.0, 5.0]})
steps.append({"id": "paso-12", "duration": 5.4, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": a_,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
F_V_WS = dict(F_V_BR); F_V_WS.update(vis(["ws-v1", "ws-v2"]))
st = dict(F_V_WS); s_, a_ = plates_covers(["v1", "v2"], BRN, 0.4); st.update(s_)
steps.append({"id": "paso-13", "duration": r(0.4 + 2 * 2.2 + 2 * 0.9 + 0.6), "camera": "plate", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "pl-v1", "qty": 2}, {"part": "cov-rt", "qty": 2}]})
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare", "v-hw"], "state": {}, "actions": [],
    "notes": [{"type": "info", "text": "notes.other-way"}]})

# ================= colgada en la pared =================
# 9p escuadras con la estantería de pie en el suelo
st = dict(FRAME); st.update(covers_hidden(BRN)); st["blanket"] = {"visible": True}
acts = [{"do": "lay", "part": "kallax", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [0.3, 2.3]}, {"do": "hide", "part": "blanket", "t": [2.3, 2.5]}]
s_, a_ = bracket_seq(BRN, 2.8); st.update(s_); acts += a_
steps.append({"id": "paso-9p", "duration": r(3.1 + 2 * 2.6), "camera": "brackets-p0", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "br-rt", "qty": 2}, {"part": "bs-rt1", "qty": 4}], "notes": [{"type": "warning", "text": "notes.wall-hang"}]})
P_BR = dict(FRAME); P_BR.update(vis([f"br-{n}" for n in BRN] + [f"bs-{n}{j}" for n in BRN for j in (1, 2)]))
# 10p entre dos, a la altura elegida contra la pared: marcar
st = dict(P_BR)
acts = [{"do": "move", "part": "kallax", "to": HUNG, "t": [0.3, 2.0], "ease": "inOut"}] + show_people(pair("hold", -W / 2, W / 2, 0, HANG + 0.4), 1.9) + wall_mark(["p1", "p2"], 2.3, level=[0, H + HANG, 0])
steps.append({"id": "paso-10p", "duration": 4.4, "camera": "wall-p", "use": ["bare", "wall"], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.two-people-hold"}, {"type": "info", "text": "notes.mark"}]})
# 11p tornillos de pared (la estantería apartada en el suelo)
st = dict(P_BR); st.update({f"ws-{k}": {"visible": True, "pos": [*screw_xy(k), r(ZB + 0.04)]} for k in ("p1", "p2")})
st["kallax"] = {"pos": [0, 0, 0.7]}
acts = []
for i, k in enumerate(("p1", "p2")):
    a = 0.5 + i * 1.2
    acts += [{"do": "screw", "part": f"ws-{k}", "axis": "y", "turns": 5, "t": [a, a + 1.0]}, {"do": "move", "part": f"ws-{k}", "to": [*screw_xy(k), r(ZB + 0.003)], "t": [a, a + 1.0]}, {"do": "highlight", "part": f"ws-{k}", "t": [a, a + 1.2]}]
steps.append({"id": "paso-11p", "duration": 3.4, "camera": "wall-p", "use": ["bare", "wall"], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
# 12p colgarla: placas, apretar y tapas
st = dict(P_BR); st.update(vis(["ws-p1", "ws-p2"])); st["kallax"] = {"pos": HUNG}
s_, a_ = plates_covers(["p1", "p2"], BRN, 0.4); st.update(s_)
st.update(vis(pair("hang", -W / 2, W / 2, 0, HANG + 0.4)))
steps.append({"id": "paso-12p", "duration": r(0.4 + 2 * 2.2 + 2 * 0.9 + 0.6), "camera": "plate-p", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "pl-p1", "qty": 2}, {"part": "cov-rt", "qty": 2}]})
steps.append({"id": "fin-p", "duration": 14, "camera": "done-p", "use": ["bare", "hung", "wall", "p-hw"], "state": {}, "actions": [],
    "notes": [{"type": "info", "text": "notes.other-way"}]})

ZOOM = {
    "paso-1": [{"in": "sc-tl1", "at": [0, -0.004, 0], "radius": 0.05}],
    "paso-2": [{"in": "dw-t1", "at": [0, 0, 0], "radius": 0.06}],
    "paso-4": [{"in": "dw-s11", "at": [0, -0.015, 0], "radius": 0.06}],
    "paso-8": [{"in": "sc-bl1", "at": [0, -0.004, 0], "radius": 0.05, "t": [1.9, 4.5]}],
    "paso-10": [{"in": "br-rt", "at": [-0.01, 0, 0.02], "radius": 0.06}],
    "paso-13": [{"in": "br-rt", "at": [-0.021, 0, 0.004], "radius": 0.05, "t": [0, 2.4]}],
    "paso-9p": [{"in": "br-rt", "at": [-0.01, 0, 0.02], "radius": 0.06, "t": [2.8, 8.0]}],
    "paso-12p": [{"in": "br-rt", "at": [-0.021, 0, 0.004], "radius": 0.05, "t": [0, 2.4]}],
}
for st_ in steps:
    if st_["id"] in ZOOM: st_["zoom"] = ZOOM[st_["id"]]

COMMON = ["piezas"] + [f"paso-{k}" for k in range(1, 9)]
model.extend(PEOPLE)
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
    "id": "ikea-20275814", "brand": "IKEA", "name": "KALLAX", "reference": "20275814", "category": "storage",
    "media": {"photo": "photo.png"},
    "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-blanco-20275814/",
    # otras referencias con el mismo manual (solo cambia el acabado); el 3D sigue blanco
    "variants": [
        {"reference": "60324520", "photo": "photo-roble.jpg", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-efecto-roble-tinte-blanco-60324520/"},
        {"reference": "20653320", "photo": "photo-nogal.jpg", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-marron-efecto-nogal-20653320/"},
        {"reference": "60275812", "photo": "photo-negro-marron.jpg", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-negro-marron-60275812/"},
    ],
    # va con la estructura inferior de 76 (y sus acabados): 77 de ancho, como la base
    "related": ["90495596"],
    "manual": "AA-1009450-15",
    "dimensions": {"width_cm": 77, "depth_cm": 39, "height_cm": 77, "compartment_cm": 33.5},
    "assembly": {"people": 1, "wallFix": True, "tools": ["tools.hammer", "tools.screwdriver", "tools.pencil", "tools.level"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0, 2.9, 2.9], "target": [0, 0, 0.55]},
        "corner-top": {"pos": [0.95, 1.05, 0.65], "target": [-0.15, 0.15, -0.2]},
        "build-top": {"pos": [1.1, 1.3, 1.05], "target": [0, 0.15, -0.05]},
        "build-mid": {"pos": [1.15, 1.35, 1.25], "target": [0, 0.15, 0.1]},
        "build-right": {"pos": [1.4, 1.35, 1.25], "target": [0.05, 0.15, 0.15]},
        "build-all": {"pos": [1.35, 1.45, 1.6], "target": [0, 0.15, 0.25]},
        "felts": {"pos": [1.3, 1.0, 1.9], "target": [0, 0.3, 0.2]},
        "brackets": {"pos": [0.05, 0.75, 1.05], "target": [0, 0.68, -0.15]},
        "wall": {"pos": [1.4, 1.3, 2.7], "target": [0, 0.45, 0.25]},
        "plate": {"pos": [0.02, 0.62, 0.42], "target": [0.3, 0.74, -0.18]},
        "done": {"pos": [1.6, 1.1, 2.3], "target": [0, 0.38, 0], "autoRotate": 12},
        "brackets-p0": {"pos": [0.6, 1.0, 1.4], "target": [0, 0.55, -0.1]},
        "wall-p": {"pos": [1.3, 1.5, 2.4], "target": [0, 1.15, 0.1]},
        "plate-p": {"pos": [0.02, 1.52, 0.42], "target": [0.3, 1.64, -0.18]},
        "done-p": {"pos": [1.7, 1.5, 2.5], "target": [0, 1.15, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
    "tutorials": [
        {"id": "suelo", "steps": COMMON + ["paso-9", "paso-10", "paso-11", "paso-12", "paso-13", "fin"]},
        {"id": "pared", "steps": COMMON + ["paso-9p", "paso-10p", "paso-11p", "paso-12p", "fin-p"]},
    ],
}
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
