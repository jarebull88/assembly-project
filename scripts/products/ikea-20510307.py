"""Genera products/ikea-20510307/product.json (NÄMMARÖ mesa de jardín, 140 × 75 × 75).

Uso: python3 scripts/products/ikea-20510307.py products/ikea-20510307/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí. Los gestos y las posturas salen de nammaro_module.py.

Manual AA-2316117-4 (17 pasos), boca abajo sobre una superficie blanda: cuatro pasadores con arandela unen las dos mitades del tablero (1 y 2);
4 espigas cortas (3), los dos travesaños largos (4) con 12 tornillos 117794 (5); 8 espigas largas en sus extremos (6); el primer lateral (7) con
2 tuercas de barril 113153 y 2 pernos 113134 (8) y 3 tornillos (9); el segundo, igual (10, 11 y 12); los dos tirantes en diagonal, atornillados
a la tabla de unión del tablero (13) y al travesaño bajo del lateral (14); dos tablas cortas a los lados de los tirantes, con separadores y un
perno que lo atraviesa todo, primero por un lado (15) y luego por el otro (16); y se le da la vuelta (17). Aquí todo se aprieta a la primera.
Coordenadas (de pie): x a lo largo de la mesa, y arriba, z a través. Las secciones, a ojo. El tirante es la pieza lib:nammaro-table-brace.
"""
import math, sys
import nammaro_module as m
from nammaro_module import node, box, r, merge, vis, step, put, tl, zm, slide, P, D995, D832, B117, B113, NUT, LEG, AH, AT, UP, FLIP
from sino import sino

W, D, TY1 = 1.40, 0.75, 0.75
TY0 = 0.726; AY = TY0 - AH / 2                          # cara de abajo del tablero y centro de los travesaños
LX, LZ = W / 2 - LEG / 2, D / 2 - LEG / 2             # centro de las patas
AXX, AZ = W / 2 - 0.004 - AT / 2, D / 2 - 0.004 - AT / 2   # centro de los travesaños, casi a ras de la pata
AX, AZL = W / 2 - LEG, D / 2 - LEG                      # hasta dónde llegan (de pata a pata)
RY, RH = 0.085, 0.05                                 # travesaño bajo de los laterales
FLIP["pos"] = [0, TY1 + 0.003, 0]                     # boca abajo: el tablero apoya en la manta
ty, tt = (TY0 + TY1) / 2, TY1 - TY0
GAP, END, IN, EDGE, HOLE = 0.004, 0.055, 0.055, 0.055, 0.025     # hueco entre mitades; tablas de fuera, del centro y de los bordes; agujero de la sombrilla
HALF = W / 2 - GAP / 2; N = 8; IZ = D / 2 - EDGE
sp = 0.011; sw = (HALF - END - IN - (N + 1) * sp) / N
BT, BW, BX0, BX1 = 0.02, 0.05, 0.045, 0.615           # tabla de unión: grosor, ancho y de dónde a dónde va
BRX = 0.078                                           # centro del apoyo del tirante
BRY = TY0 - BT
black = lambda id_, pos, rr, h, ax, mat="black": node(id_, "gen:cylinder", [v - (h / 2 if k == "xyz".index(ax) else 0) for k, v in enumerate(pos)], params={"r": rr, "h": h, "axis": ax, "seg": 20, "outline": False}, material=mat)
def half(id_, sx):
    x0, x1 = GAP / 2, GAP / 2 + IN
    arc = [[HOLE * math.cos(a), HOLE * math.sin(a)] for a in [math.asin(1) - math.radians(4.6) - k * (math.pi - math.radians(9.2)) / 16 for k in range(17)]]
    prof = [[x0, IZ], [x1, IZ], [x1, -IZ], [x0, -IZ]] + [[max(x0, u), v] for u, v in reversed(arc)]
    k = [node(f"{id_}-i", "gen:prism", [0, 0, 0], params={"axis": "y", "w": r(tt), "pts": [[r(sx * u), r(v)] for u, v in prof]})]
    k += [box(f"{id_}-e", [sx * (HALF + GAP / 2 - END / 2), 0, 0], END, tt, 2 * IZ)]
    k += [box(f"{id_}-b{j}", [sx * (W / 4 + GAP / 4), 0, sz * (D - EDGE) / 2], HALF, tt, EDGE) for j, sz in enumerate((-1, 1))]
    k += [box(f"{id_}-s{j}", [sx * (x1 + sp + sw / 2 + j * (sw + sp)), 0.001, 0], sw, tt - 0.002, 2 * IZ) for j in range(N)]
    k += [box(f"{id_}-t", [sx * (BX0 + BX1) / 2, -tt / 2 - BT / 2, 0], BX1 - BX0, BT, BW)]
    # tornillos con los que la tabla de unión viene ya puesta, y agujeros de los pasadores en el canto
    xs = [x1 - 0.004, x1 + 0.042] + [x1 + sp + sw / 2 + j * (sw + sp) for j in range(1, N)]
    k += [black(f"{id_}-w{j}", [sx * x, -tt / 2 - BT, 0], 0.004, 0.0008, "y", "metal") for j, x in enumerate(xs)]
    k += [black(f"{id_}-p{j}", [sx * x0, 0, z], 0.0033, 0.0006, "x") for j, z in enumerate(PZ)]
    return node(id_, "group", [0, ty, 0], children=k)
