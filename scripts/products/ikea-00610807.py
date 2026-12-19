"""Genera products/ikea-00610807/product.json (KRONÖREN mesita de noche 39x32x55, pino: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-00610807.py products/ikea-00610807/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2590317-2 (18 pasos). Dos laterales iguales, cada uno con dos patas (pata delantera y trasera) y tres travesaños a lo largo
del fondo: el bajo (donde apoya la balda) y el del cajón (las guías por donde corre) por dentro de las patas, y el de arriba
(bajo el tablero) por fuera. Los laterales se montan tumbados sobre la manta: deslizadores en los pies, espigas en las patas,
travesaño bajo atornillado por encima, se da la vuelta, travesaño del cajón por debajo atornillado a través de la pata, travesaño
de arriba atornillado por encima; los 12 tornillos se dejan sin apretar y se aprietan todos al final (paso 8). Después, con la
mesa tumbada sobre su espalda, se unen los dos laterales con el travesaño trasero (espigas y un tornillo largo 100229 a cada lado),
se pone de pie, se atornillan el tablero y la balda, y el cajón se monta de pie sobre su trasera: laterales con espiga, trasera,
fondo deslizado por las ranuras y frente arriba; se mete en la mesa por delante.
Coordenadas: la mesa de pie, x a lo ancho, y arriba, z hacia delante. Medidas del plano; los gruesos de los travesaños, a ojo.
"""
import json, math, re, sys
from flat_tools import tool, fit_tools
from sino import flush_screw_sino, screw_choice_sino, loose_screw_sino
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
box = lambda id_, pos, w, h, d, **kw: node(id_, "gen:box", pos, params={"w": w, "h": h, "d": d}, **kw)

# ---------------- medidas ----------------
LEG, LH = 0.024, 0.532                  # patas de 2,4 cm, 53,2 cm de alto (más el tablero, 55)
LX, LZ = 0.14, 0.137                    # centro de las patas
H2 = LEG / 2
GD = 0.005                              # hondo de las muescas de las patas (cara de dentro) donde encajan el travesaño de abajo y la guía del cajón
LR = dict(t=0.015, h=0.043, d=0.30, y=0.1515)   # travesaño bajo (por dentro), de 13 a 17,3 cm del suelo (plano)
DB = dict(t=0.02, h=0.023, d=0.298, y=0.4615)   # travesaño del cajón (por dentro): entra en la ranura del lateral del cajón
TR = dict(t=0.015, h=0.032, d=0.30, y=0.516)    # travesaño de arriba (por fuera), bajo el tablero
CB = dict(w=round(2 * (LX - H2), 4), h=0.03, d=0.015, y=0.395)   # travesaño trasero, bajo el cajón
TOP = dict(w=0.39, h=0.018, d=0.32, y=0.541)
SHELF = dict(w=0.35, h=0.014, d=0.25, y=0.18)    # la balda sobresale de las patas a los lados (plano: 35 de ancho)
DR = dict(w=0.22, h=0.086, d=0.25, t=0.012, y=0.41)      # cajón 22 × 25 × 8,6
PROUD = 0.004                           # los 12 tornillos de los laterales se dejan 4 mm fuera hasta el paso 8
SIDES = {"l": 1, "r": -1}               # s = hacia dónde queda el interior de la mesa (en x local del lateral)
FB = {"f": 1, "b": -1}

def frame(sd):
    s = SIDES[sd]; kids = []
    for fb, sz in FB.items():
        z = sz * LZ
        kids.append(node(f"leg-{sd}{fb}", "gen:box", [0, LH / 2, z], params={"w": LEG, "h": LH, "d": LEG, "grooves": [
            [r(g["y"] - g["h"] / 2 - LH / 2), r(g["y"] + g["h"] / 2 - LH / 2), GD, s] for g in (LR, DB)]}))
        kids.append(node(f"gl-{sd}{fb}", "lib:ikea-112357", [0, 0, z]))
        for j, y in enumerate((0.14, 0.163)):            # dos espigas en la muesca baja de cada pata
            kids.append(node(f"dw-{sd}{fb}{j}", "lib:ikea-101343", [s * (H2 - GD), y, z], rot=[0, 0, 90]))
        kids.append(node(f"sl-{sd}{fb}", "lib:ikea-100295", [s * (H2 - GD + LR["t"]), LR["y"], z], rot=[0, 0, -90 * s]))   # por el travesaño bajo
        kids.append(node(f"sd-{sd}{fb}", "lib:ikea-100295", [-s * H2, DB["y"], z], rot=[0, 0, 90 * s]))               # por la pata, al del cajón
        kids.append(node(f"st-{sd}{fb}", "lib:ikea-100295", [-s * (H2 + TR["t"]), TR["y"], z], rot=[0, 0, 90 * s]))   # por el de arriba
    kids.append(node(f"lr-{sd}", "group", [s * (H2 - GD + LR["t"] / 2), LR["y"], 0], children=[
        box(f"lr-{sd}-b", None, LR["t"], LR["h"], LR["d"]), node(f"lr-{sd}-dw", "lib:ikea-101343", [0, LR["h"] / 2, 0])]))
    kids.append(box(f"db-{sd}", [s * (H2 - GD + DB["t"] / 2), DB["y"], 0], DB["t"], DB["h"], DB["d"]))
    kids.append(node(f"tr-{sd}", "group", [-s * (H2 + TR["t"] / 2), TR["y"], 0], children=[
        box(f"tr-{sd}-b", None, TR["t"], TR["h"], TR["d"]), node(f"tr-{sd}-dw", "lib:ikea-101343", [0, TR["h"] / 2, 0])]))
    return node(f"frame-{sd}", "group", [-s * LX, 0, 0], children=kids)

