"""Genera products/ikea-50522040/product.json (BILLY librería 40x28x202: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-50522040.py products/ikea-50522040/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2287624-3 (12 viñetas). Como la de 80x202 pero de 40 cm de ancho (solo 6 tacos en el fondo, 2 en cada tablero fijo): un tablero fijo en medio (con sus 4 espigas, 4 pernos y 4 excéntricas), 18 tacos con pasador en el fondo (6 en cada tablero), 16 soportes y 4 baldas. Sale del generador de ikea-20522046. Dos laterales con filas de agujeros para baldas; entre ellos, el tablero de
arriba, el de abajo (con pernos 118331 y excéntricas 119081) y el zócalo (solo espigas 101351); el fondo de
cartón duro entra por la ranura de atrás y se sujeta abajo con seis tacos 151706 + pasadores 151705; dos escuadras
106989 a la pared; 8 soportes 131372 y 2 baldas sueltas.
Se monta tumbada sobre el lateral izquierdo (como las KALLAX estrechas) y después se pone de pie contra la pared.
Coordenadas: la librería de pie, x a lo ancho, y arriba, z hacia delante (trasera en z = −0,14).
Los herrajes van colgados de la tabla en la que se ponen (espigas y excéntricas en sus tableros, pernos en
los laterales), así que viajan con ella cuando la tabla se mueve.
"""
import json, re, sys
from flat_tools import tool, fit_tools, widen
from sino import cam_holes_sino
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
W, D, H, T = 0.40, 0.28, 2.02, 0.018
Y_MID = 1.0                                      # tablero fijo del medio (centro)
XS, XI = r(W / 2 - T / 2), r(W / 2 - T)          # eje y cara interior de los laterales
WB, DB = r(W - 2 * T), 0.27                      # tableros entre laterales (el fondo pasa por detrás)
ZB0 = r(D / 2 - DB / 2)                          # centro en z de los tableros (enrasados delante)
Y_TOP, Y_BOT = r(H - T / 2), 0.081               # tablero de arriba y de abajo (cara de arriba a 9 cm)
Y_PL, H_PL, Z_PL = 0.038, 0.068, r(D / 2 - 0.012 - T / 2)   # zócalo, metido 12 mm
BACK_T, BACK_Z = 0.003, -0.1315                  # fondo en la ranura, a 7 mm de la trasera
BACK_Y0, BACK_Y1 = 0.072, r(H - 0.025)
HOLE_SEGS = [(0.23, 19), (1.149, 24)]            # filas de agujeros para baldas: abajo y arriba del tablero del medio (14 cm sobre cada tablero fijo)
PITCH = 0.032
COLS = [0.098, -0.088]                           # columnas de agujeros: delante y detrás
PIN_R = 0.0046                                   # radio del disco del soporte 131372
SHELF_N = [5, 15]                                # agujero de cada balda (de abajo arriba)
PIN_Y = [r(y0 + n * PITCH) for y0, _ in HOLE_SEGS for n in SHELF_N]
SHELF_Y = [r(y + 0.0042 + T / 2) for y in PIN_Y] # la balda apoya en el cono del soporte
BZ = [0.06, -0.06]                               # pernos y excéntricas (z respecto al tablero)
DZ = [0.105, -0.105]                             # espigas de los tableros
CAM_IN = 0.034                                   # del lateral al centro de la excéntrica
Z_WALL = -0.143                                  # cara de la pared (3 mm de holgura tras la librería)
BRK_X = [-0.12, 0.12]
Y_ARM = r(H - T)                                 # el brazo de la escuadra toca el tablero de arriba por debajo
NOTCH = [0.07, 0.02]                             # rebaje de abajo atrás de los laterales para el rodapié (alto, fondo)

def box(id, pos, w, h, d, children=None, rot=None):
    return node(id, "group", pos, rot=rot, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d})] + (children or []))

