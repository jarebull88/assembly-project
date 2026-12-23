"""Genera products/ikea-60510310/product.json (NÄMMARÖ banco de jardín, 120 × 40 × 45).

Uso: python3 scripts/products/ikea-60510310.py products/ikea-60510310/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí. Los gestos y las posturas salen de nammaro_module.py.

Manual AA-2317312-4 (11 pasos), boca abajo sobre una superficie blanda: 4 espigas cortas en el asiento (1), los dos travesaños largos (2) con
8 tornillos 117794 (3); 8 espigas largas en sus extremos (4); los dos laterales a la vez (5). Aparte, los dos tirantes a los lados del listón
central con un perno 10089487 que se deja flojo (6); el conjunto se atornilla al asiento con 2 tornillos 117794 (7) y cada tirante al travesaño
bajo de su lateral con tuerca de barril 113107 y tornillo 117794 (8); se aprieta el perno flojo (9); 4 tornillos en los laterales (10) y 4 tuercas
113153 con 4 pernos 113134 en las patas (11). El manual acaba ahí: darle la vuelta es añadido nuestro, al final del paso 11.
Coordenadas (de pie): x a lo largo del banco, y arriba, z a través. Las secciones, a ojo. El tirante es la pieza lib:nammaro-bench-brace.
"""
import math, sys
import nammaro_module as m
from nammaro_module import node, box, r, merge, vis, step, put, tl, zm, slide, choose, nutpick, tighten, out, P, D995, D832, B117, B113, NUT, LEG, AH, AT, UP, FLIP
from sino import sino, flush_screw_sino

W, D, TY1, TY0 = 1.20, 0.40, 0.45, 0.426
AY = TY0 - AH / 2                                       # centro de los travesaños
LX, LZ = W / 2 - LEG / 2, D / 2 - LEG / 2               # centro de las patas
AXX, AZ = W / 2 - 0.004 - AT / 2, D / 2 - 0.004 - AT / 2     # centro de los travesaños, casi a ras de la pata
AX, AZL = W / 2 - LEG, D / 2 - LEG                        # hasta dónde llegan (de pata a pata)
RY, RH = 0.055, 0.045                                   # travesaño bajo de los laterales
FLIP["pos"] = [0, TY1 + 0.003, 0]                       # boca abajo: el asiento apoya en la manta
ty, tt = (TY0 + TY1) / 2, TY1 - TY0
END, EDGE, N, sp = 0.055, 0.055, 15, 0.011              # tablas de los extremos y de los bordes; lamas y hueco entre ellas
IZ = D / 2 - EDGE; sw = (W - 2 * END - (N + 1) * sp) / N
top = node("top", "group", [0, ty, 0], children=[
    *[box(f"top-e{k}", [sx * (W - END) / 2, 0, 0], END, tt, 2 * IZ) for k, sx in enumerate((-1, 1))],
    *[box(f"top-b{k}", [0, 0, sz * (D - EDGE) / 2], W, tt, EDGE) for k, sz in enumerate((-1, 1))],
    *[box(f"top-s{k}", [(k - (N - 1) / 2) * (sw + sp), 0.001, 0], sw, tt - 0.002, 2 * IZ) for k in range(N)]])
def apron(id_, z): return node(id_, "group", [0, AY, z], children=[box(f"{id_}-b", [0, 0, 0], 2 * AX, AH, AT)])
def unit(id_, sx):
    """lateral ya armado: dos patas con sus tacos, el travesaño de arriba y el bajo"""
    k = []; x = sx * (AXX - LX)
    for i, sz in enumerate((-1, 1)):
        k += [box(f"{id_}-g{i}", [0, (TY0 + 0.008) / 2, sz * LZ], LEG, TY0 - 0.008, LEG), box(f"{id_}-p{i}", [0, 0.004, sz * LZ], LEG - 0.01, 0.008, LEG - 0.01, material="dark")]
    return node(id_, "group", [sx * LX, 0, 0], children=[*k, box(f"{id_}-b", [x, AY, 0], AT, AH, 2 * AZL), box(f"{id_}-r", [x, RY, 0], AT, RH, 2 * AZL)])
MZ = AZ - AT / 2 - 0.002                                # el listón central va de un travesaño largo al otro
mid = node("mid", "group", [0, AY, 0], children=[box("mid-b", [0, 0, 0], AT, AH, 2 * MZ)])
BY, FT = RY + 0.343, 0.043                               # altura del perno que une tirantes y listón; grosor de la punta del tirante
brace = lambda id_, sx: node(id_, "lib:nammaro-bench-brace", [sx * AT / 2, BY, 0], rot=[0, 0 if sx > 0 else 180, 0])

