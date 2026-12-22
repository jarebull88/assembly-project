"""Genera products/ikea-90511105/product.json (NÄMMARÖ silla con reposabrazos de exterior, tinte marrón claro: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-90511105.py products/ikea-90511105/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2308985-2 (9 pasos, una persona). La misma construcción que el banco 30510302 en 56 cm de ancho, sin listón ni poste en medio.
Asiento boca abajo: el travesaño delantero con 2 tornillos 117794 (1). De pie sobre un extremo, el respaldo con 2 pernos 105089 y tuercas de
barril, sin apretar (2), y el travesaño trasero con 2 espigas (3). Un lateral, ya armado, baja sobre las lengüetas de los travesaños: 105089
con arandela al respaldo (4) y 2 tornillos 106581 con tuerca en los travesaños (5). Se le da la vuelta y lo mismo con el otro (6 y 7).
Se aprietan los 2 pernos del respaldo (8), se pone de pie y se aprietan los 6 de los laterales (9).

Coordenadas de `body`: x a lo ancho, y arriba, z hacia delante, con el asiento horizontal. Montada, el asiento cae 2,2° hacia atrás:
`body` lleva ese giro y los laterales el contrario. Medidas del plano (56 × 62 × 78, asiento a 42); las secciones, a ojo.
"""
import json, math, re, sys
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
TILT = 2.2                                   # caída del asiento hacia atrás
BW = 0.045                                   # ancho de los listones de fondo y de los postes del respaldo
SY0, SY1 = 0.3855, 0.4125                    # asiento (grosor)
SYC, ST = (SY0 + SY1) / 2, SY1 - SY0
ZF, ZB = 0.3265, -0.30                       # borde de delante y puntas de atrás del asiento
RY, RH, RT = 0.351, 0.069, 0.022             # travesaños: centro, alto y grosor
RZF, RZR = 0.301, -0.274                     # centro en z del travesaño delantero y del trasero
XB = 0.2255                                  # centro de los postes del respaldo
BKZ, BKT, BKL, BKA = -0.19, 0.027, 0.395, 17.5   # respaldo: z abajo, grosor, largo e inclinación respecto al asiento
XE = 0.2275                                  # centro de los listones de los lados del asiento
XI, XO = 0.25, 0.28                          # caras de dentro y de fuera de los laterales
SINK = 0.0023                                # la cabeza apretada queda a ras (hundida en su rebaje)
LOOSE = 0.0065                               # sin apretar, asoma unos 4 mm

seat = node("seat", "group", [0, 0, 0], children=[
    *[box(f"seat-e{k}", [sx * XE, SYC, (ZF + ZB) / 2], BW, ST, ZF - ZB) for k, sx in enumerate((-1, 1))],
    box("seat-front", [0, SYC, (ZF + 0.262) / 2], 2 * XI - 2 * BW, ST, ZF - 0.262),
    node("seat-nose", "gen:cylinder", [-XI, SYC, ZF], params={"r": r(ST / 2), "h": 2 * XI, "axis": "x", "seg": 24}),
    *[box(f"seat-s{k}", [0, SYC, 0.262 - 0.0385 - k * 0.062], 2 * XI - 2 * BW, ST - 0.005, 0.047) for k in range(7)]])
back = node("back", "group", [0, SY1, BKZ], rot=[-BKA, 0, 0], children=[
    *[box(f"back-e{k}", [sx * XB, BKL / 2, 0], BW, BKL, BKT) for k, sx in enumerate((-1, 1))],
    box("back-top", [0, BKL - 0.0225, 0], 2 * XB - BW, 0.045, BKT),
    *[box(f"back-s{k}", [0, 0.052 + k * 0.061, 0.002], 2 * XB - BW, 0.046, 0.014) for k in range(5)]])
def rail(id_, z):
    return node(id_, "group", [0, RY, z], children=[box(f"{id_}-b", [0, 0, 0], 2 * XI, RH, RT),
        *[box(f"{id_}-t{k}", [sx * (XI + 0.0055), 0, 0], 0.011, 0.04, 0.012) for k, sx in enumerate((-1, 1))]])
