"""Genera products/ikea-60594932/product.json (NÄMMARÖ mesa de centro modular exterior, 81 × 81 × 30).

Uso: python3 scripts/products/ikea-60594932.py products/ikea-60594932/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí. Los gestos y las posturas salen de nammaro_module.py.

Manual AA-2556522-1 (16 pasos), boca abajo sobre una superficie blanda: dos pasadores con arandela unen las dos mitades del tablero (1 y 2);
6 espigas cortas (3), los dos travesaños largos de los bordes (4) y el del medio, algo más largo (5), con 10 tornillos 117794 (6); 12 espigas
largas en los extremos (7); el primer lateral (8) con 4 tornillos (9) y 3 tuercas de barril con 3 pernos 113134 flojos (10); los dos
travesaños bajos con otros 2 (11); el segundo lateral (12, 13, 14 y 15); de pie se aprietan los 10 pernos (16).
Coordenadas (de pie): x a lo largo de las lamas y de los travesaños largos, y arriba, z a través. Las secciones, a ojo.
"""
import sys
import nammaro_module as m
from nammaro_module import node, box, r, merge, vis, step, put, tighten, tl, zm, slide, pick, D995, D832, B117, B113, NUT, LEG, TY0, TY1, AH, AT, AY, RY, RH, SINK, LOOSE, UP, FLIP
from sino import loose_screw_sino, flush_screw_sino

W = 0.81; LC = W / 2 - LEG / 2; AC = W / 2 - 0.004 - AT / 2; AX = W / 2 - LEG
MX = AC - AT / 2                                      # el travesaño del medio llega hasta los de los laterales
GAP, END, IN, EDGE = 0.004, 0.055, 0.045, 0.065       # hueco entre mitades; tablas de fuera, del centro y de los bordes
ty, tt = (TY0 + TY1) / 2, TY1 - TY0
HALF = W / 2 - GAP / 2
sw = (W - 2 * EDGE - 10 * 0.01) / 9; sl_len = HALF - END - IN; sl_x = GAP / 2 + IN + sl_len / 2
def half(id_, sx):
    return node(id_, "group", [0, ty, 0], children=[
        box(f"{id_}-e", [sx * (W - END) / 2, 0, 0], END, tt, W), box(f"{id_}-i", [sx * (GAP + IN) / 2, 0, 0], IN, tt, W),
        *[box(f"{id_}-b{k}", [sx * sl_x, 0, sz * (W - EDGE) / 2], sl_len, tt, EDGE) for k, sz in enumerate((-1, 1))],
        *[box(f"{id_}-s{k}", [sx * sl_x, 0, (k - 4) * (sw + 0.01)], sl_len, tt, sw) for k in range(9)]])
def apron(id_, z, x): return node(id_, "group", [0, AY, z], children=[box(f"{id_}-b", [0, 0, 0], 2 * x, AH, AT)])
def unit(id_, sx):
    k = []; x = sx * (AC - LC)
    for i, sz in enumerate((-1, 1)):
        k += [box(f"{id_}-g{i}", [0, (TY0 + 0.008) / 2, sz * LC], LEG, TY0 - 0.008, LEG), box(f"{id_}-p{i}", [0, 0.004, sz * LC], LEG - 0.01, 0.008, LEG - 0.01, material="dark"),
              box(f"{id_}-h{i}", [-sx * (LEG / 2 + 0.0001), RY, sz * AC], 0.0006, 0.032, 0.013, material="black")]
    return node(id_, "group", [sx * LC, 0, 0], children=[*k, box(f"{id_}-b", [x, AY, 0], AT, AH, 2 * AX), box(f"{id_}-r", [x, RY, 0], AT, RH, 2 * AX)])
def rail(id_, sz):
    return node(id_, "group", [0, RY, sz * AC], children=[box(f"{id_}-b", [0, 0, 0], 2 * AX, RH, AT), *[box(f"{id_}-t{k}", [sx * (AX + 0.0065), 0, 0], 0.013, 0.03, 0.011) for k, sx in enumerate((-1, 1))]])

