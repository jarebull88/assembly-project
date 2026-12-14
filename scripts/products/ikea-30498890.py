"""Genera products/ikea-30498890/product.json (LACK mueble TV 120x35x36: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-30498890.py products/ikea-30498890/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2248458-3 (10 viñetas). Otro mueble que el LACK mueble TV de 90 cm: aquí hay una base (tablero con cuatro patas de 10 cm) y una caja
(tablero de arriba con dos laterales de 5,5 cm), unidas con cuatro tornillos largos 104323 (llave Allen 100092). Los laterales se fijan al
tablero de arriba con cuatro pernos 115312 y cuatro excéntricas 130620; dos escuadras de pared 115753 (tornillos 100372) sirven para fijarlo
a la pared con dos tornillos de pared, dos placas 103693 y dos tapas 115754.
Coordenadas: el mueble de pie, x a lo ancho, y arriba, z hacia delante (la pared en z = −0,175). Todo cuelga del grupo `tv`.
Las viñetas 3 a 7 lo montan boca abajo (el tablero de arriba abajo y la base arriba); al final se le da la vuelta.
"""
import json, math, re, sys
from flat_tools import tool, fit_tools
from sino import wall_screw_sino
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
W, D = 1.20, 0.35
LEG_H, AT, SIDE_H, BT, SW = 0.10, 0.05, 0.16, 0.05, 0.055     # patas, tablero de abajo, laterales, tablero de arriba, grosor de los laterales
H = LEG_H + AT + SIDE_H + BT                                   # 0,36
YA = LEG_H + AT / 2                                            # centro del tablero de abajo (con patas)
YS = LEG_H + AT + SIDE_H / 2                                   # centro de los laterales
YB = LEG_H + AT + SIDE_H + BT / 2                              # centro del tablero de arriba
Y_UNDER = LEG_H + AT + SIDE_H                                  # cara de abajo del tablero de arriba (0,31)
LX, LZ = 0.5725, 0.1475                                        # patas y laterales: centrados a 5,5 cm del borde, patas a 3 mm del canto
ZB = -D / 2
BX = 0.46                                                      # las dos escuadras de pared
CORNERS = {"1": (-1, 1), "2": (1, 1), "3": (1, -1), "4": (-1, -1)}

# base: tablero de abajo + patas + espigas + tornillos
legs = [node(f"leg-{k}", "group", [sx * LX, LEG_H, sz * LZ], children=[
            node(f"leg-{k}-body", "gen:box", [0, -LEG_H / 2, 0], params={"w": 0.05, "h": LEG_H, "d": 0.05}),
            node(f"dw-{k}", "lib:ikea-101343", [-sx * 0.012, 0, 0], visible=False)]) for k, (sx, sz) in CORNERS.items()]
leg_sc = [node(f"sl-{k}", "lib:ikea-104323", [sx * (LX + 0.012), LEG_H + AT, sz * LZ], visible=False) for k, (sx, sz) in CORNERS.items()]
side_sc = [node(f"sb-{k}", "lib:ikea-104323", [sx * LX, LEG_H, sz * 0.07], rot=[0, 0, 180], visible=False) for k, (sx, sz) in CORNERS.items()]
base = node("base", "group", children=[node("a-board", "gen:box", [0, YA, 0], params={"w": W, "h": AT, "d": D}), *legs, *leg_sc, *side_sc])

sides = []
for k, sx in (("l", -1), ("r", 1)):
    cams = [node(f"cm-{k}-{j}", "lib:ikea-130620", [-sx * (SW / 2), r(Y_UNDER - 0.034 - YS), z], rot=[0, 0, -90 * sx], visible=False) for j, z in ((1, -0.1), (2, 0.1))]
    sides.append(node(f"side-{k}", "group", [sx * LX, YS, 0], children=[node(f"side-{k}-body", "gen:box", params={"w": SW, "h": SIDE_H, "d": D})] + cams))

