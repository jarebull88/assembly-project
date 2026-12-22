"""Genera products/ikea-30510302/product.json (NÄMMARÖ banco con respaldo de exterior, tinte marrón claro: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-30510302.py products/ikea-30510302/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2308984-2 (12 pasos). Primera aproximación hecha de los dibujos: el asiento (listones + 3 travesaños) con el travesaño
delantero (4 tornillos 117794, paso 1), el respaldo inclinado con 2 espigas (paso 2), el lateral izquierdo con 2 pernos 105089 y
tuercas de barril (paso 3), el reposabrazos con 117794 (paso 4), la pata delantera con 2 espigas y 117794 (pasos 5 y 6), el lateral
derecho ya armado (7) con 105089 + arandela (7 y 9) y 106581 (8 y 10), y se aprietan (11 y 12).
Coordenadas (banco montado): x a lo ancho (106 cm), y arriba (78 cm), z de fondo (62 cm, delante +z); origen en el suelo, en el centro.
Medidas del plano; las secciones, a ojo.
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
EPS = 0.0004                          # la cabeza queda 0,4 mm fuera de la cara para que el motor perfore
T = 0.045                             # sección de patas y travesaños
XS = 0.5075                           # centro de cada lateral (106 cm de ancho total)
SEAT_Y = 0.42
HW_SIDE = XS + T / 2                  # cara exterior de los laterales (0,53)
TILT = -12                            # inclinación del respaldo (la parte de arriba hacia atrás)

# asiento: 2 mitades de listones a lo ancho (con el travesaño del medio), 3 travesaños de abajo
slats = []
for s, cx in (("l", -0.2538), ("r", 0.2538)):
    slats += [box(f"seat-{s}{k}", [cx, 0.41, r(-0.1775 + k * 0.0585)], 0.4625, 0.02, 0.045) for k in range(8)]
seat = node("seat", "group", [0, 0, 0], children=[*slats,
    *[box(f"seat-b{k}", [x, 0.38, 0.0275], T, 0.04, 0.455) for k, x in enumerate((-0.4675, 0.0, 0.4675))]])
apron = node("apron", "group", [0, 0.38, 0.265], children=[box("apron-b", [0, 0, 0], 0.97, 0.08, 0.02)])
back = node("back", "group", [0, 0.40, -0.20], rot=[TILT, 0, 0], children=[
    *[box(f"back-p{k}", [x, 0.19, 0], T, 0.38, 0.025) for k, x in enumerate((-0.4675, 0.0, 0.4675))],
    *[box(f"back-s{s}{k}", [cx, 0.05 + k * 0.062, 0.0], 0.4625, 0.045, 0.015) for s, cx in (("l", -0.2538), ("r", 0.2538)) for k in range(5)],
    box("back-top", [0, 0.36, 0], 1.0, 0.04, 0.025)])
def frame(id_, sx, full):
    x = sx * XS
    kids = [box(f"{id_}-rl", [x, 0.21, -0.29], T, 0.42, T), box(f"{id_}-sr", [x, 0.36, 0.0], T, 0.04, 0.535), box(f"{id_}-lr", [x, 0.08, 0.0], T, 0.04, 0.535)]
    if full: kids += [box(f"{id_}-fl", [x, 0.2925, 0.29], T, 0.585, T), box(f"{id_}-arm", [x, 0.60, 0.0225], T, 0.03, 0.58)]
    return node(id_, "group", [0, 0, 0], children=kids)
sl = frame("sl", -1, False)
armL = node("arm-l", "group", [0, 0, 0], children=[box("arm-l-b", [-XS, 0.60, 0.0225], T, 0.03, 0.58)])
flL = node("fl-l", "group", [0, 0, 0], children=[box("fl-l-b", [-XS, 0.2925, 0.29], T, 0.585, T)])
sr = frame("sr", 1, True)

NUT = "lib:ikea-113107"; B117 = "lib:ikea-117794"; B105 = "lib:ikea-105089"; B106 = "lib:ikea-106581"; DW = "lib:ikea-128995"
hw = []
# paso 1: cuatro tornillos 117794 por el travesaño delantero hacia los listones
hw += [node(f"a{k}", B117, [x, 0.41, 0.275 + EPS], rot=[90, 0, 0]) for k, x in enumerate((-0.36, -0.12, 0.12, 0.36))]
# paso 2: dos espigas entre el respaldo y el travesaño del medio
hw += [node(f"dw{k}", DW, [x, 0.40, -0.19]) for k, x in enumerate((-0.01, 0.01))]
# paso 3: dos pernos 105089 con tuerca de barril, del lateral izquierdo al asiento
hw += [node(f"b3{k}", B105, [-HW_SIDE - EPS, 0.3775, z], rot=[0, 0, 90]) for k, z in enumerate((-0.12, 0.2))]
hw += [node(f"n3{k}", NUT, [-0.4675, 0.385, z]) for k, z in enumerate((-0.12, 0.2))]
# paso 4: tornillo 117794 del reposabrazos al respaldo
hw += [node("b4", B117, [-HW_SIDE - EPS, 0.60, -0.255], rot=[0, 0, 90]), node("n4", NUT, [-0.4675, 0.6075, -0.255])]
# paso 5: dos espigas entre la pata delantera y el reposabrazos
hw += [node(f"d5{k}", DW, [-XS, 0.585, z]) for k, z in enumerate((0.28, 0.30))]
# paso 6: tornillo 117794 por la pata delantera hacia el reposabrazos
hw += [node("b6", B117, [-HW_SIDE - EPS, 0.55, 0.29], rot=[0, 0, 90]), node("n6", NUT, [-XS, 0.5575, 0.29])]
# pasos 7 y 9: pernos 105089 con arandela, del lateral derecho al asiento
hw += [node(f"b7{k}", B105, [HW_SIDE + 0.002, 0.3775, z], rot=[0, 0, -90]) for k, z in enumerate((-0.12, 0.2))]
hw += [node(f"w7{k}", "lib:ikea-10089384", [HW_SIDE, 0.3775, z], rot=[0, 0, -90]) for k, z in enumerate((-0.12, 0.2))]
# paso 8: dos tornillos largos 106581 con tuerca (reposabrazos y respaldo)
hw += [node(f"b8{k}", B106, [HW_SIDE + EPS, y, -0.255], rot=[0, 0, -90]) for k, y in enumerate((0.60, 0.50))]
hw += [node(f"n8{k}", NUT, [0.4675, y + 0.0075, -0.255]) for k, y in enumerate((0.60, 0.50))]
# paso 10: dos tornillos largos 106581 con tuerca (pata delantera)
hw += [node(f"b10{k}", B106, [HW_SIDE + EPS, y, 0.29], rot=[0, 0, -90]) for k, y in enumerate((0.55, 0.08))]
hw += [node(f"n10{k}", NUT, [XS, y + 0.0075, 0.29]) for k, y in enumerate((0.55, 0.08))]

body = node("body", "group", children=[seat, apron, back, sl, armL, flL, sr, *hw])
model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 2.6, "h": 0.002, "d": 2.0, "outline": False}, material="soft", visible=False),
    body,
    node("show-zkey", "lib:ikea-100001", [0.25, 0.004, 1.15], rot=[90, 0, 0], visible=False),
    node("show-b106", B106, [-0.35, 0.004, 1.15], rot=[0, 0, 90], visible=False),
    node("show-b117", B117, [-0.2, 0.004, 1.15], rot=[0, 0, 90], visible=False),
    node("show-b105", B105, [-0.05, 0.004, 1.15], rot=[0, 0, 90], visible=False),
    node("show-dw", DW, [0.08, 0.004, 1.15], rot=[0, 0, 90], visible=False),
    node("show-nut", NUT, [0.16, 0.005, 1.15], rot=[0, 0, 90], visible=False),
    node("show-wa", "lib:ikea-10089384", [0.34, 0.0, 1.15], visible=False),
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

def off(id_, d):
    p = P(id_); return [r(p[0] + d[0]), r(p[1] + d[1]), r(p[2] + d[2])]
def slide(id_, d, t0, dur=1.0):
    """la pieza llega desde `d` hasta su sitio (el estado la deja desplazada)"""
    return {"pos": off(id_, d)}, [{"do": "move", "part": id_, "to": P(id_), "t": [r(t0), r(t0 + dur)]}, {"do": "highlight", "part": id_, "t": [r(t0), r(t0 + dur + 0.2)]}]
def dowel_in(i, t, d):
    p = P(i)
    return {i: {"visible": False, "pos": [r(p[0] + d[0]), r(p[1] + d[1]), r(p[2] + d[2])]}}, [
        {"do": "show", "part": i, "t": [r(t), r(t + 0.05)]}, {"do": "move", "part": i, "to": p, "t": [r(t), r(t + 0.5)]}, {"do": "highlight", "part": i, "t": [r(t), r(t + 0.6)]}]

# ---------------- poses ----------------
UP = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
FLIP = {"pos": [0, 0.84, 0], "rot": [180, 0, 0]}        # el asiento boca abajo sobre la manta (listones hacia abajo)
PARTS = ["seat", "apron", "back", "sl", "arm-l", "fl-l", "sr"]
def pose(shown, flip=False, **extra):
    st = {"blanket": {"visible": True}, "body": dict(FLIP if flip else UP)}
    merge(st, vis([p for p in PARTS if p not in shown], False)); merge(st, vis(shown))
    merge(st, extra); return st
def done(*lists):
    return vis([i for l in lists for i in l])
LEFT, RIGHT = [-0.6, 0.45, 0.55], [0.6, 0.45, 0.55]

# --- comprobar piezas: todo suelto sobre la manta
st = {"blanket": {"visible": True}, "body": dict(UP)}
merge(st, vis(["show-zkey", "show-b106", "show-b117", "show-b105", "show-dw", "show-nut", "show-wa"]))
st["seat"] = {"pos": [0, -0.35, 0.45]}
st["apron"] = {"pos": [0, 0.012, 0.95], "rot": [90, 0, 0]}
st["back"] = {"pos": [0, 0.013, -0.45], "rot": [-90, 0, 0]}
st["sl"] = {"pos": [-0.55, 0, 0.0]}
st["arm-l"] = {"pos": [-0.35, -0.575, 0.05]}
st["fl-l"] = {"pos": [-0.2, 0.31, -0.55], "rot": [90, 0, 0]}
st["sr"] = {"pos": [0.55, 0, 0.0]}
step("piezas", 8, "parts", st,
     [{"do": "highlight", "part": "seat", "t": [0.3, 1.5]}, {"do": "highlight", "part": ["apron", "back"], "t": [1.5, 2.7]},
      {"do": "highlight", "part": ["sl", "arm-l", "fl-l", "sr"], "t": [2.7, 3.9]}, {"do": "highlight", "part": ["show-zkey", "show-wa"], "t": [3.9, 5.0]}],
     parts=[{"part": "seat", "qty": 1}, {"part": "apron", "qty": 1}, {"part": "back", "qty": 1}, {"part": "sl", "qty": 1}, {"part": "arm-l", "qty": 1},
            {"part": "fl-l", "qty": 1}, {"part": "sr", "qty": 1}, {"part": "a0", "qty": 6}, {"part": "b80", "qty": 4}, {"part": "b30", "qty": 4}, {"part": "dw0", "qty": 4},
            {"part": "n30", "qty": 8}, {"part": "w70", "qty": 2}, {"part": "show-zkey", "qty": 1}],
     notes=[{"type": "info", "text": "notes.need-tools"}])
steps[-1]["inventory"] = True

# --- 1 el travesaño delantero sobre el asiento boca abajo y cuatro tornillos 117794
A = [f"a{k}" for k in range(4)]
st = pose(["seat", "apron"], flip=True); s_, a_ = slide("apron", [0, 0, 0.22], 0.3, 1.0); st["apron"] = s_
s2, a2 = run(A, 1.6, 0.5, dur=0.7, turns=4, dist=0.07); st.update(s2); a_ += a2
a_.append(tool("allen-z", [0.35, 0.8, -0.6], [1.5, None], size=0.2))
step("paso-1", 1.6 + 4 * 0.5 + 0.8, "seat", st, a_, parts=[{"part": "apron", "qty": 1}, {"part": "a0", "qty": 4}],
     zoom=[{"in": "a1", "at": [0, 0, 0], "radius": 0.04, "t": [1.6, 3.6], "view": [0.3, 0.5, -0.8]}])
D1 = A
# --- 2 se pone el asiento de pie y el respaldo entra con dos espigas
DW2 = ["dw0", "dw1"]
st = pose(["seat", "apron", "back"], flip=True, **done(D1)); acts = [{"do": "lay", "part": "body", "to": UP, "t": [0.2, 1.4], "ease": "inOut"}]
for k, i in enumerate(DW2):
    s_, a_ = dowel_in(i, 1.5 + 0.35 * k, [0, 0.1, 0]); st.update(s_); acts += a_
s_, a_ = slide("back", [0, 0.05, -0.28], 2.4, 1.1); st["back"] = s_; acts += a_
step("paso-2", 4.0, "work", st, acts, parts=[{"part": "back", "qty": 1}, {"part": "dw0", "qty": 2}],
     zoom=[{"in": "dw0", "at": [0, 0, 0], "radius": 0.05, "t": [1.5, 3.3], "view": [0.5, 0.5, -0.7]}])
D2 = D1 + DW2
# --- 3 lateral izquierdo: dos tuercas de barril y dos pernos 105089
N3 = ["n30", "n31"]; B3 = ["b30", "b31"]
st = pose(["seat", "apron", "back", "sl"], **done(D2)); s_, a_ = slide("sl", [-0.25, 0, 0], 0.3, 1.2); st["sl"] = s_; acts = a_
for k in range(2):
    s_, a_ = nut_in(N3[k], 1.6 + 0.2 * k); st.update(s_); acts += a_
for k in range(2):
    s_, a_ = screw_in(B3[k], 2.4 + 1.0 * k, dur=0.9, turns=6, dist=0.12); st.update(s_); acts += a_
acts += [tool("screwdriver-flat", [-0.85, 0.7, 0.3], [1.6, 2.4], size=0.2), tool("allen-z", [-0.9, 0.55, 0.3], [2.3, None], size=0.2)]
step("paso-3", 5.0, "left", st, acts, parts=[{"part": "sl", "qty": 1}, {"part": "n30", "qty": 2}, {"part": "b30", "qty": 2}],
     zoom=[{"in": "b30", "at": [0, -0.05, 0], "radius": 0.05, "t": [2.4, 5.0], "view": [-0.6, 0.4, 0.5]}])
D3 = D2 + N3 + B3
# --- 4 reposabrazos: una tuerca y un tornillo 117794 en el respaldo
st = pose(["seat", "apron", "back", "sl", "arm-l"], **done(D3)); s_, a_ = slide("arm-l", [-0.25, 0, 0], 0.3, 1.1); st["arm-l"] = s_; acts = a_
s_, a_ = nut_in("n4", 1.5); st.update(s_); acts += a_
s_, a_ = screw_in("b4", 2.1, dur=0.9, turns=6, dist=0.12); st.update(s_); acts += a_
acts += [tool("screwdriver-flat", [-0.85, 0.95, -0.2], [1.5, 2.2], size=0.2), tool("allen-z", [-0.9, 0.85, -0.2], [2.1, None], size=0.2)]
step("paso-4", 3.6, "left", st, acts, parts=[{"part": "arm-l", "qty": 1}, {"part": "n4", "qty": 1}, {"part": "b4", "qty": 1}],
     zoom=[{"in": "b4", "at": [0, -0.05, 0], "radius": 0.05, "t": [2.1, 3.6], "view": [-0.6, 0.4, -0.5]}])
D4 = D3 + ["n4", "b4"]
# --- 5 pata delantera: dos espigas en el reposabrazos y la pata se encaja
D5 = ["d50", "d51"]
st = pose(["seat", "apron", "back", "sl", "arm-l", "fl-l"], **done(D4)); acts = []
for k, i in enumerate(D5):
    s_, a_ = dowel_in(i, 0.3 + 0.35 * k, [0, 0.08, 0]); st.update(s_); acts += a_
s_, a_ = slide("fl-l", [-0.25, 0, 0], 1.2, 1.2); st["fl-l"] = s_; acts += a_
step("paso-5", 3.0, "left", st, acts, parts=[{"part": "fl-l", "qty": 1}, {"part": "d50", "qty": 2}],
     zoom=[{"in": "d50", "at": [0, 0, 0], "radius": 0.05, "t": [0.3, 2.6], "view": [-0.6, 0.5, 0.6]}])
D5 = D4 + D5
# --- 6 tuerca y tornillo 117794 por la pata delantera
st = pose(["seat", "apron", "back", "sl", "arm-l", "fl-l"], **done(D5)); s_, acts = nut_in("n6", 0.3); st.update(s_)
s_, a_ = screw_in("b6", 1.0, dur=0.9, turns=6, dist=0.12); st.update(s_); acts += a_
acts += [tool("screwdriver-flat", [-0.85, 0.8, 0.45], [0.3, 1.0], size=0.2), tool("allen-z", [-0.9, 0.7, 0.45], [1.0, None], size=0.2)]
step("paso-6", 2.6, "left", st, acts, parts=[{"part": "n6", "qty": 1}, {"part": "b6", "qty": 1}],
     zoom=[{"in": "b6", "at": [0, -0.05, 0], "radius": 0.05, "t": [1.0, 2.6], "view": [-0.6, 0.4, 0.5]}])
D6 = D5 + ["n6", "b6"]
# --- 7 el lateral derecho se acerca y se pone el primer perno 105089 con su arandela
st = pose(PARTS, **done(D6)); s_, a_ = slide("sr", [0.25, 0, 0], 0.3, 1.2); st["sr"] = s_; acts = a_
s_, a_ = screw_in("b70", 2.0, dur=0.9, turns=6, dist=0.12); st.update(s_); acts += a_
st["w70"] = {"visible": False}; acts.append({"do": "show", "part": "w70", "t": [1.8, 1.85]})
acts.append(tool("allen-z", [0.9, 0.6, -0.1], [1.9, None], size=0.2))
step("paso-7", 3.4, "right", st, acts, parts=[{"part": "sr", "qty": 1}, {"part": "b70", "qty": 1}, {"part": "w70", "qty": 1}],
     zoom=[{"in": "b70", "at": [0, -0.05, 0], "radius": 0.05, "t": [2.0, 3.4], "view": [0.6, 0.4, 0.5]}])
D7 = D6 + ["b70", "w70"]
# --- 8 dos tornillos largos 106581 con tuerca en el respaldo
N8 = ["n80", "n81"]; B8 = ["b80", "b81"]
st = pose(PARTS, **done(D7)); acts = []
for k in range(2):
    s_, a_ = nut_in(N8[k], 0.3 + 0.2 * k); st.update(s_); acts += a_
for k in range(2):
    s_, a_ = screw_in(B8[k], 1.2 + 1.0 * k, dur=0.9, turns=8, dist=0.14); st.update(s_); acts += a_
acts += [tool("screwdriver-flat", [0.85, 0.95, -0.2], [0.3, 1.2], size=0.2), tool("allen-z", [0.9, 0.85, -0.2], [1.2, None], size=0.2)]
step("paso-8", 3.8, "right", st, acts, parts=[{"part": "n80", "qty": 2}, {"part": "b80", "qty": 2}],
     zoom=[{"in": "b80", "at": [0, -0.05, 0], "radius": 0.05, "t": [1.2, 3.8], "view": [0.6, 0.4, -0.5]}])
D8 = D7 + N8 + B8
# --- 9 segundo perno 105089 con arandela
st = pose(PARTS, **done(D8)); s_, acts = screw_in("b71", 0.6, dur=0.9, turns=6, dist=0.12); st.update(s_)
st["w71"] = {"visible": False}; acts.append({"do": "show", "part": "w71", "t": [0.4, 0.45]})
acts.append(tool("allen-z", [0.9, 0.6, 0.3], [0.5, None], size=0.2))
step("paso-9", 2.4, "right", st, acts, parts=[{"part": "b71", "qty": 1}, {"part": "w71", "qty": 1}],
     zoom=[{"in": "b71", "at": [0, -0.05, 0], "radius": 0.05, "t": [0.6, 2.4], "view": [0.6, 0.4, 0.5]}])
D9 = D8 + ["b71", "w71"]
# --- 10 dos tornillos largos 106581 con tuerca en la pata delantera
N10 = ["n100", "n101"]; B10 = ["b100", "b101"]
st = pose(PARTS, **done(D9)); acts = []
for k in range(2):
    s_, a_ = nut_in(N10[k], 0.3 + 0.2 * k); st.update(s_); acts += a_
for k in range(2):
    s_, a_ = screw_in(B10[k], 1.2 + 1.0 * k, dur=0.9, turns=8, dist=0.14); st.update(s_); acts += a_
acts += [tool("screwdriver-flat", [0.85, 0.8, 0.45], [0.3, 1.2], size=0.2), tool("allen-z", [0.9, 0.5, 0.45], [1.2, None], size=0.2)]
step("paso-10", 3.8, "right", st, acts, parts=[{"part": "n100", "qty": 2}, {"part": "b100", "qty": 2}],
     zoom=[{"in": "b100", "at": [0, -0.05, 0], "radius": 0.05, "t": [1.2, 3.8], "view": [0.6, 0.4, 0.5]}])
D10 = D9 + N10 + B10
# --- 11 se aprietan los dos tornillos largos de abajo
st = pose(PARTS, **done(D10)); acts = []
for k, i in enumerate(B10):
    acts += [{"do": "screw", "part": i, "axis": "x", "turns": 1, "t": [0.4 + 0.8 * k, 1.1 + 0.8 * k]}, {"do": "highlight", "part": i, "t": [0.4 + 0.8 * k, 1.2 + 0.8 * k]}]
acts.append(tool("allen-z", [0.9, 0.5, 0.45], [0.3, None], size=0.2))
step("paso-11", 3.0, "right", st, acts, parts=[{"part": "b100", "qty": 2}, {"part": "show-zkey", "qty": 1}])
# --- 12 se aprietan los seis tornillos de los laterales
TIGHT = B3 + ["b4", "b6", "b70", "b71"]
st = pose(PARTS, **done(D10)); acts = []
for k, i in enumerate(TIGHT):
    t = 0.4 + 0.4 * k
    acts += [{"do": "screw", "part": i, "axis": "x", "turns": 1, "t": [t, t + 0.5]}, {"do": "highlight", "part": i, "t": [t, t + 0.6]}]
acts.append(tool("allen-z", [0.9, 0.6, 0.45], [0.3, None], size=0.2))
step("paso-12", 0.4 + 6 * 0.4 + 0.8, "front", st, acts, parts=[{"part": "b30", "qty": 2}, {"part": "show-zkey", "qty": 1}])

END = {"blanket": {"visible": False}, "body": dict(UP)}; merge(END, vis(PARTS + D10))
step("fin", 14, "done", END, [])

product = {
    "id": "ikea-30510302", "added": "2026-12-22T10:30:00Z", "brand": "IKEA", "name": "NÄMMARÖ", "reference": "30510302", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/nammaro-banco-con-respaldo-exterior-tinte-marron-claro-30510302/",
    "manual": "AA-2308984-2",
    "dimensions": {"width_cm": 106, "depth_cm": 62, "height_cm": 78},
    "assembly": {"people": 1, "wallFix": False, "tools": ["tools.screwdriver-flat"], "difficulty": 3},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.0, 2.6, 2.3], "target": [0, 0, 0.3]},
        "seat": {"pos": [0.9, 1.5, -1.2], "target": [0, 0.4, 0]},
        "work": {"pos": [1.5, 1.2, 1.7], "target": [0, 0.35, 0]},
        "left": {"pos": [-1.7, 1.1, 1.4], "target": [-0.3, 0.4, 0]},
        "right": {"pos": [1.7, 1.1, 1.4], "target": [0.3, 0.4, 0]},
        "front": {"pos": [0.0, 1.0, 2.2], "target": [0, 0.4, 0]},
        "done": {"pos": [1.7, 1.0, 1.9], "target": [0, 0.4, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
