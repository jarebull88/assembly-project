"""NÄMMARÖ, módulo de 63 × 63 × 30 (manual AA-2317128): modelo y pasos. Lo usan los productos que llevan ese módulo
(el módulo solo, ikea-10510299, y el sillón, que es el módulo con respaldo). Se importa: `import nammaro_module as m`.

13 pasos, boca abajo sobre una superficie blanda: 4 espigas cortas en el tablero (1), los dos travesaños largos (2) con 6 tornillos
117794 (3), 8 espigas largas en sus extremos (4), el primer lateral (5) con 3 tornillos 117794 (6) y 2 tuercas de barril y 2 pernos 113134
sin apretar (7), los dos travesaños bajos (8) con otros 2 y 2 (9), el segundo lateral (10, 11 y 12), y de pie se aprietan los 8 pernos (13).
Cada lateral viene armado: dos patas, su travesaño y su travesaño bajo.
Coordenadas (de pie): x a lo largo de las lamas, y arriba, z a través; origen en el suelo, en el centro. Las secciones, a ojo.
"""
import json, math, re
from flat_tools import tool, fit_tools
from sino import sino, flush_screw_sino, loose_screw_sino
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
LEG = 0.045; LC = W / 2 - LEG / 2            # patas de 4,5 × 4,5 a ras del borde
TY0, TY1 = 0.276, 0.30                       # tablero
END, EDGE = 0.055, 0.065                     # tablas de los extremos (a través) y de los bordes (a lo largo)
AH, AT = 0.068, 0.022                        # travesaños: alto y grosor
AY = TY0 - AH / 2                            # centro de los travesaños de arriba
AC = W / 2 - 0.004 - AT / 2                  # centro en z (o en x) de los travesaños, casi a ras de la pata
AX = W / 2 - LEG                             # los travesaños van de pata a pata
RY, RH = 0.078, 0.045                        # travesaños bajos
NX = AX - 0.045                              # tuercas de barril: a 4,5 cm del extremo
SINK, LOOSE = 0.0023, 0.0065                 # cabeza a ras / asomando unos 4 mm

ty, tt = (TY0 + TY1) / 2, TY1 - TY0
inner = (W - 2 * EDGE - 9 * 0.01) / 8
top = node("top", "group", [0, ty, 0], children=[
    *[box(f"top-e{k}", [sx * (W - END) / 2, 0, 0], END, tt, W) for k, sx in enumerate((-1, 1))],
    *[box(f"top-b{k}", [0, 0, sz * (W - EDGE) / 2], W - 2 * END, tt, EDGE) for k, sz in enumerate((-1, 1))],
    *[box(f"top-s{k}", [0, 0.001, -W / 2 + EDGE + 0.01 + inner / 2 + k * (inner + 0.01)], W - 2 * END, tt - 0.002, inner) for k in range(8)],
    box("top-t", [0, -tt / 2 - 0.0075, 0], 0.045, 0.015, W - 2 * EDGE + 0.05)])
def apron(id_, sz):
    return node(id_, "group", [0, AY, sz * AC], children=[box(f"{id_}-b", [0, 0, 0], 2 * AX, AH, AT)])
def unit(id_, sx):
    """lateral ya armado: dos patas con sus tacos, el travesaño de arriba y el bajo"""
    k = []
    for i, sz in enumerate((-1, 1)):
        k += [box(f"{id_}-g{i}", [0, (TY0 + 0.008) / 2, sz * LC], LEG, TY0 - 0.008, LEG), box(f"{id_}-p{i}", [0, 0.004, sz * LC], LEG - 0.01, 0.008, LEG - 0.01, material="dark"),
              box(f"{id_}-h{i}", [-sx * (LEG / 2 + 0.0001), RY, sz * AC], 0.0006, 0.032, 0.013, material="black")]       # caja de la lengüeta
    x = sx * (AC - LC)
    k += [box(f"{id_}-b", [x, AY, 0], AT, AH, 2 * AX), box(f"{id_}-r", [x, RY, 0], AT, RH, 2 * AX)]
    return node(id_, "group", [sx * LC, 0, 0], children=k)
def rail(id_, sz):
    return node(id_, "group", [0, RY, sz * AC], children=[box(f"{id_}-b", [0, 0, 0], 2 * AX, RH, AT),
        *[box(f"{id_}-t{k}", [sx * (AX + 0.0065), 0, 0], 0.013, 0.03, 0.011) for k, sx in enumerate((-1, 1))]])