tkids = [node("top-board", "gen:box", params={"w": W, "h": BT, "d": D})]
tkids += [node(f"cb-{k}-{j}", "lib:ikea-115312", [sx * LX, -BT / 2, z], rot=[0, 0, 180], visible=False) for k, sx in (("l", -1), ("r", 1)) for j, z in ((1, -0.1), (2, 0.1))]
tkids += [node(f"wb-{k}", "lib:ikea-115753", [sx * BX, r(-BT / 2 - 0.002), ZB], rot=[0, 0, 90], visible=False) for k, sx in (("l", -1), ("r", 1))]
tkids += [node(f"wbs-{k}-{i+1}", "lib:ikea-100372", [r(sx * BX + dx), r(-BT / 2 - 0.002), r(ZB + 0.023)], rot=[0, 0, 180], visible=False)
          for k, sx in (("l", -1), ("r", 1)) for i, dx in enumerate((-0.018, 0.018))]
top = node("top", "group", [0, YB, 0], children=tkids)
tv = node("tv", "group", children=[base, *sides, top])

HOLE_Y = r(Y_UNDER - 0.002 - 0.021)
WALL_HW = []
for k, sx in (("l", -1), ("r", 1)):
    WALL_HW += [node(f"pl-{k}", "lib:ikea-103693", [sx * BX, HOLE_Y, r(ZB + 0.002)], visible=False),
                node(f"ws-{k}", "lib:wall-screw", [sx * BX, r(HOLE_Y + 0.005), r(ZB + 0.004)], rot=[90, 0, 0], visible=False),
                node(f"cov-{k}", "lib:ikea-115754", [sx * BX, r(Y_UNDER - 0.002), ZB], rot=[0, 0, 90], visible=False)]
SHOW = [
    ("show-dw", "lib:ikea-101343", [-0.62, 0.003, 0.55], [0, 0, 90]),
    ("show-sl", "lib:ikea-104323", [-0.52, 0.004, 0.55], [0, 0, 90]),
    ("show-cb", "lib:ikea-115312", [-0.43, 0.004, 0.55], [0, 0, 90]),
    ("show-cm", "lib:ikea-130620", [-0.33, 0.006, 0.55], [-90, 0, 0]),
    ("show-s2", "lib:ikea-100372", [-0.24, 0.004, 0.55], [0, 0, 90]),
    ("show-key", "lib:ikea-100092", [-0.12, 0.003, 0.55], [-90, 0, 0]),
    ("show-wb", "lib:ikea-115753", [0.0, 0.002, 0.55], [-90, 0, 0]),
    ("show-cv", "lib:ikea-115754", [0.12, 0.035, 0.55], [0, 0, 90]),
    ("show-pl", "lib:ikea-103693", [0.27, 0.002, 0.55], [-90, 0, 0]),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.1], params={"w": 2.0, "h": 0.002, "d": 1.4, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, r(ZB - 0.01)], params={"w": 3.0, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    tv, *WALL_HW,
    *[node(i, u, p, rot=rt, visible=False) for i, u, p, rt in SHOW],
]

# ---------------- utilidades ----------------
def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
def ids_of(nodes): return [n["id"] for n in nodes]
def walk(n):
    yield n
    for c in n.get("children", []): yield from walk(c)
DW = [f"dw-{k}" for k in CORNERS]; SL = [f"sl-{k}" for k in CORNERS]; SB = [f"sb-{k}" for k in CORNERS]; LG = [f"leg-{k}" for k in CORNERS]
CB = [n["id"] for n in tkids if n["id"].startswith("cb-")]; CM = [f"cm-{k}-{j}" for k in "lr" for j in (1, 2)]
WB = ["wb-l", "wb-r"]; WBS = [n["id"] for n in tkids if n["id"].startswith("wbs-")]
PL = ["pl-l", "pl-r"]; WS = ["ws-l", "ws-r"]; COV = ["cov-l", "cov-r"]; SIDES = ["side-l", "side-r"]
HW = DW + SL + SB + CB + CM + WB + WBS + PL + WS + COV
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
states = {"bare": {"nodes": {**vis(HW, False), **vis(["top"] + SIDES + ["base"], True)}}, "wall": {"nodes": {"wall": {"visible": True}}}}