PZ = (-0.27, -0.075, 0.075, 0.27)
def apron(id_, z): return node(id_, "group", [0, AY, z], children=[box(f"{id_}-b", [0, 0, 0], 2 * AX, AH, AT)])
def unit(id_, sx):
    """lateral ya armado: dos patas con sus tacos, el travesaño de arriba y el bajo"""
    k = []; x = sx * (AXX - LX)
    for i, sz in enumerate((-1, 1)):
        k += [box(f"{id_}-g{i}", [0, (TY0 + 0.008) / 2, sz * LZ], LEG, TY0 - 0.008, LEG), box(f"{id_}-p{i}", [0, 0.004, sz * LZ], LEG - 0.01, 0.008, LEG - 0.01, material="dark")]
    return node(id_, "group", [sx * LX, 0, 0], children=[*k, box(f"{id_}-b", [x, AY, 0], AT, AH, 2 * AZL), box(f"{id_}-r", [x, RY, 0], AT, RH, 2 * AZL)])
brace = lambda id_, sx: node(id_, "lib:nammaro-table-brace", [sx * BRX, BRY, 0], rot=[0, 0 if sx > 0 else 180, 0])
ang = math.radians(47.32)
PX, PY = BRX + 0.1 * math.cos(ang), BRY - 0.1 * math.sin(ang)     # perno que atraviesa tirante y tablas
BZ, SP, LT, LH = 0.0135, 0.017, 0.022, 0.045              # medio grosor del tirante, separador y tabla corta (grosor y alto)
KZ = BZ + SP + LT / 2; KO = BZ + SP + LT
def link(id_, sz):
    h, e, c = LH / 2, PX + 0.022, 0.016                   # las esquinas de arriba, cortadas en chaflán
    pts = [[-e, -h], [e, -h], [e, h - c * 1.4], [e - c, h], [-e + c, h], [-e, h - c * 1.4]]
    return node(id_, "group", [0, PY, sz * KZ], children=[node(f"{id_}-b", "gen:prism", [0, 0, 0], params={"axis": "z", "w": LT, "pts": [[r(u), r(v)] for u, v in pts]}),
        *[black(f"{id_}-h{j}", [s * PX, 0, 0], 0.0035, LT + 0.0006, "z") for j, s in enumerate((-1, 1))]])

m.hw.clear(); m.DRILL.clear(); m.DIR.clear(); hw = m.hw; DIR = m.DIR
LRS = (("l", -1), ("r", 1)); NS = (("n", -1), ("s", 1))
PIN, WASH, B105, NUT2, B487, SPC, WA, NU6, KEY = ("lib:ikea-" + c for c in ("113004", "10065753", "105089", "113107", "10089487", "10089502", "113135", "113149", "108184"))
def add(id_, use, pos, rot, d):
    DIR[id_] = d; hw.append(node(id_, use, pos, rot=rot))
for k, z in enumerate(PZ):
    add(f"pin{k}", PIN, [0, ty, z], [0, 0, -90], (1, 0, 0)); add(f"wash{k}", WASH, [-GAP / 2, ty, z], [0, 0, -90], (1, 0, 0))