cbar = node("cbar", "group", [0, CB["y"], -LZ], children=[box("cbar-b", None, CB["w"], CB["h"], CB["d"])]
            + [node(f"cbd-{e}{j}", "lib:ikea-101343", [sx * CB["w"] / 2, dy, 0], rot=[0, 0, 90])
               for e, sx in (("l", -1), ("r", 1)) for j, dy in enumerate((-0.01, 0.01))])
scb = [node(f"scb-{e}", "lib:ikea-100229", [sx * (LX + H2), CB["y"], -LZ], rot=[0, 0, -90 * sx]) for e, sx in (("l", -1), ("r", 1))]
top = box("top", [0, TOP["y"], 0], TOP["w"], TOP["h"], TOP["d"])
stp = [node(f"stp-{e}{fb}", "lib:ikea-100295", [sx * LX, TOP["y"] + TOP["h"] / 2, sz * LZ]) for e, sx in (("l", -1), ("r", 1)) for fb, sz in FB.items()]
shelf = box("shelf", [0, SHELF["y"], 0], SHELF["w"], SHELF["h"], SHELF["d"])
LRX = LX - H2 + GD - LR["t"] / 2
ssh = [node(f"ssh-{e}{fb}", "lib:ikea-100295", [sx * LRX, SHELF["y"] + SHELF["h"] / 2, sz * 0.09]) for e, sx in (("l", -1), ("r", 1)) for fb, sz in FB.items()]
body = node("body", "group", children=[frame("l"), frame("r"), cbar, *scb, top, *stp, shelf, *ssh])

# cajón: origen en el centro de su fondo; frente hacia +z
DX = DR["w"] / 2 - DR["t"] / 2; DZ = DR["d"] / 2 - DR["t"] / 2; IW = DR["w"] - 2 * DR["t"]
dside = lambda e, sx: node(f"ds-{e}", "group", [sx * DX, 0, 0], children=[
    box(f"ds-{e}-b", [0, DR["h"] / 2, 0], DR["t"], DR["h"], DR["d"]),
    node(f"ds-{e}-g", "gen:box", [sx * (DR["t"] / 2 + 0.0002), DB["y"] - DR["y"], 0], params={"w": 0.0004, "h": 0.004, "d": DR["d"], "outline": False}, material="dark"),
    node(f"dd-{e}", "lib:ikea-101343", [-sx * DR["t"] / 2, DR["h"] / 2, 0], rot=[0, 0, 90])])
dscrews = [node(f"sk{fr}-{e}{j}", "lib:ikea-100295", [sx * DR["w"] / 2, y, fz * DZ], rot=[0, 0, -90 * sx])
           for fr, fz in (("b", -1), ("f", 1)) for e, sx in (("l", -1), ("r", 1)) for j, y in enumerate((0.022, 0.064))]
drawer = node("drawer", "group", [0, DR["y"], 0], children=[
    dside("l", -1), dside("r", 1),
    box("dback", [0, DR["h"] / 2, -DZ], IW, DR["h"], DR["t"]),
    box("dfront", [0, DR["h"] / 2, DZ], IW, DR["h"], DR["t"]),
    node("dbot", "gen:box", [0, 0.008, 0], params={"w": IW + 0.006, "h": 0.003, "d": DR["d"] - 0.018}, material="soft"),
    *dscrews])

model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.5, "h": 0.002, "d": 1.3, "outline": False}, material="soft", visible=False),
    body, drawer,
    node("show-key", "lib:ikea-100006", [0.0, 0.003, 0.55], [-90, 0, 0], visible=False),
]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
P = lambda id_: find(id_)["pos"]
def shank(id_):
    """dirección del vástago (local del padre) de un tornillo puesto con rot [0, 0, θ]"""
    th = math.radians((find(id_).get("rot") or [0, 0, 0])[2]); return (math.sin(th), -math.cos(th), 0.0)
def spin_axis(id_):
    """eje del giro de un tornillo: con rot [0, 0, ±90] el vástago queda en x (Rx se aplica el último)"""
    return "x" if (find(id_).get("rot") or [0, 0, 0])[2] else "y"
def back_off(id_, d):
    p, (dx, dy, dz) = P(id_), shank(id_); return [r(p[0] - dx * d), r(p[1] - dy * d), r(p[2] - dz * d)]