# ---------------- herrajes colgados de sus tablas ----------------
def board_dowels(b, ends_y, ends_z, half):
    """2 espigas en cada testa (±x) del tablero `b`, a media testa"""
    return [node(f"dw-{b}-{'l' if ex < 0 else 'r'}{i+1}", "lib:ikea-101351", [ex * half, y, z], rot=[0, 0, 90])
            for ex in (-1, 1) for i, (y, z) in enumerate(zip(ends_y, ends_z))]

def board_cams(b, face):
    """excéntricas cerca de cada testa, en la cara de dentro (abajo en el tablero de arriba, arriba en el de abajo)"""
    out = []
    for ex in (-1, 1):
        for i, z in enumerate(BZ):
            if face < 0: rot = [180, 0, 0] if ex > 0 else [0, 0, 180]     # tapa hacia abajo, ventana hacia el lateral
            else: rot = None if ex > 0 else [0, 180, 0]
            out.append(node(f"cm-{b}-{'l' if ex < 0 else 'r'}{i+1}", "lib:ikea-119081", [ex * r(WB / 2 - CAM_IN), face * T / 2, z], rot=rot))
    return out

def side(s):
    sx = -1 if s == "l" else 1
    inner = -sx * 0.0092
    holes = [node(f"side-{s}-holes-{k}{g}", "gen:hole-row", [inner, y0, z], rot=[0, -90 * -sx, 0], params={"count": n, "pitch": PITCH, "r": 0.0025})
             for g, (y0, n) in enumerate(HOLE_SEGS) for k, z in (("f", COLS[0]), ("b", COLS[1]))]
    bolts = [node(f"bo-{s}-{b}{i+1}", "lib:ikea-118331", [-sx * T / 2, y, r(ZB0 + z)], rot=[0, 0, 90 * sx])
             for b, y in (("t", Y_TOP), ("m", Y_MID), ("b", Y_BOT)) for i, z in enumerate(BZ)]
    return node(f"side-{s}", "group", [sx * XS, 0, 0], children=[node(f"side-{s}-board", "gen:box", [0, H / 2, 0], params={"w": T, "h": H, "d": D, "notch": NOTCH})] + holes + bolts)

top = box("top", [0, Y_TOP, ZB0], WB, T, DB, board_dowels("top", [0, 0], DZ, WB / 2) + board_cams("top", -1))
mid = box("mid", [0, Y_MID, ZB0], WB, T, DB, board_dowels("mid", [0, 0], DZ, WB / 2) + board_cams("mid", 1))
bottom = box("bottom", [0, Y_BOT, ZB0], WB, T, DB, board_dowels("bottom", [0, 0], DZ, WB / 2) + board_cams("bottom", 1))
plinth = box("plinth", [0, Y_PL, Z_PL], WB, H_PL, T, board_dowels("plinth", [0.018, -0.018], [0, 0], WB / 2))
back = node("back", "group", [0, r((BACK_Y0 + BACK_Y1) / 2), BACK_Z], children=[node("back-board", "gen:box", params={"w": r(W - 0.016), "h": r(BACK_Y1 - BACK_Y0), "d": BACK_T}, material="soft")])
shelves = [box(f"s{k+1}", [0, SHELF_Y[k], ZB0], r(WB - 0.004), T, 0.26) for k in range(4)]

# soportes de balda: el vástago lateral entra en el agujero (hacia el lateral)
PINS = []
for k, y in enumerate(PIN_Y):
    for s, sx in (("l", -1), ("r", 1)):
        for c, z in zip("fb", COLS):
            PINS.append(node(f"pin-{k+1}{s}{c}", "lib:ikea-131372", [sx * r(XI - PIN_R), y, z], rot=None if sx > 0 else [0, 180, 0]))