for e, sz in NS:
    for s, sx in LRS:
        add(f"d1-{e}{s}", D995, [sx * 0.545, TY0, sz * AZ], None, (0, 1, 0))
        for k, dy in enumerate((-0.02, 0.02)): add(f"d4-{e}{s}{k}", D832, [sx * AX, AY + dy, sz * AZ], [0, 0, 90], (-sx, 0, 0))
        m.nut(f"nu-{s}{e}", sx * (AX - 0.042), TY0 - AH, AY, sz * AZ)
        m.bolt(f"bs-{s}{e}", B113, (sx * W / 2, AY, sz * AZ), [0, 0, -90 * sx], (-sx, 0, 0))
    for k, x in enumerate((-0.578, -0.34, -0.115, 0.115, 0.34, 0.578)): m.bolt(f"ba-{e}{k}", B117, (x, TY0 - AH, sz * AZ), [180, 0, 0], (0, 1, 0))
for s, sx in LRS:
    for k, z in enumerate((-0.24, 0, 0.24)): m.bolt(f"bl-{s}{k}", B117, (sx * AXX, TY0 - AH, z), [180, 0, 0], (0, 1, 0))
    add(f"b13{s}", B105, [sx * BRX, BRY - 0.022, 0], [180, 0, 0], (0, 1, 0))
    m.bolt(f"b14{s}", B105, (sx * (AXX + AT / 2), RY, 0), [0, 0, -90 * sx], (-sx, 0, 0))
    add(f"n14{s}", NUT2, [sx * (BRX + 0.574), RY, -sx * 0.008], [-90 * sx, 0, 0], (0, 0, sx))
    add(f"b15{s}", B487, [sx * PX, PY, -KO], [-90, 0, 0], (0, 0, 1))
    for f, sz in (("a", -1), ("b", 1)): add(f"sp-{s}{f}", SPC, [sx * PX, PY, sz * (BZ + SP / 2)], [90 * sz, 0, 0], (0, 0, -sz))
    add(f"w15{s}", WA, [sx * PX, PY, KO], [90, 0, 0], (0, 0, -1)); add(f"n15{s}", NU6, [sx * PX, PY, KO + 0.0016], [90, 0, 0], (0, 0, -1))

m.PARTS[:] = PARTS = ["top-a", "top-b", "ap-n", "ap-s", "lu-l", "lu-r", "br-l", "br-r", "lk-a", "lk-b"]
def show(id_, use, x, y=0.006, rot=[0, 0, 90]): return node(id_, use, [x, y, 0.66], rot=rot, visible=False)
m.model[:] = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 3.0, "h": 0.002, "d": 2.2, "outline": False}, material="soft", visible=False),
    node("body", "group", children=[half("top-a", -1), half("top-b", 1), apron("ap-n", -AZ), apron("ap-s", AZ), unit("lu-l", -1), unit("lu-r", 1), brace("br-l", -1), brace("br-r", 1), link("lk-a", -1), link("lk-b", 1), *hw, *m.DRILL]),
    show("show-b487", B487, -0.92), show("show-b113", B113, -0.76), show("show-b117", B117, -0.62), show("show-b105", B105, -0.50), show("show-pin", PIN, -0.42), show("show-d4", D832, -0.34), show("show-d1", D995, -0.28),
    show("show-nut", NUT, -0.23), show("show-nu2", NUT2, -0.18), show("show-sp", SPC, -0.12, 0.0105, None), show("show-wh", WASH, -0.07, 0.002, None), show("show-wa", WA, -0.03, 0.002, None), show("show-nu6", NU6, 0.01, 0.002, None),
    show("show-zkey", "lib:ikea-100001", 0.14, 0.004, [90, 0, 0]), show("show-key", KEY, 0.27, 0.002, None)]
HW = [n["id"] for n in hw]
states = {"bare": {"nodes": vis(HW + [n["id"] for n in m.DRILL], False)}}
pose = m.pose