m.hw.clear(); m.DRILL.clear(); m.DIR.clear(); hw = m.hw; DIR = m.DIR
LRS = (("l", -1), ("r", 1)); NS = (("n", -1), ("s", 1))
NUT2, B487, WA, NU6, KEY = ("lib:ikea-" + c for c in ("113107", "10089487", "113135", "113149", "108184"))
def add(id_, use, pos, rot, d):
    DIR[id_] = d; hw.append(node(id_, use, pos, rot=rot))
for e, sz in NS:
    for s, sx in LRS:
        add(f"d1-{e}{s}", D995, [sx * 0.395, TY0, sz * AZ], None, (0, 1, 0))
        for k, dy in enumerate((-0.02, 0.02)): add(f"d4-{e}{s}{k}", D832, [sx * AX, AY + dy, sz * AZ], [0, 0, 90], (-sx, 0, 0))
        m.nut(f"nu-{s}{e}", sx * (AX - 0.042), TY0 - AH, AY, sz * AZ)
        m.bolt(f"bs-{s}{e}", B113, (sx * W / 2, AY, sz * AZ), [0, 0, -90 * sx], (-sx, 0, 0))
    for k, x in enumerate((-0.46, -0.155, 0.155, 0.46)): m.bolt(f"ba-{e}{k}", B117, (x, TY0 - AH, sz * AZ), [180, 0, 0], (0, 1, 0))
    m.bolt(f"bm-{e}", B117, (0, TY0 - AH, sz * 0.095), [180, 0, 0], (0, 1, 0))
for s, sx in LRS:
    for k, z in enumerate((-0.085, 0.085)): m.bolt(f"bl-{s}{k}", B117, (sx * AXX, TY0 - AH, z), [180, 0, 0], (0, 1, 0))
    m.bolt(f"b8{s}", B117, (sx * (AXX + AT / 2), RY, 0), [0, 0, -90 * sx], (-sx, 0, 0))
    add(f"n8{s}", NUT2, [sx * (AT / 2 + 0.537), RY, -sx * 0.008], [-90 * sx, 0, 0], (0, 0, sx))
FX = AT / 2 + FT                                       # caras del escalón: a la izquierda, la cabeza del perno; a la derecha, arandela y tuerca
add("b6", B487, [-FX, BY, 0], [0, 0, 90], (1, 0, 0)); add("w6", WA, [FX, BY, 0], [0, 0, -90], (-1, 0, 0)); add("n6", NU6, [FX + 0.0016, BY, 0], [0, 0, -90], (-1, 0, 0))
BACK = 0.008                                          # el perno flojo asoma 8 mm

m.PARTS[:] = PARTS = ["top", "ap-n", "ap-s", "lu-l", "lu-r", "mid", "br-l", "br-r"]
def show(id_, use, x, y=0.006, rot=[0, 0, 90]): return node(id_, use, [x, y, 0.46], rot=rot, visible=False)
m.model[:] = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 2.5, "h": 0.002, "d": 1.7, "outline": False}, material="soft", visible=False),
    node("body", "group", children=[top, apron("ap-n", -AZ), apron("ap-s", AZ), unit("lu-l", -1), unit("lu-r", 1), mid, brace("br-l", -1), brace("br-r", 1), *hw, *m.DRILL]),
    show("show-b487", B487, -0.60), show("show-b113", B113, -0.44), show("show-b117", B117, -0.30), show("show-d4", D832, -0.18), show("show-d1", D995, -0.12),
    show("show-nut", NUT, -0.07), show("show-nu2", NUT2, -0.02), show("show-wa", WA, 0.03, 0.002, None), show("show-nu6", NU6, 0.07, 0.002, None),
    show("show-zkey", "lib:ikea-100001", 0.20, 0.004, [90, 0, 0]), show("show-key", KEY, 0.33, 0.002, None)]
HW = [n["id"] for n in hw]
states = {"bare": {"nodes": vis(HW + [n["id"] for n in m.DRILL], False)}}
pose = m.pose