PLUG_X = [-0.1, 0.1]
PLUG_Y = [Y_BOT, Y_MID, Y_TOP]                   # tres tableros, dos tacos en cada uno
PLUG_XY = [(x, y) for y in PLUG_Y for x in PLUG_X]
# tacos del fondo: atraviesan el cartón y entran en el canto de atrás del tablero de abajo
PLUGS = [node(f"plug-{i+1}", "lib:ikea-151706", [x, y, r(BACK_Z - BACK_T / 2)], rot=[-90, 0, 0]) for i, (x, y) in enumerate(PLUG_XY)]
PEGS = [node(f"peg-{i+1}", "lib:ikea-151705", [x, y, r(BACK_Z - BACK_T / 2 - 0.0016)], rot=[-90, 0, 0]) for i, (x, y) in enumerate(PLUG_XY)]
# fijación a la pared: escuadra con arandela y tornillo de pared en la aleta; arandela y tornillo 109041 por debajo del brazo
WALL_HW, ARM_HW = [], []
for i, x in enumerate(BRK_X):
    WALL_HW += [node(f"brk-{i+1}", "lib:ikea-106989", [x, Y_ARM, Z_WALL]),
                node(f"wwa-{i+1}", "lib:ikea-100823", [x, r(Y_ARM + 0.024), r(Z_WALL + 0.002)], rot=[90, 0, 0]),
                node(f"wsc-{i+1}", "lib:wall-screw", [x, r(Y_ARM + 0.024), r(Z_WALL + 0.0032)], rot=[90, 0, 0])]
    ARM_HW += [node(f"awa-{i+1}", "lib:ikea-100823", [x, r(Y_ARM - 0.002 - 0.0012), r(Z_WALL + 0.045)]),
               node(f"asc-{i+1}", "lib:ikea-109041", [x, r(Y_ARM - 0.002 - 0.0012), r(Z_WALL + 0.045)], rot=[180, 0, 0])]

billy_children = [side("l"), side("r"), top, mid, bottom, plinth, back, *shelves, *PINS, *PLUGS, *PEGS, *ARM_HW]
SHOW = [  # herrajes de muestra para comprobar la caja, a escala real
    ("show-dw", "lib:ikea-101351", [-0.42, 0.004, 0.95], [0, 0, 90]),
    ("show-bolt", "lib:ikea-118331", [-0.3, 0.006, 0.95], [0, 0, 90]),
    ("show-cam", "lib:ikea-119081", [-0.18, 0.012, 0.95], None),
    ("show-pin", "lib:ikea-131372", [-0.08, 0.0018, 0.95], None),
    ("show-plug", "lib:ikea-151706", [0.02, 0.005, 0.95], [0, 0, 90]),
    ("show-peg", "lib:ikea-151705", [0.11, 0.007, 0.95], [0, 0, 90]),
    ("show-asc", "lib:ikea-109041", [0.2, 0.0042, 0.95], [0, 0, 90]),
    ("show-wa", "lib:ikea-100823", [0.28, 0.0, 0.95], None),
    ("show-brk", "lib:ikea-106989", [0.4, 0.002, 0.95], [-90, 0, 0]),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.2], params={"w": 2.6, "h": 0.002, "d": 2.2, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, r(Z_WALL - 0.01)], params={"w": 3.0, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    node("billy", "group", children=billy_children),
    *WALL_HW,
    *[node(i, u, p, rot=rt, visible=False) for i, u, p, rt in SHOW],
]

# ---------------- visibilidad ----------------
def ids_of(nodes): return [n["id"] for n in nodes]
def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
def kids(b, prefix): return [n["id"] for n in find(b)["children"] if n["id"].startswith(prefix)]
DW = {b: kids(b, "dw-") for b in ("top", "mid", "bottom", "plinth")}
CM = {b: kids(b, "cm-") for b in ("top", "mid", "bottom")}
BO = {s: kids(f"side-{s}", "bo-") for s in ("l", "r")}
ALL_HW = sum(DW.values(), []) + sum(CM.values(), []) + sum(BO.values(), []) + ids_of(PINS + PLUGS + PEGS + WALL_HW + ARM_HW)
BOARDS = ["side-l", "side-r", "top", "mid", "bottom", "plinth", "back", "s1", "s2", "s3", "s4"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}

LYING = {"billy": {"pos": [r(H / 2), r(W / 2 + 0.002), 0], "rot": [0, 0, 90]}, "blanket": {"visible": True}}
states = {
    "bare": {"nodes": vis(ALL_HW, False)},
    "wall": {"nodes": {"wall": {"visible": True}}},
}
def build(boards, hw=()):
    st = {b: {"visible": b in boards} for b in BOARDS}
    st.update(vis(hw)); return st

