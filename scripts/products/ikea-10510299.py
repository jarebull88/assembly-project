"""Genera products/ikea-10510299/product.json (NÄMMARÖ módulo sofá exterior 63x63, tinte marrón claro: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-10510299.py products/ikea-10510299/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2317128-6 (13 pasos). Se monta boca abajo sobre una superficie blanda: el tablero (listones y dos travesaños de refuerzo
por debajo), dos travesaños largos con 4 espigas cortas (paso 1) y 6 tornillos 117794 (paso 3), 8 espigas largas en sus extremos
(paso 4); un lateral con dos patas ya unidas por un travesaño se desliza sobre las espigas (paso 5) y se sujeta con 3 tornillos
117794 al tablero (paso 6), 2 tuercas de barril y 2 pernos 113134 por las patas (paso 7); los dos travesaños bajos se deslizan
(paso 8) y se fijan con otros 2 pernos y 2 tuercas (paso 9); el segundo lateral se desliza por el otro extremo (paso 10), 3
tornillos 117794 (paso 11) y 4 pernos con sus tuercas (paso 12); se le da la vuelta y se aprietan los 8 pernos (paso 13).
En la caja vienen también 2 escuadras en U y 4 tornillos pequeños para unir módulos (no se usan aquí).
Coordenadas (mesa de pie): x a lo ancho (63 cm), y arriba (30 cm), z de fondo; origen en el suelo, en el centro. Medidas del plano
(63 × 63 × 30); las secciones de las tablas, a ojo.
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
box = lambda id_, pos, w, h, d, **kw: node(id_, "gen:box", pos, params={"w": r(w), "h": r(h), "d": r(d)}, **kw)

# ---------------- medidas ----------------
W = 0.63
LEG = 0.045                           # patas de 4,5 × 4,5, de 1 cm a 28 cm (el pie de plástico, de 0 a 1 cm)
LC = W / 2 - LEG / 2                  # centro de las patas (a ras del borde)
TY0, TY1 = 0.28, 0.30                 # tablero (listones)
BT = (0.26, 0.28)                     # los dos travesaños de refuerzo, bajo los listones
AY0, AY1 = 0.20, 0.28                 # travesaños largos (bajo el tablero)
AT = 0.02
AC = W / 2 - AT / 2                   # centro en z de los travesaños (a ras de la pata)
EPS = 0.0004                          # la cabeza queda 0,4 mm fuera para que el motor perfore la cara
AX = W / 2 - LEG                      # los travesaños llegan hasta las patas
RY0, RY1 = 0.06, 0.10                 # travesaños bajos
SLAT_W, SLAT_PITCH = 0.045, 0.065

top = node("top", "group", [0, 0.27, 0], children=[
    box("top-el", [-(W / 2 - 0.025), 0.29 - 0.27, 0], 0.05, 0.02, W), box("top-er", [W / 2 - 0.025, 0.29 - 0.27, 0], 0.05, 0.02, W),
    *[box(f"top-s{k}", [0, 0.29 - 0.27, r(-0.2925 + k * SLAT_PITCH)], W - 0.1, 0.02, SLAT_W) for k in range(10)],
    *[box(f"top-t{e}", [sx * 0.12, 0.27 - 0.27, 0], 0.045, 0.02, W - 0.09) for e, sx in (("l", -1), ("r", 1))]])
def apron(id_, sz):
    return node(id_, "group", [0, 0.24, sz * AC], children=[box(f"{id_}-b", [0, 0, 0], 2 * AX, AY1 - AY0, AT)])
def unit(id_, sx):
    return node(id_, "group", [sx * LC, 0, 0], children=[
        *[box(f"{id_}-g{k}", [0, 0.145, sz * LC], LEG, 0.27, LEG) for k, sz in enumerate((-1, 1))],
        *[box(f"{id_}-p{k}", [0, 0.005, sz * LC], LEG, 0.01, LEG, material="dark") for k, sz in enumerate((-1, 1))],
        box(f"{id_}-b", [sx * (AC - LC), 0.24, 0], AT, AY1 - AY0, 2 * AX)])
def rail(id_, sz):
    return node(id_, "group", [0, 0.08, sz * AC], children=[box(f"{id_}-b", [0, 0, 0], 2 * AX, RY1 - RY0, AT)])

NS = (("n", -1), ("s", 1))
LRS = (("l", -1), ("r", 1))
hw = []
# paso 1: cuatro espigas cortas entre el tablero y los travesaños largos
hw += [node(f"d1-{e}{k}", "lib:ikea-128995", [x, 0.28, sz * AC]) for e, sz in NS for k, x in enumerate((-0.12, 0.12))]
# paso 3: seis tornillos 117794 desde el canto de abajo de los travesaños largos hacia el tablero
hw += [node(f"ba-{e}{k}", "lib:ikea-117794", [x, AY0 - EPS, sz * AC], rot=[180, 0, 0]) for e, sz in NS for k, x in enumerate((-0.15, 0, 0.15))]
# paso 4: ocho espigas largas, dos en cada extremo de los travesaños largos
hw += [node(f"d4-{e}{s}{k}", "lib:ikea-128832", [sx * AX, y, sz * AC], rot=[0, 0, 90]) for e, sz in NS for s, sx in LRS for k, y in enumerate((0.225, 0.255))]
# pasos 6 y 11: tres tornillos 117794 por cada travesaño de las patas
hw += [node(f"bl-{s}{k}", "lib:ikea-117794", [sx * AC, AY0 - EPS, z], rot=[180, 0, 0]) for s, sx in LRS for k, z in enumerate((-0.15, 0, 0.15))]
# pasos 7, 9 y 12: tuercas de barril en el canto de abajo de los travesaños y pernos 113134 por las patas
for s, sx in LRS:
    for e, sz in NS:
        hw += [node(f"nu-{s}{e}a", "lib:ikea-113153", [sx * (AX - 0.025), AY0 - EPS, sz * AC], rot=[180, 0, 0]),
               node(f"bs-{s}{e}a", "lib:ikea-113134", [sx * (W / 2 + EPS), AY0 + 0.008, sz * AC], rot=[0, 0, -90 * sx]),
               node(f"nu-{s}{e}r", "lib:ikea-113153", [sx * (AX - 0.025), RY0 - EPS, sz * AC], rot=[180, 0, 0]),
               node(f"bs-{s}{e}r", "lib:ikea-113134", [sx * (W / 2 + EPS), RY0 + 0.008, sz * AC], rot=[0, 0, -90 * sx])]

body = node("body", "group", children=[top, apron("ap-n", -1), apron("ap-s", 1), unit("lu-l", -1), unit("lu-r", 1), rail("rl-n", -1), rail("rl-s", 1), *hw])
model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.6, "h": 0.002, "d": 1.4, "outline": False}, material="soft", visible=False),
    body,
    node("show-zkey", "lib:ikea-100001", [0.45, 0.004, 0.55], rot=[90, 0, 0], visible=False),
    node("show-d1", "lib:ikea-128995", [0.05, 0.003, 0.58], rot=[0, 0, 90], visible=False),
    node("show-d4", "lib:ikea-128832", [-0.05, 0.004, 0.58], rot=[0, 0, 90], visible=False),
    node("show-b117", "lib:ikea-117794", [-0.15, 0.003, 0.58], rot=[0, 0, 90], visible=False),
    node("show-b113", "lib:ikea-113134", [-0.4, 0.003, 0.58], rot=[0, 0, 90], visible=False),
    node("show-nut", "lib:ikea-113153", [0.15, 0.005, 0.58], rot=[0, 0, 90], visible=False),
    node("show-br", "lib:ikea-10089543", [0.3, 0.001, 0.58], visible=False),
    node("show-sc", "lib:ikea-114574", [0.38, 0.004, 0.58], rot=[0, 0, 90], visible=False),
]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
P = lambda id_: find(id_)["pos"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
def merge(st, d):
    for k, v in d.items(): st[k] = {**st.get(k, {}), **v}
HW = [n["id"] for n in hw]
states = {"bare": {"nodes": vis(HW, False)}}

def shank(id_):
    rot = find(id_).get("rot") or [0, 0, 0]
    if rot[2]: th = math.radians(rot[2]); return (math.sin(th), -math.cos(th), 0.0)
    if rot[0]: th = math.radians(rot[0]); return (0.0, -math.cos(th), -math.sin(th))
    return (0.0, -1.0, 0.0)
def screw_in(id_, t0, dur=0.8, turns=4, dist=0.05, light=True):
    p, (dx, dy, dz) = P(id_), shank(id_)
    rot = find(id_).get("rot") or [0, 0, 0]
    ax = "x" if rot[2] else "y"
    st = {id_: {"visible": False, "pos": [r(p[0] - dx * dist), r(p[1] - dy * dist), r(p[2] - dz * dist)]}}
    acts = [{"do": "show", "part": id_, "t": [r(t0), r(t0 + 0.05)]}, {"do": "move", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]}]
    if turns: acts.append({"do": "screw", "part": id_, "axis": ax, "turns": turns, "t": [r(t0), r(t0 + dur)]})
    if light: acts.append({"do": "highlight", "part": id_, "t": [r(t0), r(t0 + dur + 0.1)]})
    return st, acts
def run(lst, t0, gap, **kw):
    st, acts = {}, []
    for i, id_ in enumerate(lst):
        s_, a_ = screw_in(id_, t0 + i * gap, **kw); st.update(s_); acts += a_
    return st, acts
def nut_in(i, t):
    st, acts = screw_in(i, t, dur=0.6, turns=0, dist=0.05)
    acts.append({"do": "screw", "part": i, "axis": "y", "turns": 0.25, "t": [r(t + 0.6), r(t + 0.9)]})
    return st, acts
steps = []
def step(id_, dur, cam, st, acts, parts=None, zoom=None, notes=None):
    s = {"id": id_, "duration": r(dur), "camera": cam, "use": ["bare"], "state": st, "actions": acts}
    if parts: s["parts"] = parts
    if zoom: s["zoom"] = zoom
    if notes: s["notes"] = notes
    steps.append(s); return s

# ---------------- poses ----------------
FLIP = {"pos": [0, 0.302, 0], "rot": [180, 0, 0]}        # boca abajo: el tablero apoya en la manta
UP = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
PARTS = ["top", "ap-n", "ap-s", "lu-l", "lu-r", "rl-n", "rl-s"]
def pose(shown, **extra):
    st = {"blanket": {"visible": True}, "body": dict(FLIP)}
    merge(st, vis([p for p in PARTS if p not in shown], False)); merge(st, vis(shown))
    merge(st, extra); return st
LIFT = [0, -0.18, 0]            # «arriba» en el mundo es −y en la mesa boca abajo
def off(id_, d):
    p = P(id_); return [r(p[0] + d[0]), r(p[1] + d[1]), r(p[2] + d[2])]
def slide(id_, d, t0, dur=1.0):
    """la pieza llega desde `d` hasta su sitio (el estado la deja desplazada)"""
    return {"pos": off(id_, d)}, [{"do": "move", "part": id_, "to": P(id_), "t": [r(t0), r(t0 + dur)]}, {"do": "highlight", "part": id_, "t": [r(t0), r(t0 + dur + 0.2)]}]
def dowel_in(i, t, d):
    p = P(i)
    return {i: {"visible": False, "pos": [r(p[0] + d[0]), r(p[1] + d[1]), r(p[2] + d[2])]}}, [
        {"do": "show", "part": i, "t": [r(t), r(t + 0.05)]}, {"do": "move", "part": i, "to": p, "t": [r(t), r(t + 0.5)]}, {"do": "highlight", "part": i, "t": [r(t), r(t + 0.6)]}]

# --- comprobar piezas: todo suelto sobre la manta
st = {"blanket": {"visible": True}, "body": dict(UP)}
merge(st, vis(["show-zkey", "show-d1", "show-d4", "show-b117", "show-b113", "show-nut", "show-br", "show-sc"]))
st["top"] = {"pos": [-0.35, 0.01, -0.2]}
st["ap-n"] = {"pos": [0.38, 0.01, -0.46], "rot": [90, 0, 0]}; st["ap-s"] = {"pos": [0.38, 0.01, -0.38], "rot": [90, 0, 0]}
st["rl-n"] = {"pos": [0.38, 0.01, -0.28], "rot": [90, 0, 0]}; st["rl-s"] = {"pos": [0.38, 0.01, -0.2], "rot": [90, 0, 0]}
st["lu-l"] = {"pos": [0.38, 0.0, -0.05], "rot": [0, 90, 0]}; st["lu-r"] = {"pos": [0.38, 0.0, 0.2], "rot": [0, 90, 0]}
step("piezas", 8, "parts", st,
     [{"do": "highlight", "part": "top", "t": [0.3, 1.5]}, {"do": "highlight", "part": ["ap-n", "ap-s", "rl-n", "rl-s"], "t": [1.5, 2.7]},
      {"do": "highlight", "part": ["lu-l", "lu-r"], "t": [2.7, 3.9]}, {"do": "highlight", "part": ["show-zkey", "show-br", "show-sc"], "t": [3.9, 5.0]}],
     parts=[{"part": "top", "qty": 1}, {"part": "ap-n", "qty": 2}, {"part": "lu-l", "qty": 2}, {"part": "rl-n", "qty": 2},
            {"part": "d1-n0", "qty": 4}, {"part": "d4-nl0", "qty": 8}, {"part": "ba-n0", "qty": 12}, {"part": "bs-lna", "qty": 8}, {"part": "nu-lna", "qty": 8},
            {"part": "show-br", "qty": 2}, {"part": "show-sc", "qty": 4}, {"part": "show-zkey", "qty": 1}],
     notes=[{"type": "info", "text": "notes.need-tools"}, {"type": "info", "text": "notes.joiner"}])
steps[-1]["inventory"] = True

# --- 1 cuatro espigas cortas en el tablero (boca abajo, con los listones hacia la manta)
D1 = [f"d1-{e}{k}" for e, _ in NS for k in range(2)]
st = pose(["top"]); acts = []
for k, i in enumerate(D1):
    s_, a_ = dowel_in(i, 0.4 + 0.4 * k, LIFT); st.update(s_); acts += a_
step("paso-1", 3.2, "work", st, acts, parts=[{"part": "d1-n0", "qty": 4}],
     zoom=[{"in": "d1-n0", "at": [0, 0, 0], "radius": 0.035, "t": [0.4, 3.0], "view": [0.4, -0.7, 0.5]}],
     notes=[{"type": "info", "text": "notes.dowels"}])
# --- 2 los dos travesaños largos encima, en las espigas (el que lleva la C, en el lado de la C del tablero)
st = pose(["top", "ap-n", "ap-s"], **vis(D1)); acts = []
for k, i in enumerate(("ap-n", "ap-s")):
    s_, a_ = slide(i, LIFT, 0.3 + 0.4 * k, 1.1); st[i] = {**st.get(i, {}), **s_}; acts += a_
step("paso-2", 3.0, "work", st, acts, parts=[{"part": "ap-n", "qty": 2}])
# --- 3 seis tornillos 117794 con la llave en Z
BA = [f"ba-{e}{k}" for e, _ in NS for k in range(3)]
st = pose(["top", "ap-n", "ap-s"], **vis(D1)); s_, a_ = run(BA, 0.4, 0.5, dur=0.7, turns=4, dist=0.06); st.update(s_)
a_.append(tool("allen-z", [0.3, 0.45, 0.0], [0.3, None], size=0.16))
step("paso-3", 0.4 + 6 * 0.5 + 0.8, "work", st, a_, parts=[{"part": "ba-n0", "qty": 6}],
     zoom=[{"in": "ba-n1", "at": [0, 0, 0], "radius": 0.045, "t": [0.9, 2.2], "view": [0.45, -0.75, -0.5]}])
D3 = D1 + BA
# --- 4 ocho espigas largas, dos en cada extremo de los travesaños
D4 = [f"d4-{e}{s}{k}" for e, _ in NS for s, _ in LRS for k in range(2)]
st = pose(["top", "ap-n", "ap-s"], **vis(D3)); acts = []
for k, i in enumerate(D4):
    sx = -1 if i[4] == "l" else 1
    s_, a_ = dowel_in(i, 0.3 + 0.3 * k, [sx * 0.07, 0, 0]); st.update(s_); acts += a_
step("paso-4", 0.3 + 8 * 0.3 + 0.8, "work", st, acts, parts=[{"part": "d4-nl0", "qty": 8}],
     zoom=[{"in": "d4-nl0", "at": [0, 0, 0], "radius": 0.04, "t": [0.4, 2.8], "view": [0.7, -0.4, 0.4]}])
D4_ = D3 + D4
# --- 5 el primer lateral (dos patas unidas por un travesaño) se desliza sobre las espigas
st = pose(["top", "ap-n", "ap-s", "lu-l"], **vis(D4_)); s_, a_ = slide("lu-l", [-0.15, 0, 0], 0.4, 1.4); st["lu-l"] = s_
step("paso-5", 2.6, "work", st, a_,
     parts=[{"part": "lu-l", "qty": 1}], zoom=[{"in": "d4-nl0", "at": [0, 0, 0], "radius": 0.06, "t": [0.4, 2.4], "view": [0.7, -0.5, 0.4]}])
# --- 6 tres tornillos 117794 por el travesaño del lateral
BLL = [f"bl-l{k}" for k in range(3)]
st = pose(["top", "ap-n", "ap-s", "lu-l"], **vis(D4_)); s_, a_ = run(BLL, 0.4, 0.6, dur=0.7, turns=4, dist=0.06); st.update(s_)
a_.append(tool("allen-z", [-0.3, 0.45, 0.0], [0.3, None], size=0.16))
step("paso-6", 3.2, "work", st, a_, parts=[{"part": "bl-l0", "qty": 3}])
D6 = D4_ + BLL
# --- 7 dos tuercas de barril en los travesaños largos y dos pernos 113134 por las patas
NA_L = ["nu-lna", "nu-lsa"]; BS_L = ["bs-lna", "bs-lsa"]
st = pose(["top", "ap-n", "ap-s", "lu-l"], **vis(D6)); acts = []
for k in range(2):
    s_, a_ = nut_in(NA_L[k], 0.3 + 0.2 * k); st.update(s_); acts += a_
for k in range(2):
    s_, a_ = screw_in(BS_L[k], 1.6 + 1.2 * k, dur=0.9, turns=6, dist=0.12); st.update(s_); acts += a_
acts += [tool("screwdriver-flat", [-0.35, 0.4, 0.25], [0.3, 1.6], size=0.16), tool("allen-z", [-0.55, 0.3, 0.25], [1.5, None], size=0.16)]
step("paso-7", 4.2, "work", st, acts, parts=[{"part": "nu-lna", "qty": 2}, {"part": "bs-lna", "qty": 2}],
     zoom=[{"in": "nu-lna", "at": [0, 0, 0], "radius": 0.045, "t": [0.3, 1.6], "view": [0.3, -0.8, -0.5]},
           {"in": "bs-lna", "at": [0, 0, 0], "radius": 0.05, "t": [1.6, 4.2], "view": [0.6, -0.45, -0.5]}])
D7 = D6 + NA_L + BS_L
# --- 8 los dos travesaños bajos se deslizan en las patas
st = pose(["top", "ap-n", "ap-s", "lu-l", "rl-n", "rl-s"], **vis(D7)); acts = []
for k, i in enumerate(("rl-n", "rl-s")):
    s_, a_ = slide(i, [0.3, 0, 0], 0.3 + 0.4 * k, 1.1); st[i] = {**st.get(i, {}), **s_}; acts += a_
step("paso-8", 3.0, "work", st, acts, parts=[{"part": "rl-n", "qty": 2}])
# --- 9 otras dos tuercas y dos pernos, ahora en los travesaños bajos
NR_L = ["nu-lnr", "nu-lsr"]; BR_L = ["bs-lnr", "bs-lsr"]
st = pose(["top", "ap-n", "ap-s", "lu-l", "rl-n", "rl-s"], **vis(D7)); acts = []
for k in range(2):
    s_, a_ = nut_in(NR_L[k], 0.3 + 0.2 * k); st.update(s_); acts += a_
for k in range(2):
    s_, a_ = screw_in(BR_L[k], 1.6 + 1.2 * k, dur=0.9, turns=6, dist=0.12); st.update(s_); acts += a_
acts += [tool("screwdriver-flat", [-0.35, 0.4, 0.25], [0.3, 1.6], size=0.16), tool("allen-z", [-0.55, 0.3, 0.25], [1.5, None], size=0.16)]
step("paso-9", 4.2, "work", st, acts, parts=[{"part": "nu-lnr", "qty": 2}, {"part": "bs-lnr", "qty": 2}],
     zoom=[{"in": "nu-lnr", "at": [0, 0, 0], "radius": 0.045, "t": [0.3, 1.6], "view": [0.3, -0.8, -0.5]},
           {"in": "bs-lnr", "at": [0, 0, 0], "radius": 0.05, "t": [1.6, 4.2], "view": [0.6, -0.45, -0.5]}])
D9 = D7 + NR_L + BR_L
# --- 10 el segundo lateral se desliza por el otro extremo
st = pose(PARTS, **vis(D9)); s_, a_ = slide("lu-r", [0.15, 0, 0], 0.4, 1.4); st["lu-r"] = s_
step("paso-10", 2.6, "work", st, a_, parts=[{"part": "lu-l", "qty": 1}])
# --- 11 tres tornillos 117794
BLR = [f"bl-r{k}" for k in range(3)]
st = pose(PARTS, **vis(D9)); s_, a_ = run(BLR, 0.4, 0.6, dur=0.7, turns=4, dist=0.06); st.update(s_)
a_.append(tool("allen-z", [0.3, 0.45, 0.0], [0.3, None], size=0.16))
step("paso-11", 3.2, "work", st, a_, parts=[{"part": "bl-l0", "qty": 3}])
D11 = D9 + BLR
# --- 12 cuatro tuercas y cuatro pernos en el segundo lateral
NA_R = ["nu-rna", "nu-rsa", "nu-rnr", "nu-rsr"]; BS_R = ["bs-rna", "bs-rsa", "bs-rnr", "bs-rsr"]
st = pose(PARTS, **vis(D11)); acts = []
for k in range(4):
    s_, a_ = nut_in(NA_R[k], 0.3 + 0.25 * k); st.update(s_); acts += a_
for k in range(4):
    s_, a_ = screw_in(BS_R[k], 1.6 + 1.1 * k, dur=0.8, turns=6, dist=0.12); st.update(s_); acts += a_
acts += [tool("screwdriver-flat", [0.35, 0.4, 0.25], [0.3, 1.6], size=0.16), tool("allen-z", [0.55, 0.3, 0.25], [1.5, None], size=0.16)]
step("paso-12", 6.4, "work", st, acts, parts=[{"part": "nu-lna", "qty": 4}, {"part": "bs-lna", "qty": 4}],
     zoom=[{"in": "nu-rsr", "at": [0, 0, 0], "radius": 0.045, "t": [1.05, 1.9], "view": [-0.3, -0.8, 0.5]},
           {"in": "bs-rsr", "at": [0, 0, 0], "radius": 0.05, "t": [4.85, 6.4], "view": [-0.6, -0.45, 0.5]}])
D12 = D11 + NA_R + BS_R
# --- 13 se le da la vuelta y se aprietan los ocho pernos
BS_ALL = BS_L + BR_L + BS_R
st = pose(PARTS, **vis(D12)); acts = [{"do": "lay", "part": "body", "to": UP, "t": [0.4, 2.0], "ease": "inOut"}, {"do": "highlight", "part": "top", "t": [0.4, 2.2]}]
for k, i in enumerate(BS_ALL):
    t = 2.6 + 0.3 * k
    acts += [{"do": "screw", "part": i, "axis": "x", "turns": 0.5, "t": [r(t), r(t + 0.4)]}, {"do": "highlight", "part": i, "t": [r(t), r(t + 0.5)]}]
acts.append(tool("allen-z", [0.6, 0.25, 0.0], [2.4, None], size=0.16))
step("paso-13", 2.6 + 8 * 0.3 + 0.8, "turn", st, acts, parts=[{"part": "bs-lna", "qty": 8}, {"part": "show-zkey", "qty": 1}])

END = {"blanket": {"visible": False}, "body": dict(UP)}; merge(END, vis(PARTS + D12))
step("fin", 14, "done", END, [])

product = {
    "id": "ikea-10510299", "added": "2026-12-21T09:30:00Z", "brand": "IKEA", "name": "NÄMMARÖ", "reference": "10510299", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/nammaro-modulo-sofa-exterior-tinte-marron-claro-10510299/",
    "manual": "AA-2317128-6",
    "dimensions": {"width_cm": 63, "depth_cm": 63, "height_cm": 30},
    "assembly": {"people": 1, "wallFix": False, "tools": ["tools.screwdriver-flat"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.1, 1.7, 1.45], "target": [0.0, 0, 0.1]},
        "work": {"pos": [0.55, 1.0, 0.85], "target": [0, 0.1, 0]},
        "turn": {"pos": [0.7, 0.8, 0.9], "target": [0, 0.12, 0]},
        "done": {"pos": [0.8, 0.6, 0.8], "target": [0, 0.13, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