E = ("l", "r")
GL = [f"gl-{e}{f}" for e in E for f in FB]
DW = [f"dw-{e}{f}{j}" for e in E for f in FB for j in (0, 1)]
SL = [f"sl-{e}{f}" for e in E for f in FB]; SD = [f"sd-{e}{f}" for e in E for f in FB]; ST = [f"st-{e}{f}" for e in E for f in FB]
SIDE12 = SL + SD + ST
LRS = [f"lr-{e}" for e in E]; LRD = [f"lr-{e}-dw" for e in E]; DBS = [f"db-{e}" for e in E]
TRS = [f"tr-{e}" for e in E]; TRD = [f"tr-{e}-dw" for e in E]
CBD = [f"cbd-{e}{j}" for e in E for j in (0, 1)]; SCB = [n["id"] for n in scb]
STP = [n["id"] for n in stp]; SSH = [n["id"] for n in ssh]
DD = [f"dd-{e}" for e in E]; SKB = [f"skb-{e}{j}" for e in E for j in (0, 1)]; SKF = [f"skf-{e}{j}" for e in E for j in (0, 1)]
HW = GL + DW + SIDE12 + LRD + TRD + CBD + SCB + STP + SSH + DD + SKB + SKF
states = {"bare": {"nodes": vis(HW, False)}}

# ---------------- poses ----------------
FY = H2                                   # tumbados: el centro de la pata a media altura de la pata
IN_UP = {"l": [0, 0, 90], "r": [180, 0, 90]}          # tumbados con la cara de dentro hacia arriba (pies hacia +x)
OUT_UP = {"l": [180, 0, 90], "r": [0, 0, 90]}         # vueltos: la cara de fuera hacia arriba
FZ = {"l": -0.2, "r": 0.2}
def lying(sd, up=IN_UP, y=FY): return {"pos": [0.27, r(y), FZ[sd]], "rot": up[sd]}
UPRIGHT = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
def final_frame(sd): return {"pos": [-SIDES[sd] * LX, 0, 0], "rot": [0, 0, 0]}
ON_BACK = {"pos": [0, r(LZ + H2), 0], "rot": [-90, 0, 0]}      # mesa tumbada sobre su espalda
DR_STAND = {"pos": [0.5, r(DR["d"] / 2), 0.15], "rot": [-90, 0, 0]}  # cajón de pie sobre su trasera, frente arriba
DR_FLAT = {"pos": [0.5, 0, 0.15], "rot": [0, 0, 0]}
DR_FINAL = {"pos": [0, DR["y"], 0], "rot": [0, 0, 0]}

def base(frames="in", **extra):
    st = {"blanket": {"visible": True}, "body": dict(UPRIGHT), "drawer": {"visible": False}}
    st.update(vis(["cbar", "top", "shelf"], False))
    for sd in E:
        st[f"frame-{sd}"] = lying(sd, IN_UP) if frames == "in" else lying(sd, OUT_UP, FY + LR["t"])
    st.update(extra)
    return st

def appear(id_, frm, t0, dur=0.7, light=True):
    to = P(id_)
    acts = [{"do": "show", "part": id_, "t": [r(t0), r(t0 + 0.05)]}, {"do": "move", "part": id_, "to": to, "t": [r(t0), r(t0 + dur)]}]
    if light: acts.append({"do": "highlight", "part": id_, "t": [r(t0), r(t0 + dur + 0.2)]})
    return {id_: {"visible": False, "pos": frm}}, acts

def screw_in(id_, t0, dur=0.8, turns=4, dist=0.03, stop=0.0, light=True):
    """tornillo que entra girando por su vástago; `stop` = cuánto se queda fuera"""
    st = {id_: {"visible": False, "pos": back_off(id_, dist)}}
    ax = spin_axis(id_)
    acts = [{"do": "show", "part": id_, "t": [r(t0), r(t0 + 0.05)]}, {"do": "move", "part": id_, "to": back_off(id_, stop), "t": [r(t0), r(t0 + dur)]},
            {"do": "screw", "part": id_, "axis": ax, "turns": turns, "t": [r(t0), r(t0 + dur)]}]
    if light: acts.append({"do": "highlight", "part": id_, "t": [r(t0), r(t0 + dur + 0.1)]})
    return st, acts

def run(ids, fn, t0, gap, **kw):
    st, acts = {}, []
    for i, id_ in enumerate(ids):
        s_, a_ = fn(id_, t0 + i * gap, **kw); st.update(s_); acts += a_
    return st, acts

steps = []
def step(id_, dur, cam, st, acts, parts=None, zoom=None, notes=None):
    s = {"id": id_, "duration": r(dur), "camera": cam, "use": ["bare"], "state": st, "actions": acts}
    if parts: s["parts"] = parts
    if zoom: s["zoom"] = zoom
    if notes: s["notes"] = notes
    steps.append(s); return s

# --- comprobar piezas: las cuatro patas y los travesaños sobre la manta, el tablero, la balda y el cajón desmontado
# Todo suelto y sin tocarse: las patas en el centro, los travesaños a su derecha, tablero y balda a la izquierda,
# las piezas del cajón y el travesaño trasero en una fila delante, y la llave a la derecha.
def frame_local(sd, w, y_up):
    """posición local en el lateral (tumbado como en IN_UP) de un punto del mundo, con su cara de `y_up` de alto"""
    p = lying(sd, IN_UP)["pos"]; dx, dz = w[0] - p[0], w[1] - p[2]
    return [r(y_up - p[1]), r(-dx), r(dz)] if sd == "l" else [r(-(y_up - p[1])), r(-dx), r(-dz)]