m.hw.clear(); m.DRILL.clear(); m.DIR.clear(); hw = m.hw; DIR = m.DIR
LRS = (("l", -1), ("r", 1)); LONG = (("n", -AC, AX), ("m", 0, MX), ("s", AC, AX))     # travesaños largos: z y hasta dónde llegan
PIN, WASH = "lib:ikea-113004", "lib:ikea-10065753"
for k, z in enumerate((-0.24, 0.24)):
    DIR[f"pin{k}"] = (1, 0, 0); hw.append(node(f"pin{k}", PIN, [0, ty, z], rot=[0, 0, -90]))
    DIR[f"wash{k}"] = (1, 0, 0); hw.append(node(f"wash{k}", WASH, [-GAP / 2, ty, z], rot=[0, 0, -90]))
for e, z, xe in LONG:
    for s, sx in LRS:
        i = f"d1-{e}{s}"; DIR[i] = (0, 1, 0); hw.append(node(i, D995, [sx * (0.30 if e == "m" else 0.318), TY0, z]))
        for k, dy in enumerate((-0.02, 0.02)):
            i = f"d4-{e}{s}{k}"; DIR[i] = (-sx, 0, 0); hw.append(node(i, D832, [sx * xe, AY + dy, z], rot=[0, 0, 90]))
    for k, x in enumerate((-0.1136, 0.1136) if e == "m" else (-0.291, -0.1136, 0.1136, 0.291)): m.bolt(f"ba-{e}{k}", B117, (x, TY0 - AH, z), [180, 0, 0], (0, 1, 0))
    for s, sx in LRS:
        m.nut(f"nu-{s}{e}a", sx * (xe - 0.042), TY0 - AH, AY, z)
        m.bolt(f"bs-{s}{e}a", B113, (sx * (AC + AT / 2 if e == "m" else W / 2), AY, z), [0, 0, -90 * sx], (-sx, 0, 0))
        if e != "m":
            m.nut(f"nu-{s}{e}r", sx * (AX - 0.042), RY - RH / 2, RY, z); m.bolt(f"bs-{s}{e}r", B113, (sx * W / 2, RY, z), [0, 0, -90 * sx], (-sx, 0, 0))
for s, sx in LRS:
    for k, z in enumerate((-0.27, -0.12, 0.12, 0.27)): m.bolt(f"bl-{s}{k}", B117, (sx * AC, TY0 - AH, z), [180, 0, 0], (0, 1, 0))

m.PARTS[:] = PARTS = ["top-a", "top-b", "ap-n", "ap-s", "ap-m", "lu-l", "lu-r", "rl-n", "rl-s"]
show = lambda id_, use, x, y=0.006, rot=[0, 0, 90]: node(id_, use, [x, y, 0.50], rot=rot, visible=False)
m.model[:] = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 2.1, "h": 0.002, "d": 1.8, "outline": False}, material="soft", visible=False),
    node("body", "group", children=[half("top-a", -1), half("top-b", 1), apron("ap-n", -AC, AX), apron("ap-s", AC, AX), apron("ap-m", 0, MX), unit("lu-l", -1), unit("lu-r", 1), rail("rl-n", -1), rail("rl-s", 1), *hw, *m.DRILL]),
    show("show-b113", B113, -0.46), show("show-b117", B117, -0.33), show("show-pin", PIN, -0.21), show("show-d4", D832, -0.15), show("show-d1", D995, -0.10), show("show-nut", NUT, -0.05),
    show("show-wa", WASH, 0.0, 0.002, None), show("show-sc", "lib:ikea-114574", 0.06, 0.004), show("show-br", "lib:ikea-10089543", 0.15, 0.002, None), show("show-zkey", "lib:ikea-100001", 0.27, 0.004, [90, 0, 0])]
