"""Genera products/ikea-80275887/product.json (KALLAX estantería 77x147: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-80275887.py products/ikea-80275887/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Dos tutoriales (`tutorials`, manual AA-2703431-1): los pasos 1–14 son comunes (se monta tumbada boca
arriba) y los 15–19 cambian según se use de pie o en horizontal.
Coordenadas: la estantería de pie, x a lo ancho, y arriba, z hacia delante (la trasera
queda en z = −0,195, contra la pared). Medidas: tablas exteriores de 38 mm, interiores
de 15 mm, huecos de 33,5 cm y fieltros de 4 mm (alto total 146,5 cm).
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
H = FELT + 2 * T + 4 * C + 3 * t                    # 1,465
ZB = -D / 2                                         # trasera
XS = W / 2 - T / 2                                  # eje de los laterales (0,3635)
XI = W / 2 - T                                      # cara interior de los laterales (0,3445)
Y0, Y1 = FELT + T, H - T                            # caras interiores del fondo y del techo
SY = [r(Y0 + C + t / 2 + k * (C + t)) for k in range(3)]       # baldas s1..s3 (de abajo arriba)
DY = [r(Y0 + C / 2 + k * (C + t)) for k in range(4)]           # divisorias d1..d4
DZ = [0.1, -0.1]                                    # espigas: delante y detrás
SZ = [0.12, -0.12]                                  # tornillos de unión

def board(id, pos, w, h, d):
    return node(id, "group", pos, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d})])

# ---------------- herrajes ----------------
hw = []
# espigas (eje Y salvo las de los laterales, que van en X)
DW = {}
DW["t"] = [node(f"dw-t{i+1}", "lib:ikea-101339", [0, Y1, z]) for i, z in enumerate(DZ)]
for k in range(3):
    DW[f"l{k+1}"] = [node(f"dw-l{k+1}{i+1}", "lib:ikea-101339", [-XI, SY[k], z], rot=[0, 0, 90]) for i, z in enumerate(DZ)]
    DW[f"s{k+1}"] = [node(f"dw-s{k+1}{i+1}", "lib:ikea-101339", [0, SY[k], z]) for i, z in enumerate(DZ)]
    DW[f"r{k+1}"] = [node(f"dw-r{k+1}{i+1}", "lib:ikea-101339", [XI, SY[k], z], rot=[0, 0, 90]) for i, z in enumerate(DZ)]
DW["b"] = [node(f"dw-b{i+1}", "lib:ikea-101339", [0, Y0, z]) for i, z in enumerate(DZ)]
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
for name, side, end in [("rt", "r", "top"), ("lt", "l", "top"), ("rb", "r", "bot")]:
    BR[name], HOLE[name] = bracket(name, side, end)
# sitio del destornillador (oculto): en el primer tornillo de cada escuadra
sd = node("sd-tool", "group", [XI - 0.002, BRY["top"] + 0.018, ZB + 0.023], rot=[0, 0, 90], visible=False, children=[node("sd", "lib:screwdriver-cross")])

# fieltros: 4 debajo (de pie) u 8 en el lateral izquierdo (en horizontal)
FV = [node(f"fv{i+1}", "lib:ikea-10002300", [x, FELT, z]) for i, (x, z) in enumerate([(-0.3, 0.16), (0.3, 0.16), (-0.3, -0.16), (0.3, -0.16)])]
FH = [node(f"fh{i+1}", "lib:ikea-10002300", [-W / 2, y, z], rot=[0, 0, -90]) for i, (y, z) in enumerate([(y, z) for y in (0.1, 0.55, 0.92, 1.37) for z in (0.16, -0.16)])]

kallax_children = [
    board("bottom", [0, FELT + T / 2, 0], W, T, D),
    board("top", [0, H - T / 2, 0], W, T, D),
    board("side-l", [-XS, (Y0 + Y1) / 2, 0], T, Y1 - Y0, D),
    board("side-r", [XS, (Y0 + Y1) / 2, 0], T, Y1 - Y0, D),
    *[board(f"s{k+1}", [0, SY[k], 0], W - 2 * T, t, D) for k in range(3)],
    *[board(f"d{k+1}", [0, DY[k], 0], t, C, D) for k in range(4)],
    *sum(DW.values(), []), *sum(SC.values(), []), key,
    node("hm-tool", "group", visible=False, children=[node("hm", "lib:hammer")]),
    *sum(BR.values(), []), sd, *FV, *FH,
]

# tornillos de pared y placas: van en la pared (fuera del mueble, que se aparta en el paso 18)
# de pie: el mueble en el origen. En horizontal: girado 90° en Z y apoyado sobre el lateral izquierdo.
HPOS, HROT = [r(H / 2), r(W / 2 + FELT), 0], [0, 0, 90]
def horiz(x, y):            # de coordenadas de la estantería de pie al mundo, en horizontal
    return r(-y + HPOS[0]), r(x + HPOS[1])
SLIDE = 0.005               # la placa baja 5 mm en la escuadra hasta que la ranura sujeta el tornillo
WALL = {}                   # nombre -> (x, y, giro) del agujero de la escuadra en el mundo
WALL["v1"] = (HOLE["rt"]["x"], HOLE["rt"]["y"], None); WALL["v2"] = (HOLE["lt"]["x"], HOLE["lt"]["y"], None)
WALL["h1"] = (*horiz(HOLE["rt"]["x"], HOLE["rt"]["y"]), HROT); WALL["h2"] = (*horiz(HOLE["rb"]["x"], HOLE["rb"]["y"]), HROT)
def screw_xy(k):            # el tornillo queda 5 mm "arriba" de la escuadra (en su eje y)
    x, y, rot = WALL[k]
    return (x, r(y + SLIDE)) if rot is None else (r(x - SLIDE), y)
wall_items = []
for k in WALL:
    x, y, rot = WALL[k]
    sxp, syp = screw_xy(k)
    wall_items.append(node(f"ws-{k}", "lib:wall-screw", [sxp, syp, ZB + 0.003], rot=[90, 0, 0]))
    wall_items.append(node(f"pl-{k}", "lib:ikea-103693", [x, y, ZB + 0.002], rot=rot))

SHOW = [  # herrajes de muestra para comprobar la caja (más grandes)
    ("show-sc", "lib:ikea-104321", [-0.55, 0.012, 1.45], [0, 0, 90], 2.5),
    ("show-dw", "lib:ikea-101339", [-0.3, 0.008, 1.45], [0, 0, 90], 2.5),
    ("show-key", "lib:ikea-100001", [-0.05, 0.006, 1.5], [-90, 0, 0], 2.5),
    ("show-bs", "lib:ikea-100372", [0.15, 0.01, 1.45], [0, 0, 90], 2.5),
    ("show-pl", "lib:ikea-103693", [0.3, 0.004, 1.45], [-90, 0, 0], 2.5),
    ("show-br", "lib:ikea-115753", [0.5, 0.07, 1.45], None, 2.5),
    ("show-cov", "lib:ikea-115754", [0.75, 0.07, 1.45], None, 2.5),
    ("show-felt", "lib:ikea-10002300", [0.25, 0.009, 1.68], None, 2.5),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.2], params={"w": 2.6, "h": 0.002, "d": 3.0, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, ZB - 0.0105], params={"w": 3.2, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    node("kallax", "group", children=kallax_children),
    *wall_items,
    *[node(i, u, p, rot=rt, scale=s, visible=False, params={"count": 4} if i == "show-felt" else None) for i, u, p, rt, s in SHOW],
    node("pen-tool", "group", visible=False, children=[node("pen", "lib:pencil")]),
    node("lvl-tool", "group", visible=False, children=[node("lvl", "lib:level")]),
]

# ---------------- visibilidad ----------------
BOARDS = ["top", "side-l", "d4", "s3", "d3", "s2", "d2", "s1", "d1", "side-r", "bottom"]
ALL_DW = [n["id"] for n in sum(DW.values(), [])]
ALL_SC = [n["id"] for n in sum(SC.values(), [])]
V_ONLY = [n["id"] for n in FV + BR["lt"]] + ["ws-v1", "ws-v2", "pl-v1", "pl-v2"]
H_ONLY = [n["id"] for n in FH + BR["rb"]] + ["ws-h1", "ws-h2", "pl-h1", "pl-h2"]
SHARED_WALL = [n["id"] for n in BR["rt"]]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
ids = lambda key_: [n["id"] for n in DW[key_]]

# por defecto (modelo en reposo = de pie, terminada): visible lo de pie, oculto lo de horizontal
for n in model:
    if n["id"] in H_ONLY: n["visible"] = False
for n in kallax_children:
    if n["id"] in H_ONLY: n["visible"] = False

LYING = {"kallax": {"pos": [0, r(-ZB + 0.002), r(H / 2)], "rot": [-90, 0, 0]}, "blanket": {"visible": True}}
states = {
    "bare": {"nodes": vis(ALL_DW + ALL_SC + V_ONLY + H_ONLY + SHARED_WALL, False)},
    "lying": {"nodes": LYING},
    "horiz": {"nodes": {"kallax": {"pos": HPOS, "rot": HROT}}},
    "wall": {"nodes": {"wall": {"visible": True}}},
    "v-hw": {"nodes": vis(V_ONLY + SHARED_WALL)},
    "h-hw": {"nodes": vis(H_ONLY + SHARED_WALL)},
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

# --- comprobar piezas (despiece tumbado sobre la manta)
# tablas tumbadas en filas sobre la manta (la estantería en su sitio, sin tumbar)
lie = lambda th: r(th / 2 + 0.002)
st = {"side-l": {"pos": [0, lie(T), -0.8], "rot": [0, 0, 90]}, "side-r": {"pos": [0, lie(T), -0.36], "rot": [0, 0, 90]},
      "top": {"pos": [-0.43, lie(T), 0.08]}, "bottom": {"pos": [0.43, lie(T), 0.08]}, "blanket": {"visible": True}}
for k in range(3): st[f"s{k+1}"] = {"pos": [r(-0.73 + 0.73 * k), lie(t), 0.54]}
for k in range(4): st[f"d{k+1}"] = {"pos": [r(-0.66 + 0.44 * k), lie(t), 0.98], "rot": [0, 0, 90]}
st.update(vis([s[0] for s in SHOW]))
lab = lambda text, at: {"do": "label", "text": text, "at": at, "t": [0, 10]}
steps.append({"id": "piezas", "duration": 10, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": ["side-l", "side-r"], "t": [0.3, 1.3]},
        {"do": "highlight", "part": ["top", "bottom"], "t": [1.3, 2.3]},
        {"do": "highlight", "part": ["s1", "s2", "s3"], "t": [2.3, 3.3]},
        {"do": "highlight", "part": ["d1", "d2", "d3", "d4"], "t": [3.3, 4.3]},
        {"do": "highlight", "part": ["show-sc", "show-dw", "show-key"], "t": [4.5, 6.0]},
        {"do": "highlight", "part": ["show-bs", "show-pl", "show-br", "show-cov", "show-felt"], "t": [6.0, 7.5]},
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("side-l", 2), ("top", 2), ("s1", 3), ("d1", 4),
              ("show-sc", 8), ("show-dw", 22), ("show-key", 1), ("show-bs", 4), ("show-pl", 2), ("show-br", 2), ("show-cov", 2), ("show-felt", 2)]],
    "notes": [{"type": "warning", "text": "notes.two-people"}, {"type": "info", "text": "notes.soft-surface"}]})

# --- 1 techo y lateral izquierdo, 2 tornillos
st = build("side-l"); s1_, a1 = board_in("top", "y", 0.12, 0.3, 1.2); st.update(s1_)
s2_, a2 = screw_seq(ids_ := [n["id"] for n in SC["tl"]], 1.9); st.update(s2_)
steps.append({"id": "paso-1", "duration": 5.6, "camera": "corner-top", "use": LY, "state": st, "actions": a1 + a2,
    "parts": [{"part": "sc-tl1", "qty": 2}, {"part": "show-key", "qty": 1}], "notes": [{"type": "info", "text": "notes.holes-out"}]})

# pasos 2–11: divisoria y balda alternas (espigas en el techo o en la balda, y en el lateral)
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
           "parts": ([{"part": ids(dw_key)[0], "qty": 2}] if dw_key else []) + ([{"part": piece, "qty": 1}] if piece else [])}
    steps.append(stp)
seq_step("paso-2", "side-l", "t", "y", -1, "d4", "y", -0.12, "build-top")
seq_step("paso-3", "d4", "l3", "x", 1, "s3", "x", 0.14, "build-top")
seq_step("paso-4", "s3", "s3", "y", -1, None, None, None, "build-mid")
seq_step("paso-5", "s3", None, None, None, "d3", "y", -0.12, "build-mid")
seq_step("paso-6", "d3", "l2", "x", 1, "s2", "x", 0.14, "build-mid")
seq_step("paso-7", "s2", "s2", "y", -1, None, None, None, "build-mid")
seq_step("paso-8", "s2", None, None, None, "d2", "y", -0.12, "build-low")
seq_step("paso-9", "d2", "l1", "x", 1, "s1", "x", 0.14, "build-low")
seq_step("paso-10", "s1", "s1", "y", -1, None, None, None, "build-low")
seq_step("paso-11", "s1", None, None, None, "d1", "y", -0.12, "build-low")

# --- 12 espigas en los extremos de las baldas y en la última divisoria
st = build("d1", done_dw, done_sc); acts = []
for k, key_ in enumerate(["r3", "r2", "r1"]):
    s_, a_ = dowel_in(ids(key_), "x", 1, 0.4 + k * 0.5); st.update(s_); acts += a_
s_, a_ = dowel_in(ids("b"), "y", -1, 1.9); st.update(s_); acts += a_
done_dw += ids("r1") + ids("r2") + ids("r3") + ids("b")
steps.append({"id": "paso-12", "duration": 3.6, "camera": "build-right", "use": LY, "state": st, "actions": acts, "parts": [{"part": "dw-r11", "qty": 8}]})

# --- 13 lateral derecho
st = build("d1", done_dw, done_sc); s_, a_ = board_in("side-r", "x", 0.2, 0.6, 1.8); st.update(s_)
steps.append({"id": "paso-13", "duration": 3.8, "camera": "build-right", "use": LY, "state": st, "actions": a_ + [arrow([0.62, 0.73, 0.25], [0, 0, 90], [0.3, 2.4])],
    "parts": [{"part": "side-r", "qty": 1}], "notes": [{"type": "info", "text": "notes.holes-out"}]})

# --- 14 fondo y los 6 tornillos que faltan
st = build("side-r", done_dw, done_sc); s_, a_ = board_in("bottom", "y", -0.14, 0.3, 1.3); st.update(s_)
order = [n["id"] for n in SC["bl"] + SC["br"] + SC["tr"]]
s2_, a2 = screw_seq(order, 1.9, per=1.3); st.update(s2_)
done_sc = done_sc + order
steps.append({"id": "paso-14", "duration": r(2.3 + 6 * 1.3), "camera": "build-all", "use": LY, "state": st, "actions": a_ + a2,
    "parts": [{"part": "sc-tl1", "qty": 6}]})
FRAME = build("bottom", [], done_sc)       # montada: las espigas quedan dentro y no se ven (sus aristas asomarían por las caras)

# ================= de pie =================
# --- 15 fieltros debajo y levantarla
st = dict(FRAME); acts = []
for k, f in enumerate(FV):
    p = f["pos"]; st[f["id"]] = {"visible": True, "pos": [p[0], r(p[1] - 0.06), p[2]]}
    acts.append({"do": "insert", "part": f["id"], "to": p, "t": [0.4 + k * 0.35, 0.9 + k * 0.35]})
acts += [{"do": "highlight", "part": [f["id"] for f in FV], "t": [0.3, 2.3]},
         {"do": "lay", "part": "kallax", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [2.8, 4.8]},
         {"do": "hide", "part": "blanket", "t": [4.8, 5.0]}, *show_people(pair("up", -W / 2, W / 2, 0, H * 0.62), 4.7)]
steps.append({"id": "paso-15", "duration": 6.6, "camera": "felts", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "show-felt", "qty": 1}], "notes": [{"type": "info", "text": "notes.felts-v"}]})
FRAME_V = dict(FRAME); FRAME_V.update(vis([f["id"] for f in FV]))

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

# --- 16 escuadras
st = dict(FRAME_V); s_, a_ = bracket_seq(V_BR, 0.5); st.update(s_)
steps.append({"id": "paso-16", "duration": r(0.8 + 2 * 2.6), "camera": "brackets", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "br-rt", "qty": 2}, {"part": "bs-rt1", "qty": 4}], "notes": [{"type": "warning", "text": "notes.wall-fix"}]})
FRAME_V_BR = dict(FRAME_V); FRAME_V_BR.update(vis([f"br-{n}" for n in V_BR] + [f"bs-{n}{j}" for n in V_BR for j in (1, 2)]))
# --- 17 marcar
steps.append({"id": "paso-17", "duration": 3.4, "camera": "brackets", "use": ["bare", "wall"], "state": dict(FRAME_V_BR), "actions": wall_mark(V_KEYS, 0.5, level=[0, H, 0]),
    "notes": [{"type": "info", "text": "notes.mark"}]})
# --- 18 tornillos de pared
st = dict(FRAME_V_BR); s_, a_ = wall_screws(V_KEYS, [0, 0, 0.6], 0.3); st.update(s_)
a_.append({"do": "move", "part": "kallax", "to": [0, 0, 0], "t": [4.0, 5.0]})
steps.append({"id": "paso-18", "duration": 5.4, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": a_,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
FRAME_V_WS = dict(FRAME_V_BR); FRAME_V_WS.update(vis([f"ws-{k}" for k in V_KEYS]))
# --- 19 placas y tapas
st = dict(FRAME_V_WS); s_, a_ = plates_covers(V_KEYS, V_BR, 0.4); st.update(s_)
steps.append({"id": "paso-19", "duration": r(0.4 + 2 * 2.2 + 2 * 0.9 + 0.6), "camera": "plate", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "pl-v1", "qty": 2}, {"part": "cov-rt", "qty": 2}]})
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare", "v-hw"], "state": dict(FRAME_V), "actions": [],
    "notes": [{"type": "info", "text": "notes.other-way"}]})

# ================= en horizontal =================
st = dict(FRAME); acts = []
for k, f in enumerate(FH):
    p = f["pos"]; st[f["id"]] = {"visible": True, "pos": [r(p[0] - 0.06), p[1], p[2]]}
    acts.append({"do": "insert", "part": f["id"], "to": p, "t": [0.4 + k * 0.25, 0.9 + k * 0.25]})
acts += [{"do": "highlight", "part": [f["id"] for f in FH], "t": [0.3, 2.6]},
         {"do": "lay", "part": "kallax", "to": {"pos": HPOS, "rot": HROT}, "t": [3.0, 5.0]},
         {"do": "hide", "part": "blanket", "t": [5.0, 5.2]}, *show_people(pair("hz", -H / 2, H / 2, 0, W + FELT - 0.06), 4.9)]
steps.append({"id": "paso-15h", "duration": 6.8, "camera": "felts-h", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "show-felt", "qty": 2}], "notes": [{"type": "info", "text": "notes.felts-h"}]})
FRAME_H = dict(FRAME); FRAME_H.update(vis([f["id"] for f in FH]))
H_BR = ["rt", "rb"]; H_KEYS = ["h1", "h2"]
st = dict(FRAME_H); s_, a_ = bracket_seq(H_BR, 0.5); st.update(s_)
steps.append({"id": "paso-16h", "duration": r(0.8 + 2 * 2.6), "camera": "brackets-h", "use": ["bare", "horiz", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "br-rt", "qty": 2}, {"part": "bs-rt1", "qty": 4}], "notes": [{"type": "warning", "text": "notes.wall-fix"}]})
FRAME_H_BR = dict(FRAME_H); FRAME_H_BR.update(vis([f"br-{n}" for n in H_BR] + [f"bs-{n}{j}" for n in H_BR for j in (1, 2)]))
steps.append({"id": "paso-17h", "duration": 3.4, "camera": "brackets-h", "use": ["bare", "horiz", "wall"], "state": dict(FRAME_H_BR), "actions": wall_mark(H_KEYS, 0.5, level=[0, W + FELT, 0]),
    "notes": [{"type": "info", "text": "notes.mark"}]})
st = dict(FRAME_H_BR); s_, a_ = wall_screws(H_KEYS, [HPOS[0], HPOS[1], 0.6], 0.3); st.update(s_)
a_.append({"do": "move", "part": "kallax", "to": HPOS, "t": [4.0, 5.0]})
steps.append({"id": "paso-18h", "duration": 5.4, "camera": "wall-h", "use": ["bare", "horiz", "wall"], "state": st, "actions": a_,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
FRAME_H_WS = dict(FRAME_H_BR); FRAME_H_WS.update(vis([f"ws-{k}" for k in H_KEYS]))
st = dict(FRAME_H_WS); s_, a_ = plates_covers(H_KEYS, H_BR, 0.4); st.update(s_)
steps.append({"id": "paso-19h", "duration": r(0.4 + 2 * 2.2 + 2 * 0.9 + 0.6), "camera": "plate-h", "use": ["bare", "horiz", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "pl-h1", "qty": 2}, {"part": "cov-rt", "qty": 2}]})
steps.append({"id": "fin-h", "duration": 14, "camera": "done-h", "use": ["bare", "horiz", "h-hw"], "state": dict(FRAME_H), "actions": [],
    "notes": [{"type": "info", "text": "notes.other-way"}]})

# vistas de detalle
ZOOM = {
    "paso-1": [{"in": "sc-tl1", "at": [0, -0.004, 0], "radius": 0.05}],
    "paso-2": [{"in": "dw-t1", "at": [0, 0, 0], "radius": 0.06}],
    "paso-4": [{"in": "dw-s31", "at": [0, -0.015, 0], "radius": 0.06}],
    "paso-14": [{"in": "sc-bl1", "at": [0, -0.004, 0], "radius": 0.05, "t": [1.9, 4.5]}],
    "paso-16": [{"in": "br-rt", "at": [-0.01, 0, 0.02], "radius": 0.06}],
    "paso-19": [{"in": "br-rt", "at": [-0.021, 0, 0.004], "radius": 0.05, "t": [0, 2.4]}],
    "paso-16h": [{"in": "br-rt", "at": [-0.01, 0, 0.02], "radius": 0.06}],
    "paso-19h": [{"in": "br-rt", "at": [-0.021, 0, 0.004], "radius": 0.05, "t": [0, 2.4]}],
}
for st_ in steps:
    if st_["id"] in ZOOM: st_["zoom"] = ZOOM[st_["id"]]

COMMON = ["piezas"] + [f"paso-{k}" for k in range(1, 15)]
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
    "id": "ikea-80275887", "brand": "IKEA", "name": "KALLAX", "reference": "80275887", "category": "storage",
    "media": {"photo": "photo.png", "dimensions": "dimensions.png"},
    "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-blanco-80275887/",
    # otras referencias con el mismo manual (solo cambia el acabado); el 3D sigue blanco
    "variants": [
        {"reference": "00324518", "photo": "photo-roble.jpg", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-efecto-roble-tinte-blanco-00324518/"},
        {"reference": "90653326", "photo": "photo-nogal.jpg", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-marron-efecto-nogal-90653326/"},
        {"reference": "20275885", "photo": "photo-negro-marron.jpg", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estanteria-negro-marron-20275885/"},
    ],
    "manual": "AA-2703431-1",
    "dimensions": {"width_cm": 76.5, "depth_cm": 39, "height_cm": 146.5, "compartment_cm": 33.5},
    "assembly": {"people": 2, "wallFix": True, "tools": ["tools.hammer", "tools.screwdriver", "tools.pencil", "tools.level"], "difficulty": 3},
    "model": model,
    "cameras": {
        "parts": {"pos": [0, 3.3, 2.9], "target": [0, 0, 0.42]},
        "corner-top": {"pos": [1.05, 1.25, 0.45], "target": [-0.15, 0.15, -0.5]},
        "build-top": {"pos": [1.3, 1.6, 0.9], "target": [0, 0.15, -0.38]},
        "build-mid": {"pos": [1.45, 1.75, 1.35], "target": [0, 0.15, -0.1]},
        "build-low": {"pos": [1.45, 1.75, 1.75], "target": [0, 0.15, 0.15]},
        "build-right": {"pos": [2.0, 1.8, 1.4], "target": [0.05, 0.15, 0]},
        "build-all": {"pos": [1.6, 1.9, 2.2], "target": [0, 0.15, 0.1]},
        "felts": {"pos": [2.3, 1.6, 3.4], "target": [0, 0.7, 0.3]},
        "brackets": {"pos": [0.05, 1.2, 1.25], "target": [0, 1.33, -0.15]},
        "wall": {"pos": [1.1, 1.55, 2.1], "target": [0, 1.15, 0.1]},
        "plate": {"pos": [0.02, 1.27, 0.42], "target": [0.3, 1.38, -0.18]},
        "done": {"pos": [2.0, 1.5, 3.2], "target": [0, 0.72, 0], "autoRotate": 12},
        "felts-h": {"pos": [-2.8, 1.8, 3.2], "target": [0, 0.45, 0.2]},
        "brackets-h": {"pos": [0, 0.5, 1.75], "target": [0, 0.62, -0.15]},
        "wall-h": {"pos": [1.6, 1.5, 2.6], "target": [0, 0.5, 0.1]},
        "plate-h": {"pos": [0.3, 0.55, 0.45], "target": [0.62, 0.69, -0.18]},
        "done-h": {"pos": [2.1, 1.4, 3.0], "target": [0, 0.38, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
    "tutorials": [
        {"id": "de-pie", "steps": COMMON + ["paso-15", "paso-16", "paso-17", "paso-18", "paso-19", "fin"]},
        {"id": "horizontal", "steps": COMMON + ["paso-15h", "paso-16h", "paso-17h", "paso-18h", "paso-19h", "fin-h"]},
    ],
}
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