_g = {}
def choose(s, ok, no, t, c=0.05, radius=0.07):
    """«este sí, estos no»: el bueno en un círculo y, en el otro, los que el manual tacha, juntos"""
    k = (ok, tuple(no))
    if k not in _g:
        n = len(_g); _g[k] = (f"pick{n}-ok", f"pick{n}-no")
        for j, (id_, us) in enumerate(zip(_g[k], ((ok,), no))):
            m.model.append(node(id_, "group", [-40 - 2 * n + 0.7 * j, 12, 0], visible=False, children=[node(f"{id_}-{q}", u, [(q - (len(us) - 1) / 2) * 0.032, c, 0]) for q, u in enumerate(us)]))
    sino(s, *_g[k], [0, 0, 0], radius, [0.2, -0.15, -1], t=[r(v) for v in t])
nutpick = lambda s, ok, no, t: choose(s, ok, [no], t, c=0.008, radius=0.02)

# --- comprobar piezas
st = {"blanket": {"visible": True}, "body": dict(UP)}
merge(st, vis([n["id"] for n in m.model if n["id"].startswith("show-")]))
f = 0.003 - TY0
st["top-a"] = {"pos": [-0.42, ty + f + BT, -0.52], }; st["top-b"] = {"pos": [-0.36, ty + f + BT, -0.52]}
st["lu-l"] = {"pos": [1.14, 0.026, -0.52], "rot": [0, 0, 90]}; st["lu-r"] = {"pos": [1.14, 0.026, 0.30], "rot": [0, 0, 90]}
for i, z in (("ap-n", -0.05), ("ap-s", 0.05)): st[i] = {"pos": [-0.40, 0.013, z], "rot": [90, 0, 0]}
for i, z in (("br-l", 0.18), ("br-r", 0.27)): st[i] = {"pos": [-1.02, 0.016, z], "rot": [90, 0, 47.32]}
for i, z in (("lk-a", 0.36), ("lk-b", 0.44)): st[i] = {"pos": [-0.86, 0.013, z], "rot": [90, 0, 0]}
step("piezas", 8, "parts", st, [{"do": "highlight", "part": p, "t": [r(0.3 + 1.2 * k), r(1.5 + 1.2 * k)]} for k, p in enumerate((["top-a", "top-b"], ["ap-n", "ap-s"], ["lu-l", "lu-r"], ["br-l", "br-r"], ["lk-a", "lk-b"]))],
     parts=[("top-a", 2), ("ap-n", 2), ("lu-r", 2), ("br-r", 2), ("lk-a", 2), ("b15r", 2), ("bs-rn", 4), ("ba-n0", 18), ("b13r", 4), ("pin0", 4), ("d4-nl0", 8), ("d1-nl", 4), ("nu-rn", 4), ("n14r", 2), ("sp-ra", 4), ("wash0", 4), ("w15r", 2), ("n15r", 2), ("show-zkey", 1), ("show-key", 1)],
     notes=["need-tools"])
m.steps[-1]["inventory"] = True
# --- 1 pasadores y arandelas en una mitad
APART = [-0.22, 0, 0]
st = pose(["top-a", "top-b"]); st["top-a"]["pos"] = [APART[0], r(ty), 0]; acts = []
for k in (0, 1, 2, 3):
    t = 0.5 + 0.35 * k; acts += put(st, f"pin{k}", t, dur=0.7, turns=0, dist=0.10) + put(st, f"wash{k}", t + 1.7, dur=0.6, turns=0, dist=0.07)
