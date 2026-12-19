"""Genera products/ikea-00591366/product.json (BOLLPOJKE escritorio 90x55: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-00591366.py products/ikea-00591366/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2571590-4 (14 viñetas). Un estante con una trasera baja (espigas); dos patas en X ya montadas, cada una
con un travesaño arriba; el estante se une a los travesaños con pernos 118331 + excéntricas 102509 y tornillos
100212 en la trasera; el tablero lleva pernos 118331 que entran en los travesaños (excéntricas largas 123509), y
seis pernos largos 105330 lo atornillan desde abajo; dos riostras negras van del cruce de cada pata (perno 128574 +
tuerca 117056) a la cara de abajo del estante (tornillos 105307); contera 107271 en cada pata.
Desde el paso 5 todo se monta boca abajo (el escritorio girado 180° en X) y en el 14 se le da la vuelta entre dos.
Coordenadas del escritorio montado: x a lo ancho, y arriba, z hacia delante.
Los herrajes cuelgan de su pieza y viajan con ella.
"""
import json, math, re, sys
from flat_tools import tool, fit_tools, people, widen
from sino import EX_Y, sino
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
H = 0.75                                    # alto total
TW, TT, TD = 0.90, 0.028, 0.55              # tablero
Y_TB = r(H - TT)                            # cara de abajo del tablero
XF, S = 0.3525, 0.035                       # eje de cada pata (74 cm por fuera) y sección de los listones
CBW, CBH, CBD = 0.022, 0.07, 0.40           # travesaño de arriba de cada pata
Y_CB = r(Y_TB - CBH / 2)
ZF, ZT = 0.243, 0.22                        # pie y cabeza de cada listón (centro, en z)
WS = r(2 * (XF - CBW / 2))                  # estante y trasera: de travesaño a travesaño
ST, SD, Y_SH = 0.016, 0.39, r(Y_TB - CBH + 0.008)   # estante (cara de abajo a 65 cm)
RH, RT, Z_R = r(Y_TB - (Y_SH + ST / 2)), 0.016, r(-SD / 2 + 0.105)  # trasera sobre el estante, a 10,5 cm del borde de atrás (medido en el dibujo)
NOTCH_X, NOTCH_H = (-0.22, -0.17), 0.016          # muesca para cables en el canto de arriba de la trasera
Y_RL = r(ST / 2 + RH / 2)                   # centro de la trasera respecto al estante
Y_X = r(Y_TB * ZF / (ZF + ZT))              # altura del cruce de los listones
BZ = [0.09, -0.09]                          # pernos y excéntricas del estante
DZ = [0.16, -0.16]                          # espigas en las testas del estante
TZ = [0.12, -0.12]                          # pernos del tablero en los travesaños
LBZ = (0.035, -0.035)                       # pernos largos de los travesaños: cerca del centro, donde los listones no tapan el agujero (más hacia las puntas, la pata pasa por encima)
PL = (0.26, 0.0)                            # pletina de la riostra (x, z) bajo el estante: a media profundidad (agujeros medidos en el dibujo del paso 10)

def leg_pts(zf, zt):
    """perfil de un listón de la pata del pie (zf, 0) a la cabeza (zt, Y_TB), con los cortes horizontales"""
    th = math.atan2(abs(zf - zt), Y_TB); hw = S / 2 / math.cos(th)
    return [[r(zf - hw), 0], [r(zf + hw), 0], [r(zt + hw), Y_TB], [r(zt - hw), Y_TB]]

