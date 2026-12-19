"""Genera products/ikea-00625521/product.json (LACK mueble TV 90x36x45: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-00625521.py products/ikea-00625521/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2499216-1 (12 viñetas). Tablero hueco de 90 × 36 × 5 cm con cuatro patas de 5 × 5 × 40 cm que se enroscan en
tornillos dobles 115980 (como la mesa auxiliar LACK). La balda (2 cm) descansa sobre cuatro escuadras de plástico 120298
atornilladas a la cara de dentro de las patas (con 108530), que se marcan con una plantilla de chapa 120938; después la balda
se atornilla a las escuadras con cuatro 109041. Para fijarlo a la pared: escuadra 115753 bajo el borde de atrás del tablero,
tornillo de pared (no incluido), placa 103693 y tapa 115754.
Coordenadas: el mueble de pie, x a lo ancho, y arriba, z hacia delante (la pared en z = −0,18). Todo cuelga del grupo `tv`.
Las viñetas 4–7 lo tumban de lado y 8–9 lo ponen boca abajo (la balda baja por las patas).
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
W, D, TH, LEG_H, LEGW = 0.90, 0.36, 0.05, 0.40, 0.05
H = LEG_H + TH
LX, LZ = 0.4225, 0.1525                       # centro de las patas (el hueco entre las de los dos lados mide 79,5 cm)
XIN = r(LX - LEGW / 2)                        # cara de dentro de las patas
SW, ST, SD = 0.793, 0.02, 0.33                # balda: sus extremos llegan hasta las patas (la orejeta de la escuadra queda por debajo)
SH_Y = 0.21                                   # centro de la balda: abajo a 20 cm y encima 18 cm hasta el tablero
BR_Y = r(SH_Y - ST / 2 - 0.008)               # centro de la orejeta de la escuadra: la cara de arriba de su soporte (8 mm más arriba) es donde apoya la balda
ZB = -D / 2                                   # la pared
WB_X = 0.0                                    # escuadra de pared, en el centro del borde de atrás
CORNERS = {"1": (-1, 1), "2": (1, 1), "3": (1, -1), "4": (-1, -1)}
FRONT, BACK = ["1", "2"], ["3", "4"]

def bracket_set(k, sx):
    """escuadra de plástico, su tornillo largo y la plantilla, colgados de la pata k (origen de la pata: arriba, y = 0,40)"""
    yb = r(BR_Y - LEG_H)
    return [node(f"br-{k}", "lib:ikea-120298", [-sx * LEGW / 2, yb, 0], rot=[0, -90 * sx, 0]),
            node(f"bs-{k}", "lib:ikea-108530", [-sx * (LEGW / 2 + 0.003), r(yb - 0.002), 0], rot=[0, 0, 90 * sx]),
            node(f"tp-{k}", "lib:ikea-120938", [-sx * LEGW / 2, r(-LEG_H - 0.001), 0], rot=[0, -90 * sx, 0])] + \
           [node(f"mk-{k}", "gen:disc", [-sx * (LEGW / 2 + 0.0004), r(yb - 0.002), 0], rot=[0, -90 * sx, 0], params={"r": 0.002}, visible=False)]   # el punto marcado por el agujerito de la plantilla = el agujero de la escuadra

top_kids = [node("top-board", "gen:box", params={"w": W, "h": TH, "d": D})]
top_kids += [node(f"sc-{k}", "lib:ikea-115980", [sx * LX, -TH / 2, sz * LZ]) for k, (sx, sz) in CORNERS.items()]
top_kids += [node("wb", "lib:ikea-115753", [WB_X, r(-TH / 2 - 0.002), ZB], rot=[0, 0, 90])]
top_kids += [node(f"wbs-{i+1}", "lib:ikea-100372", [r(WB_X + dx), r(-TH / 2 - 0.002), r(ZB + 0.023)], rot=[0, 0, 180]) for i, dx in enumerate((-0.018, 0.018))]
top = node("top", "group", [0, r(LEG_H + TH / 2), 0], children=top_kids)
legs = [node(f"leg-{k}", "group", [sx * LX, LEG_H, sz * LZ],
             children=[node(f"leg-{k}-body", "gen:box", [0, r(-LEG_H / 2), 0], params={"w": LEGW, "h": LEG_H, "d": LEGW})] + bracket_set(k, sx))
        for k, (sx, sz) in CORNERS.items()]
shelf = node("shelf", "group", [0, SH_Y, 0], children=[node("shelf-board", "gen:box", params={"w": SW, "h": ST, "d": SD})]
             + [node(f"ss-{k}", "lib:ikea-109041", [sx * r(XIN - 0.012), r(SH_Y - ST / 2 - 0.003 - SH_Y), sz * LZ], rot=[0, 0, 180]) for k, (sx, sz) in CORNERS.items()])
tv = node("tv", "group", children=[top, *legs, shelf])

HOLE_Y = r(LEG_H - 0.002 - 0.021)                 # centro del agujero de la escuadra de pared
WALL_HW = [node("pl", "lib:ikea-103693", [WB_X, HOLE_Y, r(ZB + 0.002)]),
           node("ws", "lib:wall-screw", [WB_X, r(HOLE_Y + 0.005), r(ZB + 0.004)], rot=[90, 0, 0]),
           node("cov", "lib:ikea-115754", [WB_X, r(LEG_H - 0.002), ZB], rot=[0, 0, 90])]   # mismo origen y giro que la escuadra: encaja encima de ella

SHOW = [  # herrajes de muestra para comprobar la caja, a escala real
    ("show-ds", "lib:ikea-115980", [-0.62, 0.006, 0.4], [0, 0, 90]),
    ("show-s1", "lib:ikea-108530", [-0.52, 0.004, 0.4], [0, 0, 90]),
    ("show-s2", "lib:ikea-100372", [-0.44, 0.004, 0.4], [0, 0, 90]),
    ("show-s3", "lib:ikea-109041", [-0.36, 0.004, 0.4], [0, 0, 90]),
    ("show-br", "lib:ikea-120298", [-0.27, 0.011, 0.4], [-90, 0, 0]),
    ("show-wb", "lib:ikea-115753", [-0.12, 0.002, 0.4], [-90, 0, 0]),
    ("show-cv", "lib:ikea-115754", [0.02, 0.035, 0.4], [0, 0, 90]),
    ("show-pl", "lib:ikea-103693", [0.17, 0.002, 0.4], [-90, 0, 0]),
    ("show-tp", "lib:ikea-120938", [0.3, 0.002, 0.3], [-90, 0, 0]),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.1], params={"w": 1.9, "h": 0.002, "d": 1.2, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, r(ZB - 0.01)], params={"w": 3.0, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    tv, *WALL_HW,
    *[node(i, u, p, rot=rt, visible=False) for i, u, p, rt in SHOW],
]

# ---------------- utilidades ----------------
def ids_of(nodes): return [n["id"] for n in nodes]
def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
def walk(n):
    yield n
    for c in n.get("children", []): yield from walk(c)
SC = [f"sc-{k}" for k in CORNERS]; LG = [f"leg-{k}" for k in CORNERS]
MK = [f"mk-{k}" for k in CORNERS]
MKF = [m for m in MK if m.split("-")[1] in FRONT]; MKB = [m for m in MK if m.split("-")[1] in BACK]
BR = [f"br-{k}" for k in CORNERS]; BS = [f"bs-{k}" for k in CORNERS]; TP = [f"tp-{k}" for k in CORNERS]
SS = [f"ss-{k}" for k in CORNERS]; WBS = ["wbs-1", "wbs-2"]
HW = ["wb"] + WBS + SC + LG + BR + BS + TP + MK + SS + ids_of(WALL_HW) + ["shelf"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
states = {"bare": {"nodes": vis(HW, False)}, "wall": {"nodes": {"wall": {"visible": True}}}}

def axis_of(id_):
    rot = find(id_).get("rot") or [0, 0, 0]
    v = [0.0, 1.0, 0.0]
    for ax, ang in zip("xyz"[::-1], rot[::-1]):
        a = math.radians(ang); c, s = math.cos(a), math.sin(a); x, y, z = v
        if ax == "x": v = [x, y * c - z * s, y * s + z * c]
        elif ax == "y": v = [x * c + z * s, y, -x * s + z * c]
        else: v = [x * c - y * s, x * s + y * c, z]
    k = max(range(3), key=lambda i: abs(v[i]))
    return "xyz"[k], (1 if v[k] > 0 else -1)

def insert_from(id_, axis, dist, t0, dur=0.7, hl=True):
    p = list(find(id_).get("pos", [0, 0, 0])); q = list(p); q["xyz".index(axis)] = r(q["xyz".index(axis)] + dist)
    a = [{"do": "insert", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]}]
    if hl: a.append({"do": "highlight", "part": id_, "t": [r(max(0, t0 - 0.2)), r(t0 + dur + 0.3)]})
    return {id_: {"visible": True, "pos": q}}, a

def screw_in(ids_, t0, gap=0.5, dist=0.012, turns=3, dur=0.7):
    """tornillos que aparecen fuera de su agujero y entran girando"""
    st, acts = {}, []
    for k, i in enumerate(ids_):
        ax, sg = axis_of(i); p = find(i)["pos"]; q = list(p); q["xyz".index(ax)] = r(q["xyz".index(ax)] + sg * dist)
        st[i] = {"visible": False, "pos": q}
        a = t0 + k * gap
        acts.append({"do": "show", "part": i, "t": [r(a), r(a + 0.05)]})
        if ax == "z":
            acts += [{"do": "move", "part": i, "to": p, "t": [r(a), r(a + dur)]}, {"do": "screw", "part": i, "axis": "y", "turns": turns, "t": [r(a), r(a + dur)]}]
        else:
            acts.append({"do": "screw", "part": i, "axis": ax, "turns": turns, "advance": r(-sg * dist), "t": [r(a), r(a + dur)]})
        acts.append({"do": "highlight", "part": i, "t": [r(a), r(a + dur + 0.1)]})
    return st, acts

# ---------------- posiciones del mueble ----------------
FLIPPED = {"tv": {"pos": [0, r(H + 0.002), 0], "rot": [180, 0, 0]}, "blanket": {"visible": True}}          # boca abajo, legs arriba
POSE_A = {"tv": {"pos": [0, r(D / 2 + 0.002), r(H / 2)], "rot": [-90, 0, 0]}, "blanket": {"visible": True}}  # de lado, delante hacia arriba
POSE_B = {"tv": {"pos": [0, r(D / 2 + 0.002), r(-H / 2)], "rot": [90, 0, 0]}, "blanket": {"visible": True}}  # de lado, detrás hacia arriba
UPRIGHT = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
MID_B_TO_F = {"pos": [0, 0.47, -0.1], "rot": [135, 0, 0]}

def turn(t0, pose, dur=1.6, via=None):
    """el mueble gira de una vez a otra posición (velocidad constante)"""
    if via:
        h = dur / 2
        return [{"do": "lay", "part": "tv", "to": via, "t": [r(t0), r(t0 + h)], "ease": "linear"},
                {"do": "lay", "part": "tv", "to": pose["tv"] if "tv" in pose else pose, "t": [r(t0 + h), r(t0 + dur)], "ease": "linear"}]
    return [{"do": "lay", "part": "tv", "to": pose["tv"] if "tv" in pose else pose, "t": [r(t0), r(t0 + dur)], "ease": "linear"}]

def build(extra=()):
    return vis(list(extra))        # el mueble y el tablero ya se ven siempre: no se tocan para no pisar la posición

steps = []
BASE = vis(["top"])
# --- comprobar piezas
st = {"blanket": {"visible": True}, "tv": {"pos": [0, 0, 0]}, "top": {"pos": [-0.3, 0.027, -0.3]},
      "shelf": {"visible": True, "pos": [-0.3, 0.012, 0.15], "rot": [0, 0, 0]}}
for i, k in enumerate(CORNERS):
    st[f"leg-{k}"] = {"visible": True, "pos": [0.25, 0.027, r(-0.37 + 0.07 * i)], "rot": [0, 0, 90]}
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 8, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [{"do": "highlight", "part": ["top", "shelf"], "t": [0.3, 1.5]}, {"do": "highlight", "part": LG, "t": [1.5, 2.7]},
                {"do": "highlight", "part": [s[0] for s in SHOW[:4]], "t": [2.7, 3.9]}, {"do": "highlight", "part": [s[0] for s in SHOW[4:]], "t": [3.9, 5.2]}],
    "parts": [{"part": "top", "qty": 1}, {"part": "shelf", "qty": 1}, {"part": "leg-1", "qty": 4}, {"part": "show-ds", "qty": 4}, {"part": "show-s1", "qty": 4},
              {"part": "show-s2", "qty": 2}, {"part": "show-s3", "qty": 4}, {"part": "show-br", "qty": 4}, {"part": "show-wb", "qty": 1},
              {"part": "show-cv", "qty": 1}, {"part": "show-pl", "qty": 1}, {"part": "show-tp", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 escuadra de pared bajo el borde de atrás del tablero (boca abajo), con dos tornillos
st = dict(FLIPPED); st.update(build(["wb"])); acts = []
s_, a_ = insert_from("wb", "y", -0.05, 0.4, 0.6); st.update(s_); acts += a_
s_, a_ = screw_in(WBS, 1.2, gap=0.5); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0.04, 0.3, -0.05], [1.0, None], tilt=-20, size=0.16))
steps.append({"id": "paso-1", "duration": 3.4, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-wb", "qty": 1}, {"part": "show-s2", "qty": 2}],
    "zoom": [{"in": "wb", "at": [0, 0, 0.011], "radius": 0.04, "t": [1.2, 3.4], "view": [-0.4, -0.5, -1]}]})
D1 = ["wb"] + WBS

# --- 2 cuatro tornillos dobles en las esquinas
st = dict(FLIPPED); st.update(build(D1)); acts = []
for k, sc in enumerate(SC):
    p = find(sc)["pos"]; a = 0.4 + k * 1.3
    st[sc] = {"visible": False, "pos": [p[0], r(p[1] - 0.04), p[2]]}
    acts += [{"do": "show", "part": sc, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": sc, "axis": "y", "turns": 6, "advance": 0.04, "t": [r(a), r(a + 1.1)]},
             {"do": "highlight", "part": sc, "t": [r(a), r(a + 1.2)]}]
steps.append({"id": "paso-2", "duration": 6.0, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-ds", "qty": 4}],
    "zoom": [{"in": "sc-1", "at": [0, 0.01, 0], "radius": 0.035, "t": [0.4, 2.0], "view": [-0.5, -0.5, -1]}]})
D2 = D1 + SC

# --- 3 las patas, enroscadas a mano
st = dict(FLIPPED); st.update(build(D2)); acts = []
for k, lg in enumerate(LG):
    p = find(lg)["pos"]; a = 0.4 + k * 1.7
    st[lg] = {"visible": False, "pos": [p[0], r(p[1] - 0.2), p[2]]}
    acts += [{"do": "show", "part": lg, "t": [r(a), r(a + 0.05)]},
             {"do": "move", "part": lg, "to": [p[0], r(p[1] - 0.035), p[2]], "t": [r(a), r(a + 0.5)]},
             {"do": "screw", "part": lg, "axis": "y", "turns": 6, "advance": 0.035, "t": [r(a + 0.5), r(a + 1.5)]},
             {"do": "highlight", "part": lg, "t": [r(a), r(a + 1.6)]}]
steps.append({"id": "paso-3", "duration": r(0.4 + 4 * 1.7 + 0.4), "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "leg-1", "qty": 4}]})
D3 = D2 + LG

def mark_step(sid, ks, pose, end_pose, prev, via=None):
    """la plantilla se engancha en el pie de la pata (la pestaña, en el canto del pie), un destornillador marca un punto por su agujerito y se quita"""
    st = dict(pose); st.update(build(prev)); acts = []; zooms = []
    for n, k in enumerate(ks):
        tp = f"tp-{k}"; a = 0.4 + n * 3.0; sx, sz = CORNERS[k]
        p = list(find(tp)["pos"]); q = [p[0], r(p[1] - 0.14), p[2]]               # la plantilla llega y se retira a lo largo de la pata, por el lado del pie
        st[tp] = {"visible": False, "pos": q}
        acts += [{"do": "show", "part": tp, "t": [r(a), r(a + 0.05)]},
                 {"do": "move", "part": tp, "to": p, "t": [r(a), r(a + 0.7)]},
                 {"do": "highlight", "part": tp, "t": [r(a), r(a + 2.2)]}]
        # el destornillador marca el punto por el agujerito del extremo de la plantilla
        mk = f"mk-{k}"; ta = a + 1.0
        acts += [{"do": "show", "part": mk, "t": [r(ta), r(ta + 0.05)]}, {"do": "highlight", "part": mk, "t": [r(ta), r(a + 2.8)]}]
        acts.append(tool("screwdriver-cross", [r(sx * 0.46), r(0.17), r(sz * 0.2)], [r(a + 0.8), r(a + 2.0)], tilt=-20, size=0.14))
        acts += [{"do": "move", "part": tp, "to": q, "t": [r(a + 2.1), r(a + 2.7)]}, {"do": "hide", "part": tp, "t": [r(a + 2.7), r(a + 2.8)]}]
        # las marcas y la plantilla están en la cara de dentro de la pata: el círculo las mira desde el centro del mueble
        zooms.append({"in": tp, "at": [0, 0.175, 0], "radius": 0.05, "t": [r(a), r(a + 2.8)], "view": [sx, -0.35, -0.15]})
    dur = r(0.4 + len(ks) * 3.0 + 0.4)
    if end_pose:
        acts += turn(dur, end_pose, 1.6, via); dur = r(dur + 1.8)
    return {"id": sid, "duration": dur, "camera": "side", "use": ["bare"], "state": st, "actions": acts, "zoom": zooms,
            "parts": [{"part": "show-tp", "qty": 1}]}

def bracket_step(sid, ks, pose, prev, end_pose=None, via=None):
    st = dict(pose); st.update(build(prev)); acts = []; zooms = []
    for n, k in enumerate(ks):
        sx = CORNERS[k][0]; a = 0.4 + n * 2.6
        br = f"br-{k}"; p = list(find(br)["pos"])
        st[br] = {"visible": False, "pos": [r(p[0] - sx * 0.06), p[1], p[2]]}         # llega desde el centro del mueble
        acts += [{"do": "show", "part": br, "t": [r(a), r(a + 0.05)]},
                 {"do": "move", "part": br, "to": p, "t": [r(a), r(a + 0.6)]},
                 {"do": "highlight", "part": br, "t": [r(a), r(a + 2.0)]}]
        s_, a_ = screw_in([f"bs-{k}"], a + 0.8, turns=5, dist=0.015); st.update(s_); acts += a_
        acts.append(tool("screwdriver-cross", [r(sx * 0.46), r(0.16), r(CORNERS[k][1] * 0.2)], [r(a + 0.8), r(a + 1.9)], tilt=-20, size=0.14))
        # las escuadras van en la cara de dentro de la pata: el círculo las mira desde el centro del mueble
        zooms.append({"in": br, "at": [0, 0, 0.008], "radius": 0.05, "t": [r(a), r(a + 2.2)], "view": [sx, -0.35, -0.15]})
    dur = r(0.4 + len(ks) * 2.6 + 0.4)
    if end_pose:
        acts += turn(dur, end_pose, 1.6, via); dur = r(dur + 1.8)
    return {"id": sid, "duration": dur, "camera": "side", "use": ["bare"], "state": st, "actions": acts, "zoom": zooms,
            "parts": [{"part": "show-br", "qty": len(ks)}, {"part": "show-s1", "qty": len(ks)}],
            "notes": [{"type": "info", "text": "notes.long-screw"}]}

# --- 4 el mueble se tumba de lado y se marcan las dos patas de arriba
s = mark_step("paso-4", FRONT, POSE_A, POSE_B, D3)
# el mueble llega desde boca abajo: gira hasta de lado antes de marcar
st = s["state"]; st.update(FLIPPED)
s["actions"] += [{"do": "lay", "part": "tv", "to": POSE_A["tv"], "t": [0.0, 1.2], "ease": "linear"}]
steps.append(s)
# --- 5 escuadras de plástico en las marcas
steps.append(bracket_step("paso-5", FRONT, POSE_A, D3 + MKF, POSE_B))
D5 = D3 + MKF + BR[:2] + BS[:2]
# --- 6 al otro lado: las otras dos patas
steps.append(mark_step("paso-6", BACK, POSE_B, None, D5))
# --- 7 escuadras de las otras dos patas, y se pone boca abajo
steps.append(bracket_step("paso-7", BACK, POSE_B, D5 + MKB))
D7 = D3 + MK + BR + BS

# --- 8 la balda se desliza entre las patas, apoyada en los soportes de las cuatro escuadras (el mueble sigue de lado)
st = dict(POSE_B); st.update(build(D7)); st["shelf"] = {"visible": True}
s_, a_ = insert_from("shelf", "z", -0.55, 0.4, 1.6); st.update(s_)
steps.append({"id": "paso-8", "duration": 3.2, "camera": "side", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "shelf", "qty": 1}],
    "zoom": [{"in": "br-4", "at": [0, 0, 0.008], "radius": 0.05, "t": [0.4, 3.0], "view": [-1, -0.35, -0.15]}]})
D8 = D7 + ["shelf"]

# --- 9 cuatro tornillos cortos, desde abajo, por la ranura del soporte de cada escuadra, a la balda
st = dict(POSE_B); st.update(build(D8)); acts = []; zooms = []
s_, a_ = screw_in(SS, 0.4, gap=0.9, turns=4, dist=0.015); st.update(s_); acts += a_
for n, k in enumerate("1234"):
    sx = CORNERS[k][0]
    zooms.append({"in": f"ss-{k}", "at": [0, -0.004, 0], "radius": 0.035, "t": [r(0.4 + n * 0.9 - 0.2), r(0.4 + n * 0.9 + 1.1)], "view": [sx * 0.5, -0.2, 1]})
acts.append(tool("screwdriver-cross", [0.2, 0.28, 0.4], [0.4, None], tilt=-20, size=0.14))
steps.append({"id": "paso-9", "duration": 4.6, "camera": "side", "use": ["bare"], "state": st, "actions": acts, "zoom": zooms,
    "parts": [{"part": "show-s3", "qty": 4}],
    "notes": [{"type": "info", "text": "notes.short-screw"}]})
D9 = D8 + SS

# --- 10 de pie junto a la pared: marca con lápiz el agujero de la escuadra
st = dict(); st.update(build(D9)); st.update(POSE_B)
acts = [{"do": "lay", "part": "tv", "to": {"pos": [0, 0.2, -0.1], "rot": [45, 0, 0]}, "t": [0.0, 0.9], "ease": "linear"},
        {"do": "lay", "part": "tv", "to": UPRIGHT, "t": [0.9, 1.8], "ease": "linear"}]
acts += [tool("pencil", [r(WB_X + 0.1), r(HOLE_Y - 0.03), r(ZB + 0.12)], [2.2, 3.5], tilt=150, size=0.14),
         {"do": "click", "at": [WB_X, HOLE_Y, r(ZB - 0.001)], "t": [2.7, 3.5]}]
st["blanket"] = {"visible": False}
steps.append({"id": "paso-10", "duration": 4.2, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.wall-fix"}]})

# --- 11 se aparta el mueble y se atornilla el tornillo de pared en la marca
st = dict(); st.update(build(D9)); st["tv"] = {"pos": [0, 0, 0.6], "rot": [0, 0, 0]}; acts = []
p = find("ws")["pos"]
st["ws"] = {"visible": True, "pos": [p[0], p[1], r(p[2] + 0.035)]}
acts += [{"do": "move", "part": "ws", "to": p, "t": [0.5, 1.5]}, {"do": "screw", "part": "ws", "axis": "y", "turns": 4, "t": [0.5, 1.5]},
         {"do": "highlight", "part": "ws", "t": [0.4, 1.7]},
         tool("screwdriver-flat", [r(WB_X + 0.2), r(HOLE_Y + 0.05), r(ZB + 0.1)], [0.5, None], tilt=60, size=0.16)]
steps.append({"id": "paso-11", "duration": 3.0, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})

# --- 12 el mueble vuelve, la placa cuelga del tornillo, se aprieta y se encaja la tapa
st = dict(); st.update(build(D9 + ["ws"])); st["tv"] = {"pos": [0, 0, 0.6], "rot": [0, 0, 0]}; acts = [{"do": "move", "part": "tv", "to": [0, 0, 0], "t": [0.3, 1.5], "ease": "inOut"}]
pp = find("pl")["pos"]
st["pl"] = {"visible": True, "pos": [pp[0], r(pp[1] + 0.005), r(pp[2] + 0.05)]}
acts += [{"do": "move", "part": "pl", "to": [pp[0], r(pp[1] + 0.005), pp[2]], "t": [1.7, 2.3]}, {"do": "move", "part": "pl", "to": pp, "t": [2.4, 2.8]},
         {"do": "highlight", "part": "pl", "t": [1.6, 3.0]},
         {"do": "screw", "part": "ws", "axis": "y", "turns": 1, "t": [3.0, 3.6]},
         tool("screwdriver-flat", [r(WB_X + 0.2), r(HOLE_Y + 0.05), r(ZB + 0.1)], [3.0, 3.8], tilt=60, size=0.16)]
cp = find("cov")["pos"]
st["cov"] = {"visible": True, "pos": [cp[0], r(cp[1] - 0.03), r(cp[2] + 0.08)]}   # llega desde delante y abajo y encaja encima de la escuadra
acts += [{"do": "move", "part": "cov", "to": cp, "t": [4.0, 4.7]}, {"do": "highlight", "part": "cov", "t": [3.9, 5.0]}]
steps.append({"id": "paso-12", "duration": 5.6, "camera": "wall", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "show-pl", "qty": 1}, {"part": "show-cv", "qty": 1}],
    "zoom": [{"in": "pl", "at": [0, 0, 0.002], "radius": 0.04, "t": [1.7, 5.6], "view": [0.3, 0.3, -1]}]})

END = {"tv": UPRIGHT}; END.update(vis(["tv", "top"] + D9 + ["ws", "pl", "cov"]))
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare", "wall"], "state": END, "actions": []})

# con el mueble de lado y la trasera hacia arriba (pasos 6 a 9) la cámara mira desde el otro lado, donde están las patas
for s_ in steps:
    if s_["id"] in ("paso-6", "paso-7", "paso-8", "paso-9"):
        s_["camera"] = "side2"
        for z in s_.get("zoom", []):
            if z["view"][2] < 0: z["view"] = [z["view"][0], z["view"][1], -z["view"][2]]

product = {
    "id": "ikea-00625521", "added": "2026-12-14T11:26:55Z", "brand": "IKEA", "name": "LACK", "reference": "00625521", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/lack-mueble-tv-blanco-00625521/",
    "manual": "AA-2499216-1",
    "dimensions": {"width_cm": 90, "depth_cm": 36, "height_cm": 45},
    "assembly": {"people": 1, "wallFix": True, "tools": ["tools.screwdriver", "tools.screwdriver-flat", "tools.pencil"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.0, 1.5, 1.1], "target": [-0.05, 0, 0.0]},
        "work": {"pos": [0.9, 0.9, 1.2], "target": [0, 0.15, 0]},
        "side": {"pos": [1.0, 0.7, 1.0], "target": [0.2, 0.15, 0]},
        "wall": {"pos": [0.2, 0.31, 0.7], "target": [-0.1, 0.375, -0.17]},
        "side2": {"pos": [1.0, 0.7, -1.0], "target": [0.2, 0.15, 0]},
        "done": {"pos": [1.2, 0.7, 1.4], "target": [0, 0.22, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
wall_screw_sino(product["steps"], model, node)
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