# --- comprobar piezas
st = {"blanket": {"visible": True}, "body": dict(UP)}
merge(st, vis([n["id"] for n in m.model if n["id"].startswith("show-")]))
st["top"] = {"pos": [-0.40, 0.016, -0.42]}
st["lu-l"] = {"pos": [0.74, 0.026, -0.42], "rot": [0, 0, 90]}; st["lu-r"] = {"pos": [0.74, 0.026, 0.05], "rot": [0, 0, 90]}
for i, z in (("ap-n", -0.13), ("ap-s", -0.03)): st[i] = {"pos": [-0.42, 0.013, z], "rot": [90, 0, 0]}
for i, z in (("br-l", 0.10), ("br-r", 0.20)): st[i] = {"pos": [-0.96, 0.016, z], "rot": [90, 0, 33.5]}
st["mid"] = {"pos": [-0.78, 0.036, 0.32], "rot": [0, 90, 0]}
step("piezas", 8, "parts", st, [{"do": "highlight", "part": p, "t": [r(0.3 + 1.2 * k), r(1.5 + 1.2 * k)]} for k, p in enumerate(("top", ["ap-n", "ap-s"], ["lu-l", "lu-r"], ["br-l", "br-r"], "mid"))],
     parts=[("top", 1), ("ap-n", 2), ("lu-r", 2), ("br-r", 2), ("mid", 1), ("b6", 1), ("bs-rn", 4), ("ba-n0", 16), ("d4-nl0", 8), ("d1-nl", 4), ("nu-rn", 4), ("n8r", 2), ("w6", 1), ("n6", 1), ("show-zkey", 1), ("show-key", 1)],
     notes=["need-tools"])
m.steps[-1]["inventory"] = True
# --- 1 cuatro espigas cortas
D1 = [f"d1-{k}" for k in ("nl", "nr", "sr", "sl")]; shown = ["top"]; st = pose(shown); acts = []
for k, i in enumerate(D1): acts += put(st, i, 2.0 + 0.45 * k, dur=0.5, turns=0, dist=-0.12)
s = step("paso-1", 4.9, "flat", st, acts, parts=[("d1-nl", 4)], zoom=[zm("d1-nl", [2.0, 4.9], [-0.4, -0.7, -0.5], radius=0.035)])
choose(s, D995, [D832], (0, 1.9), c=0.0, radius=0.032); done = list(D1)
# --- 2 los dos travesaños largos
shown += ["ap-n", "ap-s"]; st = pose(shown, done); acts = slide(st, "ap-s", [0, -0.2, 0], 0.4, 1.1) + slide(st, "ap-n", [0, -0.2, 0], 0.9, 1.1)
step("paso-2", 3.4, "flat", st, acts, parts=[("ap-n", 2)], notes=["mark-c"], zoom=[zm("d1-nl", [0.4, 2.1], [-0.5, -0.45, -0.7], radius=0.05)])
# --- 3 ocho tornillos 117794
BA = [f"ba-{e}{k}" for e in "ns" for k in range(4)]
st = pose(shown, done); acts = [tl("allen-z", "ba-n1", [0.05, 0.20, -0.20], [2.0, None])]
for k, i in enumerate(BA): acts += put(st, i, 2.0 + 0.5 * k)
s = step("paso-3", 7.0, "flat", st, acts, parts=[("ba-n0", 8)], zoom=[zm("ba-n0", [2.0, 7.0], [-0.4, -0.8, -0.45])]); choose(s, B117, [B113, B487], (0, 1.9)); done += BA
# --- 4 ocho espigas largas
D4 = [f"d4-{e}{s_}{k}" for s_ in "lr" for e in "ns" for k in range(2)]; st = pose(shown, done); acts = []
for k, i in enumerate(D4): acts += put(st, i, 0.4 + 0.3 * k, dur=0.5, turns=0, dist=0.08)
step("paso-4", 3.9, "flat", st, acts, parts=[("d4-nl0", 8)], zoom=[zm("d4-nl1", [0.4, 3.9], [-0.75, -0.45, -0.45], radius=0.05)]); done += D4
# --- 5 los dos laterales sobre las espigas
shown += ["lu-l", "lu-r"]; st = pose(shown, done); acts = slide(st, "lu-l", [-0.22, 0, 0], 0.5, 1.3) + slide(st, "lu-r", [0.22, 0, 0], 1.1, 1.3)
step("paso-5", 3.6, "work", st, acts, parts=[("lu-r", 2)], zoom=[zm("d4-nl1", [0.2, 1.7], [-0.35, -0.55, -0.7], radius=0.06)])
# --- 6 aparte: los dos tirantes a los lados del listón central, con el perno flojo
SUB = ["mid", "br-l", "br-r"]; J = ["b6", "w6", "n6"]
LOW = {"pos": [0, TY0 + 0.003, 0], "rot": [180, 0, 0]}       # el conjunto solo, apoyado en la manta
st = pose(SUB, at=LOW); acts = slide(st, "br-l", [-0.14, 0, 0], 2.1, 0.9) + slide(st, "br-r", [0.14, 0, 0], 2.5, 0.9)
acts += put(st, "b6", 3.7, dur=1.1, turns=0, dist=0.17, end=BACK) + put(st, "w6", 4.9, dur=0.5, turns=0, dist=0.09) + put(st, "n6", 5.5, dur=0.9, turns=5, dist=0.08)
acts += [tl("allen-z", "b6", [-0.11, 0.05, 0.10], [4.8, None], at=LOW), tl("wrench", "n6", [0.17, 0.06, -0.12], [5.4, None], at=LOW)]
s = step("paso-6", 8.4, "sub", st, acts, parts=[("mid", 1), ("br-r", 2), ("b6", 1), ("w6", 1), ("n6", 1)],
         zoom=[zm("b6", [3.7, 4.9], [-0.55, -0.45, -0.75], at=LOW, radius=0.075), zm("n6", [4.9, 6.6], [0.6, -0.5, -0.7], at=LOW, radius=0.06)], notes=["mid-holes", "loose"])