def frame(s):
    sx = -1 if s == "l" else 1
    inr = -sx                                # hacia dentro del escritorio
    kids = [node(f"frame-{s}-a", "gen:prism", params={"w": S, "pts": leg_pts(ZF, -ZT)}),
            node(f"frame-{s}-b", "gen:prism", params={"w": S, "pts": leg_pts(-ZF, ZT)}),
            node(f"frame-{s}-bar", "gen:box", [0, Y_CB, 0], params={"w": CBW, "h": CBH, "d": CBD})]
    # pernos 118331 en la cara de dentro del travesaño (entran en la testa del estante)
    kids += [node(f"bo-{s}{i+1}", "lib:ikea-118331", [inr * CBW / 2, Y_SH, z], rot=[0, 0, -90 * inr]) for i, z in enumerate(BZ)]
    # excéntricas largas en la cara de dentro, a la altura de la cabeza de los pernos del tablero
    kids += [node(f"cl-{s}{i+1}", "lib:ikea-123509", [inr * CBW / 2, r(Y_TB - 0.034), z], rot=[0, 0, -90 * inr]) for i, z in enumerate(TZ)]
    kids.append(node(f"dt-{s}", "lib:ikea-101350", [0, Y_TB, 0]))                                     # espiga arriba
    kids += [node(f"lb-{s}{i+1}", "lib:ikea-105330", [0, r(Y_TB - CBH), z], rot=[180, 0, 0]) for i, z in enumerate(LBZ)]
    kids.append(node(f"sc-{s}", "lib:ikea-100212", [sx * CBW / 2, r(Y_SH + Y_RL), Z_R], rot=[0, 0, 90 * inr]))  # a la trasera
    kids += [node(f"gl-{s}{i+1}", "lib:ikea-107271", [0, 0, z]) for i, z in enumerate((ZF, -ZF))]  # conteras
    return node(f"frame-{s}", "group", [sx * XF, 0, 0], children=kids)

def board(id, pos, w, h, d, children=()):
    return node(id, "group", pos, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d})] + list(children))

# estante + trasera (grupo con origen en el centro del estante)
# la trasera es un prisma (perfil con la muesca, grosor en z): no se perfora
hw_, hh_ = WS / 2, RH / 2
RAIL_PTS = [[-hw_, -hh_], [hw_, -hh_], [hw_, hh_], [NOTCH_X[1], hh_], [NOTCH_X[1], hh_ - NOTCH_H], [NOTCH_X[0], hh_ - NOTCH_H], [NOTCH_X[0], hh_], [-hw_, hh_]]
rail = node("rail", "group", [0, Y_RL, Z_R], children=[node("rail-board", "gen:prism", params={"axis": "z", "w": RT, "pts": [[r(a), r(b)] for a, b in RAIL_PTS]}),
    *[node(f"dr-{i+1}", "lib:ikea-101350", [x, r(-RH / 2), 0]) for i, x in enumerate((-0.23, 0.23))],
    *[node(f"de-r{s}", "lib:ikea-101350", [r(e * WS / 2), 0, 0], rot=[0, 0, 90]) for s, e in (("l", -1), ("r", 1))],
])
shelf = board("shelf", [0, 0, 0], WS, ST, SD, [
    *[node(f"de-s{s}{i+1}", "lib:ikea-101350", [r(e * WS / 2), 0, z], rot=[0, 0, 90]) for s, e in (("l", -1), ("r", 1)) for i, z in enumerate(DZ)],
    *[node(f"cm-{s}{i+1}", "lib:ikea-102509", [r(e * (WS / 2 - 0.034)), r(-ST / 2), z], rot=[180, 0, 0] if e > 0 else [0, 0, 180])
      for s, e in (("l", -1), ("r", 1)) for i, z in enumerate(BZ)],
    *[node(f"lm-{i+1}", "lib:ikea-105330", [x, r(-ST / 2), Z_R], rot=[180, 0, 0]) for i, x in enumerate((-0.14, 0.14))],
])
shelfset = node("shelfset", "group", [0, Y_SH, 0], children=[shelf, rail])

# riostras: ojo en la cara de dentro del cruce y pletina bajo el estante, en el plano del cruce (van hacia el centro)
XI = r(XF - S / 2)
dx, dy, dz = r(XI - PL[0]), r(Y_SH - ST / 2 - Y_X), PL[1]
hz = (dx / math.hypot(dx, dz), dz / math.hypot(dx, dz))
BRACE = []
for s, e in (("l", -1), ("r", 1)):
    rot = None if e < 0 else [0, 180, 0]
    BRACE.append(node(f"br-{s}", "lib:ikea-10129189", [e * XI, Y_X, 0], rot=rot, params={"dx": dx, "dy": dy, "dz": dz}))
    BRACE.append(node(f"bb-{s}", "lib:ikea-128574", [r(e * (XI - 0.003)), Y_X, 0], rot=[0, 0, 90 * e]))
    BRACE.append(node(f"bn-{s}", "lib:ikea-117056", [r(e * (XF + S / 2)), Y_X, 0], rot=[0, 0, -90 * e]))
    for k, sg in enumerate((-1, 1)):                     # tornillos de la pletina: hacia arriba, al estante
        px, pz = e * PL[0], (PL[1] if e < 0 else -PL[1])
        hx, hzz = (hz[0], hz[1]) if e < 0 else (-hz[0], -hz[1])
        BRACE.append(node(f"bs-{s}{k+1}", "lib:ikea-105307", [r(px + sg * 0.011 * hx), r(Y_SH - ST / 2 - 0.003), r(pz + sg * 0.011 * hzz)], rot=[180, 0, 0]))