step("paso-1", 4.5, "flat", st, acts, parts=[("pin0", 4), ("wash0", 4)], zoom=[zm("pin0", [0.4, 4.5], [-0.7, -0.6, -0.45], radius=0.05)])
done = [f"pin{k}" for k in range(4)] + [f"wash{k}" for k in range(4)]
# --- 2 las dos mitades se juntan
st = pose(["top-a", "top-b"], done); acts = slide(st, "top-a", APART, 0.5, 1.3)
step("paso-2", 3.0, "flat", st, acts, parts=[("top-a", 1)], zoom=[zm("pin0", [0.2, 1.7], [-0.6, -0.7, -0.45], radius=0.06)])
shown = ["top-a", "top-b"]
# --- 3 cuatro espigas cortas
D1 = [f"d1-{k}" for k in ("nl", "nr", "sr", "sl")]; st = pose(shown, done); acts = []
for k, i in enumerate(D1): acts += put(st, i, 2.0 + 0.45 * k, dur=0.5, turns=0, dist=-0.12)
s = step("paso-3", 4.9, "flat", st, acts, parts=[("d1-nl", 4)], zoom=[zm("d1-nl", [2.0, 4.9], [-0.4, -0.7, -0.5], radius=0.035)])
choose(s, D995, [D832], (0, 1.9), c=0.0, radius=0.032); done += D1
# --- 4 los dos travesaños largos
shown += ["ap-n", "ap-s"]; st = pose(shown, done); acts = slide(st, "ap-s", [0, -0.2, 0], 0.4, 1.1) + slide(st, "ap-n", [0, -0.2, 0], 0.9, 1.1)
step("paso-4", 3.4, "flat", st, acts, parts=[("ap-n", 2)], notes=["mark-c"], zoom=[zm("d1-nl", [0.4, 2.1], [-0.5, -0.45, -0.7], radius=0.05)])
# --- 5 doce tornillos 117794
BA = [f"ba-{e}{k}" for e in "ns" for k in range(6)]
st = pose(shown, done); acts = [tl("allen-z", "ba-n2", [0.05, 0.22, -0.25], [2.0, None])]
for k, i in enumerate(BA): acts += put(st, i, 2.0 + 0.4 * k)
s = step("paso-5", 7.7, "flat", st, acts, parts=[("ba-n0", 12)], zoom=[zm("ba-n0", [2.0, 7.7], [-0.4, -0.8, -0.45])]); choose(s, B117, [B487, B113, B105], (0, 1.9)); done += BA
# --- 6 ocho espigas largas
D4 = [f"d4-{e}{s_}{k}" for s_ in "lr" for e in "ns" for k in range(2)]; st = pose(shown, done); acts = []
for k, i in enumerate(D4): acts += put(st, i, 0.4 + 0.3 * k, dur=0.5, turns=0, dist=0.08)
step("paso-6", 3.9, "flat", st, acts, parts=[("d4-nl0", 8)], zoom=[zm("d4-nl1", [0.4, 3.9], [-0.75, -0.45, -0.45], radius=0.05)]); done += D4
def lateral(n, s_, cam):
    """un lateral: se desliza sobre las espigas (n), dos tuercas y dos pernos 113134 (n + 1) y tres tornillos 117794 (n + 2)"""
    global done, shown
    sx = 1 if s_ == "r" else -1; u = f"lu-{s_}"
    st = pose(shown + [u], done); acts = slide(st, u, [sx * 0.24, 0, 0], 0.5, 1.4)
    step(f"paso-{n}", 2.9, cam, st, acts, parts=[(u, 1)], zoom=[zm(f"d4-n{s_}1", [0.2, 1.75], [sx * 0.35, -0.55, -0.7], radius=0.06)])
    shown = shown + [u]; K = [f"{s_}n", f"{s_}s"]
    st = pose(shown, done); acts = []
    for k, i in enumerate(K): acts += put(st, f"nu-{i}", 3.2 + 0.4 * k, dur=0.6, turns=0, dist=0.08) + put(st, f"bs-{i}", 4.4 + 1.0 * k, dist=0.14)
    acts += [tl("screwdriver-flat", f"nu-{K[0]}", [0.02, 0.19, 0.02], [3.1, None]), tl("allen-z", f"bs-{K[0]}", [sx * 0.16, 0.10, 0.04], [4.4, None])]
    s = step(f"paso-{n + 1}", 6.9, cam, st, acts, parts=[(f"nu-{K[0]}", 2), (f"bs-{K[0]}", 2)],
             zoom=[zm(f"nu-{K[0]}", [3.1, 4.4], [-sx * 0.4, -0.7, -0.55]), zm(f"bs-{K[0]}", [4.4, 6.9], [sx * 0.75, -0.4, -0.5])], notes=["nut-hole"])
    choose(s, B113, [B487, B117, B105], (1.6, 3.1)); nutpick(s, NUT, NUT2, (0, 1.6))
    done = done + [f"nu-{i}" for i in K] + [f"bs-{i}" for i in K]; B = [f"bl-{s_}{k}" for k in (0, 1, 2)]
    st = pose(shown, done); acts = [tl("allen-z", B[1], [-sx * 0.1, 0.24, 0.10], [2.0, None])]
    for k, i in enumerate(B): acts += put(st, i, 2.0 + 0.7 * k)
    s = step(f"paso-{n + 2}", 4.8, cam, st, acts, parts=[(B[0], 3)], zoom=[zm(B[1], [2.0, 4.8], [-sx * 0.6, -0.75, -0.25])])
    choose(s, B117, [B487, B113, B105] if n == 7 else [B487, B105], (0, 1.9)); done = done + B