rf, rr = rail("rf", RZF), rail("rr", RZR)
ct, sn = math.cos(math.radians(TILT)), math.sin(math.radians(TILT))
to_frame = lambda y, z: (y * ct + z * sn, -y * sn + z * ct)          # del asiento al lateral (vertical de verdad)
to_core = lambda y, z: (y * ct - z * sn, y * sn + z * ct)
LZ = 0.2875                                  # centro de las patas (62 cm de fondo)
def frame(id_, sx):
    """lateral ya armado: dos patas, reposabrazos encima, travesaño bajo, pletinas de unión y tacos"""
    x = sx * (XI + XO) / 2; T = XO - XI; k = []
    for e, z in (("f", LZ), ("b", -LZ)):
        q = -1 if z > 0 else 1
        k += [box(f"{id_}-{e}", [x, 0.3065, z], T, 0.597, BW), box(f"{id_}-{e}p", [x, 0.004, z], T - 0.008, 0.008, BW - 0.012, material="dark"),
              box(f"{id_}-{e}k1", [x, 0.592, z + q * (BW / 2 + 0.001)], 0.02, 0.026, 0.002, material="metal"),
              box(f"{id_}-{e}k2", [x, 0.052, z + q * (BW / 2 + 0.001)], 0.02, 0.026, 0.002, material="metal")]
        yy, zz = to_frame(RY, RZF if z > 0 else RZR)
        k += [box(f"{id_}-{e}h", [sx * (XI - 0.0001), yy, zz], 0.0006, 0.043, 0.015, material="black")]      # caja donde entra la lengüeta
    k += [box(f"{id_}-arm", [x, 0.62, 0], T, 0.03, 0.62), box(f"{id_}-low", [x, 0.08, 0], T, 0.03, 2 * LZ - BW)]
    return node(id_, "group", [0, 0, 0], rot=[TILT, 0, 0], children=k)
sl, sr = frame("sl", -1), frame("sr", 1)

NUT, B117, B105, B106, DW, WA = ("lib:ikea-" + c for c in ("113107", "117794", "105089", "106581", "128995", "10089384"))
SIDES = (("r", 1), ("l", -1))
hw, DIR = [], {}
def bolt(id_, use, head, rot, d):
    """`head`: punto de la cara donde entra; `d`: hacia dónde va el vástago. Montado queda a ras"""
    DIR[id_] = d; hw.append(node(id_, use, [head[k] + d[k] * SINK for k in range(3)], rot=rot))
def nut(id_, pos, rot, d):
    DIR[id_] = d; hw.append(node(id_, NUT, pos, rot=rot))
def dowel(id_, pos):
    DIR[id_] = (0, 1, 0); hw.append(node(id_, DW, pos))
E = 0.0003                                   # las tuercas quedan a ras (0,3 mm fuera, para que se perfore la cara)
# 1: del canto de abajo del travesaño delantero al listón de delante
for k, x in enumerate((-0.15, 0.15)): bolt(f"a{k}", B117, (x, RY - RH / 2, RZF), [180, 0, 0], (0, 1, 0))
# 2: pernos 105089 por los listones de los lados hacia los postes, con la tuerca por detrás del respaldo
for s, sx in SIDES:
    bolt(f"b2{s}", B105, (sx * XB, SY0, -0.202), [180, 0, 0], (0, 1, 0))
    nut(f"n2{s}", [sx * XB, SY1 + 0.02, -0.2106], [-90, 90, 0], (0, 0, 1))