top = board("top", [0, r(H - TT / 2), 0], TW, TT, TD,
            [node(f"bt-{s}{i+1}", "lib:ikea-118331", [e * XF, r(-TT / 2), z], rot=[180, 0, 0]) for s, e in (("l", -1), ("r", 1)) for i, z in enumerate(TZ)])
base = node("base", "group", children=[frame("l"), frame("r"), shelfset, *BRACE])
desk = node("desk", "group", children=[base, top])

SHOW = [  # herrajes de muestra para comprobar la caja, a escala real
    ("show-dw", "lib:ikea-101350", [-0.5, 0.004, 1.0], [0, 0, 90]),
    ("show-bolt", "lib:ikea-118331", [-0.4, 0.006, 1.0], [0, 0, 90]),
    ("show-cam", "lib:ikea-102509", [-0.3, 0.012, 1.0], None),
    ("show-caml", "lib:ikea-123509", [-0.24, 0.02, 1.0], None),
    ("show-sc", "lib:ikea-100212", [-0.16, 0.005, 1.0], [0, 0, 90]),
    ("show-lb", "lib:ikea-105330", [-0.05, 0.007, 1.0], [0, 0, 90]),
    ("show-bb", "lib:ikea-128574", [0.08, 0.007, 1.0], [0, 0, 90]),
    ("show-bn", "lib:ikea-117056", [0.15, 0.006, 1.0], [0, 0, 90]),
    ("show-bs", "lib:ikea-105307", [0.21, 0.004, 1.0], [0, 0, 90]),
    ("show-gl", "lib:ikea-107271", [0.28, 0.003, 1.0], None),
    ("show-key", "lib:ikea-100001", [0.36, 0.003, 0.98], [-90, 0, 0]),
    ("show-key2", "lib:ikea-100002", [0.46, 0.003, 0.98], [-90, 0, 0]),
    ("show-br", "lib:ikea-10129189", [0.62, 0.008, 0.85], [0, 0, 90]),
]
EXAMPLES = [node("ex-cam-ok", "group", [-20, EX_Y, 0], visible=False, children=[node("ex-cam-ok-c", "lib:ikea-102509", rot=[-20, 0, 0])]),
            node("ex-cam-no", "group", [-17, EX_Y, 0], visible=False, children=[node("ex-cam-no-c", "lib:ikea-123509", rot=[-20, 0, 0])])]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.2], params={"w": 2.8, "h": 0.002, "d": 2.4, "outline": False}, material="soft", visible=False),
    desk,
    *[node(i, u, p, rot=rt, visible=False) for i, u, p, rt in SHOW],
    *EXAMPLES,
]

# ---------------- visibilidad ----------------
def ids_of(nodes): return [n["id"] for n in nodes]
def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
def all_ids(n, pred):
    out = [n["id"]] if pred(n) else []
    for c in n.get("children", []): out += all_ids(c, pred)
    return out
HW = all_ids(desk, lambda n: n["use"].startswith("lib:"))
pick = lambda prefix: [i for i in HW if i.startswith(prefix)]
PIECES = ["frame-l", "frame-r", "shelf", "rail", "top", "br-l", "br-r"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
INV = {"desk": {"pos": [0, r(H + 0.002), 0], "rot": [180, 0, 0]}, "blanket": {"visible": True}}  # boca abajo sobre la manta
states = {"bare": {"nodes": vis([i for i in HW if not i.startswith("br-")], False)}}

def build(pieces, hw=()):
    st = {p: {"visible": p in pieces} for p in PIECES}
    st.update(vis(hw)); return st

def insert_from(id_, axis, dist, t0, dur=0.7, hl=True):
    """la pieza llega desde `dist` metros en su eje (en el marco de su padre) y encaja"""
    p = list(find(id_)["pos"]); q = list(p); q["xyz".index(axis)] = r(q["xyz".index(axis)] + dist)
    a = [{"do": "insert", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]}]
    if hl: a.append({"do": "highlight", "part": id_, "t": [r(max(0, t0 - 0.2)), r(t0 + dur + 0.3)]})
    return {id_: {"visible": True, "pos": q}}, a