def loose_pair(s, prefix, ok, no, t, x):
    """el perno en la cara de la madera: `ok` y `no` son cuánto asoma la cabeza en cada círculo"""
    flush_screw_sino(s, m.model, node, B487, x=x, when=[r(v) for v in t], sunk=-no, ok_depth=-ok, prefix=prefix)
loose_pair(s, "ex-loose6", 0.008, 0.0, (6.6, 8.4), -36.0)
for id_, x, big in (("ex-hole-ok", -70.0, True), ("ex-hole-no", -69.0, False)):      # la cara de arriba del listón: agujero ancho (sí) o estrecho (no)
    cyl = lambda i, rr, h, mat: node(f"{id_}-{i}", "gen:cylinder", [0, AH / 2, 0], params={"r": rr, "h": h, "seg": 28, "outline": False}, material=mat)
    m.model.append(node(id_, "group", [x, 12, 0], visible=False, children=[box(f"{id_}-w", [0, 0, 0], AT, AH, 0.12), *([cyl("a", 0.0078, 0.0003, "dark"), cyl("b", 0.0034, 0.0006, "black")] if big else [cyl("b", 0.0034, 0.0006, "black")])]))
sino(s, "ex-hole-ok", "ex-hole-no", [0, AH / 2 - 0.01, 0], 0.042, [-0.8, -0.8, -0.35], t=[0, 2.0])
choose(s, B487, [B117, B113], (2.0, 3.7)); LJ = {"b6": {"visible": True, "pos": out("b6", BACK)}, "w6": {"visible": True}, "n6": {"visible": True}}
# --- 7 el conjunto baja entre los travesaños y se atornilla al asiento
shown += SUB; st = pose(shown, done); merge(st, LJ); acts = []; up = 0.30
for i in SUB + J:
    p = st[i].get("pos") or P(i); st[i] = {**st[i], "pos": [p[0], r(p[1] - up), p[2]]}
    acts.append({"do": "move", "part": i, "to": p, "t": [0.5, 1.9]})