lateral(7, "l", "left"); lateral(10, "r", "right")
# --- 13 los dos tirantes sobre la tabla de unión, cada uno con un perno 105089
shown += ["br-l", "br-r"]; st = pose(shown, done); acts = []
for k, s_ in enumerate("lr"): acts += slide(st, f"br-{s_}", [0, -0.24, 0], 0.4 + 0.5 * k, 1.2) + put(st, f"b13{s_}", 2.6 + 1.0 * k, dist=0.12)
acts.append(tl("allen-z", "b13r", [0.0, 0.24, 0.14], [2.6, None]))
s = step("paso-13", 5.3, "work", st, acts, parts=[("br-r", 2), ("b13r", 2)], zoom=[zm("b13r", [1.9, 5.3], [-0.75, -0.55, -0.5], radius=0.055)]); choose(s, B105, [B487], (0, 1.9)); done += ["b13l", "b13r"]
# --- 14 tuerca de barril en la punta de cada tirante y perno 105089 desde fuera
st = pose(shown, done); acts = []
for k, s_ in enumerate("rl"): acts += put(st, f"n14{s_}", 2.0 + 0.4 * k, dur=0.6, turns=0, dist=0.07) + put(st, f"b14{s_}", 3.3 + 1.0 * k, dist=0.12)
acts += [tl("screwdriver-flat", "n14r", [-0.02, 0.05, 0.20], [1.9, None]), tl("allen-z", "b14r", [0.10, 0.08, 0.08], [3.2, None])]
s = step("paso-14", 5.9, "work", st, acts, parts=[("n14r", 2), ("b14r", 2)], zoom=[zm("n14r", [1.9, 3.2], [-0.45, -0.3, -0.85], radius=0.05), zm("b14r", [3.2, 5.9], [0.9, -0.4, -0.12], radius=0.05)], notes=["nut-hole"])
choose(s, B105, [B487], (0, 1.8)); done += ["n14r", "n14l", "b14r", "b14l"]
# --- 15 las dos tablas cortas a los lados, con separadores y el perno largo por el tirante derecho
def through(s_, t):
    a = put(st, f"b15{s_}", t, dur=1.2, turns=0, dist=0.17) + put(st, f"w15{s_}", t + 1.2, dur=0.5, turns=0, dist=0.08) + put(st, f"n15{s_}", t + 1.8, dur=0.9, turns=5, dist=0.07)
    return a + [tl("allen-z", f"b15{s_}", [0.05, 0.08, 0.14], [t + 1.2, None]), tl("wrench", f"n15{s_}", [0.10, 0.16, -0.05], [t + 1.8, None])]
bolt_zoom = lambda s_, t0, t1, t2: [zm(f"b15{s_}", [t0, t1], [-0.35, -0.5, -0.8], radius=0.075), zm(f"n15{s_}", [t1, t2], [0.35, -0.5, 0.8], radius=0.06)]
shown += ["lk-a", "lk-b"]; st = pose(shown, done); acts = []
for f_, sz in (("a", -1), ("b", 1)):
    acts += put(st, f"sp-r{f_}", 2.4, dur=0.7, turns=0, dist=0.09)
    acts += [x for x in slide(st, f"lk-{f_}", [0, -0.05, sz * 0.17], 3.2, 1.0)]