def turn_seq(ids_, axis, dist, t0, gap=0.45, turns=0.5, advance=None, hl=True):
    """herrajes que entran (desde `dist` en su eje) y giran; devuelve estado y acciones"""
    st, acts = {}, []
    for j, i in enumerate(ids_):
        p = find(i)["pos"]; q = list(p); q["xyz".index(axis)] = r(q["xyz".index(axis)] + dist)
        st[i] = {"visible": True, "pos": q}; a = t0 + j * gap
        if advance is None:
            acts += [{"do": "insert", "part": i, "to": p, "t": [r(a), r(a + 0.4)]},
                     {"do": "screw", "part": i, "axis": "y", "turns": turns, "t": [r(a + 0.45), r(a + 0.85)]}]
        else:
            acts += [{"do": "screw", "part": i, "axis": axis, "turns": turns, "advance": r(-dist), "t": [r(a), r(a + 0.8)]}]
        if hl: acts.append({"do": "highlight", "part": i, "t": [r(a), r(a + 0.9)]})
    return st, acts

lie = lambda th: r(th / 2 + 0.002)
steps = []

# --- comprobar piezas: todo tumbado sobre la manta (las patas, tumbadas por su cara de fuera)
FRAME_LIE = {"frame-l": {"pos": [0.95, r(S / 2 + 0.002), -0.3], "rot": [0, 0, 90]},
             "frame-r": {"pos": [-0.95, r(S / 2 + 0.002), -0.3], "rot": [0, 0, -90]}}
st = {"blanket": {"visible": True}, "top": {"pos": [0, lie(TT), -0.95]},
      "shelfset": {"pos": [-0.3, lie(ST), 0.42]}, "rail": {"pos": [0.72, 0, 0], "rot": [90, 0, 0]},
      "br-l": {"visible": True, "pos": [0.25, 0.01, 0.75], "rot": [0, 0, 90]}, "br-r": {"visible": True, "pos": [0.45, 0.01, 0.75], "rot": [0, 0, 90]}}
st.update(FRAME_LIE)
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 9, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": ["top", "frame-l", "frame-r"], "t": [0.3, 1.3]},
        {"do": "highlight", "part": ["shelf", "rail", "br-l", "br-r"], "t": [1.3, 2.3]},
        {"do": "highlight", "part": ["show-dw", "show-bolt", "show-cam", "show-caml", "show-sc", "show-lb"], "t": [2.5, 4.0]},
        {"do": "highlight", "part": ["show-bb", "show-bn", "show-bs", "show-gl", "show-key", "show-key2"], "t": [4.0, 5.5]},
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("top", 1), ("frame-l", 2), ("shelf", 1), ("rail", 1), ("br-l", 2),
              ("show-dw", 10), ("show-bolt", 8), ("show-cam", 4), ("show-caml", 4), ("show-sc", 2), ("show-lb", 6),
              ("show-bb", 2), ("show-bn", 2), ("show-bs", 4), ("show-gl", 4), ("show-key", 1), ("show-key2", 1)]],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 dos espigas en el canto de abajo de la trasera (de canto, boca arriba, sobre la manta)
RAIL_UP = {"shelfset": {"pos": [0, r(RT / 2 + 0.002 - Z_R), Y_RL], "rot": [-90, 0, 0]}}   # tumbada sobre su cara, canto de abajo hacia delante
st = build(["rail"]); st.update(RAIL_UP); st["blanket"] = {"visible": True}; acts = []
for k, i in enumerate(pick("dr-")):
    s_, a_ = insert_from(i, "y", -0.04, 0.4 + k * 0.5, 0.5, hl=False); st.update(s_); acts += a_