acts += [{"do": "highlight", "part": i, "t": [0.5, 2.1]} for i in SUB] + put(st, "bm-n", 2.6) + put(st, "bm-s", 3.6) + [tl("allen-z", "bm-n", [0.04, 0.22, 0.12], [2.6, None])]
s = step("paso-7", 5.4, "work", st, acts, parts=[("mid", 1), ("bm-n", 2)], zoom=[zm("bm-n", [2.3, 5.4], [0.5, -0.75, -0.45], radius=0.055)]); choose(s, B117, [B113], (0, 2.1)); done += ["bm-n", "bm-s"]
# --- 8 tuerca de barril en la punta de cada tirante y tornillo 117794 desde fuera
st = pose(shown, done); merge(st, LJ); acts = []
for k, s_ in enumerate("rl"): acts += put(st, f"n8{s_}", 3.4 + 0.4 * k, dur=0.6, turns=0, dist=0.07) + put(st, f"b8{s_}", 4.6 + 1.0 * k, dist=0.14)
acts += [tl("screwdriver-flat", "n8r", [-0.02, 0.05, 0.18], [3.3, None]), tl("allen-z", "b8r", [0.10, 0.08, 0.06], [4.5, None])]
s = step("paso-8", 7.2, "work", st, acts, parts=[("n8r", 2), ("b8r", 2)], zoom=[zm("n8r", [3.3, 4.6], [-0.45, -0.3, -0.85], radius=0.05), zm("b8r", [4.6, 7.2], [0.9, -0.4, -0.12], radius=0.05)], notes=["nut-hole"])
nutpick(s, NUT2, NUT, (1.7, 3.2)); choose(s, B117, [B113], (0, 1.7)); done += ["n8r", "n8l", "b8r", "b8l"]
# --- 9 se aprieta del todo el perno de los tirantes
st = pose(shown, done); merge(st, LJ); acts = tighten("b6", 1.0)
acts += [tl("allen-z", "b6", [-0.10, 0.10, 0.10], [0.5, 2.4])]
s = step("paso-9", 4.4, "near", st, acts, parts=[("b6", 1), ("show-zkey", 1)], zoom=[zm("b6", [0.3, 2.4], [-0.55, -0.45, -0.75], radius=0.05)])
loose_pair(s, "ex-tight9", 0.0, 0.008, (2.4, 4.4), -33.0); done += J
# --- 10 cuatro tornillos en los laterales
B = ["bl-l0", "bl-l1", "bl-r0", "bl-r1"]; st = pose(shown, done); acts = [tl("allen-z", "bl-l0", [0.10, 0.22, 0.05], [2.0, 3.5]), tl("allen-z", "bl-r0", [-0.10, 0.22, 0.05], [3.5, None])]
for k, i in enumerate(B): acts += put(st, i, 2.0 + 0.75 * k)
s = step("paso-10", 5.7, "work", st, acts, parts=[("bl-l0", 4)], zoom=[zm("bl-l0", [2.0, 5.7], [0.6, -0.75, -0.25])]); choose(s, B117, [B113], (0, 1.9)); done += B
# --- 11 cuatro tuercas de barril y cuatro pernos 113134 en las patas; y se le da la vuelta
K = ["ln", "ls", "rn", "rs"]; st = pose(shown, done); acts = []
for k, i in enumerate(K): acts += put(st, f"nu-{i}", 0.5 + 0.35 * k, dur=0.6, turns=0, dist=0.08) + put(st, f"bs-{i}", 2.4 + 0.8 * k, dist=0.14)
acts += [tl("screwdriver-flat", "nu-ln", [0.02, 0.18, 0.02], [0.4, 5.7]), tl("allen-z", "bs-ln", [-0.13, 0.04, -0.12], [2.3, 5.7])]
t0 = 6.2
for a, y, t1, e in ((150, 0.52, 6.6, "in"), (120, 0.46, 6.9, "linear"), (90, 0.26, 7.3, "linear"), (45, 0.17, 7.75, "linear"), (0, 0, 8.3, "out")):
    acts.append({"do": "lay", "part": "body", "to": {"pos": [0, y, r(-0.225 * math.sin(math.radians(a)))], "rot": [a, 0, 0]}, "t": [t0, t1], "ease": e}); t0 = t1
step("paso-11", 9.4, "work", st, acts, parts=[("nu-ln", 4), ("bs-ln", 4)], zoom=[zm("nu-ln", [0.4, 2.3], [0.4, -0.7, -0.55]), zm("bs-ln", [2.3, 5.8], [-0.75, -0.4, -0.5])], notes=["nut-hole", "flip"])
done += [f"nu-{i}" for i in K] + [f"bs-{i}" for i in K]
END_ = {"blanket": {"visible": False}, "body": dict(UP)}; merge(END_, vis(PARTS + done))
step("fin", 14, "done", END_, [])

m.write({
    "id": "ikea-60510310", "added": "2026-12-23T11:00:00Z", "brand": "IKEA", "name": "NÄMMARÖ", "reference": "60510310", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/nammaro-banco-jardin-tinte-marron-claro-60510310/",
    "manual": "AA-2317312-4",
    "dimensions": {"width_cm": 120, "depth_cm": 40, "height_cm": 45},
    "assembly": {"people": 1, "wallFix": False, "tools": ["tools.screwdriver-flat"], "difficulty": 2},
    "model": m.model,
    "cameras": {
        "parts": {"pos": [-0.10, 2.35, 1.35], "target": [-0.10, 0, 0.0]},
        "flat": {"pos": [-0.75, 1.1, 1.2], "target": [0.02, 0.0, 0.05]},
        "work": {"pos": [-1.0, 1.42, 1.75], "target": [0.0, 0.21, 0.05]},
        "sub": {"pos": [-0.62, 1.1, 1.5], "target": [-0.03, 0.17, 0.03]},
        "near": {"pos": [-0.6, 0.95, 1.1], "target": [0.0, 0.13, 0.03]},
        "done": {"pos": [-1.05, 0.9, 1.6], "target": [0, 0.19, 0], "autoRotate": 12},
    },
    "states": states, "steps": m.steps,
}, sys.argv[1])