st = base("in"); st.update(vis(["top", "shelf"]))
st["top"] = {"visible": True, "pos": [-0.5, 0.009, -0.24], "rot": [0, 0, 0]}
st["shelf"] = {"visible": True, "pos": [-0.5, 0.007, 0.21], "rot": [0, 0, 0]}
ROW = 0.53
st["cbar"] = {"visible": True, "pos": [-0.56, 0.0075, ROW], "rot": [90, 0, 0]}
for e in E:
    for k, (rail, g) in enumerate((("lr", LR), ("db", DB), ("tr", TR))):
        st[f"{rail}-{e}"] = {"pos": frame_local(e, [0.37 + 0.065 * k, FZ[e]], g["t"] / 2 if rail != "db" else g["t"] / 2)}
st["drawer"] = {"visible": True, "pos": [0, 0, ROW], "rot": [0, 0, 0]}
for e, x in (("l", 0.12), ("r", 0.25)):
    sx = -1 if e == "l" else 1
    st[f"ds-{e}"] = {"pos": [r(x - sx * DR["h"] / 2), 0.006, 0], "rot": [0, 0, -90 * sx]}
st["dback"] = {"pos": [-0.3, 0.006, 0], "rot": [90, 0, 0]}; st["dfront"] = {"pos": [-0.07, 0.006, 0], "rot": [90, 0, 0]}
st["dbot"] = {"pos": [0.46, 0.0015, 0]}
st["show-key"] = {"visible": True, "pos": [0.64, 0.003, -0.05]}
step("piezas", 9, "parts", st,
     [{"do": "highlight", "part": ["frame-l", "frame-r"], "t": [0.3, 1.5]}, {"do": "highlight", "part": ["top", "shelf"], "t": [1.5, 2.6]},
      {"do": "highlight", "part": "drawer", "t": [2.6, 3.8]}, {"do": "highlight", "part": "show-key", "t": [3.8, 4.8]}],
     parts=[{"part": "leg-lf", "qty": 4}, {"part": "lr-l", "qty": 2}, {"part": "db-l", "qty": 2}, {"part": "tr-l", "qty": 2},
            {"part": "cbar", "qty": 1}, {"part": "top", "qty": 1}, {"part": "shelf", "qty": 1}, {"part": "ds-l", "qty": 2},
            {"part": "dback", "qty": 1}, {"part": "dfront", "qty": 1}, {"part": "dbot", "qty": 1},
            {"part": "sl-lf", "qty": 28}, {"part": "scb-l", "qty": 2}, {"part": "dw-lf0", "qty": 18}, {"part": "gl-lf", "qty": 4},
            {"part": "show-key", "qty": 1}],
     notes=[{"type": "info", "text": "notes.need-tools"}])
steps[-1]["inventory"] = True

HIDE_RAILS = vis(LRS + DBS + TRS, False)
# --- 1 un deslizador en el pie de cada pata (las cuatro patas tumbadas, con las muescas hacia arriba)
st = base("in"); st.update(HIDE_RAILS)
s_, a_ = run(GL, lambda i, t, **k: appear(i, [P(i)[0], -0.05, P(i)[2]], t, 0.6), 0.4, 0.5); st.update(s_)
step("paso-1", 3.2, "floor", st, a_, parts=[{"part": "gl-lf", "qty": 4}],
     zoom=[{"in": "gl-lf", "at": [0, 0.004, 0], "radius": 0.03, "t": [0.3, 1.6], "view": [-0.6, -0.6, -0.5]}])

# --- 2 dos espigas en la muesca de abajo de cada pata
st = base("in"); st.update(HIDE_RAILS); st.update(vis(GL))
def dw_in(i, t, **k):
    p = P(i); s = 1 if i.startswith("dw-l") else -1
    return appear(i, [r(p[0] + s * 0.04), p[1], p[2]], t, 0.5)
s_, a_ = run(DW, dw_in, 0.3, 0.3); st.update(s_)
step("paso-2", 3.2, "floor", st, a_, parts=[{"part": "dw-lf0", "qty": 8}],
     zoom=[{"in": "leg-lf", "at": [H2, -LH / 2 + 0.155, 0], "radius": 0.035, "t": [0.2, 1.4], "view": [-0.7, -0.5, -0.4]}])
D2 = GL + DW

# --- 3 una espiga en cada travesaño bajo (al lado de las patas, sobre la manta)
LR_BESIDE = {e: [r(SIDES[e] * (H2 + LR["t"] / 2) - SIDES[e] * 0.0045 - SIDES[e] * (H2 + LR["t"] / 2) + SIDES[e] * 0.0), -0.17, 0] for e in E}
for e in E:      # tumbado junto a los pies: misma altura que las patas, apoyado en la manta
    s = SIDES[e]; LR_BESIDE[e] = [r(-s * (H2 - LR["t"] / 2)), -0.17, 0]
st = base("in"); st.update(vis(D2)); st.update(vis(DBS + TRS, False))
for e in E: st[f"lr-{e}"] = {"pos": LR_BESIDE[e], "rot": [0, 0, 0]}
s_, a_ = run(LRD, lambda i, t, **k: appear(i, [0, r(LR["h"] / 2 + 0.04), 0], t, 0.6), 0.4, 0.6); st.update(s_)
step("paso-3", 2.4, "floor", st, a_, parts=[{"part": "lr-l-dw", "qty": 2}])
D3 = D2 + LRD