def axis_of(id_):
    rot = (find(id_).get("rot")) or [0, 0, 0]
    v = [0.0, 1.0, 0.0]
    for ax, ang in zip("xyz"[::-1], rot[::-1]):
        a = math.radians(ang); c, s = math.cos(a), math.sin(a); x, y, z = v
        if ax == "x": v = [x, y * c - z * s, y * s + z * c]
        elif ax == "y": v = [x * c + z * s, y, -x * s + z * c]
        else: v = [x * c - y * s, x * s + y * c, z]
    k = max(range(3), key=lambda i: abs(v[i]))
    return "xyz"[k], (1 if v[k] > 0 else -1)

def screw_in(ids_, t0, gap=0.5, dist=0.012, turns=3, dur=0.7):
    """piezas que aparecen fuera de su agujero y entran girando"""
    st, acts = {}, []
    for k, i in enumerate(ids_):
        ax, sg = axis_of(i); p = find(i)["pos"]; q = list(p); q["xyz".index(ax)] = r(q["xyz".index(ax)] + sg * dist)
        st[i] = {"visible": False, "pos": q}
        a = t0 + k * gap
        acts += [{"do": "show", "part": i, "t": [r(a), r(a + 0.05)]},
                 {"do": "screw", "part": i, "axis": ax, "turns": turns, "advance": r(-sg * dist), "t": [r(a), r(a + dur)]},
                 {"do": "highlight", "part": i, "t": [r(a), r(a + dur + 0.1)]}]
    return st, acts

def drop_in(id_, dy, t0, dur=0.8):
    """una pieza o grupo llega desplazado `dy` metros en y (del mueble) y encaja"""
    p = list(find(id_).get("pos", [0, 0, 0])); q = list(p); q[1] = r(q[1] + dy)
    return {id_: {"visible": True, "pos": q}}, [{"do": "insert", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]}, {"do": "highlight", "part": id_, "t": [r(max(0, t0 - 0.2)), r(t0 + dur + 0.3)]}]

FLIPPED = {"tv": {"pos": [0, r(H + 0.002), 0], "rot": [180, 0, 0]}, "blanket": {"visible": True}}
UPRIGHT = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
pose = lambda p: {"tv": p, "blanket": {"visible": True}}
steps = []

# --- comprobar piezas
st = {"blanket": {"visible": True}, "tv": {"pos": [0, 0, 0]}, "top": {"pos": [-0.3, 0.027, -0.45]}, "a-board": {"pos": [-0.3, 0.027, 0.05]},
      "side-l": {"pos": [0.5, 0.0275, -0.4], "rot": [0, 0, 90]}, "side-r": {"pos": [0.5, 0.0275, -0.25], "rot": [0, 0, 90]}}
for i, k in enumerate(CORNERS):
    st[f"leg-{k}"] = {"visible": True, "pos": [0.55, 0.027, r(0.0 + 0.08 * i)], "rot": [0, 0, 90]}
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 9, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [{"do": "highlight", "part": ["top", "a-board"], "t": [0.3, 1.5]}, {"do": "highlight", "part": SIDES, "t": [1.5, 2.5]}, {"do": "highlight", "part": LG, "t": [2.5, 3.5]},
                {"do": "highlight", "part": [s[0] for s in SHOW[:6]], "t": [3.5, 5.0]}, {"do": "highlight", "part": [s[0] for s in SHOW[6:]], "t": [5.0, 6.3]}],
    "parts": [{"part": "top", "qty": 1}, {"part": "a-board", "qty": 1}, {"part": "side-l", "qty": 2}, {"part": "leg-1", "qty": 4}, {"part": "show-dw", "qty": 4},
              {"part": "show-sl", "qty": 8}, {"part": "show-cb", "qty": 4}, {"part": "show-cm", "qty": 4}, {"part": "show-s2", "qty": 4}, {"part": "show-key", "qty": 1},
              {"part": "show-wb", "qty": 2}, {"part": "show-cv", "qty": 2}, {"part": "show-pl", "qty": 2}],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

ONLY_BASE = ["top"] + SIDES            # en los pasos 1 y 2 solo se ve la base: el resto de piezas aún no
def hidden_for_base(): return {**vis(ONLY_BASE, False)}

