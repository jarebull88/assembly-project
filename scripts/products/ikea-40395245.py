"""Genera products/ikea-40395245/product.json (NEIDEN estructura de cama 90x200, pino: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-40395245.py products/ikea-40395245/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2044866-4 (14 pasos). Es la NEIDEN de 140 cm en versión de 90 cm, sin larguero del medio: cabecero (dos postes de 65 cm con
un taco abajo, travesaño de arriba de dos tablas encoladas en escalón con 2 espigas y 2 tornillos 100217, y el travesaño de abajo)
y pies (dos patas de 30 cm y su travesaño) montados tumbados con espigas y 12 tornillos 128745; luego, con el cabecero de pie,
los dos largueros (dos tablas en escalón: el de dentro aguanta el somier) con un perno 120209 y una tuerca de barril 100514 en
cada esquina; 4 tornillos 100217 en las esquinas; un único travesaño corto con una escuadra 10036350 en cada punta (tornillo
146899) que se cuelga de los escalones (2 tornillos 109594 por escuadra); y 4 espigas 101357 para el somier enrollable.
Coordenadas: x a lo ancho (94 cm), y arriba, z a lo largo (cabecero en −z); origen en el suelo, en el centro. Medidas del plano
(205 × 94, cabecero 65, pies 30, 20 cm libres debajo); secciones de las tablas, a ojo.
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
W, L = 0.94, 2.05
PT, PD = 0.022, 0.056                 # poste: tabla de 2,2 (x) × 5,6 (z)
PX = W / 2 - PT / 2                   # centro de la tabla del poste
BX = W / 2 - PT - PT / 2              # centro del taco (por dentro del poste)
HZ, FZ = -L / 2 + PD / 2, L / 2 - PD / 2
RL = W - 2 * PT                       # travesaños entre postes
Y0, Y1 = 0.20, 0.30                   # tabla de fuera de travesaños y largueros
RT = 0.022
IN0, IN1 = 0.15, 0.25                 # tabla de dentro: la misma, encolada y bajada media altura (el escalón aguanta el somier)
LEDGE = (IN0, IN1)
SRX = BX                              # largueros: la tabla de fuera por dentro de los postes, encima del taco
ZO, ZI = HZ - RT / 2, HZ + RT / 2      # travesaños del cabecero: tabla de fuera (atrás) y de dentro
SRZ = HZ + RT                         # cara de dentro de los travesaños (−0,975)
SRL = 2 * abs(SRZ)
LGX = SRX - RT                        # centro de la tabla de dentro de los largueros
TOP_A, TOP_B = (0.56, 0.65), (0.515, 0.605)   # travesaño de arriba: la de atrás arriba, la de delante media altura más abajo
SUP = (0.181, 0.226)                  # travesaño corto, colgado de las escuadras bajo el escalón
SUPX = LGX - RT / 2                   # de una cara de dentro del escalón a la otra

def post(id_, s, zc, h, head):
    """poste (tabla + taco) con sus espigas y su tornillo; s = lado (−1 izquierda, +1 derecha)"""
    rz = 90 * s                             # tornillo del taco: vástago hacia fuera (−x a la izquierda)
    cut = [[r(-PD / 2), 0], [r(PD / 2), 0], [r(PD / 2), r(h - 0.045)], [0, h], [r(-PD / 2), h]]
    board = (node(f"{id_}-b", "gen:prism", [s * PX, 0, zc], params={"pts": cut, "w": PT}) if head
             else box(f"{id_}-b", [s * PX, h / 2, zc], PT, h, PD))
    kids = [board,
            box(f"{id_}-k", [s * BX, Y0 / 2, zc], PT, Y0, PD),
            *[node(f"{id_}-d{j}", "lib:ikea-101348", [s * (W / 2 - PT), y, zc], rot=[0, 0, 90]) for j, y in enumerate((0.05, 0.15))],
            node(f"{id_}-s", "lib:ikea-100217", [s * (W / 2 - 2 * PT), 0.1, zc], rot=[0, 0, rz])]
    yz = (((0.62, ZO), (0.545, ZI)) if head else ()) + ((0.27, ZO), (0.185, ZI))
    kids += [node(f"{id_}-w{j}", "lib:ikea-128745", [s * W / 2, y, z], rot=[0, 0, -rz]) for j, (y, z) in enumerate(yz)]
    return node(id_, "group", children=kids)

def end_rail(id_, zc, inner):
    """travesaño de dos tablas encoladas en escalón (la de dentro, media altura más abajo), con una espiga por tabla en
    cada punta y la espiga para el larguero en cada esquina (paso 8); inner = hacia dónde queda el centro de la cama"""
    zo, zi = zc - inner * RT / 2, zc + inner * RT / 2
    kids = [node(f"{id_}-r", "group", children=[box(f"{id_}-b", [0, (Y0 + Y1) / 2, zo], RL, Y1 - Y0, RT), box(f"{id_}-i", [0, (IN0 + IN1) / 2, zi], RL, IN1 - IN0, RT)])]
    kids += [node(f"{id_}-d{e}{j}", "lib:ikea-101357", [sx * (RL / 2 - 0.012), y, z], rot=[0, 0, 90]) for e, sx in (("l", -1), ("r", 1)) for j, (y, z) in enumerate(((0.25, zo), (0.2, zi)))]
    kids += [node(f"{id_}-c{e}", "lib:ikea-101357", [sx * SRX, 0.215, zi + inner * RT / 2], rot=[90, 0, 0]) for e, sx in (("l", -1), ("r", 1))]
    return node(id_, "group", children=kids)

ZA, ZB = ZO, ZI                       # las dos tablas del travesaño de arriba
TOPY = 0.582                          # altura donde se solapan (espigas y tornillos)
head = node("head", "group", children=[
    post("hp-l", -1, HZ, 0.65, True), post("hp-r", 1, HZ, 0.65, True),
    node("top", "group", children=[
        box("top-a", [0, sum(TOP_A) / 2, ZA], RL, TOP_A[1] - TOP_A[0], RT),
        *[node(f"top-d{j}", "lib:ikea-101348", [x, TOPY, ZA + RT / 2], rot=[90, 0, 0]) for j, x in enumerate((-0.3, 0.3))],
        node("top-b", "gen:box", [0, sum(TOP_B) / 2, ZB], params={"w": RL, "h": r(TOP_B[1] - TOP_B[0]), "d": RT}),
        # los tornillos van por detrás (la cara que queda contra la pared): delante no se ve ningún agujero
        *[node(f"top-s{j}", "lib:ikea-100217", [x, TOPY, ZA - RT / 2], rot=[-90, 0, 0]) for j, x in enumerate((-0.12, 0.12))],
        *[node(f"top-e{e}", "lib:ikea-101357", [sx * (RL / 2 - 0.012), 0.62, ZA], rot=[0, 0, 90]) for e, sx in (("l", -1), ("r", 1))]]),
    end_rail("hr", HZ, 1),
    # pernos de los largueros y del larguero del medio (por detrás del travesaño)
    *[node(f"hb-{e}", "lib:ikea-120209", [sx * SRX, 0.265, ZO - RT / 2], rot=[-90, 0, 0]) for e, sx in (("l", -1), ("r", 1))],
    # tornillos de las esquinas (paso 14): por dentro del larguero, al poste
    *[node(f"hk-{e}", "lib:ikea-100217", [sx * (SRX - RT / 2), 0.275, SRZ + 0.003], rot=[0, 0, 90 * sx]) for e, sx in (("l", -1), ("r", 1))],
])
foot = node("foot", "group", children=[
    post("fp-l", -1, FZ, 0.30, False), post("fp-r", 1, FZ, 0.30, False),
    end_rail("fr", FZ, -1),
    *[node(f"fb-{e}", "lib:ikea-120209", [sx * SRX, 0.265, FZ + RT], rot=[90, 0, 0]) for e, sx in (("l", -1), ("r", 1))],
    *[node(f"fk-{e}", "lib:ikea-100217", [sx * (SRX - RT / 2), 0.275, -SRZ - 0.003], rot=[0, 0, 90 * sx]) for e, sx in (("l", -1), ("r", 1))],
])
SLAT_Z = [r(-0.95 + k * 0.11875) for k in range(17)]
DOWEL_Z = (-0.85, 0.85)
def side_rail(e, sx):
    return node(f"sr-{e}", "group", children=[
        node(f"sr-{e}-r", "group", children=[box(f"sr-{e}-b", [sx * SRX, (Y0 + Y1) / 2, 0], RT, Y1 - Y0, SRL),
                                             box(f"sr-{e}-i", [sx * LGX, (IN0 + IN1) / 2, 0], RT, IN1 - IN0, SRL)]),
        *[node(f"sr-{e}-n{k}", "lib:ikea-100514", [sx * (SRX - RT / 2), 0.265, z], rot=[0, 0, -90 * sx]) for k, z in ((0, ZO - RT / 2 + 0.11), (1, -(ZO - RT / 2 + 0.11)))],
        *[node(f"sr-{e}-p{k}", "lib:ikea-101357", [sx * LGX, LEDGE[1], z]) for k, z in enumerate(DOWEL_Z)]])
def support():
    """travesaño corto con una escuadra en cada punta: la pestaña va debajo del travesaño con su tornillo 146899 y la pletina se
    cuelga por fuera, contra el escalón, con dos tornillos 109594"""
    kids = [box("sp-b", [0, sum(SUP) / 2, 0], 2 * SUPX, SUP[1] - SUP[0], RT)]
    for k, (x, ry, d) in enumerate(((-SUPX, 90, 1), (SUPX, -90, -1))):
        kids += [node(f"sp-q{k}", "lib:ikea-10036350", [x, SUP[1], 0], rot=[0, ry, 0]),
                 node(f"sp-t{k}", "lib:ikea-146899", [r(x + d * 0.012), SUP[1], 0]),
                 *[node(f"sp-v{k}{j}", "lib:ikea-109594", [x, r(SUP[1] + 0.013), z], rot=[0, 0, -90 * d]) for j, z in enumerate((-0.024, 0.024))]]
    return node("sp", "group", children=kids)
slats = node("slats", "group", visible=False, children=[box(f"sl-{k}", [0, 0.255, z], 2 * (SRX - RT / 2), 0.01, 0.065) for k, z in enumerate(SLAT_Z)])

model = [
    node("blanket", "gen:box", [0, 0.001, 0.15], params={"w": 2.8, "h": 0.002, "d": 3.2, "outline": False}, material="soft", visible=False),
    head, foot, side_rail("l", -1), side_rail("r", 1), support(), slats,
    node("show-zkey", "lib:ikea-100001", [0.75, 0.004, 1.3], rot=[90, 0, 0], visible=False),
    node("show-key", "lib:ikea-100092", [0.85, 0.0024, 1.45], rot=[-90, 0, 0], visible=False),
    node("show-handle", "lib:ikea-121030", [0.95, 0.006, 1.45], rot=[0, 90, 0], visible=False),
]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
P = lambda id_: find(id_)["pos"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
def merge(st, d):
    """añade al estado sin borrar lo que ya tiene cada pieza (posición, giro)"""
    for k, v in d.items(): st[k] = {**st.get(k, {}), **v}
def ids(pred):
    out = []
    def walk(n):
        if pred(n): out.append(n["id"])
        for c in n.get("children", []): walk(c)
    for n in model: walk(n)
    return out
HW = ids(lambda n: n["use"].startswith("lib:ikea-") and not n["id"].startswith("show-"))
states = {"bare": {"nodes": vis(HW, False)}}

def shank(id_):
    rot = find(id_).get("rot") or [0, 0, 0]
    if rot[2]: th = math.radians(rot[2]); return (math.sin(th), -math.cos(th), 0.0)
    if rot[0]: th = math.radians(rot[0]); return (0.0, -math.cos(th), -math.sin(th))
    return (0.0, -1.0, 0.0)
def screw_in(id_, t0, dur=0.8, turns=4, dist=0.04, light=True):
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
steps = []
def step(id_, dur, cam, st, acts, parts=None, zoom=None, notes=None):
    s = {"id": id_, "duration": r(dur), "camera": cam, "use": ["bare"], "state": st, "actions": acts}
    if parts: s["parts"] = parts
    if zoom: s["zoom"] = zoom
    if notes: s["notes"] = notes
    steps.append(s); return s

# ---------------- poses ----------------
HEAD_LYING = {"pos": [0, r(-HZ + PD / 2 + 0.002), -0.25], "rot": [-90, 0, 0]}      # cabecero tumbado, la cara de dentro arriba
FOOT_LYING = {"pos": [0, r(FZ + PD / 2 + 0.002), 0.35], "rot": [90, 0, 0]}
FOOT_AWAY = {"pos": [0, r(FZ + PD / 2 + 0.002), 1.25], "rot": [90, 0, 0]}
UP = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
POSTS_H, POSTS_F = ["hp-l", "hp-r"], ["fp-l", "fp-r"]
OUT = 0.3                                   # postes apartados mientras se preparan las tablas

GROUPS = ["head", "foot", "sr-l", "sr-r", "sp"]
def lying(**extra):
    st = {"blanket": {"visible": True}, "head": dict(HEAD_LYING), "foot": dict(FOOT_LYING)}
    merge(st, vis(["sr-l", "sr-r", "sp"], False))
    for p in POSTS_H + POSTS_F: st[p] = {"pos": [r((-1 if p.endswith("l") else 1) * OUT), 0, 0]}
    merge(st, extra); return st

# --- comprobar piezas
st = lying(**vis(["sr-l", "sr-r", "sp", "show-zkey", "show-key", "show-handle"]))
st["sr-l"] = {"pos": [r(1.15 + 0.25), r(SRX + RT / 2 + 0.002), 0.15], "rot": [0, 0, 90]}       # tumbados, el escalón arriba
st["sr-r"] = {"pos": [r(1.32 - 0.25), r(SRX + RT / 2 + 0.002), 0.15], "rot": [0, 0, -90]}
st["sp"] = {"pos": [-0.15, r(-SUP[0] + 0.002), 1.15]}
step("piezas", 9, "parts", st,
     [{"do": "highlight", "part": ["head", "foot"], "t": [0.3, 1.6]}, {"do": "highlight", "part": ["sr-l", "sr-r"], "t": [1.6, 2.8]},
      {"do": "highlight", "part": "sp", "t": [2.8, 3.8]}, {"do": "highlight", "part": ["show-zkey", "show-key", "show-handle"], "t": [3.8, 4.8]}],
     parts=[{"part": "hp-l-b", "qty": 2}, {"part": "fp-l-b", "qty": 2}, {"part": "hp-l-k", "qty": 4}, {"part": "top-a", "qty": 1}, {"part": "top-b", "qty": 1},
            {"part": "hr-r", "qty": 1}, {"part": "fr-r", "qty": 1}, {"part": "sr-l-r", "qty": 2}, {"part": "sp-b", "qty": 1},
            {"part": "hb-l", "qty": 4}, {"part": "hp-l-w0", "qty": 12}, {"part": "top-s0", "qty": 10},
            {"part": "sr-l-n0", "qty": 4}, {"part": "hr-dl0", "qty": 18}, {"part": "top-d0", "qty": 10},
            {"part": "sp-q0", "qty": 2}, {"part": "sp-t0", "qty": 2}, {"part": "sp-v00", "qty": 4},
            {"part": "show-zkey", "qty": 1}, {"part": "show-key", "qty": 1}, {"part": "show-handle", "qty": 1}],
     notes=[{"type": "info", "text": "notes.need-tools"}, {"type": "info", "text": "notes.no-slats"}])
steps[-1]["inventory"] = True

ALL_H = ["top", "hr", *POSTS_H]; ALL_F = ["fr", *POSTS_F]
def only(shown):
    """tumbados, con solo las piezas de `shown` a la vista"""
    st = lying(); merge(st, vis([p for p in ALL_H + ALL_F if p not in shown], False)); merge(st, vis(shown))
    return st
# --- 1-3 el travesaño de arriba se monta del revés (la cara de atrás arriba) y al final se le da la vuelta
TOP_FLIP = {"pos": [0, r(2 * (TOP_B[0] + TOP_A[1]) / 2), r(2 * HZ)], "rot": [180, 0, 0]}
TOP_UP = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
st = only(["top"]); merge(st, vis(["top-a"], False)); st["top"] = dict(TOP_FLIP)
s_, a_ = run(["top-d0", "top-d1"], 0.4, 0.6, turns=0, dist=-0.05); st.update(s_)
step("paso-1", 2.6, "top", st, a_, parts=[{"part": "top-b", "qty": 1}, {"part": "top-d0", "qty": 2}],
     zoom=[{"in": "top-d0", "at": [0, 0, 0], "radius": 0.03, "t": [0.3, 1.8], "view": [0.4, -0.8, -0.4]}])
D1 = ["top-d0", "top-d1"]
# --- 2 la otra tabla encima, media altura desplazada (escalón)
st = only(["top"]); merge(st, vis(D1)); st["top"] = dict(TOP_FLIP); pa = P("top-a"); st["top-a"] = {"pos": [pa[0], pa[1], r(pa[2] - 0.12)]}
step("paso-2", 2.4, "top", st, [{"do": "move", "part": "top-a", "to": pa, "t": [0.4, 1.6]}, {"do": "highlight", "part": "top-a", "t": [0.4, 1.8]}],
     parts=[{"part": "top-a", "qty": 1}])
# --- 3 cuatro tornillos 100217 con la llave en Z, por la cara de atrás; se le da la vuelta
TS = ["top-s0", "top-s1"]
st = only(["top"]); merge(st, vis(D1)); st["top"] = dict(TOP_FLIP); s_, a_ = run(TS, 0.4, 0.6); st.update(s_)
a_ += [tool("allen-z", [0.1, 0.2, -0.75], [0.3, 3.0], size=0.16),
       {"do": "lay", "part": "top", "to": TOP_UP, "t": [3.4, 4.6]}, {"do": "highlight", "part": "top", "t": [3.4, 4.8]}]
step("paso-3", 5.4, "top", st, a_, parts=[{"part": "top-s0", "qty": 2}, {"part": "show-zkey", "qty": 1}],
     zoom=[{"in": "top-s1", "at": [0, -0.005, 0], "radius": 0.03, "t": [0.9, 3.0], "view": [0.4, -0.8, -0.4]}])
D3 = D1 + TS
# --- 4 diez espigas 101357 en las puntas de los travesaños
RD = ["top-el", "top-er"] + [f"{rr}-d{e}{j}" for rr in ("hr", "fr") for e in "lr" for j in (0, 1)]
st = only(["top", "hr", "fr"]); merge(st, vis(D3))
def dowel_in(i, t, **k):
    p = P(i); sx = -1 if "-dl" in i or i.endswith("l") or "-el" in i else 1
    if i.startswith("top-e"): sx = -1 if i.endswith("l") else 1
    return {i: {"visible": False, "pos": [r(p[0] + sx * 0.06), p[1], p[2]]}}, [
        {"do": "show", "part": i, "t": [r(t), r(t + 0.05)]}, {"do": "move", "part": i, "to": p, "t": [r(t), r(t + 0.5)]}, {"do": "highlight", "part": i, "t": [r(t), r(t + 0.6)]}]
acts = []
for k, i in enumerate(RD):
    s_, a_ = dowel_in(i, 0.3 + 0.25 * k); st.update(s_); acts += a_
step("paso-4", 3.4, "ends", st, acts, parts=[{"part": "hr-dl0", "qty": 10}],
     zoom=[{"in": "hr-dr0", "at": [0, 0, 0], "radius": 0.04, "t": [1.0, 3.4], "view": [-0.6, -0.6, 0.5]}])
D4 = D3 + RD
# --- 5 dos espigas 101348 en cada poste y pata
PD5 = [f"{p}-d{j}" for p in POSTS_H + POSTS_F for j in (0, 1)]
st = only(ALL_H + ALL_F); merge(st, vis(D4)); merge(st, vis([f"{p}-k" for p in POSTS_H + POSTS_F], False))
acts = []
for k, i in enumerate(PD5):
    p = P(i); sx = -1 if i[3] == "l" else 1
    st[i] = {"visible": False, "pos": [r(p[0] - sx * 0.05), p[1], p[2]]}
    acts += [{"do": "show", "part": i, "t": [r(0.3 + 0.2 * k), r(0.35 + 0.2 * k)]}, {"do": "move", "part": i, "to": p, "t": [r(0.3 + 0.2 * k), r(0.8 + 0.2 * k)]},
             {"do": "highlight", "part": i, "t": [r(0.3 + 0.2 * k), r(0.9 + 0.2 * k)]}]
step("paso-5", 2.4 + 0.2 * 8, "ends", st, acts, parts=[{"part": "top-d0", "qty": 8}])
D5 = D4 + PD5
# --- 6 el taco en cada poste, con un tornillo 100217
KS = [f"{p}-s" for p in POSTS_H + POSTS_F]; KB = [f"{p}-k" for p in POSTS_H + POSTS_F]
st = only(ALL_H + ALL_F); merge(st, vis(D5)); acts = []
for k, (b, sc) in enumerate(zip(KB, KS)):
    p = P(b); sx = -1 if b[3] == "l" else 1; t = 0.3 + 0.9 * k
    st[b] = {"pos": [r(p[0] - sx * 0.08), p[1], p[2]]}
    acts += [{"do": "move", "part": b, "to": p, "t": [r(t), r(t + 0.5)]}, {"do": "highlight", "part": b, "t": [r(t), r(t + 0.6)]}]
    s_, a_ = screw_in(sc, t + 0.5, dur=0.4, turns=3); st.update(s_); acts += a_
acts.append(tool("allen-z", [0.95, 0.2, 0.0], [0.3, None], size=0.16))
step("paso-6", 0.3 + 0.9 * 4 + 0.6, "ends", st, acts, parts=[{"part": "hp-l-k", "qty": 4}, {"part": "hp-l-s", "qty": 4}],
     zoom=[{"in": "hp-r-k", "at": [0, -0.05, 0], "radius": 0.06, "t": [1.2, 2.2], "view": [-0.5, -0.4, 0.8]}],
     notes=[{"type": "info", "text": "notes.flush"}])
D6 = D5 + KS
# --- 7 cabecero y pies: postes y patas contra los travesaños, con 12 tornillos 128745
WS = [f"{p}-w{j}" for p in POSTS_H for j in range(4)] + [f"{p}-w{j}" for p in POSTS_F for j in range(2)]
st = only(ALL_H + ALL_F); merge(st, vis(D6)); acts = []
for k, p in enumerate(POSTS_H + POSTS_F):
    t = 0.3 + 0.3 * k
    acts += [{"do": "move", "part": p, "to": [0, 0, 0], "t": [r(t), r(t + 0.8)]}, {"do": "highlight", "part": p, "t": [r(t), r(t + 1.0)]}]
s_, a_ = run(WS, 1.8, 0.3, dur=0.6, turns=4, dist=0.06); st.update(s_); acts += a_
acts.append(tool("allen", [-0.95, 0.25, -0.1], [1.7, None], size=0.14))
step("paso-7", 1.8 + 12 * 0.3 + 0.8, "ends", st, acts, parts=[{"part": "hp-l-w0", "qty": 12}, {"part": "show-key", "qty": 1}, {"part": "show-handle", "qty": 1}],
     zoom=[{"in": "hp-l-w2", "at": [0, -0.01, 0], "radius": 0.05, "t": [2.4, 5.0], "view": [0.8, -0.5, 0.3]}])
D7 = D6 + WS
def joined(**extra):
    st = lying(); merge(st, vis(ALL_H + ALL_F)); merge(st, vis(D7))
    for p in POSTS_H + POSTS_F: st[p] = {"pos": [0, 0, 0]}
    merge(st, extra); return st
# --- 8 una espiga 101357 en cada esquina, por dentro de los travesaños
CD = ["hr-cl", "hr-cr", "fr-cl", "fr-cr"]
st = joined(); acts = []
for k, i in enumerate(CD):
    p = P(i); dz = 0.05 if i.startswith("hr") else -0.05
    st[i] = {"visible": False, "pos": [p[0], p[1], r(p[2] + dz)]}
    acts += [{"do": "show", "part": i, "t": [r(0.3 + 0.4 * k), r(0.35 + 0.4 * k)]}, {"do": "move", "part": i, "to": p, "t": [r(0.3 + 0.4 * k), r(0.9 + 0.4 * k)]},
             {"do": "highlight", "part": i, "t": [r(0.3 + 0.4 * k), r(1.0 + 0.4 * k)]}]
step("paso-8", 2.6, "ends", st, acts, parts=[{"part": "hr-cl", "qty": 4}],
     zoom=[{"in": "hr-cr", "at": [0, 0, 0], "radius": 0.04, "t": [0.6, 2.6], "view": [-0.4, -0.8, 0.4]}])
D8 = D7 + CD

def bed(**extra):
    st = {"blanket": {"visible": True}, "head": dict(UP), "foot": dict(FOOT_AWAY)}
    merge(st, vis(GROUPS)); merge(st, vis(ALL_H + ALL_F)); merge(st, vis(D8)); merge(st, vis(["sp"], False))
    merge(st, extra); return st
def nut_in(i, t):
    """tuerca de barril: entra por su agujero desde la cara de dentro y se gira un poco con el destornillador plano"""
    st, acts = screw_in(i, t, dur=0.6, turns=0, dist=0.05)
    acts.append({"do": "screw", "part": i, "axis": "x", "turns": 0.25, "t": [r(t + 0.6), r(t + 0.9)]})
    return st, acts
# --- 9 con el cabecero de pie, los dos largueros: perno largo 120209 y tuerca de barril
st = bed(**vis(["foot"], False)); acts = []
for k, e in enumerate("lr"):
    st[f"sr-{e}"] = {"pos": [0, 0, 0.35]}
    acts += [{"do": "move", "part": f"sr-{e}", "to": [0, 0, 0], "t": [r(0.3 + 0.3 * k), r(1.3 + 0.3 * k)]}, {"do": "highlight", "part": f"sr-{e}", "t": [r(0.3 + 0.3 * k), r(1.5 + 0.3 * k)]}]
    s_, a_ = nut_in(f"sr-{e}-n0", 1.8 + 1.8 * k); st.update(s_); acts += a_
    s_, a_ = screw_in(f"hb-{e}", 2.8 + 1.8 * k, dur=0.8, turns=6, dist=0.14); st.update(s_); acts += a_
acts += [tool("screwdriver-flat", [0.35, 0.45, -0.6], [1.7, 3.0], size=0.18), tool("allen-z", [-0.35, 0.45, -1.2], [2.8, None], size=0.16)]
step("paso-9", 6.6, "head", st, acts, parts=[{"part": "sr-l-r", "qty": 2}, {"part": "hb-l", "qty": 2}, {"part": "sr-l-n0", "qty": 2}],
     zoom=[{"in": "sr-r-n0", "at": [0, 0, 0], "radius": 0.06, "t": [3.6, 6.6], "view": [0.5, -0.6, -0.5]}])
SIDE = ["sr-l-n0", "sr-r-n0", "hb-l", "hb-r"]
# --- 10 los pies: perno largo 120209 y tuerca en cada larguero
st = bed(**vis(SIDE)); st["foot"] = {"pos": [0, 0, 0.35], "rot": [0, 0, 0]}
acts = [{"do": "lay", "part": "foot", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [0.3, 1.5]}, {"do": "highlight", "part": "foot", "t": [0.3, 1.7]}]
for k, e in enumerate("lr"):
    s_, a_ = nut_in(f"sr-{e}-n1", 1.8 + 1.8 * k); st.update(s_); acts += a_
    s_, a_ = screw_in(f"fb-{e}", 2.8 + 1.8 * k, dur=0.8, turns=6, dist=0.14); st.update(s_); acts += a_
acts += [tool("screwdriver-flat", [0.35, 0.45, 0.6], [1.7, 3.0], size=0.18), tool("allen-z", [-0.35, 0.45, 1.2], [2.8, None], size=0.16)]
step("paso-10", 6.6, "foot", st, acts, parts=[{"part": "fb-l", "qty": 2}, {"part": "sr-l-n1", "qty": 2}],
     zoom=[{"in": "sr-r-n1", "at": [0, 0, 0], "radius": 0.06, "t": [3.6, 6.6], "view": [0.5, -0.6, 0.5]}])
FOOTB = ["sr-l-n1", "sr-r-n1", "fb-l", "fb-r"]
def done(**extra):
    st = bed(**extra); st["foot"] = dict(UP); return st
D10 = SIDE + FOOTB
# --- 11 cuatro tornillos 100217 en las esquinas, por dentro
CK = ["hk-l", "hk-r", "fk-l", "fk-r"]
st = done(**vis(D10)); s_, a_ = run(CK, 0.4, 0.9, dur=0.7, turns=4, dist=0.05); st.update(s_)
a_.append(tool("allen-z", [0, 0.5, 0], [0.3, None], size=0.16))
step("paso-11", 4.4, "frame", st, a_, parts=[{"part": "hk-l", "qty": 4}],
     zoom=[{"in": "hk-l", "at": [0, -0.01, 0], "radius": 0.05, "t": [0.4, 2.0], "view": [-0.6, -0.6, -0.4]}])
D11 = D10 + CK
# --- 12 una escuadra en cada punta del travesaño corto, con un tornillo 146899
SQ = ["sp-q0", "sp-q1"]; ST = ["sp-t0", "sp-t1"]
st = done(**vis(D11)); merge(st, vis(["sp"])); st["sp"] = {"pos": [-0.15, 0.0, 1.35]}; acts = []
for k, (q, t_) in enumerate(zip(SQ, ST)):
    t = 0.3 + 1.2 * k; p = P(q); st[q] = {"visible": False, "pos": [p[0], r(p[1] + 0.06), p[2]]}
    acts += [{"do": "show", "part": q, "t": [r(t), r(t + 0.05)]}, {"do": "move", "part": q, "to": p, "t": [r(t), r(t + 0.5)]}, {"do": "highlight", "part": q, "t": [r(t), r(t + 0.6)]}]
    s_, a_ = screw_in(t_, t + 0.5, dur=0.5, turns=3, dist=0.03); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0, 0.25, 1.45], [0.3, None], size=0.16))
step("paso-12", 3.6, "sup", st, acts, parts=[{"part": "sp-b", "qty": 1}, {"part": "sp-q0", "qty": 2}, {"part": "sp-t0", "qty": 2}],
     zoom=[{"in": "sp-q1", "at": [0, 0.008, 0.008], "radius": 0.03, "t": [1.6, 3.6], "view": [0.4, -0.7, -0.5]}])
D12 = D11 + SQ + ST
# --- 13 el travesaño corto se cuelga de los escalones de los largueros, con 4 tornillos 109594
SV = [f"sp-v{k}{j}" for k in (0, 1) for j in (0, 1)]
st = done(**vis(D12)); merge(st, vis(["sp"])); st["sp"] = {"pos": [0, 0.15, 0]}
acts = [{"do": "move", "part": "sp", "to": [0, 0, 0], "t": [0.3, 1.5]}, {"do": "highlight", "part": "sp", "t": [0.3, 1.7]}]
s_, a_ = run(SV, 2.0, 0.4, dur=0.5, turns=3, dist=0.03); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0, 0.6, 0.25], [1.9, None], size=0.16))
step("paso-13", 2.0 + 4 * 0.4 + 0.7, "frame", st, acts, parts=[{"part": "sp-b", "qty": 1}, {"part": "sp-v00", "qty": 4}],
     zoom=[{"in": "sp-q1", "at": [0, 0.01, 0], "radius": 0.07, "t": [2.0, 4.3], "view": [0.7, -0.5, -0.5]}])
D13 = D12 + SV
# --- 14 cuatro espigas 101357 en los escalones (para el somier enrollable) y el somier
LD = [f"sr-{e}-p{k}" for e in "lr" for k in range(2)]
st = done(**vis(D13)); merge(st, vis(["sp"])); acts = []
for k, i in enumerate(LD):
    p = P(i); st[i] = {"visible": False, "pos": [p[0], r(p[1] + 0.06), p[2]]}
    acts += [{"do": "show", "part": i, "t": [r(0.3 + 0.3 * k), r(0.35 + 0.3 * k)]}, {"do": "move", "part": i, "to": p, "t": [r(0.3 + 0.3 * k), r(0.9 + 0.3 * k)]},
             {"do": "highlight", "part": i, "t": [r(0.3 + 0.3 * k), r(1.0 + 0.3 * k)]}]
st["slats"] = {"visible": False, "pos": [0, 0.3, 0]}
acts += [{"do": "show", "part": "slats", "t": [2.3, 2.35]}, {"do": "move", "part": "slats", "to": [0, 0, 0], "t": [2.3, 3.6]}]
step("paso-14", 4.6, "frame", st, acts, parts=[{"part": "sr-l-p0", "qty": 4}],
     zoom=[{"in": "sr-r-p0", "at": [0, 0, 0], "radius": 0.04, "t": [0.3, 2.3], "view": [0.5, -0.7, -0.4]}],
     notes=[{"type": "info", "text": "notes.slats"}])
END = done(**vis(D13 + LD)); merge(END, vis(["sp"])); END["blanket"] = {"visible": False}
step("fin", 14, "done", END, [])

product = {
    "id": "ikea-40395245", "added": "2026-12-19T19:30:00Z", "brand": "IKEA", "name": "NEIDEN", "reference": "40395245", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/neiden-estructura-cama-pino-40395245/",
    "manual": "AA-2044866-4",
    "dimensions": {"width_cm": 94, "depth_cm": 205, "height_cm": 65},
    "assembly": {"people": 2, "wallFix": False, "tools": ["tools.screwdriver-flat", "tools.screwdriver-cross"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.3, 3.4, 3.6], "target": [0, 0, 0.45]},
        "top": {"pos": [0.4, 1.1, 0.7], "target": [0, 0, -0.75]},
        "ends": {"pos": [0.3, 2.3, 1.9], "target": [0, 0, 0.0]},
        "head": {"pos": [1.7, 1.5, 0.8], "target": [0, 0.25, -0.5]},
        "foot": {"pos": [1.7, 1.4, 2.3], "target": [0, 0.25, 0.5]},
        "sup": {"pos": [0.8, 1.2, 2.4], "target": [0, 0.1, 1.2]},
        "frame": {"pos": [1.6, 1.8, 2.0], "target": [0, 0.2, 0]},
        "done": {"pos": [1.9, 1.5, 2.4], "target": [0, 0.25, 0], "autoRotate": 10},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