NS, LRS = (("n", -1), ("s", 1)), (("l", -1), ("r", 1))
D995, D832, B117, B113, NUT = ("lib:ikea-" + c for c in ("128995", "128832", "117794", "113134", "113153"))
hw, DIR, DRILL = [], {}, []
def bolt(id_, use, head, rot, d):
    DIR[id_] = d; hw.append(node(id_, use, [head[k] + d[k] * SINK for k in range(3)], rot=rot))
def nut(id_, x, face, y, z):
    """tuerca metida en su agujero hasta que la rosca queda en el eje del perno (y); el taladro llega desde la cara de abajo"""
    DIR[id_] = (0, 1, 0); hw.append(node(id_, NUT, [x, y - 0.008, z], rot=[180, 0, 0]))
    DRILL.append(node(f"drill-{id_}", "gen:cylinder", [x, face - 0.0003, z], params={"r": 0.0052, "h": r(y + 0.008 - face), "hole": True}, material="dark"))
SX = 0.18
for e, sz in NS:
    for k, x in enumerate((-0.215, 0.215)):
        DIR[f"d1-{e}{k}"] = (0, 1, 0); hw.append(node(f"d1-{e}{k}", D995, [x, TY0, sz * AC]))
    for k, x in enumerate((-SX, 0, SX)): bolt(f"ba-{e}{k}", B117, (x, TY0 - AH, sz * AC), [180, 0, 0], (0, 1, 0))
    for s, sx in LRS:
        for k, dy in enumerate((-0.02, 0.02)):
            DIR[f"d4-{e}{s}{k}"] = (-sx, 0, 0); hw.append(node(f"d4-{e}{s}{k}", D832, [sx * AX, AY + dy, sz * AC], rot=[0, 0, 90]))
for s, sx in LRS:
    for k, z in enumerate((-SX, 0, SX)): bolt(f"bl-{s}{k}", B117, (sx * AC, TY0 - AH, z), [180, 0, 0], (0, 1, 0))
    for e, sz in NS:
        for h, y, f in (("a", AY, TY0 - AH), ("r", RY, RY - RH / 2)):
            nut(f"nu-{s}{e}{h}", sx * NX, f, y, sz * AC)
            bolt(f"bs-{s}{e}{h}", B113, (sx * W / 2, y, sz * AC), [0, 0, -90 * sx], (-sx, 0, 0))

PARTS = ["top", "ap-n", "ap-s", "lu-l", "lu-r", "rl-n", "rl-s"]
body = node("body", "group", children=[top, apron("ap-n", -1), apron("ap-s", 1), unit("lu-l", -1), unit("lu-r", 1), rail("rl-n", -1), rail("rl-s", 1), *hw, *DRILL])
_show = lambda id_, use, x, y=0.006, rot=[0, 0, 90]: node(id_, use, [x, y, 0.44], rot=rot, visible=False)
model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.7, "h": 0.002, "d": 1.4, "outline": False}, material="soft", visible=False),
    body,
    _show("show-b113", B113, -0.42), _show("show-b117", B117, -0.29), _show("show-d4", D832, -0.17), _show("show-d1", D995, -0.12), _show("show-nut", NUT, -0.06),
    _show("show-sc", "lib:ikea-114574", 0.0, 0.004), _show("show-br", "lib:ikea-10089543", 0.10, 0.002, None), _show("show-zkey", "lib:ikea-100001", 0.2, 0.004, [90, 0, 0]),
]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n["children"]) if n.get("children") else None
        if c: return c
P = lambda id_: find(id_)["pos"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
def merge(st, d):
    for k, v in d.items(): st[k] = {**st.get(k, {}), **v}
HW = [n["id"] for n in hw]
states = {"bare": {"nodes": vis(HW + [n["id"] for n in DRILL], False)}}

# ---------------- posturas y gestos ----------------
UP = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
FLIP = {"pos": [0, TY1 + 0.003, 0], "rot": [180, 0, 0]}        # boca abajo: el tablero apoya en la manta
def world(p, pose_):
    x, y, z = p; a, b, c = (math.radians(v) for v in pose_["rot"])
    x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)
    x, z = x * math.cos(b) + z * math.sin(b), -x * math.sin(b) + z * math.cos(b)
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    return [x + pose_["pos"][0], y + pose_["pos"][1], z + pose_["pos"][2]]
def out(i, dist): return [r(P(i)[k] - DIR[i][k] * dist) for k in range(3)]
def pose(shown, done=(), loose=(), at=FLIP):
    st = {"blanket": {"visible": True}, "body": dict(at)}
    merge(st, vis([p for p in PARTS if p not in shown], False)); merge(st, vis(shown)); merge(st, vis(done))
    merge(st, {i: {"visible": True, "pos": out(i, LOOSE)} for i in loose}); return st