acts.append({"do": "highlight", "part": pick("dr-"), "t": [0.3, 1.6]})
acts.append(tool("hammer", [0.38, 0.1, 0.05], [0.3, 1.6], tilt=-30))
steps.append({"id": "paso-1", "duration": 2.6, "camera": "rail", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-dw", "qty": 2}]})
DONE = pick("dr-")

# --- 2 la trasera baja sobre el estante (tumbado sobre la manta)
SHELF_FLAT = {"shelfset": {"pos": [0, lie(ST), 0]}}
st = build(["shelf", "rail"], DONE); st.update(SHELF_FLAT); st["blanket"] = {"visible": True}
s_, a_ = insert_from("rail", "y", 0.15, 0.4, 1.0); st.update(s_)
steps.append({"id": "paso-2", "duration": 2.2, "camera": "shelf", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "rail", "qty": 1}, {"part": "shelf", "qty": 1}]})

# --- 3 seis espigas en las testas (dos en el estante y una en la trasera a cada lado) y se da la vuelta al conjunto
ENDS = pick("de-")
st = build(["shelf", "rail"], DONE); st.update(SHELF_FLAT); st["blanket"] = {"visible": True}; acts = []
for k, i in enumerate(ENDS):
    e = -1 if i == "de-rl" or i.startswith("de-sl") else 1
    s_, a_ = insert_from(i, "x", e * 0.05, 0.4 + k * 0.3, 0.4, hl=False); st.update(s_); acts += a_
acts.append({"do": "highlight", "part": ENDS, "t": [0.3, 2.5]})
SHELF_DOWN = {"pos": [0, r(RH + ST / 2 + 0.004), 0], "rot": [180, 0, 0]}
acts.append({"do": "lay", "part": "shelfset", "to": SHELF_DOWN, "t": [2.8, 4.2]})
steps.append({"id": "paso-3", "duration": 4.6, "camera": "shelf", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-dw", "qty": 6}]})
DONE += ENDS

# --- 4 cuatro pernos en la cara de dentro de los travesaños (patas tumbadas)
FRAME_FLAT = {"frame-l": {"pos": [0.75, r(S / 2 + 0.002), -0.3], "rot": [0, 0, 90]},
              "frame-r": {"pos": [-0.75, r(S / 2 + 0.002), 0.3], "rot": [0, 0, -90]}}
st = build(["frame-l", "frame-r"], DONE); st.update(FRAME_FLAT); st["blanket"] = {"visible": True}; acts = []
BO = pick("bo-")
for k, i in enumerate(BO):
    e = -1 if i.startswith("bo-l") else 1
    n = find(i); p = n["pos"]
    st[i] = {"visible": False, "pos": [r(p[0] - e * 0.012), p[1], p[2]]}   # empieza fuera de la cara, hacia dentro
    a = 0.4 + k * 0.5
    acts += [{"do": "show", "part": i, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": i, "axis": "x", "turns": 4, "advance": r(e * 0.012), "t": [r(a), r(a + 0.8)]},
             {"do": "highlight", "part": i, "t": [r(a), r(a + 0.9)]}]
acts.append(tool("screwdriver-cross", [0.2, 0.2, -0.3], [0.3, r(0.4 + 4 * 0.5 + 0.6)], tilt=-20))
steps.append({"id": "paso-4", "duration": r(0.4 + 4 * 0.5 + 1.0), "camera": "frames", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "frame-l", "qty": 2}, {"part": "show-bolt", "qty": 4}]})
DONE += BO

# --- 5 boca abajo: el estante entre las dos patas y cuatro excéntricas (las cortas, 102509)
LIFT = {"base": {"pos": [0, -0.15, 0]}}       # el conjunto levantado sobre la manta (en el marco boca abajo, −y es arriba)
REST = {"base": {"pos": [0, TT, 0]}}          # sin el tablero: los travesaños apoyan en la manta
st = build(["frame-l", "frame-r", "shelf", "rail"], DONE); st.update(INV); st.update(REST); acts = []
for f, e in (("frame-l", -1), ("frame-r", 1)):                   # las patas llegan desde los lados: espigas y pernos entran en las testas
    s_, a_ = insert_from(f, "x", e * 0.25, 0.3, 1.2); st.update(s_); acts += a_
CM = pick("cm-")
s_, a_ = turn_seq(CM, "y", -0.03, 1.9); st.update(s_); acts += a_
acts.append(tool("screwdriver-flat", [0.15, 0.62, 0.25], [1.8, None], tilt=160, size=0.16))
steps.append({"id": "paso-5", "duration": r(1.9 + 4 * 0.45 + 1.0), "camera": "inv", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "shelf", "qty": 1}, {"part": "show-cam", "qty": 4}],
    "zoom": [{"in": "cm-r1", "at": [0, 0, 0], "radius": 0.03, "t": [3.5, 5.0], "view": [0.3, -1, 0.4]}],
    "notes": [{"type": "info", "text": "notes.short-cams"}]})