# --- 4 el travesaño bajo, por encima, en la muesca de las dos patas, con dos tornillos sin apretar; y se dan la vuelta
st = base("in"); st.update(vis(D3)); st.update(vis(DBS + TRS, False)); acts = []
for k, e in enumerate(E):
    st[f"lr-{e}"] = {"pos": LR_BESIDE[e]}
    acts += [{"do": "move", "part": f"lr-{e}", "to": [r(SIDES[e] * 0.05), -0.05, 0], "t": [r(0.3 + k * 0.2), r(0.9 + k * 0.2)]},
             {"do": "move", "part": f"lr-{e}", "to": P(f"lr-{e}"), "t": [r(0.9 + k * 0.2), r(1.5 + k * 0.2)]},
             {"do": "highlight", "part": f"lr-{e}", "t": [0.3, 1.8]}]
s_, a_ = run(SL, screw_in, 1.9, 0.45, stop=PROUD, turns=3); st.update(s_); acts += a_
T4 = 1.9 + 4 * 0.45 + 1.7
for sd in E:
    acts += [{"do": "lay", "part": f"frame-{sd}", "to": {"pos": [0.27, 0.16, FZ[sd]], "rot": [90 if sd == "l" else 90, 0, 90]}, "t": [r(T4), r(T4 + 0.8)], "ease": "linear"},
             {"do": "lay", "part": f"frame-{sd}", "to": lying(sd, OUT_UP, FY + LR["t"]), "t": [r(T4 + 0.8), r(T4 + 1.6)], "ease": "linear"}]
acts.append(tool("allen", [0.15, 0.12, -0.05], [1.8, r(T4)], tilt=-30, size=0.14))
s4 = step("paso-4", T4 + 2.2, "floor", st, acts, parts=[{"part": "lr-l", "qty": 2}, {"part": "sl-lf", "qty": 4}],
          zoom=[{"in": "sl-lf", "at": [0, -0.01, 0], "radius": 0.04, "t": [2.0, 3.2], "view": [-0.5, -0.7, -0.5]}])
screw_choice_sino(s4, model, node, "lib:ikea-100295", "lib:ikea-100229", when=[0, 1.9])
loose_screw_sino(s4, model, node, "lib:ikea-100295", when=[3.2, r(T4 + 0.6)])
D4 = D3 + LRS + SL
PROUD_ST = lambda ids: {i: {"visible": True, "pos": back_off(i, PROUD)} for i in ids}

# --- 5 el travesaño del cajón, por debajo, en la muesca de arriba de las patas, con dos tornillos que atraviesan la pata
st = base("out"); st.update(vis(D4)); st.update(PROUD_ST(SL)); st.update(vis(TRS, False)); acts = []
for k, e in enumerate(E):
    p = P(f"db-{e}"); st[f"db-{e}"] = {"visible": False, "pos": [p[0], p[1], r(p[2] + 0.35)]}
    acts += [{"do": "show", "part": f"db-{e}", "t": [r(0.3 + k * 0.2), r(0.35 + k * 0.2)]}, {"do": "move", "part": f"db-{e}", "to": p, "t": [r(0.3 + k * 0.2), r(1.3 + k * 0.2)]},
             {"do": "highlight", "part": f"db-{e}", "t": [0.3, 1.7]}]
s_, a_ = run(SD, screw_in, 1.8, 0.45, stop=PROUD, turns=3); st.update(s_); acts += a_
acts.append(tool("allen", [0.0, 0.14, -0.05], [1.7, None], tilt=-30, size=0.14))
s5 = step("paso-5", 1.8 + 4 * 0.45 + 2.3, "floor", st, acts, parts=[{"part": "db-l", "qty": 2}, {"part": "sl-lf", "qty": 4}],
          zoom=[{"in": "sd-lf", "at": [0, -0.012, 0], "radius": 0.04, "t": [1.9, 3.1], "view": [-0.5, -0.7, -0.5]}])
screw_choice_sino(s5, model, node, "lib:ikea-100295", "lib:ikea-100229", when=[0, 1.8])
loose_screw_sino(s5, model, node, "lib:ikea-100295", when=[3.1, s5["duration"]])
D5 = D4 + DBS + SD

# --- 6 una espiga en cada travesaño de arriba
TR_BESIDE = {e: [r(-SIDES[e] * (H2 + LR["t"] + TR["t"] / 2) + SIDES[e] * (H2 + LR["t"] + TR["t"] / 2) - (-SIDES[e]) * (H2 + LR["t"] - TR["t"] / 2)), -0.17, 0] for e in E}
for e in E:      # tumbado junto a los pies, sobre la manta (los laterales están ahora vueltos)
    s = SIDES[e]; TR_BESIDE[e] = [r(s * (H2 + LR["t"] - TR["t"] / 2)), -0.17, 0]