# 3: dos espigas entre las puntas del asiento y el travesaño trasero
for s, sx in SIDES: dowel(f"d3{s}", [sx * XE, SY0, RZR])
# 4 y 6: perno 105089 con arandela por el reposabrazos hacia el respaldo. 5 y 7: tornillos 106581 por las patas hacia los travesaños
ay, az = to_core(0.62, -0.284)
for s, sx in SIDES:
    rot, d = [0, 0, -90 * sx], (-sx, 0, 0)
    bolt(f"b4{s}", B105, (sx * XO, ay, az), rot, d)
    hw.append(node(f"w4{s}", WA, [sx * (XB + BW / 2), ay, az], rot=[0, 0, -90 * sx]))
    zf, zb = RZF - RT / 2 - E + 0.008, RZR + RT / 2 + E - 0.008
    bolt(f"b5{s}f", B106, (sx * XO, RY, zf), rot, d); nut(f"n5{s}f", [sx * 0.202, RY, zf - 0.008], [-90, 0, 0], (0, 0, 1))
    bolt(f"b5{s}b", B106, (sx * XO, RY, zb), rot, d); nut(f"n5{s}b", [sx * 0.202, RY, zb + 0.008], [90, 0, 0], (0, 0, -1))

body = node("body", "group", children=[seat, back, rf, rr, sl, sr, *hw])
show = lambda id_, use, x, y=0.004, rot=[0, 0, 90]: node(id_, use, [x, y, 0.64], rot=rot, visible=False)
model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 2.1, "h": 0.002, "d": 1.6, "outline": False}, material="soft", visible=False),
    body,
    show("show-b106", B106, -0.46, 0.008), show("show-b117", B117, -0.28, 0.008), show("show-b105", B105, -0.12, 0.008),
    show("show-dw", DW, 0.0), show("show-nut", NUT, 0.07, 0.006), show("show-wa", WA, 0.13, 0.002, None), show("show-zkey", "lib:ikea-100001", 0.28, 0.004, [90, 0, 0]),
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
states = {"bare": {"nodes": vis(HW, False)}}

# ---------------- posturas de la silla ----------------
UP = {"pos": [0, 0, 0], "rot": [-TILT, 0, 0]}                 # montado, de frente
FLAT = {"pos": [0, SY1 + 0.003, 0], "rot": [180, 0, 0]}       # asiento boca abajo sobre la manta
STAND = {"pos": [-0.40, 0.264, 0], "rot": [180, 0, -90]}      # de pie sobre el extremo izquierdo (el derecho, arriba)
OVER = {"pos": [0.40, XO + 0.003, 0], "rot": [180, 0, 90]}    # dado la vuelta: apoyado en el lateral derecho
BACKV = {"pos": [0, 0, 0], "rot": [180 + TILT, 0, 180]}       # montado, visto por detrás
def world(p, pose):
    """punto de la silla en el mundo (giros XYZ, como Three.js)"""
    x, y, z = p; a, b, c = (math.radians(v) for v in pose["rot"])
    x, y = x * math.cos(c) - y * math.sin(c), x * math.sin(c) + y * math.cos(c)
    y, z = y * math.cos(a) - z * math.sin(a), y * math.sin(a) + z * math.cos(a)
    return [x + pose["pos"][0], y + pose["pos"][1], z + pose["pos"][2]]
PARTS = ["seat", "back", "rf", "rr", "sl", "sr"]
def pose(shown, at, done=(), loose=()):
    st = {"blanket": {"visible": True}, "body": dict(at)}
    merge(st, vis([p for p in PARTS if p not in shown], False)); merge(st, vis(shown)); merge(st, vis(done))
    merge(st, {i: {"visible": True, "pos": out(i, LOOSE)} for i in loose}); return st
def out(i, dist):
    return [r(P(i)[k] - DIR[i][k] * dist) for k in range(3)]
def slide(st, i, d, t0, dur=1.0):
    p = P(i); st[i] = {**st.get(i, {}), "pos": [r(p[k] + d[k]) for k in range(3)]}
    return [{"do": "move", "part": i, "to": p, "t": [r(t0), r(t0 + dur)]}, {"do": "highlight", "part": i, "t": [r(t0), r(t0 + dur + 0.2)]}]
AXIS = lambda i: "x" if (find(i).get("rot") or [0, 0, 0])[2] else "y"      # eje de Euler que hace girar el herraje sobre sí mismo
def put(st, i, t, dur=0.9, turns=6, dist=0.11, end=0.0):
    """el herraje entra en línea recta (girando si es un tornillo) y se queda a `end` de su sitio"""
    st[i] = {"visible": False, "pos": out(i, dist)}
    a = [{"do": "show", "part": i, "t": [r(t), r(t + 0.05)]}, {"do": "move", "part": i, "to": out(i, end), "t": [r(t), r(t + dur)]}, {"do": "highlight", "part": i, "t": [r(t), r(t + dur + 0.1)]}]
    if turns: a.append({"do": "screw", "part": i, "axis": AXIS(i), "turns": turns, "t": [r(t), r(t + dur)]})
    return a