HW = [n["id"] for n in hw]
states = {"bare": {"nodes": vis(HW + [n["id"] for n in m.DRILL], False)}}
pose = m.pose

# --- comprobar piezas
st = {"blanket": {"visible": True}, "body": dict(UP)}
merge(st, vis([n["id"] for n in m.model if n["id"].startswith("show-")]))
flat = -TY0 + 0.003
st["top-a"] = {"pos": [-0.46, ty + flat, -0.32]}; st["top-b"] = {"pos": [-0.42, ty + flat, -0.32]}
for i, z in (("ap-n", -0.70), ("ap-s", -0.60), ("ap-m", -0.50), ("rl-n", -0.40), ("rl-s", -0.32)): st[i] = {"pos": [0.50, 0.013, z], "rot": [90, 0, 0]}
st["lu-l"] = {"pos": [0.50, 0, -0.10], "rot": [0, 90, 0]}; st["lu-r"] = {"pos": [0.50, 0, 0.22], "rot": [0, 90, 0]}
step("piezas", 8, "parts", st, [{"do": "highlight", "part": p, "t": [r(0.3 + 1.2 * k), r(1.5 + 1.2 * k)]} for k, p in enumerate((["top-a", "top-b"], ["ap-n", "ap-s", "ap-m"], ["rl-n", "rl-s"], ["lu-l", "lu-r"], ["show-br", "show-sc"]))],
     parts=[("top-a", 2), ("ap-n", 2), ("ap-m", 1), ("lu-r", 2), ("rl-n", 2), ("bs-rna", 10), ("ba-n0", 18), ("pin0", 2), ("d4-nl0", 12), ("show-sc", 4), ("nu-rna", 10), ("d1-nl", 6), ("wash0", 2), ("show-br", 2), ("show-zkey", 1)],
     notes=["need-tools", "joiner"])
m.steps[-1]["inventory"] = True
# --- 1 pasadores y arandelas en una mitad
APART = [-0.16, 0, 0]
st = pose(["top-a", "top-b"]); st["top-a"]["pos"] = [APART[0], r(ty), 0]; acts = []
for k in (1, 0):
    t = 0.5 + 0.5 * (1 - k); acts += put(st, f"pin{k}", t, dur=0.7, turns=0, dist=0.09) + put(st, f"wash{k}", t + 1.2, dur=0.7, turns=0, dist=0.07)