# --- 1 una espiga en la parte de arriba de cada pata
st = pose(UPRIGHT); st.update(hidden_for_base()); st.update(vis(["a-board"], False)); st.update(vis(LG)); acts = []
for k, dw in enumerate(DW):
    p = find(dw, find(f"leg-{k+1}")["children"])["pos"]; a = 0.4 + k * 1.0
    st[dw] = {"visible": False, "pos": [p[0], r(p[1] + 0.05), p[2]]}
    acts += [{"do": "show", "part": dw, "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": dw, "to": p, "t": [r(a), r(a + 0.6)]}, {"do": "highlight", "part": dw, "t": [r(a), r(a + 0.8)]}]
steps.append({"id": "paso-1", "duration": 4.6, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-dw", "qty": 4}],
    "zoom": [{"in": "dw-1", "at": [0, 0, 0], "radius": 0.035, "t": [0.4, 2.4], "view": [-0.4, -0.5, -1]}]})
D1 = DW

# --- 2 el tablero de abajo baja sobre las patas y se atornilla con cuatro tornillos largos (llave Allen)
st = pose(UPRIGHT); st.update(hidden_for_base()); st.update(vis(LG)); st.update(vis(D1)); acts = []
s_, a_ = drop_in("a-board", 0.3, 0.3, 0.9); st.update(s_); acts += a_
s_, a_ = screw_in(SL, 1.5, gap=0.9, turns=6, dist=0.04, dur=0.8); st.update(s_); acts += a_
acts.append(tool("allen", [0.7, 0.45, 0.2], [1.4, None], tilt=-20, size=0.14))
steps.append({"id": "paso-2", "duration": 5.8, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-sl", "qty": 4}, {"part": "show-key", "qty": 1}],
    "zoom": [{"in": "sl-1", "at": [0, -0.01, 0], "radius": 0.04, "t": [1.5, 3.3], "view": [-0.4, -0.5, -1]}]})
D2 = D1 + ["a-board"] + SL

# --- 3 se pone boca abajo el tablero de arriba y se atornillan cuatro pernos
st = dict(FLIPPED); st.update(vis(["a-board"], False)); st.update(vis(LG, False)); st.update(vis(SIDES, False)); st.update(vis(["top"])); acts = []
s_, a_ = screw_in(CB, 0.4, gap=0.8, turns=5, dist=0.04, dur=0.7); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0.55, 0.7, 0.2], [0.3, None], tilt=-20, size=0.16))
steps.append({"id": "paso-3", "duration": 4.8, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-cb", "qty": 4}],
    "zoom": [{"in": "cb-l-1", "at": [0, -0.015, 0], "radius": 0.04, "t": [0.4, 2.0], "view": [-0.3, -0.7, -1]}]})
D3 = CB

# --- 4 los dos laterales bajan sobre los pernos
st = dict(FLIPPED); st.update(vis(["a-board"], False)); st.update(vis(LG, False)); st.update(vis(["top"])); st.update(vis(D3)); acts = []
for n, sd in enumerate(SIDES):
    s_, a_ = drop_in(sd, -0.25, 0.4 + n * 1.0, 0.9); st.update(s_); acts += a_
steps.append({"id": "paso-4", "duration": 3.6, "camera": "work", "use": ["bare"], "state": st, "actions": acts, "parts": [{"part": "side-l", "qty": 2}]})
D4 = D3 + SIDES

# --- 5 cuatro excéntricas, una en cada agujero de las caras de dentro de los laterales, y se giran con un destornillador plano
st = dict(FLIPPED); st.update(vis(["a-board"], False)); st.update(vis(LG, False)); st.update(vis(["top"])); st.update(vis(D4)); acts = []
s_, a_ = screw_in(CM, 0.4, gap=0.9, turns=1, dist=0.03, dur=0.8); st.update(s_); acts += a_
acts.append(tool("screwdriver-flat", [0.0, 0.55, 0.45], [0.4, None], tilt=-30, size=0.16))
steps.append({"id": "paso-5", "duration": 5.0, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-cm", "qty": 4}],
    "zoom": [{"in": "cm-l-1", "at": [0, 0, 0], "radius": 0.035, "t": [0.4, 2.0], "view": [-1, -0.3, -0.3]}]})
D5 = D4 + CM