nut_in = lambda st, i, t: put(st, i, t, dur=0.6, turns=0, dist=0.05)
def tighten(i, t):
    return [{"do": "move", "part": i, "to": P(i), "t": [r(t), r(t + 0.5)]}, {"do": "screw", "part": i, "axis": AXIS(i), "turns": 2, "t": [r(t), r(t + 0.5)]},
            {"do": "highlight", "part": i, "t": [r(t), r(t + 0.6)]}]
def tl(icon, i, at, d, t, size=0.2):
    """herramienta junto al herraje `i`, desplazada `d` en el mundo"""
    w = world(P(i), at); return tool(icon, [w[k] + d[k] for k in range(3)], t, size=size)
steps = []
def step(id_, dur, cam, st, acts, parts=None, zoom=None, notes=None):
    s = {"id": id_, "duration": r(dur), "camera": cam, "use": ["bare"], "state": st, "actions": acts}
    if parts: s["parts"] = [{"part": p, "qty": q} for p, q in parts]
    if zoom: s["zoom"] = zoom
    if notes: s["notes"] = [{"type": "info", "text": f"notes.{n}"} for n in notes]
    steps.append(s); return s
def zm(i, t, side, pose_, at=(0, 0, 0), radius=0.045):
    """círculo sobre el herraje `i`, mirado desde `side` (dirección en la silla, tal como está en `pose_`)"""
    o, w = world((0, 0, 0), pose_), world(side, pose_); view = [r(o[k] - w[k]) for k in range(3)]
    return {"in": i, "at": list(at), "radius": radius, "t": [r(t[0]), r(t[1])], "view": list(view)}
def pick(s, ok, *no, t=(0, 1.8)):
    """«este tornillo sí, estos no»: el bueno en un círculo y los que el manual tacha, juntos en el otro"""
    a, b = f"pick-{ok[-6:]}-ok", f"pick-{ok[-6:]}-no" + str(len(no))
    x = {B117: -40.0, B105: -42.0}.get(ok, -44.0) - 5 * len(no)
    for id_, x0, uses in ((a + str(len(no)), x, (ok,)), (b, x + 0.4, no)):
        if not any(n["id"] == id_ for n in model):
            model.append(node(id_, "group", [x0, 12, 0], visible=False, children=[node(f"{id_}-{k}", u, [(k - (len(uses) - 1) / 2) * 0.03, 0.05, 0]) for k, u in enumerate(uses)]))
    sino(s, a + str(len(no)), b, [0, 0, 0], 0.062, [0.2, -0.15, -1], t=list(t))

# --- comprobar piezas: todo suelto sobre la manta
st = {"blanket": {"visible": True}, "body": {"pos": [0, 0, 0], "rot": [0, 0, 0]}}
merge(st, vis([n["id"] for n in model if n["id"].startswith("show-")]))
st["seat"] = {"pos": [0, -SY0 + 0.003, -0.42]}
st["back"] = {"pos": [0, 0.017, 0.35], "rot": [-90, 0, 0]}
st["rf"] = {"pos": [0, 0.014, 0.43], "rot": [90, 0, 0]}; st["rr"] = {"pos": [0, 0.014, 0.54], "rot": [90, 0, 0]}
st["sr"] = {"pos": [-0.33, XI * -1 + 0.003, -0.05], "rot": [0, 0, 90]}; st["sl"] = {"pos": [0.33, XI * -1 + 0.003, -0.05], "rot": [0, 0, -90]}
step("piezas", 8, "parts", st,
     [{"do": "highlight", "part": p, "t": [r(0.3 + 1.2 * k), r(1.5 + 1.2 * k)]} for k, p in enumerate(("seat", "back", ["rf", "rr"], ["sl", "sr"]))],
     parts=[("seat", 1), ("back", 1), ("rf", 1), ("rr", 1), ("sr", 2), ("b5rf", 4), ("a0", 2), ("b2r", 4), ("d3r", 2), ("n2r", 6), ("w4r", 2), ("show-zkey", 1)],
     notes=["need-tools"])