def insert_from(id_, axis, dist, t0, dur=0.7, hl=True):
    """la pieza llega desde `dist` metros en su eje (en el marco de su padre) y encaja"""
    p = list(find(id_)["pos"]); q = list(p); q["xyz".index(axis)] = r(q["xyz".index(axis)] + dist)
    a = [{"do": "insert", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]}]
    if hl: a.append({"do": "highlight", "part": id_, "t": [r(max(0, t0 - 0.2)), r(t0 + dur + 0.3)]})
    return {id_: {"visible": True, "pos": q}}, a

steps = []
LY = ["bare"]

# --- comprobar piezas: todo tumbado sobre la manta
lie = lambda th: r(th / 2 + 0.002)
st = {"blanket": {"visible": True},
      "side-l": {"pos": [r(H / 2), lie(T), -0.58], "rot": [0, 0, 90]}, "side-r": {"pos": [r(H / 2), lie(T), -0.24], "rot": [0, 0, 90]},
      "top": {"pos": [0.4, lie(T), 0.12]}, "mid": {"pos": [1.3, lie(T), 0.12]}, "bottom": {"pos": [2.2, lie(T), 0.12]},
      "plinth": {"pos": [0.4, lie(T), 0.5], "rot": [90, 0, 0]},
      "s1": {"pos": [1.3, lie(T), 0.5]}, "s2": {"pos": [2.2, lie(T), 0.5]}, "s3": {"pos": [1.3, lie(T), 0.8]}, "s4": {"pos": [2.2, lie(T), 0.8]},
      "back": {"pos": [3.3, 0.0035, 0.1], "rot": [-90, 0, 0]}}
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 9, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": ["side-l", "side-r"], "t": [0.3, 1.3]},
        {"do": "highlight", "part": ["top", "mid", "bottom", "plinth"], "t": [1.3, 2.3]},
        {"do": "highlight", "part": ["s1", "s2", "s3", "s4", "back"], "t": [2.3, 3.3]},
        {"do": "highlight", "part": ["show-dw", "show-bolt", "show-cam", "show-pin"], "t": [3.5, 5.0]},
        {"do": "highlight", "part": ["show-plug", "show-peg", "show-asc", "show-wa", "show-brk"], "t": [5.0, 6.5]},
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("side-l", 2), ("top", 1), ("mid", 1), ("bottom", 1), ("plinth", 1), ("s1", 4), ("back", 1),
              ("show-bolt", 12), ("show-dw", 16), ("show-peg", 6), ("show-plug", 6), ("show-cam", 12), ("show-pin", 16), ("show-asc", 2), ("show-wa", 4), ("show-brk", 2)]],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 dieciséis espigas en las testas de los cuatro tableros, tumbados en la manta
LAYOUT1 = {"top": {"pos": [-0.5, lie(T), -0.3]}, "mid": {"pos": [0.5, lie(T), -0.3]}, "bottom": {"pos": [-0.5, lie(T), 0.5]}, "plinth": {"pos": [0.5, lie(T), 0.5], "rot": [90, 0, 0]}}
BOARDS1 = ("top", "mid", "bottom", "plinth")
st = build(list(BOARDS1)); st.update(LAYOUT1); st["blanket"] = {"visible": True}; acts = []
for k, b in enumerate(BOARDS1):
    for j, i in enumerate(DW[b]):
        ex = -1 if "-l" in i else 1
        s_, a_ = insert_from(i, "x", ex * 0.04, 0.4 + k * 0.9 + (j % 2) * 0.15, 0.5, hl=False); st.update(s_); acts += a_
    acts.append({"do": "highlight", "part": DW[b], "t": [r(0.3 + k * 0.9), r(1.1 + k * 0.9)]})
    p = LAYOUT1[b]["pos"]
    acts.append(tool("hammer", [r(p[0] + 0.24), 0.08, r(p[2] + 0.12)], [r(0.3 + k * 0.9), r(1.1 + k * 0.9)], tilt=-30))