st = base("out"); st.update(vis(D5)); st.update(PROUD_ST(SL + SD))
for e in E: st[f"tr-{e}"] = {"pos": TR_BESIDE[e]}
s_, a_ = run(TRD, lambda i, t, **k: appear(i, [0, r(TR["h"] / 2 + 0.04), 0], t, 0.6), 0.4, 0.6); st.update(s_)
step("paso-6", 2.4, "floor", st, a_, parts=[{"part": "tr-l-dw", "qty": 2}])
D6 = D5 + TRD

# --- 7 el travesaño de arriba, por encima, en la punta de las patas, con dos tornillos sin apretar
st = base("out"); st.update(vis(D6)); st.update(PROUD_ST(SL + SD)); acts = []
for k, e in enumerate(E):
    st[f"tr-{e}"] = {"pos": TR_BESIDE[e]}
    acts += [{"do": "move", "part": f"tr-{e}", "to": [r(-SIDES[e] * 0.06), r(LH + 0.05), 0], "t": [r(0.3 + k * 0.2), r(1.0 + k * 0.2)]},
             {"do": "move", "part": f"tr-{e}", "to": P(f"tr-{e}"), "t": [r(1.0 + k * 0.2), r(1.6 + k * 0.2)]},
             {"do": "highlight", "part": f"tr-{e}", "t": [0.3, 1.9]}]
s_, a_ = run(ST, screw_in, 2.0, 0.45, stop=PROUD, turns=3); st.update(s_); acts += a_
acts.append(tool("allen", [-0.35, 0.14, -0.05], [1.9, None], tilt=-30, size=0.14))
s7 = step("paso-7", 2.0 + 4 * 0.45 + 2.3, "floor", st, acts, parts=[{"part": "tr-l", "qty": 2}, {"part": "sl-lf", "qty": 4}],
          zoom=[{"in": "st-lf", "at": [0, -0.012, 0], "radius": 0.04, "t": [2.1, 3.3], "view": [-0.5, -0.7, -0.5]}])
screw_choice_sino(s7, model, node, "lib:ikea-100295", "lib:ikea-100229", when=[0, 2.0])
loose_screw_sino(s7, model, node, "lib:ikea-100295", when=[3.3, s7["duration"]])
D7 = D6 + TRS + ST

# --- 8 se aprietan del todo los 12 tornillos, hasta que la cabeza quede enrasada (no hundida)
st = base("out"); st.update(vis(D7)); st.update(PROUD_ST(SIDE12)); acts = []
for i, id_ in enumerate(SIDE12):
    a = 2.0 + i * 0.25
    acts += [{"do": "move", "part": id_, "to": P(id_), "t": [r(a), r(a + 0.5)]}, {"do": "screw", "part": id_, "axis": spin_axis(id_), "turns": 1.5, "t": [r(a), r(a + 0.5)]},
             {"do": "highlight", "part": id_, "t": [r(a), r(a + 0.6)]}]
acts.append(tool("allen", [-0.1, 0.14, -0.05], [1.9, None], tilt=-30, size=0.14))
s8 = step("paso-8", 2.0 + 12 * 0.25 + 1.0, "floor", st, acts, parts=[{"part": "sl-lf", "qty": 12}])
flush_screw_sino(s8, model, node, "lib:ikea-100295", when=[0, 2.0])
D8 = D7

# --- 9 dos espigas en cada punta del travesaño trasero
st = base("out"); st.update(vis(D8)); st["cbar"] = {"visible": True, "pos": [-0.1, 0.0075, 0.48], "rot": [90, 0, 0]}
def cbd_in(i, t, **k):
    p = P(i); s = -1 if "-l" in i else 1
    return appear(i, [r(p[0] + s * 0.05), p[1], p[2]], t, 0.5)
s_, a_ = run(CBD, cbd_in, 0.4, 0.4); st.update(s_)
step("paso-9", 2.6, "floor9", st, a_, parts=[{"part": "cbd-l0", "qty": 4}],
     zoom=[{"in": "cbar", "at": [-CB["w"] / 2, 0, 0], "radius": 0.04, "t": [0.3, 1.5], "view": [0.6, -0.6, -0.5]}])
D9 = D8 + CBD

def body_state(extra_hidden=()):
    st = {"blanket": {"visible": True}, "drawer": {"visible": False}}
    st.update(vis(D9)); st.update(vis(["top", "shelf"], False)); st.update(vis(list(extra_hidden), False))
    for sd in E: st[f"frame-{sd}"] = final_frame(sd)
    return st

# --- 10 con la mesa tumbada sobre su espalda: el travesaño trasero en un lateral y un tornillo largo por la pata
st = body_state(); st["body"] = dict(ON_BACK); st["frame-r"] = {"visible": False, **final_frame("r")}
p = P("cbar"); st["cbar"] = {"visible": True, "pos": [r(p[0] + 0.15), p[1], p[2]]}
acts = [{"do": "move", "part": "cbar", "to": p, "t": [0.4, 1.4]}, {"do": "highlight", "part": "cbar", "t": [0.4, 1.6]}]
s_, a_ = screw_in("scb-l", 1.8, dur=1.0, turns=6, dist=0.05); st.update(s_); acts += a_
acts.append(tool("allen", [-0.3, 0.32, -0.35], [1.7, None], tilt=-30, size=0.14))
s10 = step("paso-10", 3.4, "back", st, acts, parts=[{"part": "cbar", "qty": 1}, {"part": "scb-l", "qty": 1}],
           zoom=[{"in": "scb-l", "at": [0, -0.01, 0], "radius": 0.045, "t": [1.7, 3.4], "view": [0.6, -0.5, 0.6]}])