# --- 6 las dos escuadras de pared bajo el tablero de arriba, cada una con dos tornillos
st = dict(FLIPPED); st.update(vis(["a-board"], False)); st.update(vis(LG, False)); st.update(vis(["top"])); st.update(vis(D5)); acts = []
for n, wb in enumerate(WB):
    a = 0.4 + n * 2.2
    p = list(find(wb, find("top")["children"])["pos"]); st[wb] = {"visible": False, "pos": [p[0], r(p[1] - 0.06), p[2]]}
    acts += [{"do": "show", "part": wb, "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": wb, "to": p, "t": [r(a), r(a + 0.6)]}, {"do": "highlight", "part": wb, "t": [r(a), r(a + 1.8)]}]
    s_, a_ = screw_in([f"wbs-{wb[-1]}-{i}" for i in (1, 2)], a + 0.7, gap=0.5); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0.2, 0.7, 0.0], [0.4, None], tilt=-20, size=0.16))
steps.append({"id": "paso-6", "duration": 5.2, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-wb", "qty": 2}, {"part": "show-s2", "qty": 4}],
    "zoom": [{"in": "wb-l", "at": [0, 0, 0.011], "radius": 0.04, "t": [0.4, 2.0], "view": [0.3, -0.7, -1]}]})
D6 = D5 + WB + WBS

# --- 7 la base (tablero de abajo con patas) boca abajo sobre los laterales, con cuatro tornillos largos
st = dict(FLIPPED); st.update(vis(["top"])); st.update(vis(D6)); acts = []
st.update({"base": {"visible": True, "pos": [0, r(-0.3), 0]}}); acts += [{"do": "insert", "part": "base", "to": [0, 0, 0], "t": [0.4, 1.4]}, {"do": "highlight", "part": "base", "t": [0.2, 1.8]}]
st.update(vis(["a-board"] + LG + DW + SL))
s_, a_ = screw_in(SB, 1.8, gap=0.8, turns=6, dist=0.04, dur=0.8); st.update(s_); acts += a_
acts.append(tool("allen", [0.7, 0.8, 0.2], [1.7, None], tilt=-20, size=0.14))
steps.append({"id": "paso-7", "duration": 6.2, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-sl", "qty": 4}, {"part": "show-key", "qty": 1}],
    "zoom": [{"in": "sb-1", "at": [0, 0.01, 0], "radius": 0.04, "t": [1.8, 4.0], "view": [0.4, -0.6, -1]}]})
D7 = D6 + ["a-board"] + LG + DW + SL + SB

# --- 8 (viñeta 8) de pie junto a la pared: se marcan con lápiz los agujeros de las escuadras
st = {**vis(D7)}; acts = [{"do": "lay", "part": "tv", "to": {"pos": [0, 0.2, -0.1], "rot": [45, 0, 0]}, "t": [0.0, 0.9], "ease": "linear"},
                           {"do": "lay", "part": "tv", "to": UPRIGHT, "t": [0.9, 1.8], "ease": "linear"}]
st["tv"] = FLIPPED["tv"]; st["blanket"] = {"visible": False}
for n, k in enumerate("lr"):
    sx = -1 if k == "l" else 1; a = 2.2 + n * 1.3
    acts += [tool("pencil", [r(sx * BX + 0.1), r(HOLE_Y - 0.03), r(ZB + 0.12)], [r(a), r(a + 1.1)], tilt=150, size=0.14),
             {"do": "click", "at": [sx * BX, HOLE_Y, r(ZB - 0.001)], "t": [r(a + 0.4), r(a + 1.1)]}]