steps[-1]["inventory"] = True

# --- 1 travesaño delantero sobre el asiento boca abajo, con dos tornillos 117794
A = ["a0", "a1"]
st = pose(["seat", "rf"], FLAT); acts = slide(st, "rf", [0, -0.16, 0], 1.0, 1.0)
for k, i in enumerate(A): acts += put(st, i, 2.3 + 1.0 * k)
acts += [tl("allen-z", "a0", FLAT, [0.10, 0.18, 0.05], [2.2, 3.3]), tl("allen-z", "a1", FLAT, [0.10, 0.18, 0.05], [3.3, None])]
s = step("paso-1", 4.8, "flat", st, acts, parts=[("rf", 1), ("a0", 2)], zoom=[zm("a1", [2.2, 4.8], [0.35, -0.7, -0.6], FLAT)], notes=["rf-side"])
pick(s, B117, B106, B105, t=(0, 2.2))
D = A
# --- 2 el asiento se pone de pie sobre un extremo; el respaldo con dos tuercas y dos pernos 105089, sin apretar del todo
st = pose(["seat", "rf", "back"], FLAT, D)
acts = [{"do": "lay", "part": "body", "to": {"pos": [-0.25, 0.52, 0], "rot": [180, 0, -45]}, "t": [0.2, 0.9], "ease": "in"},
        {"do": "lay", "part": "body", "to": STAND, "t": [0.9, 1.6], "ease": "out"}]
back_v = [0, math.cos(math.radians(BKA)) * 0.2, -math.sin(math.radians(BKA)) * 0.2]
st["back"] = {"visible": False}; acts += slide(st, "back", back_v, 1.9, 1.0) + [{"do": "show", "part": "back", "t": [1.7, 1.75]}]
for k, s_ in enumerate("rl"): acts += nut_in(st, f"n2{s_}", 3.3 + 0.3 * k) + put(st, f"b2{s_}", 4.5 + 1.0 * k, dist=0.12, end=LOOSE)
acts += [tl("screwdriver-flat", "n2r", STAND, [0.02, 0.10, 0.18], [3.2, 4.4]), tl("allen-z", "b2r", STAND, [-0.18, 0.08, 0.05], [4.4, None])]
s = step("paso-2", 8.4, "stand", st, acts, parts=[("back", 1), ("n2r", 2), ("b2r", 2)],
         zoom=[zm("n2r", [3.2, 4.4], [-0.35, 0.55, -0.8], STAND), zm("b2r", [4.4, 6.6], [-0.5, -0.7, -0.4], STAND)], notes=["back-side", "loose"])
pick(s, B105, B106, t=(0, 3.0)); loose_screw_sino(s, model, node, B105, when=[6.6, 8.4])
L = ["b2r", "b2l"]; D = D + ["n2r", "n2l"]
# --- 3 travesaño trasero con dos espigas en las puntas del asiento
D3 = ["d3r", "d3l"]
st = pose(["seat", "rf", "back", "rr"], STAND, D, L); acts = slide(st, "rr", [0, -0.2, 0], 1.3, 1.1)
for i in D3:
    st[i] = {"visible": False, "pos": [P(i)[0], r(P(i)[1] - 0.08), P(i)[2]]}
    acts += [{"do": "show", "part": i, "t": [0.3, 0.35]}, {"do": "move", "part": i, "to": P(i), "t": [0.5, 1.1]}, {"do": "highlight", "part": i, "t": [0.3, 1.3]}]
step("paso-3", 3.4, "stand", st, acts, parts=[("d3r", 2), ("rr", 1)], zoom=[zm("d3r", [0.3, 3.4], [0.4, -0.55, -0.7], STAND, at=(0, -0.012, 0), radius=0.06)], notes=["rr-side"])
D = D + D3
CORE = ["seat", "rf", "back", "rr"]