screw_choice_sino(s10, model, node, "lib:ikea-100229", "lib:ikea-100295", when=[0, 1.7], prefix="ex-pick2")

# --- 11 el otro lateral y su tornillo largo
st = body_state(); st["body"] = dict(ON_BACK); st.update(vis(["cbar", "scb-l"]))
fr = final_frame("r"); st["frame-r"] = {"pos": [r(fr["pos"][0] + 0.2), 0, 0], "rot": [0, 0, 0]}
acts = [{"do": "lay", "part": "frame-r", "to": fr, "t": [0.4, 1.5]}, {"do": "highlight", "part": "frame-r", "t": [0.4, 1.7]}]
s_, a_ = screw_in("scb-r", 1.9, dur=1.0, turns=6, dist=0.05); st.update(s_); acts += a_
acts.append(tool("allen", [0.35, 0.32, -0.35], [1.8, None], tilt=-30, size=0.14))
s11 = step("paso-11", 3.5, "back", st, acts, parts=[{"part": "scb-l", "qty": 1}],
           zoom=[{"in": "scb-r", "at": [0, -0.01, 0], "radius": 0.045, "t": [1.8, 3.5], "view": [-0.6, -0.5, 0.6]}])
screw_choice_sino(s11, model, node, "lib:ikea-100229", "lib:ikea-100295", when=[0, 1.8], prefix="ex-pick2")
D11 = D9 + ["cbar"] + SCB

# --- 12 de pie: el tablero encima y cuatro tornillos en las patas
st = body_state(); st["body"] = dict(UPRIGHT); st.update(vis(D11)); st["blanket"] = {"visible": False}
st["top"] = {"visible": True, "pos": [0, r(TOP["y"] + 0.2), 0]}
acts = [{"do": "move", "part": "top", "to": P("top"), "t": [0.3, 1.3]}, {"do": "highlight", "part": "top", "t": [0.3, 1.5]}]
s_, a_ = run(STP, screw_in, 1.6, 0.6, turns=4); st.update(s_); acts += a_
acts.append(tool("allen", [0.3, 0.65, 0.25], [1.5, None], tilt=-30, size=0.14))
step("paso-12", 1.6 + 4 * 0.6 + 0.6, "table", st, acts, parts=[{"part": "top", "qty": 1}, {"part": "sl-lf", "qty": 4}],
     zoom=[{"in": "stp-rf", "at": [0, -0.005, 0], "radius": 0.04, "t": [r(1.5 + 0.6 * 1), r(1.6 + 0.6 * 3)], "view": [-0.4, -0.8, -0.4]}])
D12 = D11 + ["top"] + STP

# --- 13 la balda: entra de lado entre las patas, baja sobre los travesaños de abajo y se atornilla
st = body_state(); st["body"] = dict(UPRIGHT); st.update(vis(D12)); st["blanket"] = {"visible": False}
p = P("shelf"); st["shelf"] = {"visible": True, "pos": [0.42, r(p[1] + 0.03), 0]}
acts = [{"do": "move", "part": "shelf", "to": [0, r(p[1] + 0.03), 0], "t": [0.3, 1.3]}, {"do": "move", "part": "shelf", "to": p, "t": [1.3, 1.7]},
        {"do": "highlight", "part": "shelf", "t": [0.3, 1.9]}]
s_, a_ = run(SSH, screw_in, 2.0, 0.6, turns=4); st.update(s_); acts += a_
acts.append(tool("allen", [0.3, 0.3, 0.25], [1.9, None], tilt=-30, size=0.14))
step("paso-13", 2.0 + 4 * 0.6 + 0.6, "table", st, acts, parts=[{"part": "shelf", "qty": 1}, {"part": "sl-lf", "qty": 4}],
     zoom=[{"in": "ssh-rf", "at": [0, -0.005, 0], "radius": 0.04, "t": [2.5, 3.8], "view": [-0.4, -0.8, -0.4]}])
D13 = D12 + ["shelf"] + SSH

def drawer_state(pose, **extra):
    st = body_state(); st["body"] = dict(UPRIGHT); st.update(vis(D13)); st["blanket"] = {"visible": True}
    st["drawer"] = {"visible": True, **pose}; st.update(extra); return st
# --- 14 una espiga en cada lateral del cajón (tumbados sobre la manta)
SIDE_FLAT = {f"ds-{e}": {"pos": [r(sx * 0.09), 0.006, 0], "rot": [0, 0, -90 * sx]} for e, sx in (("l", -1), ("r", 1))}
st = drawer_state(DR_FLAT); st.update(SIDE_FLAT); st.update(vis(["dback", "dfront", "dbot"], False))
s_, a_ = run(DD, lambda i, t, **k: appear(i, [r(0.04 if i == "dd-l" else -0.04), DR["h"] / 2, 0], t, 0.6), 0.4, 0.6); st.update(s_)
step("paso-14", 2.4, "drawer", st, a_, parts=[{"part": "dd-l", "qty": 2}],
     zoom=[{"in": "ds-l", "at": [0, DR["h"] / 2, 0], "radius": 0.035, "t": [0.3, 1.6], "view": [0.4, -0.8, -0.4]}])