steps.append({"id": "paso-1", "duration": 4.6, "camera": "dowels", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-dw", "qty": 16}]})

# --- 2 doce pernos en la cara de dentro de los dos laterales, tumbados
LAYOUT2 = {"side-l": {"pos": [r(H / 2), lie(T), -0.2], "rot": [0, 0, 90]}, "side-r": {"pos": [r(-H / 2), lie(T), 0.2], "rot": [0, 0, -90]}}
st = build(["side-l", "side-r"]); st.update(LAYOUT2); st["blanket"] = {"visible": True}; acts = []
order = BO["l"] + BO["r"]
for k, i in enumerate(order):
    n = find(i); sx = -1 if "-l-" in i else 1; p = n["pos"]
    st[i] = {"visible": False, "pos": [r(p[0] - sx * 0.012), p[1], p[2]]}
    a = 0.4 + k * 0.35
    acts += [{"do": "show", "part": i, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": i, "axis": "x", "turns": 4, "advance": r(sx * 0.012), "t": [r(a), r(a + 0.8)]},
             {"do": "highlight", "part": i, "t": [r(a), r(a + 0.9)]}]
acts.append(tool("screwdriver-cross", [0.25, 0.18, -0.1], [0.3, r(0.4 + 12 * 0.35 + 0.6)], tilt=-20))
steps.append({"id": "paso-2", "duration": r(0.4 + 12 * 0.35 + 1.0), "camera": "bolts", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-bolt", "qty": 12}]})
DONE = BO["l"] + BO["r"] + sum(DW.values(), [])

# --- 3 el tablero de abajo, el del medio y el zócalo sobre el lateral tumbado (espigas y pernos en sus agujeros)
st = build(["side-l", "bottom", "mid", "plinth"], DONE); st.update(LYING); acts = []
for k, b in enumerate(("bottom", "mid", "plinth")):
    s_, a_ = insert_from(b, "x", 0.14, 0.4 + k * 0.7, 1.0); st.update(s_); acts += a_
steps.append({"id": "paso-3", "duration": 3.6, "camera": "lying", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "bottom", "qty": 1}, {"part": "mid", "qty": 1}, {"part": "plinth", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.cam-holes"}]})
cam_holes_sino(steps[-1], model, node, "lib:ikea-119081", T)

def cams_seq(ids_, t0, tool_at):
    """las excéntricas entran en su agujero y giran media vuelta (destornillador plano dibujado al lado)"""
    st, acts = {}, []
    for j, i in enumerate(ids_):
        n = find(i); p = n["pos"]; up = 1 if p[1] > 0 else -1
        st[i] = {"visible": True, "pos": [p[0], r(p[1] + up * 0.03), p[2]]}
        a = t0 + j * 0.5
        acts += [{"do": "insert", "part": i, "to": p, "t": [r(a), r(a + 0.4)]},
                 {"do": "screw", "part": i, "axis": "y", "turns": 0.5, "t": [r(a + 0.45), r(a + 0.85)]}]
    acts.append({"do": "highlight", "part": list(ids_), "t": [r(t0), r(t0 + len(ids_) * 0.5 + 0.5)]})
    acts.append(tool("screwdriver-flat", tool_at, [r(t0 + 0.3), r(t0 + len(ids_) * 0.5 + 0.5)], tilt=160, size=0.16))
    return st, acts

# --- 4 cuatro excéntricas (tablero de abajo y del medio) del lado del lateral de abajo
CAMS_L = [i for b in ("mid", "bottom") for i in CM[b] if "-l" in i]
st = build(["side-l", "bottom", "mid", "plinth"], DONE); st.update(LYING)
s_, a_ = cams_seq(CAMS_L, 0.4, [0.17, 0.13, 0.22]); st.update(s_)
steps.append({"id": "paso-4", "duration": 3.4, "camera": "lying", "zoom": [{"in": "cm-mid-l1", "at": [0, 0, 0], "radius": 0.03, "view": [1, -0.45, -0.35]}], "use": LY, "state": st, "actions": a_,
    "parts": [{"part": "show-cam", "qty": 4}], "notes": [{"type": "info", "text": "notes.cams"}]})
DONE += CAMS_L

# --- 5 el tablero de arriba entra en sus espigas y se meten sus dos excéntricas
CAMS_T = [i for i in CM["top"] if "-l" in i]
st = build(["side-l", "bottom", "mid", "plinth", "top"], DONE); st.update(LYING)
s_, a_ = insert_from("top", "x", 0.14, 0.4, 1.0); st.update(s_)
s2, a2 = cams_seq(CAMS_T, 1.8, [-0.36, 0.13, 0.22]); st.update(s2)
steps.append({"id": "paso-5", "duration": 4.0, "camera": "lying", "use": LY, "state": st, "actions": a_ + a2,
    "parts": [{"part": "top", "qty": 1}, {"part": "show-cam", "qty": 2}]})
DONE += CAMS_T

# --- 6 el otro lateral encima
st = build(["side-l", "top", "mid", "bottom", "plinth", "side-r"], DONE); st.update(LYING)
s_, a_ = insert_from("side-r", "x", 0.2, 0.4, 1.4); st.update(s_)
steps.append({"id": "paso-6", "duration": 2.6, "camera": "lying", "use": LY, "state": st, "actions": a_,
    "parts": [{"part": "side-l", "qty": 1}]})

# --- 7 las seis excéntricas que faltan
CAMS_R = [i for b in ("top", "mid", "bottom") for i in CM[b] if "-r" in i]
st = build(["side-l", "top", "mid", "bottom", "plinth", "side-r"], DONE); st.update(LYING)
s_, a_ = cams_seq(CAMS_R, 0.4, [0.17, 0.4, 0.22]); st.update(s_)
steps.append({"id": "paso-7", "duration": 4.4, "camera": "lying", "zoom": [{"in": "cm-mid-r1", "at": [0, 0, 0], "radius": 0.03, "view": [1, 0.15, -0.6]}], "use": LY, "state": st, "actions": a_,
    "parts": [{"part": "show-cam", "qty": 6}]})
DONE += CAMS_R
FRAME = ["side-l", "top", "mid", "bottom", "plinth", "side-r"]

# --- 8 el fondo entra por la ranura, 6 tacos con su pasador (2 en cada tablero) y la librería se pone de pie
st = build(FRAME + ["back"], DONE); st.update(LYING); acts = []
s_, a_ = insert_from("back", "y", -0.6, 0.3, 1.6); st.update(s_); acts += a_
for k, (pl, pg) in enumerate(zip(ids_of(PLUGS), ids_of(PEGS))):
    s_, a_ = insert_from(pl, "z", -0.05, 2.2 + k * 0.1, 0.35); st.update(s_); acts += a_
    s_, a_ = insert_from(pg, "z", -0.05, 4.4 + k * 0.1, 0.35); st.update(s_); acts += a_
acts += [{"do": "lay", "part": "billy", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [7.0, 8.8]}, {"do": "hide", "part": "blanket", "t": [8.8, 9.0]}]
steps.append({"id": "paso-8", "duration": 9.6, "camera": "back", "use": LY, "state": st, "actions": acts,
    "parts": [{"part": "back", "qty": 1}, {"part": "show-plug", "qty": 6}, {"part": "show-peg", "qty": 6}],
    "zoom": [{"in": "plug-3", "at": [0, -0.002, 0], "radius": 0.035, "t": [2.0, 6.8], "view": [-0.3, 0.25, 1]}]})
DONE += ids_of(PLUGS + PEGS)
STAND = build(FRAME + ["back"], DONE)

# --- 8 contra la pared: marcar con lápiz donde irán las escuadras (bajo el tablero de arriba)
st = dict(STAND); acts = []
for k, x in enumerate(BRK_X):
    a = 0.5 + k * 1.0
    acts += [tool("pencil", [r(x + 0.05), r(Y_ARM - 0.045), r(Z_WALL + 0.06)], [r(a), r(a + 0.9)], tilt=150, size=0.14),
             {"do": "click", "at": [x, r(Y_ARM - 0.004), r(Z_WALL - 0.001)], "t": [r(a + 0.3), r(a + 0.9)]}]
steps.append({"id": "paso-9", "duration": 2.8, "camera": "mark", "use": ["bare", "wall"], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.wall-fix"}]})

# --- 9 se aparta la librería y se atornillan las escuadras a la pared (arandela y tornillo de pared)
st = dict(STAND); st["billy"] = {"pos": [0, 0, 0.7]}; acts = []
for k in range(2):
    a = 0.4 + k * 1.6
    s_, a_ = insert_from(f"brk-{k+1}", "z", 0.06, a, 0.5); st.update(s_); acts += a_
    s_, a_ = insert_from(f"wwa-{k+1}", "z", 0.04, a + 0.5, 0.3, hl=False); st.update(s_); acts += a_
    p = find(f"wsc-{k+1}")["pos"]
    st[f"wsc-{k+1}"] = {"visible": True, "pos": [p[0], p[1], r(p[2] + 0.035)]}
    acts += [{"do": "move", "part": f"wsc-{k+1}", "to": p, "t": [r(a + 0.8), r(a + 1.5)]},
             {"do": "screw", "part": f"wsc-{k+1}", "axis": "y", "turns": 4, "t": [r(a + 0.8), r(a + 1.5)]}]
acts.append(tool("screwdriver-flat", [r(BRK_X[0] + 0.25), r(Y_ARM + 0.04), r(Z_WALL + 0.1)], [0.9, None], tilt=60, size=0.16))
steps.append({"id": "paso-10", "duration": 4.0, "camera": "wall-br", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "show-brk", "qty": 2}, {"part": "show-wa", "qty": 2}],
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
WALL_DONE = ids_of(WALL_HW)

# --- 10 la librería vuelve a la pared: el brazo de cada escuadra entra bajo el tablero de arriba
st = dict(STAND); st.update(vis(WALL_DONE)); st["billy"] = {"pos": [0, 0, 0.7]}
acts = [{"do": "move", "part": "billy", "to": [0, 0, 0], "t": [0.4, 2.2], "ease": "inOut"}, {"do": "highlight", "part": ids_of(WALL_HW[0::3]), "t": [1.6, 3.0]}]
steps.append({"id": "paso-11", "duration": 3.2, "camera": "brackets", "use": ["bare", "wall"], "state": st, "actions": acts})

# --- 11 arandela y tornillo 109041 por debajo del brazo, hasta el tablero de arriba
st = dict(STAND); st.update(vis(WALL_DONE)); acts = []
for k in range(2):
    a = 0.4 + k * 1.5
    wa, sc = f"awa-{k+1}", f"asc-{k+1}"
    s_, a_ = insert_from(wa, "y", -0.03, a, 0.4, hl=False); st.update(s_); acts += a_
    p = find(sc)["pos"]
    st[sc] = {"visible": True, "pos": [p[0], r(p[1] - 0.025), p[2]]}
    acts += [{"do": "move", "part": sc, "to": p, "t": [r(a + 0.4), r(a + 1.3)]}, {"do": "screw", "part": sc, "axis": "y", "turns": 4, "t": [r(a + 0.4), r(a + 1.3)]},
             {"do": "highlight", "part": [wa, sc], "t": [r(a), r(a + 1.4)]}]
acts.append(tool("screwdriver-cross", [r(BRK_X[0] + 0.18), r(Y_ARM - 0.1), r(Z_WALL + 0.045)], [0.4, None], tilt=180, size=0.16))
steps.append({"id": "paso-12", "duration": 3.8, "camera": "arm", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "show-asc", "qty": 2}, {"part": "show-wa", "qty": 2}],
    "zoom": [{"in": "asc-2", "at": [0, -0.004, 0], "radius": 0.035, "t": [1.9, 3.8], "view": [-0.25, 0.75, -1]}]})
WALL_DONE += ids_of(ARM_HW)
FIXED = dict(STAND); FIXED.update(vis(WALL_DONE))

# --- 12 ocho soportes de balda en los agujeros de los laterales
st = dict(FIXED); acts = []
for k, n in enumerate(PINS):
    sx = 1 if n["pos"][0] > 0 else -1
    s_, a_ = insert_from(n["id"], "x", -sx * 0.03, 0.4 + k * 0.25, 0.4, hl=False); st.update(s_); acts += a_
acts.append({"do": "highlight", "part": ids_of(PINS), "t": [0.3, r(0.4 + 16 * 0.25 + 0.5)]})
steps.append({"id": "paso-13", "duration": r(0.4 + 16 * 0.25 + 1.0), "camera": "pins", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "show-pin", "qty": 16}],
    "zoom": [{"in": "pin-1rf", "at": [0.003, 0.002, 0], "radius": 0.022, "t": [0.6, 3.6], "view": [1, -0.35, -0.5]}]})

# --- 13 las dos baldas bajan sobre los soportes
st = dict(FIXED); st.update(vis(ids_of(PINS))); acts = []
for k in range(4):
    s_, a_ = insert_from(f"s{k+1}", "y", 0.12, 0.4 + k * 0.8, 0.9); st.update(s_); acts += a_
steps.append({"id": "paso-14", "duration": 4.8, "camera": "shelves", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "s1", "qty": 4}]})
END = dict(FIXED); END.update(vis(ids_of(PINS))); END.update({f"s{k+1}": {"visible": True} for k in range(4)})
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare"], "state": END, "actions": []})

product = {
    "id": "ikea-50522040", "added": "2026-12-13T12:57:39Z", "brand": "IKEA", "name": "BILLY", "reference": "50522040", "category": "storage",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/billy-libreria-blanco-50522040/",
    # otras referencias con el mismo manual (solo cambia el acabado); el 3D sigue blanco
    "variants": [
        {"reference": "40594928", "photo": "photo-azul.webp", "officialUrl": "https://www.ikea.com/es/es/p/billy-libreria-azul-40594928/"},
        {"reference": "60477382", "photo": "photo-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/billy-libreria-efecto-roble-60477382/"},
        {"reference": "80508641", "photo": "photo-nogal.webp", "officialUrl": "https://www.ikea.com/es/es/p/billy-libreria-marron-efecto-nogal-80508641/"},
        {"reference": "70477334", "photo": "photo-negro-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/billy-libreria-negro-efecto-roble-70477334/"},
    ],
    "manual": "AA-2287624-3",
    "dimensions": {"width_cm": 40, "depth_cm": 28, "height_cm": 202},
    "assembly": {"people": 1, "wallFix": True, "tools": ["tools.screwdriver-flat", "tools.screwdriver", "tools.pencil", "tools.hammer"], "difficulty": 3},
    "model": model,
    "cameras": {
        "parts": {"pos": [1.6, 5.2, 4.4], "target": [1.6, 0, 0.1]},
        "dowels": {"pos": [0.0, 2.4, 2.1], "target": [0.0, 0, 0.1]},
        "bolts": {"pos": [0, 3.4, 2.4], "target": [0, 0, 0]},
        "lying": {"pos": [2.4, 2.8, 3.6], "target": [0, 0.4, 0]},
        "back": {"pos": [2.4, 2.6, -3.8], "target": [0, 0.3, 0]},
        "mark": {"pos": [0.5, 2.1, 1.9], "target": [0, 1.96, -0.13]},
        "brackets": {"pos": [1.4, 2.5, 2.4], "target": [0, 1.95, -0.1]},
        "wall-br": {"pos": [0.4, 2.3, 0.75], "target": [0, 2.02, -0.14]},
        "arm": {"pos": [0.8, 1.8, 0.8], "target": [0.3, 1.98, -0.1]},
        "pins": {"pos": [1.0, 1.5, 3.4], "target": [0, 1.0, 0]},
        "shelves": {"pos": [1.6, 1.7, 3.8], "target": [0, 1.0, 0]},
        "done": {"pos": [3.0, 2.0, 5.2], "target": [0, 1.0, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