def slide(st, i, d, t0, dur=1.0):
    p = P(i); st[i] = {**st.get(i, {}), "pos": [r(p[k] + d[k]) for k in range(3)]}
    return [{"do": "move", "part": i, "to": p, "t": [r(t0), r(t0 + dur)]}, {"do": "highlight", "part": i, "t": [r(t0), r(t0 + dur + 0.2)]}]
AXIS = lambda i: "x" if (find(i).get("rot") or [0, 0, 0])[2] else "y"
def put(st, i, t, dur=0.8, turns=6, dist=0.11, end=0.0):
    """el herraje entra recto (girando si es un tornillo) y se queda a `end` de su sitio"""
    st[i] = {"visible": False, "pos": out(i, dist)}
    a = [{"do": "show", "part": i, "t": [r(t), r(t + 0.05)]}, {"do": "move", "part": i, "to": out(i, end), "t": [r(t), r(t + dur)]}, {"do": "highlight", "part": i, "t": [r(t), r(t + dur + 0.1)]}]
    if turns: a.append({"do": "screw", "part": i, "axis": AXIS(i), "turns": turns, "t": [r(t), r(t + dur)]})
    return a
def tighten(i, t):
    return [{"do": "move", "part": i, "to": P(i), "t": [r(t), r(t + 0.4)]}, {"do": "screw", "part": i, "axis": AXIS(i), "turns": 2, "t": [r(t), r(t + 0.4)]},
            {"do": "highlight", "part": i, "t": [r(t), r(t + 0.5)]}]
def tl(icon, i, d, t, at=FLIP, size=0.16):
    w = world(P(i), at); return tool(icon, [w[k] + d[k] for k in range(3)], t, size=size)
steps = []
def step(id_, dur, cam, st, acts, parts=None, zoom=None, notes=None):
    s = {"id": id_, "duration": r(dur), "camera": cam, "use": ["bare"], "state": st, "actions": acts}
    if parts: s["parts"] = [{"part": p, "qty": q} for p, q in parts]
    if zoom: s["zoom"] = zoom
    if notes: s["notes"] = [{"type": "info", "text": f"notes.{n}"} for n in notes]
    steps.append(s); return s
def zm(i, t, side, at=FLIP, radius=0.045):
    """círculo sobre `i`, mirado desde `side` (dirección en el mueble tal como está en `at`)"""
    o, w = world((0, 0, 0), at), world(side, at)
    return {"in": i, "at": [0, 0, 0], "radius": radius, "t": [r(t[0]), r(t[1])], "view": [r(o[k] - w[k]) for k in range(3)]}
_ex = {}
def pick(s, ok, no, t, center=0.05, radius=0.062):
    """«este sí, este no»: los dos herrajes parecidos, cada uno en su círculo"""
    k = (ok, no)
    if k not in _ex:
        n = len(_ex); _ex[k] = (f"pick{n}-ok", f"pick{n}-no")
        for j, (id_, u) in enumerate(zip(_ex[k], k)):
            model.append(node(id_, "group", [-40 - 2 * n + 0.5 * j, 12, 0], visible=False, children=[node(f"{id_}-s", u, [0, center, 0])]))
    sino(s, *_ex[k], [0, 0, 0], radius, [0.2, -0.15, -1], t=[r(v) for v in t])

_g = {}
def choose(s, ok, no, t, c=0.05, radius=0.07):
    """«este sí, estos no»: el bueno en un círculo y, en el otro, los que el manual tacha, juntos"""
    k = (ok, tuple(no))
    if k not in _g:
        n = len(_g); _g[k] = (f"pick{n}-ok", f"pick{n}-no")
        for j, (id_, us) in enumerate(zip(_g[k], ((ok,), no))):
            model.append(node(id_, "group", [-40 - 2 * n + 0.7 * j, 12, 0], visible=False, children=[node(f"{id_}-{q}", u, [(q - (len(us) - 1) / 2) * 0.032, c, 0]) for q, u in enumerate(us)]))
    sino(s, *_g[k], [0, 0, 0], radius, [0.2, -0.15, -1], t=[r(v) for v in t])
nutpick = lambda s, ok, no, t: choose(s, ok, [no], t, c=0.008, radius=0.02)