def side(n, s_, at, cam, shown, pre, D, L, view_y):
    """un lateral: baja sobre las lengüetas y perno 105089 con arandela (paso n); dos tornillos 106581 con tuerca (paso n + 1)"""
    sx = 1 if s_ == "r" else -1; fr = f"s{s_}"; t = pre
    st = pose(CORE + shown + [fr], at, D, L); acts = slide(st, fr, [sx * 0.24, 0, 0], t + 0.5, 1.3)
    w, b = f"w4{s_}", f"b4{s_}"
    st[w] = {"visible": False, "pos": [r(P(w)[0] + sx * 0.03), *P(w)[1:]]}
    acts += [{"do": "show", "part": w, "t": [r(t + 0.1), r(t + 0.15)]}, {"do": "move", "part": w, "to": P(w), "t": [r(t + 0.2), r(t + 0.5)]}, {"do": "highlight", "part": w, "t": [r(t + 0.1), r(t + 0.9)]}]
    acts += put(st, b, t + 2.2, dist=0.12, end=LOOSE) + [tl("allen-z", b, at, [0.10, 0.20, 0.05], [t + 2.1, None])]
    s = step(f"paso-{n}", t + 5.0, cam, st, acts, parts=[(fr, 1), (w, 1), (b, 1)],
             zoom=[zm(w, [t + 0.1, t + 2.1], [sx * 0.7, view_y, -0.6], at, radius=0.05), zm(b, [t + 2.1, t + 3.5], [sx * 0.7, view_y, -0.6], at)], notes=["frame-side", "loose"])
    pick(s, B105, B106, t=(0, t + 0.1) if t > 1 else (t + 0.1, t + 1.9))
    loose_screw_sino(s, model, node, B105, when=[r(t + 3.5), r(t + 5.0)])
    D = D + [w]; L = L + [b]
    st = pose(CORE + shown + [fr], at, D, L); acts = []; N, B = [f"n5{s_}b", f"n5{s_}f"], [f"b5{s_}b", f"b5{s_}f"]
    for k in range(2): acts += nut_in(st, N[k], 1.9 + 0.3 * k) + put(st, B[k], 3.0 + 1.1 * k, dist=0.15, end=LOOSE)
    acts += [tl("screwdriver-flat", N[0], at, [0, 0.02, -0.2], [1.8, 2.9]), tl("allen-z", B[0], at, [0.06, 0.24, 0.02], [2.9, 4.0]), tl("allen-z", B[1], at, [0.06, 0.24, 0.02], [4.0, None])]
    s = step(f"paso-{n + 1}", 7.0, cam, st, acts, parts=[(N[0], 2), (B[0], 2)],
             zoom=[zm(N[0], [1.8, 2.9], [-sx * 0.5, -0.55, 0.65], at, radius=0.05), zm(B[0], [2.9, 5.3], [sx * 0.7, -0.5, -0.5], at)], notes=["loose"])
    pick(s, B106, B105); loose_screw_sino(s, model, node, B106, when=[5.4, 7.0], x=-37.0, prefix="ex-loose2")
    return D + N, L + B
# --- 4 y 5 primer lateral (queda arriba)
D, L = side(4, "r", STAND, "standup", [], 0, D, L, -0.3)
# --- 6 y 7 se le da la vuelta y se pone el otro lateral igual
D, L = side(6, "l", OVER, "over", ["sr"], 2.2, D, L, -0.3)
s6 = next(s for s in steps if s["id"] == "paso-6")
s6["state"]["body"] = dict(STAND); s6["state"]["sl"]["visible"] = False
TURN = [(-60, 0.72, 0.6, "in"), (-25, 0.92, 0.9, "linear"), (25, 0.92, 1.3, "linear"), (60, 0.72, 1.6, "linear")]     # giro, altura (para no rozar el suelo) y hasta cuándo
t0 = 0.2; s6_turn = []
for a_, y_, t1, e_ in TURN:
    s6_turn.append({"do": "lay", "part": "body", "to": {"pos": [r(0.4 * a_ / 90), y_, 0], "rot": [180, 0, a_]}, "t": [t0, t1], "ease": e_}); t0 = t1