# --- 15 el cajón de pie: los dos laterales y la trasera abajo, con cuatro tornillos
st = drawer_state(DR_STAND); st.update(vis(DD)); st.update(vis(["dfront", "dbot"], False)); acts = []
for k, e in enumerate(E):
    p = P(f"ds-{e}"); sx = -1 if e == "l" else 1
    st[f"ds-{e}"] = {"pos": [r(p[0] + sx * 0.08), p[1], p[2]]}
    acts += [{"do": "move", "part": f"ds-{e}", "to": p, "t": [r(0.3 + 0.2 * k), r(1.1 + 0.2 * k)]}, {"do": "highlight", "part": f"ds-{e}", "t": [0.3, 1.5]}]
s_, a_ = run(SKB, screw_in, 1.6, 0.5, turns=4); st.update(s_); acts += a_
acts.append(tool("allen", [0.78, 0.12, 0.3], [1.5, None], tilt=-30, size=0.14))
step("paso-15", 1.6 + 4 * 0.5 + 0.6, "drawer", st, acts, parts=[{"part": "ds-l", "qty": 2}, {"part": "dback", "qty": 1}, {"part": "sl-lf", "qty": 4}],
     zoom=[{"in": "skb-r0", "at": [0, -0.005, 0], "radius": 0.035, "t": [2.0, 3.4], "view": [-0.8, -0.3, -0.5]}])

# --- 16 el fondo baja por las ranuras de los laterales
st = drawer_state(DR_STAND); st.update(vis(DD + SKB)); st.update(vis(["dfront"], False))
p = P("dbot"); st["dbot"] = {"visible": True, "pos": [p[0], p[1], r(p[2] + 0.3)]}
acts = [{"do": "move", "part": "dbot", "to": p, "t": [0.3, 1.6]}, {"do": "highlight", "part": "dbot", "t": [0.3, 1.8]}]
step("paso-16", 2.4, "drawer", st, acts, parts=[{"part": "dbot", "qty": 1}])

# --- 17 el frente arriba, con cuatro tornillos
st = drawer_state(DR_STAND); st.update(vis(DD + SKB + ["dbot"]))
p = P("dfront"); st["dfront"] = {"visible": True, "pos": [p[0], p[1], r(p[2] + 0.15)]}
acts = [{"do": "move", "part": "dfront", "to": p, "t": [0.3, 1.2]}, {"do": "highlight", "part": "dfront", "t": [0.3, 1.4]}]
s_, a_ = run(SKF, screw_in, 1.5, 0.5, turns=4); st.update(s_); acts += a_
acts.append(tool("allen", [0.78, 0.3, 0.3], [1.4, None], tilt=-30, size=0.14))
step("paso-17", 1.5 + 4 * 0.5 + 0.6, "drawer", st, acts, parts=[{"part": "dfront", "qty": 1}, {"part": "sl-lf", "qty": 4}],
     zoom=[{"in": "skf-r0", "at": [0, -0.005, 0], "radius": 0.035, "t": [1.9, 3.3], "view": [-0.8, -0.5, -0.3]}])
DRW = DD + SKB + SKF + ["dbot"]

# --- 18 el cajón entra por delante: sus ranuras corren por los travesaños del cajón
st = drawer_state({"pos": [0, DR["y"], 0.4], "rot": [0, 0, 0]}); st.update(vis(DRW)); st["blanket"] = {"visible": False}
acts = [{"do": "lay", "part": "drawer", "to": DR_FINAL, "t": [0.4, 1.8], "ease": "inOut"}, {"do": "highlight", "part": "drawer", "t": [0.4, 2.0]}]
step("paso-18", 2.6, "table", st, acts)

END = drawer_state(DR_FINAL); END.update(vis(DRW)); END["blanket"] = {"visible": False}
step("fin", 14, "done", END, [], notes=[{"type": "warning", "text": "notes.fragile"}])

product = {
    "id": "ikea-00610807", "added": "2026-12-16T13:00:00Z", "brand": "IKEA", "name": "KRONÖREN", "reference": "00610807", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/kronoren-mesita-noche-pino-00610807/",
    "manual": "AA-2590317-2",
    "dimensions": {"width_cm": 39, "depth_cm": 32, "height_cm": 55},
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.1, 1.55, 1.55], "target": [0.0, 0.0, 0.3]},
        "floor": {"pos": [0.1, 0.95, 0.95], "target": [0.0, 0.0, 0.0]},
        "floor9": {"pos": [0.1, 0.95, 1.2], "target": [0.0, 0.0, 0.2]},
        "back": {"pos": [0.75, 0.75, 0.45], "target": [0.0, 0.12, -0.27]},
        "table": {"pos": [0.7, 0.75, 0.9], "target": [0, 0.3, 0]},
        "drawer": {"pos": [0.9, 0.55, 0.7], "target": [0.45, 0.1, 0.1]},
        "done": {"pos": [0.75, 0.6, 0.9], "target": [0, 0.28, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