step("paso-1", 3.9, "work", st, acts, parts=[("pin0", 2), ("wash0", 2)], zoom=[zm("pin1", [0.4, 3.9], [-0.7, -0.6, -0.45], radius=0.05)])
P2 = ["pin0", "pin1", "wash0", "wash1"]; done = list(P2)
# --- 2 la otra mitad
st = pose(["top-a", "top-b"], done); acts = slide(st, "top-a", APART, 0.5, 1.3)
step("paso-2", 3.0, "work", st, acts, parts=[("top-a", 1)], zoom=[zm("pin1", [0.2, 1.4], [-0.6, -0.7, -0.45], radius=0.06)])
TOP = ["top-a", "top-b"]
# --- 3 seis espigas cortas
D1 = [f"d1-{e}{s}" for e in "smn" for s in "lr"]; st = pose(TOP, done); acts = []
for k, i in enumerate(D1): acts += put(st, i, 2.0 + 0.4 * k, dur=0.5, turns=0, dist=-0.12)
s = step("paso-3", 5.4, "work", st, acts, parts=[("d1-sl", 6)], zoom=[zm("d1-sl", [2.0, 5.4], [-0.4, -0.7, -0.5], radius=0.035)], notes=["dowels"])
pick(s, D995, D832, (0, 1.9), center=0.0, radius=0.032); done += D1
# --- 4 y 5 travesaños largos: primero los dos de los bordes y luego el del medio
shown = TOP + ["ap-n", "ap-s"]; st = pose(shown, done); acts = slide(st, "ap-s", [0, -0.18, 0], 0.4, 1.1) + slide(st, "ap-n", [0, -0.18, 0], 0.9, 1.1)
step("paso-4", 3.4, "work", st, acts, parts=[("ap-n", 2)], notes=["not-long", "mark-c"])
shown = shown + ["ap-m"]; st = pose(shown, done); acts = slide(st, "ap-m", [0, -0.18, 0], 0.5, 1.2)
step("paso-5", 2.9, "work", st, acts, parts=[("ap-m", 1)])
# --- 6 diez tornillos 117794
BA = [f"ba-{e}{k}" for e, n in (("s", 4), ("m", 2), ("n", 4)) for k in range(n)]
st = pose(shown, done); acts = [tl("allen-z", "ba-m0", [0.16, 0.22, -0.3], [2.0, None])]
for k, i in enumerate(BA): acts += put(st, i, 2.0 + 0.45 * k)
s = step("paso-6", 7.6, "work", st, acts, parts=[("ba-n0", 10)], zoom=[zm("ba-s0", [2.0, 7.6], [-0.4, -0.8, 0.45])]); pick(s, B117, B113, (0, 1.9)); done += BA
# --- 7 doce espigas largas
D4 = [f"d4-{e}{s}{k}" for s in "lr" for e in "nms" for k in range(2)]; st = pose(shown, done); acts = []
for k, i in enumerate(D4): acts += put(st, i, 2.0 + 0.25 * k, dur=0.5, turns=0, dist=0.08)
s = step("paso-7", 6.2, "work", st, acts, parts=[("d4-nl0", 12)], zoom=[zm("d4-nl1", [2.0, 6.2], [-0.75, -0.45, 0.45], radius=0.05)]); pick(s, D832, D995, (0, 1.9), center=0.0, radius=0.032); done += D4
loose = []
def lateral(n, s_):
    global done, shown
    sx = 1 if s_ == "r" else -1; u = f"lu-{s_}"; e = "s" if s_ == "r" else "n"
    st = pose(shown + [u], done, loose); acts = slide(st, u, [sx * 0.22, 0, 0], 0.5, 1.4)
    step(f"paso-{n}", 2.9, "work", st, acts, parts=[(u, 1)], zoom=[zm(f"d4-{e}{s_}1", [0.2, 1.75], [sx * 0.6, -0.5, 0.55 if s_ == "l" else -0.55], radius=0.06)])
    shown = shown + [u]; B = [f"bl-{s_}{k}" for k in (3, 2, 1, 0)]
    st = pose(shown, done, loose); acts = [tl("allen-z", B[1], [-sx * 0.1, 0.24, 0.12], [2.0, None])]
    for k, i in enumerate(B): acts += put(st, i, 2.0 + 0.6 * k)
    s = step(f"paso-{n + 1}", 5.1, "work", st, acts, parts=[(B[0], 4)], zoom=[zm(B[1], [2.0, 5.1], [-sx * 0.6, -0.75, 0.25])]); pick(s, B117, B113, (0, 1.9)); done = done + B