sino(steps[-1], "ex-cam-ok", "ex-cam-no", [0, -0.005, 0], 0.022, [0, -0.25, -1], t=[0, 1.8])
DONE += CM
BASE = ["frame-l", "frame-r", "shelf", "rail"]

# --- 6 dos tornillos 100212 por fuera de los travesaños hasta la trasera (llave en Z)
SC = pick("sc-")
st = build(BASE, DONE); st.update(INV); st.update(REST)
acts = []
for k, i in enumerate(SC):                                       # entran desde fuera, en su eje (x del padre)
    p = find(i)["pos"]; e = -1 if i.endswith("l") else 1; a = 0.4 + k * 1.2
    st[i] = {"visible": False, "pos": [r(p[0] + e * 0.03), p[1], p[2]]}
    acts += [{"do": "show", "part": i, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": i, "axis": "x", "turns": 5, "advance": r(-e * 0.03), "t": [r(a), r(a + 1.0)]},
             {"do": "highlight", "part": i, "t": [r(a), r(a + 1.1)]}]
acts += [tool("allen-z", [r(XF + 0.12), 0.75, 0.25], [0.3, None], tilt=0, size=0.14)]
steps.append({"id": "paso-6", "duration": 3.2, "camera": "inv-side", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-sc", "qty": 2}, {"part": "show-key", "qty": 1}],
    "zoom": [{"in": "sc-r", "at": [0, 0, 0], "radius": 0.03, "t": [1.6, 3.2], "view": [-1, 0.2, -0.3]}]})
DONE += SC

# --- 7 el tablero boca abajo en la manta: cuatro pernos en la cara de abajo
BT = pick("bt-")
st = build(["top"], DONE); st.update(INV); acts = []
for k, i in enumerate(BT):
    p = find(i)["pos"]
    st[i] = {"visible": False, "pos": [p[0], r(p[1] + 0.012), p[2]]}
    a = 0.4 + k * 0.5
    acts += [{"do": "show", "part": i, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": i, "axis": "y", "turns": 4, "advance": -0.012, "t": [r(a), r(a + 0.8)]},
             {"do": "highlight", "part": i, "t": [r(a), r(a + 0.9)]}]
acts.append(tool("screwdriver-cross", [0.15, 0.22, 0.25], [0.3, r(0.4 + 4 * 0.5 + 0.6)], tilt=-20))
steps.append({"id": "paso-7", "duration": r(0.4 + 4 * 0.5 + 1.0), "camera": "top", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "top", "qty": 1}, {"part": "show-bolt", "qty": 4}]})
DONE += BT

# --- 8 una espiga en el canto de arriba de cada travesaño (el conjunto, levantado)
DT = pick("dt-")
st = build(BASE, DONE); st.update(INV); st.update(LIFT); acts = []
for k, i in enumerate(DT):
    s_, a_ = insert_from(i, "y", 0.04, 0.4 + k * 0.6, 0.5); st.update(s_); acts += a_