def build():
    """comprobar piezas y los 13 pasos; deja el módulo de pie con los pernos apretados"""
    st = {"blanket": {"visible": True}, "body": dict(UP)}
    merge(st, vis([n["id"] for n in model if n["id"].startswith("show-")]))
    st["top"] = {"pos": [-0.38, 0.03, -0.18]}
    for i, z in (("ap-n", -0.50), ("ap-s", -0.39), ("rl-n", -0.29), ("rl-s", -0.21)): st[i] = {"pos": [0.38, 0.013, z], "rot": [90, 0, 0]}
    st["lu-l"] = {"pos": [0.38, 0, -0.03], "rot": [0, 90, 0]}; st["lu-r"] = {"pos": [0.38, 0, 0.24], "rot": [0, 90, 0]}
    step("piezas", 8, "parts", st, [{"do": "highlight", "part": p, "t": [r(0.3 + 1.2 * k), r(1.5 + 1.2 * k)]} for k, p in enumerate(("top", ["ap-n", "ap-s"], ["rl-n", "rl-s"], ["lu-l", "lu-r"], ["show-br", "show-sc"]))],
         parts=[("top", 1), ("ap-n", 2), ("lu-r", 2), ("rl-n", 2), ("bs-rna", 8), ("ba-n0", 12), ("show-sc", 4), ("d4-nl0", 8), ("d1-n0", 4), ("nu-rna", 8), ("show-br", 2), ("show-zkey", 1)],
         notes=["need-tools", "joiner"])
    steps[-1]["inventory"] = True
    # 1 cuatro espigas cortas en los bordes del tablero
    D1 = [f"d1-{e}{k}" for e in "sn" for k in range(2)]
    st = pose(["top"]); acts = []
    for k, i in enumerate(D1): acts += put(st, i, 2.0 + 0.45 * k, dur=0.5, turns=0, dist=-0.12)
    s = step("paso-1", 4.8, "work", st, acts, parts=[("d1-n0", 4)], zoom=[zm("d1-s0", [2.0, 4.8], [-0.4, -0.7, -0.5], radius=0.035)], notes=["dowels"])
    pick(s, D995, D832, (0, 1.9), center=0.0, radius=0.032)
    done = list(D1)
    # 2 los dos travesaños largos, con los agujeros grandes hacia arriba
    st = pose(["top", "ap-n", "ap-s"], done); acts = slide(st, "ap-s", [0, -0.18, 0], 0.4, 1.1) + slide(st, "ap-n", [0, -0.18, 0], 0.9, 1.1)
    step("paso-2", 3.4, "work", st, acts, parts=[("ap-n", 2)], notes=["mark-c"])
    # 3 seis tornillos 117794
    BA = [f"ba-{e}{k}" for e in "sn" for k in range(3)]
    st = pose(["top", "ap-n", "ap-s"], done); acts = [tl("allen-z", "ba-s1", [0.16, 0.2, -0.25], [2.0, None])]
    for k, i in enumerate(BA): acts += put(st, i, 2.0 + 0.5 * k)
    s = step("paso-3", 6.0, "work", st, acts, parts=[("ba-n0", 6)], zoom=[zm("ba-s0", [2.0, 6.0], [-0.4, -0.8, 0.45])]); pick(s, B117, B113, (0, 1.9))
    done += BA
    # 4 ocho espigas largas en los extremos
    D4 = [f"d4-{e}{s_}{k}" for s_ in "lr" for e in "ns" for k in range(2)]
    st = pose(["top", "ap-n", "ap-s"], done); acts = []
    for k, i in enumerate(D4): acts += put(st, i, 0.4 + 0.3 * k, dur=0.5, turns=0, dist=0.08)
    step("paso-4", 3.9, "work", st, acts, parts=[("d4-nl0", 8)], zoom=[zm("d4-nl1", [0.4, 3.9], [-0.75, -0.45, 0.45], radius=0.05)])
    done += D4; shown = ["top", "ap-n", "ap-s"]; loose = []
    def lateral(n, s_):
        """el lateral se desliza sobre las espigas (paso n) y tres tornillos 117794 (paso n + 1)"""
        nonlocal done, shown
        sx = 1 if s_ == "r" else -1; u = f"lu-{s_}"
        st = pose(shown + [u], done, loose); acts = slide(st, u, [sx * 0.2, 0, 0], 0.5, 1.4)
        e = "s" if s_ == "r" else "n"
        step(f"paso-{n}", 2.9, "work", st, acts, parts=[(u, 1)], zoom=[zm(f"d4-{e}{s_}1", [0.2, 1.75], [sx * 0.6, -0.5, 0.55 if s_ == "l" else -0.55], radius=0.06)])
        shown = shown + [u]; B = [f"bl-{s_}{k}" for k in (2, 1, 0)]
        st = pose(shown, done, loose); acts = [tl("allen-z", B[1], [-sx * 0.1, 0.24, 0.12], [2.0, None])]
        for k, i in enumerate(B): acts += put(st, i, 2.0 + 0.7 * k)
        s = step(f"paso-{n + 1}", 4.8, "work", st, acts, parts=[(B[0], 3)], zoom=[zm(B[1], [2.0, 4.8], [-sx * 0.6, -0.75, 0.25])]); pick(s, B117, B113, (0, 1.9))
        done = done + B
    def nuts(n, s_, levels):
        """tuercas de barril y pernos 113134, sin apretar"""
        nonlocal done, loose
        sx = 1 if s_ == "r" else -1; K = [f"{s_}{e}{h}" for h in levels for e in "sn"]; m = len(K)
        st = pose(shown, done, loose); acts = []
        for k, i in enumerate(K): acts += put(st, f"nu-{i}", 2.0 + 0.35 * k, dur=0.6, turns=0, dist=0.07)
        t1 = 2.0 + 0.35 * m + 0.6; t2 = t1 + 0.9 * m + 0.3
        for k, i in enumerate(K): acts += put(st, f"bs-{i}", t1 + 0.9 * k, dist=0.13, end=LOOSE)
        z = -0.5
        acts.append(tl("screwdriver-flat", f"nu-{K[0]}", [0.02, 0.17, -0.02], [1.9, t2]))
        s = step(f"paso-{n}", t2 + 1.8, "work", st, acts, parts=[(f"nu-{K[0]}", m), (f"bs-{K[0]}", m)],
                 zoom=[zm(f"nu-{K[0]}", [1.9, t1], [-sx * 0.45, -0.75, z]), zm(f"bs-{K[0]}", [t1, t2], [sx * 0.75, -0.4, z])], notes=["loose"])
        pick(s, B113, B117, (0, 1.8)); loose_screw_sino(s, model, node, B113, when=[r(t2), r(t2 + 1.8)])
        done = done + [f"nu-{i}" for i in K]; loose = loose + [f"bs-{i}" for i in K]
    lateral(5, "r"); nuts(7, "r", "a")
    # 8 los dos travesaños bajos: sus lengüetas entran en las patas
    shown += ["rl-n", "rl-s"]; st = pose(shown, done, loose); acts = slide(st, "rl-s", [-0.25, 0, 0], 0.4, 1.2) + slide(st, "rl-n", [-0.25, 0, 0], 0.9, 1.2)
    step("paso-8", 3.6, "work", st, acts, parts=[("rl-n", 2)], notes=["rail-side"])
    nuts(9, "r", "r"); lateral(10, "l"); nuts(12, "l", "ar")
    # 13 se le da la vuelta y se aprietan los ocho pernos
    B = [f"bs-{s_}{e}{h}" for s_ in "lr" for e in "sn" for h in "ar"]
    st = pose(PARTS, done, loose)
    acts = [{"do": "lay", "part": "body", "to": {"pos": [0, 0.35, -0.12], "rot": [90, 0, 0]}, "t": [0.3, 1.1], "ease": "in"}, {"do": "lay", "part": "body", "to": UP, "t": [1.1, 1.9], "ease": "out"}]
    for k, i in enumerate(B): acts += tighten(i, 2.4 + 0.45 * k)
    acts += [tl("allen-z", "bs-lsa", [-0.14, 0.10, 0.03], [2.3, 4.1], at=UP), tl("allen-z", "bs-rsa", [0.14, 0.10, 0.03], [4.1, 6.0], at=UP)]
    s = step("paso-13", 7.9, "turn", st, acts, parts=[("bs-lna", 8), ("show-zkey", 1)], zoom=[zm("bs-lsa", [2.3, 6.0], [-0.8, 0.3, 0.5], at=UP)])
    flush_screw_sino(s, model, node, B113, when=[6.1, 7.9], sunk=-0.004, ok_depth=SINK, prefix="ex-tight")
    return done + loose

CAMERAS = {
    "parts": {"pos": [0.0, 2.0, 1.6], "target": [0.0, 0, 0.02]},
    "work": {"pos": [-0.72, 0.98, 0.98], "target": [0.02, 0.10, 0.02]},
    "turn": {"pos": [-0.95, 0.95, 1.2], "target": [0, 0.16, 0]},
    "done": {"pos": [-1.0, 0.75, 1.12], "target": [0, 0.13, 0], "autoRotate": 12},
}
def write(product, path):
    fit_tools(product["steps"])
    s = json.dumps(product, ensure_ascii=False, indent=2)
    s = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', s)
    open(path, 'w').write(s + '\n')