s6_turn.append({"do": "lay", "part": "body", "to": OVER, "t": [t0, 2.0], "ease": "out"})
s6["actions"] = s6_turn + [{"do": "show", "part": "sl", "t": [2.2, 2.25]}] + s6["actions"]
ALL = CORE + ["sr", "sl"]
# --- 8 se aprietan los dos pernos del respaldo, por debajo del asiento
st = pose(ALL, OVER, D, L); acts = tighten("b2l", 0.8) + tighten("b2r", 1.8) + [tl("allen-z", "b2l", OVER, [0.12, 0.12, 0.05], [0.6, 1.7]), tl("allen-z", "b2r", OVER, [0.12, 0.14, 0.05], [1.7, 2.8])]
s = step("paso-8", 4.4, "over", st, acts, parts=[("b2r", 2), ("show-zkey", 1)], zoom=[zm("b2l", [0.4, 2.6], [0.45, -0.8, 0.35], OVER)])
flush_screw_sino(s, model, node, B105, when=[2.7, 4.4], sunk=-0.004, ok_depth=SINK, prefix="ex-tight")
D = D + ["b2r", "b2l"]; L = [i for i in L if i not in ("b2r", "b2l")]
# --- 9 se pone de pie y se aprietan los seis tornillos de los laterales
st = pose(ALL, OVER, D, L)
acts = [{"do": "lay", "part": "body", "to": {"pos": [0.18, 0.28, 0], "rot": [180, 0, 135]}, "t": [0.2, 1.0], "ease": "in"}, {"do": "lay", "part": "body", "to": BACKV, "t": [1.0, 1.8], "ease": "out"}]
SIX = ["b4l", "b5lb", "b5lf", "b4r", "b5rb", "b5rf"]
for k, i in enumerate(SIX): acts += tighten(i, 2.3 + 0.6 * k)
acts += [tl("allen-z", "b5lb", BACKV, [0.08, 0.10, 0.08], [2.2, 4.1]), tl("allen-z", "b5rb", BACKV, [-0.08, 0.10, 0.08], [4.1, 6.0])]
s = step("paso-9", 7.8, "rear", st, acts, parts=[("b4r", 2), ("b5rf", 4), ("show-zkey", 1)], zoom=[zm("b5lb", [2.2, 5.9], [-0.75, 0.3, -0.55], BACKV)])
flush_screw_sino(s, model, node, B105, when=[6.0, 7.8], sunk=-0.004, ok_depth=SINK, prefix="ex-tight")

END = {"blanket": {"visible": False}, "body": dict(UP)}; merge(END, vis(ALL + HW))
step("fin", 14, "done", END, [])

product = {
    "id": "ikea-90511105", "added": "2026-12-22T17:30:00Z", "brand": "IKEA", "name": "NÄMMARÖ", "reference": "90511105", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "manual": "AA-2308985-2",
    "dimensions": {"width_cm": 56, "depth_cm": 62, "height_cm": 78},
    "assembly": {"people": 1, "wallFix": False, "tools": ["tools.screwdriver-flat"], "difficulty": 3},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.0, 2.75, 1.65], "target": [0, 0, 0.13]},
        "flat": {"pos": [0.5, 1.0, 1.2], "target": [0, 0.08, -0.05]},
        "stand": {"pos": [-1.35, 1.1, 1.15], "target": [0.05, 0.24, 0]},
        "standup": {"pos": [-1.5, 1.5, 1.4], "target": [0, 0.33, 0]},
        "over": {"pos": [1.5, 1.5, 1.4], "target": [0, 0.33, 0]},
        "rear": {"pos": [1.35, 1.25, 1.75], "target": [0, 0.40, 0]},
        "done": {"pos": [1.2, 1.0, 1.85], "target": [0, 0.30, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out_ = json.dumps(product, ensure_ascii=False, indent=2)
out_ = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out_)
open(sys.argv[1], 'w').write(out_ + '\n')