def nuts(n, s_, K, rails=False):
    """tuercas de barril y pernos 113134, sin apretar; con `rails`, antes entran los dos travesaños bajos"""
    global done, loose, shown
    sx = 1 if s_ == "r" else -1; K = [s_ + k for k in K]; q = len(K); acts = []; t0 = 2.0
    if rails: shown = shown + ["rl-n", "rl-s"]
    st = pose(shown, done, loose)
    if rails: acts = slide(st, "rl-s", [-0.28, 0, 0], 2.0, 1.1) + slide(st, "rl-n", [-0.28, 0, 0], 2.4, 1.1); t0 = 3.8
    for k, i in enumerate(K): acts += put(st, f"nu-{i}", t0 + 0.35 * k, dur=0.6, turns=0, dist=0.07)
    t1 = t0 + 0.35 * q + 0.6; t2 = t1 + 0.9 * q + 0.3
    for k, i in enumerate(K): acts += put(st, f"bs-{i}", t1 + 0.9 * k, dist=0.13, end=LOOSE)
    acts += [tl("screwdriver-flat", f"nu-{K[0]}", [0.02, 0.19, -0.02], [t0 - 0.1, t2])]
    parts = ([("rl-n", 2)] if rails else []) + [(f"nu-{K[0]}", q), (f"bs-{K[0]}", q)]
    s = step(f"paso-{n}", t2 + 1.8, "work", st, acts, parts=parts,
             zoom=[zm(f"nu-{K[0]}", [t0 - 0.1, t1], [-sx * 0.45, -0.75, -0.5]), zm(f"bs-{K[0]}", [t1, t2], [sx * 0.75, -0.4, -0.5])], notes=(["rail-side"] if rails else []) + ["loose"])
    pick(s, B113, B117, (0, 1.8)); loose_screw_sino(s, m.model, node, B113, when=[r(t2), r(t2 + 1.8)])
    done = done + [f"nu-{i}" for i in K]; loose = loose + [f"bs-{i}" for i in K]
lateral(8, "r"); nuts(10, "r", ["sa", "ma", "na"]); nuts(11, "r", ["sr", "nr"], rails=True)
lateral(12, "l"); nuts(14, "l", ["sa", "ma", "na"]); nuts(15, "l", ["sr", "nr"])
# --- 16 se le da la vuelta y se aprietan los diez pernos
B = [f"bs-{s}{k}" for s in "lr" for k in ("sr", "sa", "ma", "na", "nr")]; st = pose(PARTS, done, loose)
acts = [{"do": "lay", "part": "body", "to": {"pos": [0, 0.44, -0.12], "rot": [90, 0, 0]}, "t": [0.3, 1.1], "ease": "in"}, {"do": "lay", "part": "body", "to": UP, "t": [1.1, 1.9], "ease": "out"}]
for k, i in enumerate(B): acts += tighten(i, 2.4 + 0.4 * k)
acts += [tl("allen-z", "bs-lsa", [-0.16, 0.10, 0.03], [2.3, 4.3], at=UP), tl("allen-z", "bs-rsa", [0.16, 0.10, 0.03], [4.3, 6.4], at=UP)]
s = step("paso-16", 8.3, "turn", st, acts, parts=[("bs-lna", 10), ("show-zkey", 1)], zoom=[zm("bs-lsa", [2.3, 6.4], [-0.8, 0.3, 0.5], at=UP)])
flush_screw_sino(s, m.model, node, B113, when=[6.5, 8.3], sunk=-0.004, ok_depth=SINK, prefix="ex-tight")
END_ = {"blanket": {"visible": False}, "body": dict(UP)}; merge(END_, vis(PARTS + done + loose))
step("fin", 14, "done", END_, [])

m.write({
    "id": "ikea-60594932", "added": "2026-12-22T14:30:00Z", "brand": "IKEA", "name": "NÄMMARÖ", "reference": "60594932", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "manual": "AA-2556522-1",
    "related": ["00594930"],
    "dimensions": {"width_cm": 81, "depth_cm": 81, "height_cm": 30},
    "assembly": {"people": 1, "wallFix": False, "tools": ["tools.screwdriver-flat"], "difficulty": 2},
    "model": m.model,
    "cameras": {
        "parts": {"pos": [0.0, 2.45, 1.95], "target": [0.0, 0, -0.03]},
        "work": {"pos": [-0.92, 1.25, 1.25], "target": [0.02, 0.10, 0.02]},
        "turn": {"pos": [-1.15, 1.1, 1.45], "target": [0, 0.17, 0]},
        "done": {"pos": [-1.2, 0.88, 1.35], "target": [0, 0.13, 0], "autoRotate": 12},
    },
    "states": states, "steps": m.steps,
}, sys.argv[1])