steps.append({"id": "paso-8", "duration": 2.2, "camera": "inv-low", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-dw", "qty": 2}]})
DONE += DT

# --- 9 el conjunto baja sobre el tablero y cuatro excéntricas largas en los travesaños
CL = pick("cl-")
st = build(BASE + ["top"], DONE); st.update(INV); st.update(LIFT); acts = []
acts.append({"do": "move", "part": "base", "to": [0, 0, 0], "t": [0.3, 1.6], "ease": "inOut"})
for k, i in enumerate(CL):
    p = find(i)["pos"]; e = -1 if "-l" in i else 1
    st[i] = {"visible": True, "pos": [r(p[0] - e * 0.03), p[1], p[2]]}
    a = 1.9 + k * 0.45
    acts += [{"do": "insert", "part": i, "to": p, "t": [r(a), r(a + 0.4)]},
             {"do": "screw", "part": i, "axis": "x", "turns": 0.5, "t": [r(a + 0.45), r(a + 0.85)]},
             {"do": "highlight", "part": i, "t": [r(a), r(a + 0.9)]}]
acts.append(tool("screwdriver-flat", [0.12, 0.4, 0.3], [1.8, None], tilt=160, size=0.16))
steps.append({"id": "paso-9", "duration": r(1.9 + 4 * 0.45 + 1.0), "camera": "inv", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-caml", "qty": 4}],
    "zoom": [{"in": "cl-r1", "at": [0, 0, 0], "radius": 0.032, "t": [2.6, 4.7], "view": [1, 0.1, -0.4]}]})
DONE += CL

# --- 10 seis pernos largos: cuatro por los travesaños y dos por el estante y la trasera, hasta el tablero
LB = pick("lb-") + pick("lm-")
st = build(BASE + ["top"], DONE); st.update(INV); acts = []
for k, i in enumerate(LB):
    p = find(i)["pos"]
    st[i] = {"visible": False, "pos": [p[0], r(p[1] - 0.06), p[2]]}
    a = 0.4 + k * 0.45
    acts += [{"do": "show", "part": i, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": i, "axis": "y", "turns": 6, "advance": 0.06, "t": [r(a), r(a + 0.9)]},
             {"do": "highlight", "part": i, "t": [r(a), r(a + 1.0)]}]
acts.append(tool("allen-z", [0.1, 0.85, 0.3], [0.3, None], size=0.14))
steps.append({"id": "paso-10", "duration": r(0.4 + 6 * 0.45 + 1.1), "camera": "inv", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-lb", "qty": 6}, {"part": "show-key", "qty": 1}],
    "zoom": [{"in": "frame-l-bar", "at": [0, r(-CBH / 2), LBZ[0]], "radius": 0.035, "t": [0.3, 2.2], "view": [0.25, -1, 0.3]}]})
DONE += LB

# --- 11 riostras: el ojo contra el cruce de cada pata, perno por dentro y tuerca de manguito por fuera
BB, BN = pick("bb-"), pick("bn-")
st = build(BASE + ["top"], DONE); st.update(INV); acts = []
for k, s in enumerate(("l", "r")):
    a = 0.3 + k * 2.0; e = -1 if s == "l" else 1
    s_, a_ = insert_from(f"br-{s}", "x", -e * 0.12, a, 0.7); st.update(s_); acts += a_
    i = f"bb-{s}"; p = find(i)["pos"]
    st[i] = {"visible": False, "pos": [r(p[0] - e * 0.05), p[1], p[2]]}
    acts += [{"do": "show", "part": i, "t": [r(a + 0.8), r(a + 0.85)]}, {"do": "insert", "part": i, "to": p, "t": [r(a + 0.8), r(a + 1.3)]},
             {"do": "highlight", "part": i, "t": [r(a + 0.7), r(a + 1.5)]}]
    i = f"bn-{s}"; p = find(i)["pos"]
    st[i] = {"visible": False, "pos": [r(p[0] + e * 0.04), p[1], p[2]]}
    acts += [{"do": "show", "part": i, "t": [r(a + 1.3), r(a + 1.35)]}, {"do": "insert", "part": i, "to": p, "t": [r(a + 1.3), r(a + 1.8)]},
             {"do": "highlight", "part": i, "t": [r(a + 1.2), r(a + 2.0)]}]
steps.append({"id": "paso-11", "duration": 4.8, "camera": "brace", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "br-l", "qty": 2}, {"part": "show-bb", "qty": 2}, {"part": "show-bn", "qty": 2}],
    "zoom": [{"in": "bb-r", "at": [0, 0, 0], "radius": 0.035, "t": [2.8, 4.8], "view": [1, 0.1, -0.35]}],
    "notes": [{"type": "info", "text": "notes.brace-loose"}]})
DONE += ["br-l", "br-r"] + BB + BN

# --- 12 la pletina de cada riostra, con dos tornillos bajo el estante
BS = pick("bs-")
st = build(BASE + ["top"], DONE); st.update(INV); acts = []
for k, i in enumerate(BS):
    p = find(i)["pos"]
    st[i] = {"visible": False, "pos": [p[0], r(p[1] - 0.012), p[2]]}
    a = 0.4 + k * 0.55
    acts += [{"do": "show", "part": i, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": i, "axis": "y", "turns": 4, "advance": 0.012, "t": [r(a), r(a + 0.8)]},
             {"do": "highlight", "part": i, "t": [r(a), r(a + 0.9)]}]
acts.append(tool("screwdriver-cross", [-0.1, 0.4, 0.35], [0.3, None], tilt=160))
steps.append({"id": "paso-12", "duration": r(0.4 + 4 * 0.55 + 1.0), "camera": "plates", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-bs", "qty": 4}],
    "zoom": [{"in": "bs-r1", "at": [0, 0, 0], "radius": 0.035, "t": [2.2, 3.6], "view": [0.2, -1, 0.3]}]})
DONE += BS

# --- 13 se aprieta el perno de cada cruce con las dos llaves (una por cada lado)
st = build(BASE + ["top"], DONE); st.update(INV); acts = []
for k, s in enumerate(("l", "r")):
    a = 0.4 + k * 1.6
    acts += [{"do": "screw", "part": f"bb-{s}", "axis": "x", "turns": 2, "t": [r(a), r(a + 1.2)]},
             {"do": "highlight", "part": [f"bb-{s}", f"bn-{s}"], "t": [r(a), r(a + 1.3)]}]
acts += [tool("allen-z", [-0.55, 0.38, 0.2], [0.3, None], size=0.13), tool("allen-z", [-0.2, 0.38, 0.2], [0.3, None], size=0.13, flip=True)]
steps.append({"id": "paso-13", "duration": 3.8, "camera": "brace", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-key", "qty": 1}, {"part": "show-key2", "qty": 1}],
    "zoom": [{"in": "bn-l", "at": [0, 0, 0], "radius": 0.03, "t": [0.4, 2.0], "view": [1, 0.1, -0.3]}]})

# --- 14 conteras en las cuatro patas y, entre dos, se le da la vuelta al escritorio
GL = pick("gl-")
st = build(BASE + ["top"], DONE); st.update(INV); acts = []
for k, i in enumerate(GL):
    s_, a_ = insert_from(i, "y", -0.04, 0.4 + k * 0.4, 0.4); st.update(s_); acts += a_
acts += people(-TW / 2, TW / 2, 0, 0.75, 2.2)
acts += [{"do": "lay", "part": "desk", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [2.6, 4.8]}, {"do": "hide", "part": "blanket", "t": [4.8, 5.0]}]
steps.append({"id": "paso-14", "duration": 5.4, "camera": "flip", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-gl", "qty": 4}]})
DONE += GL

END = build(BASE + ["top"], DONE)
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare"], "state": END, "actions": []})

product = {
    "id": "ikea-00591366", "added": "2026-12-13T20:12:02Z", "brand": "IKEA", "name": "BOLLPOJKE", "reference": "00591366", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/bollpojke-escritorio-pino-blanco-00591366/",
    "manual": "AA-2571590-4",
    "dimensions": {"width_cm": 90, "depth_cm": 55, "height_cm": 75},
    "assembly": {"people": 2, "wallFix": False, "tools": ["tools.screwdriver-flat", "tools.screwdriver"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.1, 3.7, 2.7], "target": [0.05, 0, 0.05]},
        "rail": {"pos": [0.3, 0.6, 0.9], "target": [0, 0, 0.1]},
        "shelf": {"pos": [0.5, 0.9, 1.2], "target": [0, 0.05, 0]},
        "frames": {"pos": [0, 1.9, 1.6], "target": [0, 0, 0]},
        "inv": {"pos": [1.7, 1.6, 2.3], "target": [0, 0.42, 0]},
        "inv-side": {"pos": [1.5, 1.0, 1.3], "target": [0.25, 0.3, -0.1]},
        "inv-low": {"pos": [1.9, 0.8, 2.4], "target": [0, 0.45, 0]},
        "top": {"pos": [0.6, 1.3, 1.2], "target": [0, 0, 0]},
        "brace": {"pos": [0.2, 0.9, 1.4], "target": [0, 0.35, 0]},
        "plates": {"pos": [0.4, 1.5, 1.0], "target": [0, 0.1, 0]},
        "flip": {"pos": [1.4, 1.4, 2.2], "target": [0, 0.4, 0]},
        "done": {"pos": [1.4, 1.1, 1.9], "target": [0, 0.4, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
widen(product["cameras"], ["flip"])
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