steps.append({"id": "paso-8", "duration": 5.2, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.wall-fix"}]})

# --- 9 se aparta el mueble y se atornillan los dos tornillos de pared en las marcas
st = {**vis(D7)}; st["tv"] = {"pos": [0, 0, 0.6], "rot": [0, 0, 0]}; st["blanket"] = {"visible": False}; acts = []
for n, ws in enumerate(WS):
    p = find(ws)["pos"]; a = 0.4 + n * 1.3
    st[ws] = {"visible": False, "pos": [p[0], p[1], r(p[2] + 0.035)]}
    acts += [{"do": "show", "part": ws, "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": ws, "to": p, "t": [r(a), r(a + 0.9)]},
             {"do": "screw", "part": ws, "axis": "y", "turns": 4, "t": [r(a), r(a + 0.9)]}, {"do": "highlight", "part": ws, "t": [r(a), r(a + 1.0)]}]
acts.append(tool("screwdriver-flat", [0.0, 0.42, ZB + 0.15], [0.4, None], tilt=60, size=0.16))
steps.append({"id": "paso-9", "duration": 3.6, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})

# --- 10 el mueble vuelve, las placas cuelgan de los tornillos, se aprietan y se encajan las tapas
st = {**vis(D7 + WS)}; st["tv"] = {"pos": [0, 0, 0.6], "rot": [0, 0, 0]}; st["blanket"] = {"visible": False}
acts = [{"do": "move", "part": "tv", "to": [0, 0, 0], "t": [0.3, 1.5], "ease": "inOut"}]
for n, (pl, cv, ws) in enumerate(zip(PL, COV, WS)):
    pp = find(pl)["pos"]; a = 1.7 + n * 0.5
    st[pl] = {"visible": False, "pos": [pp[0], r(pp[1] + 0.005), r(pp[2] + 0.05)]}
    acts += [{"do": "show", "part": pl, "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": pl, "to": [pp[0], r(pp[1] + 0.005), pp[2]], "t": [r(a), r(a + 0.6)]},
             {"do": "move", "part": pl, "to": pp, "t": [r(a + 0.65), r(a + 1.0)]}, {"do": "highlight", "part": pl, "t": [r(a), r(a + 1.3)]}]
acts += [{"do": "screw", "part": ws, "axis": "y", "turns": 1, "t": [3.3, 3.9]} for ws in WS]
acts.append(tool("screwdriver-flat", [0.0, 0.42, ZB + 0.15], [3.2, 4.1], tilt=60, size=0.16))
for n, cv in enumerate(COV):
    cp = find(cv)["pos"]; a = 4.4 + n * 0.8
    st[cv] = {"visible": False, "pos": [cp[0], r(cp[1] - 0.03), r(cp[2] + 0.08)]}
    acts += [{"do": "show", "part": cv, "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": cv, "to": cp, "t": [r(a), r(a + 0.7)]}, {"do": "highlight", "part": cv, "t": [r(a - 0.1), r(a + 1.0)]}]
steps.append({"id": "paso-10", "duration": 7.0, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "show-pl", "qty": 2}, {"part": "show-cv", "qty": 2}],
    "zoom": [{"in": "pl-r", "at": [0, 0, 0.002], "radius": 0.04, "t": [1.7, 7.0], "view": [0.3, 0.3, -1]}]})

END = {"tv": UPRIGHT}; END.update(vis(D7 + WS + PL + COV))
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare", "wall"], "state": END, "actions": []})

product = {
    "id": "ikea-30498890", "added": "2026-12-14T18:30:00Z", "brand": "IKEA", "name": "LACK", "reference": "30498890", "category": "furniture",
    "media": {"photo": "photo.jpg", "dimensions": "dimensions.png"},
    "officialUrl": "https://www.ikea.com/es/es/p/lack-mueble-tv-blanco-30498890/",
    "variants": [{"reference": "20498937", "photo": "photo-negro-marron.jpg", "officialUrl": "https://www.ikea.com/es/es/p/lack-mueble-tv-negro-marron-20498937/"}],
    "manual": "AA-2248458-3",
    "dimensions": {"width_cm": 120, "depth_cm": 35, "height_cm": 36},
    "assembly": {"people": 1, "wallFix": True, "tools": ["tools.screwdriver", "tools.screwdriver-flat", "tools.pencil"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.1, 2.7, 1.7], "target": [0.05, 0, 0.1]},
        "work": {"pos": [1.35, 1.0, 1.5], "target": [0, 0.15, 0]},
        "wall": {"pos": [0.0, 0.85, 1.9], "target": [0, 0.28, -0.17]},
        "done": {"pos": [1.5, 0.8, 1.7], "target": [0, 0.17, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
wall_screw_sino(product["steps"], model, node)
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