acts += through("r", 4.4)
s = step("paso-15", 8.1, "links", st, acts, parts=[("lk-a", 2), ("sp-ra", 2), ("b15r", 1), ("w15r", 1), ("n15r", 1)], zoom=[zm("sp-ra", [2.4, 4.4], [-0.35, -0.5, -0.8], radius=0.085)] + bolt_zoom("r", 4.4, 5.6, 8.1), notes=["link-side"])
for id_, x, up in (("ex-link-ok", -70.0, 1), ("ex-link-no", -69.0, -1)):      # como en el manual: boca abajo, el chaflán mira al tablero
    l = link(id_, 1); l["pos"] = [x, 12, 0]; l["visible"] = False
    if up > 0: l["rot"] = [180, 0, 0]
    m.model.append(l)
sino(s, "ex-link-ok", "ex-link-no", [0, 0, 0], 0.19, [0.25, -0.35, -1], t=[0, 2.3])
D15 = lambda s_: [f"sp-{s_}a", f"sp-{s_}b", f"b15{s_}", f"w15{s_}", f"n15{s_}"]
done += D15("r")
# --- 16 lo mismo en el tirante izquierdo
st = pose(shown, done); acts = []
for f_ in "ab":
    i = f"sp-l{f_}"; st[i] = {"visible": False, "pos": [P(i)[0], r(P(i)[1] - 0.09), P(i)[2]]}
    acts += [{"do": "show", "part": i, "t": [0.4, 0.45]}, {"do": "move", "part": i, "to": P(i), "t": [0.4, 1.2]}, {"do": "highlight", "part": i, "t": [0.4, 1.4]}]
acts += through("l", 1.6)
step("paso-16", 5.3, "links", st, acts, parts=[("sp-la", 2), ("b15l", 1), ("w15l", 1), ("n15l", 1)], zoom=[zm("sp-la", [0.3, 1.6], [-0.35, -0.7, -0.65], radius=0.07)] + bolt_zoom("l", 1.6, 2.8, 5.3)); done += D15("l")
# --- 17 se le da la vuelta: varios puntos para que no roce el suelo
st = pose(PARTS, done); acts = []; t0 = 0.5
for a, y, t1, e in ((155, 0.86, 0.9, "in"), (135, 0.84, 1.15, "linear"), (110, 0.66, 1.45, "linear"), (90, 0.43, 1.75, "linear"), (45, 0.31, 2.2, "linear"), (0, 0, 2.8, "out")):
    acts.append({"do": "lay", "part": "body", "to": {"pos": [0, y, r(-0.375 * math.sin(math.radians(a)))], "rot": [a, 0, 0]}, "t": [t0, t1], "ease": e}); t0 = t1
step("paso-17", 4.2, "turn", st, acts)
END_ = {"blanket": {"visible": False}, "body": dict(UP)}; merge(END_, vis(PARTS + done))
step("fin", 14, "done", END_, [])

m.write({
    "id": "ikea-20510307", "added": "2026-12-23T09:00:00Z", "brand": "IKEA", "name": "NÄMMARÖ", "reference": "20510307", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/nammaro-mesa-jardin-tinte-marron-claro-20510307/",
    "manual": "AA-2316117-4",
    "dimensions": {"width_cm": 140, "depth_cm": 75, "height_cm": 75},
    "assembly": {"people": 1, "wallFix": False, "tools": ["tools.screwdriver-flat"], "difficulty": 3},
    "model": m.model,
    "cameras": {
        "parts": {"pos": [0.03, 3.2, 1.85], "target": [0.03, 0, -0.03]},
        "flat": {"pos": [-1.0, 1.5, 1.6], "target": [0.02, 0.0, 0.10]},
        "left": {"pos": [-1.65, 1.65, 1.9], "target": [-0.08, 0.25, 0.05]},
        "right": {"pos": [1.65, 1.75, 2.0], "target": [0.05, 0.28, 0.05]},
        "work": {"pos": [-1.2, 1.85, 2.2], "target": [0.02, 0.33, 0.05]},
        "links": {"pos": [-0.55, 1.35, 1.55], "target": [0.0, 0.20, 0.05]},
        "turn": {"pos": [-1.55, 1.45, 2.6], "target": [0, 0.36, 0]},
        "done": {"pos": [-1.35, 1.15, 2.05], "target": [0, 0.33, 0], "autoRotate": 12},
    },
    "states": states, "steps": m.steps,
}, sys.argv[1])
