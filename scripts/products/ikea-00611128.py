"""Genera products/ikea-00611128/product.json (RAGGBERG perchero+estante 40x21x17, pino: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-00611128.py products/ikea-00611128/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2550269-3 (9 pasos). Caja de pino que se cuelga en la pared: trasera y frente (con el pomo para colgar) entre dos
laterales, una barra de delante a atrás por debajo (perchas) y un estante metido en una ranura de la trasera y del frente, a 4 cm
del borde de arriba. Los laterales se atornillan con 8 tornillos 100214 y la llave Allen metida en su mango; la barra, con un
tornillo corto 109562 por detrás de la trasera, y el pomo, con el largo 109564 por dentro del frente. Se marca en la pared con un
nivel por los dos agujeros de arriba de la trasera y se cuelga con dos tornillos de pared de cabeza redonda (no incluidos).
Coordenadas de la caja: x a lo ancho, y arriba, z hacia delante; origen abajo en el centro de la cara de atrás. Medidas del plano.
"""
import json, re, sys
from flat_tools import tool, fit_tools
from sino import screw_choice_sino, sino, EX_Y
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
W, H, D, T = 0.40, 0.17, 0.21, 0.015
IW = W - 2 * T                      # trasera, frente y estante: 37 cm entre los laterales
SX = W / 2 - T / 2                  # centro de los laterales
BZ, FZ = T / 2, D - T / 2           # centro de la trasera y del frente
SH0, SH1 = 0.113, 0.127             # estante: su cara de arriba a 4,3 cm del borde
GD = 0.005                          # hondo de la ranura del estante
ROD_Y, ROD_R = 0.052, 0.01          # barra de Ø 2 cm a la altura del pomo
WH_X, WH_Y = 0.14, 0.152            # agujeros para colgar, en la franja de arriba de la trasera
SCR_Y = (0.019, 0.152)              # tornillos de los laterales
Y0 = 1.40                           # en la pared: el borde de abajo a 1,40 m
groove = lambda side: [[r(SH0 - H / 2), r(SH1 - H / 2), GD, side]]

def side(sd):
    s = -1 if sd == "l" else 1
    kids = [box(f"side-{sd}-b", [0, H / 2, D / 2], T, H, D)]
    for k, (z, tag) in enumerate(((BZ, "b"), (FZ, "f"))):
        for j, y in enumerate(SCR_Y):
            kids.append(node(f"s{sd}-{tag}{j}", "lib:ikea-100214", [s * T / 2, y, z], rot=[0, 0, -90 * s]))
    return node(f"side-{sd}", "group", [s * SX, 0, 0], children=kids)

unit = node("unit", "group", children=[
    # trasera y frente: cajas giradas para que la ranura del estante quede en su cara de dentro (cara ±x local)
    node("back", "gen:box", [0, H / 2, BZ], rot=[0, 90, 0], params={"w": T, "h": H, "d": IW, "grooves": groove(-1)}),
    node("screw-rod", "lib:ikea-109562", [0, ROD_Y, 0], rot=[-90, 0, 0]),
    node("rod", "gen:cylinder", [0, ROD_Y, T - 0.006], params={"r": ROD_R, "h": r(D - 2 * T + 0.012), "axis": "z", "hole": True}),
    node("front-g", "group", children=[
        node("front", "gen:box", [0, H / 2, FZ], rot=[0, 90, 0], params={"w": T, "h": H, "d": IW, "grooves": groove(1)}),
        node("screw-knob", "lib:ikea-109564", [0, ROD_Y, D - T], rot=[-90, 0, 0]),
        node("knob", "lib:ikea-10132117", [0, ROD_Y, D], rot=[90, 0, 0])]),
    box("shelf", [0, (SH0 + SH1) / 2, D / 2], IW, SH1 - SH0, r(D - 2 * T + 2 * GD)),
    side("l"), side("r"),
    *[node(f"ws-{k}", "lib:wall-screw", [sx * WH_X, WH_Y, T], rot=[90, 0, 0]) for k, sx in ((1, -1), (2, 1))],
    # los dos agujeros para colgar (pasantes): una varilla dentro de la trasera que solo sirve para perforarla
    *[node(f"wh-{k}", "gen:cylinder", [sx * WH_X, WH_Y, -0.001], params={"r": 0.0025, "h": r(T + 0.002), "axis": "z", "hole": True}) for k, sx in ((1, -1), (2, 1))],
])
model = [
    node("blanket", "gen:box", [0, 0.001, 0.15], params={"w": 1.3, "h": 0.002, "d": 1.0, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, -0.01], params={"w": 3.0, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    unit,
    *[node(f"mk-{k}", "gen:disc", [sx * WH_X, r(Y0 + WH_Y), 0.0004], params={"r": 0.003}, visible=False) for k, sx in ((1, -1), (2, 1))],
    node("show-key", "lib:ikea-100092", [0.25, 0.0024, 0.3], rot=[-90, 0, 0], visible=False),
    node("show-handle", "lib:ikea-121030", [0.4, 0.006, 0.27], rot=[-90, 0, 0], visible=False),
]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
P = lambda id_: find(id_)["pos"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}

SL = [f"sl-{t}{j}" for t in "bf" for j in (0, 1)]; SR = [f"sr-{t}{j}" for t in "bf" for j in (0, 1)]
SRB = ["sr-b0", "sr-b1"]; SRF = ["sr-f0", "sr-f1"]
WS = ["ws-1", "ws-2"]; MK = ["mk-1", "mk-2"]
HW = SL + SR + WS + ["screw-rod", "screw-knob", "wh-1", "wh-2"]
states = {"bare": {"nodes": vis(HW, False)}, "wall": {"nodes": {"wall": {"visible": True}}}}
steps = []

def shank(id_):
    rot = find(id_).get("rot") or [0, 0, 0]
    if rot[2] == 90: return (1, 0, 0)
    if rot[2] == -90: return (-1, 0, 0)
    return (0, 0, 1) if rot[0] == -90 else (0, 0, -1)
def screw_in(id_, t0, dur=0.8, turns=4, dist=0.03):
    p, (dx, dy, dz) = P(id_), shank(id_)
    ax = "x" if (find(id_).get("rot") or [0, 0, 0])[2] else "y"
    st = {id_: {"visible": False, "pos": [r(p[0] - dx * dist), r(p[1] - dy * dist), r(p[2] - dz * dist)]}}
    return st, [{"do": "show", "part": id_, "t": [r(t0), r(t0 + 0.05)]}, {"do": "move", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]},
                {"do": "screw", "part": id_, "axis": ax, "turns": turns, "t": [r(t0), r(t0 + dur)]},
                {"do": "highlight", "part": id_, "t": [r(t0), r(t0 + dur + 0.1)]}]
def run(ids, t0, gap, **kw):
    st, acts = {}, []
    for i, id_ in enumerate(ids):
        s_, a_ = screw_in(id_, t0 + i * gap, **kw); st.update(s_); acts += a_
    return st, acts
def step(id_, dur, cam, st, acts, parts=None, zoom=None, notes=None, use=("bare",)):
    s = {"id": id_, "duration": r(dur), "camera": cam, "use": list(use), "state": st, "actions": acts}
    if parts: s["parts"] = parts
    if zoom: s["zoom"] = zoom
    if notes: s["notes"] = notes
    steps.append(s); return s

PARTS = ["back", "rod", "front-g", "shelf", "side-l", "side-r"]
def floor(shown, **extra):
    """sobre la manta, de pie; `shown`: piezas ya puestas"""
    st = {"blanket": {"visible": True}, "unit": {"pos": [0, 0.002, 0]}}
    st.update(vis([p for p in PARTS if p not in shown], False)); st.update(vis(shown)); st.update(extra)
    return st
FRONT_AWAY = {"pos": [0, 0, 0.3]}

# --- comprobar piezas: todo suelto sobre la manta
st = floor(PARTS, **vis(["show-key", "show-handle"]))
# todo tumbado y separado: trasera (con la ranura hacia arriba), frente (con el pomo hacia arriba) y estante en una columna,
# los dos laterales a la derecha, la barra entre medias y la llave con su mango delante
st["back"] = {"pos": [-0.2, r(T / 2), -0.18], "rot": [0, 90, -90]}
st["front-g"] = {"pos": [-0.2, r(T / 2 - FZ), r(0.08 + H / 2)], "rot": [-90, 0, 0]}
st["shelf"] = {"pos": [-0.2, 0.007, 0.285], "rot": [0, 0, 0]}
st["side-l"] = {"pos": [0.285, r(T / 2), -0.305], "rot": [0, 0, 90]}; st["side-r"] = {"pos": [0.285, r(T / 2), -0.055], "rot": [0, 0, 90]}
st["rod"] = {"pos": [0.08, ROD_R, 0.0], "rot": [0, 0, 0]}
step("piezas", 8, "parts", st,
     [{"do": "highlight", "part": ["back", "front-g", "shelf"], "t": [0.3, 1.6]}, {"do": "highlight", "part": ["side-l", "side-r", "rod"], "t": [1.6, 2.8]},
      {"do": "highlight", "part": ["show-key", "show-handle"], "t": [2.8, 4.0]}],
     parts=[{"part": "back", "qty": 1}, {"part": "front", "qty": 1}, {"part": "side-l-b", "qty": 2}, {"part": "shelf", "qty": 1},
            {"part": "rod", "qty": 1}, {"part": "knob", "qty": 1}, {"part": "sl-b0", "qty": 8}, {"part": "screw-knob", "qty": 1},
            {"part": "screw-rod", "qty": 1}, {"part": "show-key", "qty": 1}, {"part": "show-handle", "qty": 1}],
     notes=[{"type": "info", "text": "notes.need-tools"}, {"type": "warning", "text": "notes.wall-load"}])
steps[-1]["inventory"] = True

# --- 1 un lateral en la punta de la trasera, con dos tornillos
st = floor(["back", "side-r"]); p = P("side-r"); st["side-r"] = {"pos": [r(p[0] + 0.12), 0, 0]}
acts = [{"do": "move", "part": "side-r", "to": p, "t": [0.3, 1.2]}, {"do": "highlight", "part": "side-r", "t": [0.3, 1.4]}]
s_, a_ = run(SRB, 1.5, 1.0, turns=5); st.update(s_); acts += a_
acts.append(tool("allen", [0.32, 0.2, 0.1], [1.4, None], tilt=-30, size=0.12))
step("paso-1", 4.2, "work", st, acts, parts=[{"part": "side-r-b", "qty": 1}, {"part": "sr-b0", "qty": 2}],
     zoom=[{"in": "sr-b0", "at": [0, -0.01, 0], "radius": 0.03, "t": [1.5, 3.6], "view": [-1, -0.3, -0.4]}])

# --- 2 la barra, con el tornillo corto por detrás de la trasera
st = floor(["back", "side-r", "rod"], **vis(SRB)); p = P("rod"); st["rod"] = {"pos": [p[0], p[1], r(p[2] + 0.2)]}
acts = [{"do": "move", "part": "rod", "to": p, "t": [0.3, 1.2]}, {"do": "highlight", "part": "rod", "t": [0.3, 1.4]}]
s_, a_ = screw_in("screw-rod", 1.5, dur=1.0, turns=5); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [-0.12, 0.12, -0.12], [1.4, None], tilt=-40, size=0.14))
s2 = step("paso-2", 3.4, "back", st, acts, parts=[{"part": "rod", "qty": 1}, {"part": "screw-rod", "qty": 1}])
screw_choice_sino(s2, model, node, "lib:ikea-109562", "lib:ikea-109564", when=[0, 1.5])

# --- 3 el pomo en el frente, con el tornillo largo por dentro
st = floor(["back", "side-r", "rod", "front-g"], **vis(SRB + ["screw-rod"])); st["front-g"] = dict(FRONT_AWAY)
pk = P("knob"); st["knob"] = {"pos": [pk[0], pk[1], r(pk[2] + 0.08)]}
acts = [{"do": "move", "part": "knob", "to": pk, "t": [0.3, 1.1]}, {"do": "highlight", "part": "knob", "t": [0.3, 1.3]}]
s_, a_ = screw_in("screw-knob", 1.4, dur=1.0, turns=6, dist=0.04); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0.1, 0.16, 0.38], [1.3, None], tilt=-40, size=0.14))
s3 = step("paso-3", 3.3, "front", st, acts, parts=[{"part": "knob", "qty": 1}, {"part": "screw-knob", "qty": 1}])
screw_choice_sino(s3, model, node, "lib:ikea-109564", "lib:ikea-109562", when=[0, 1.4], prefix="ex-pick2")

# --- 4 el frente entra en la punta de la barra
st = floor(["back", "side-r", "rod", "front-g"], **vis(SRB + ["screw-rod", "screw-knob"])); st["front-g"] = dict(FRONT_AWAY)
acts = [{"do": "move", "part": "front-g", "to": [0, 0, 0], "t": [0.4, 1.8]}, {"do": "highlight", "part": "front", "t": [0.4, 2.0]}]
step("paso-4", 2.6, "work", st, acts, parts=[{"part": "front", "qty": 1}])

# --- 5 el lateral se atornilla al frente
st = floor(["back", "side-r", "rod", "front-g"], **vis(SRB + ["screw-rod", "screw-knob"]))
s_, a_ = run(SRF, 0.4, 1.0, turns=5); st.update(s_)
a_.append(tool("allen", [0.32, 0.2, 0.3], [0.3, None], tilt=-30, size=0.12))
step("paso-5", 3.0, "work", st, a_, parts=[{"part": "sr-b0", "qty": 2}],
     zoom=[{"in": "sr-f0", "at": [0, -0.01, 0], "radius": 0.03, "t": [0.4, 2.6], "view": [-1, -0.3, -0.4]}])
D5 = SRB + SRF + ["screw-rod", "screw-knob"]

# --- 6 el estante entra por el lado abierto, por las ranuras de la trasera y del frente
st = floor(["back", "side-r", "rod", "front-g", "shelf"], **vis(D5)); p = P("shelf"); st["shelf"] = {"pos": [r(p[0] - 0.42), p[1], p[2]]}
acts = [{"do": "move", "part": "shelf", "to": p, "t": [0.4, 2.0]}, {"do": "highlight", "part": "shelf", "t": [0.4, 2.2]}]
step("paso-6", 2.8, "work", st, acts, parts=[{"part": "shelf", "qty": 1}],
     zoom=[{"in": "front", "at": [GD - T / 2, r(SH1 - H / 2 + 0.002), r(IW / 2 - 0.01)], "radius": 0.025, "t": [0.3, 2.8], "view": [0.4, -0.3, 1]}])

# --- 7 el otro lateral, con cuatro tornillos
st = floor(PARTS, **vis(D5)); p = P("side-l"); st["side-l"] = {"pos": [r(p[0] - 0.12), 0, 0]}
acts = [{"do": "move", "part": "side-l", "to": p, "t": [0.3, 1.2]}, {"do": "highlight", "part": "side-l", "t": [0.3, 1.4]}]
s_, a_ = run(SL, 1.5, 0.7, turns=4); st.update(s_); acts += a_
acts.append(tool("allen", [-0.32, 0.2, 0.2], [1.4, None], tilt=-30, flip=True, size=0.12))
step("paso-7", 1.5 + 4 * 0.7 + 0.8, "work2", st, acts, parts=[{"part": "side-l-b", "qty": 1}, {"part": "sl-b0", "qty": 4}])
D7 = D5 + SL

# --- 8 en la pared: con el nivel encima, se marcan los dos agujeros de arriba de la trasera
ON_WALL = {"pos": [0, Y0, 0]}
st = floor(PARTS, **vis(D7)); st["blanket"] = {"visible": False}; st["unit"] = dict(ON_WALL)
acts = [tool("level", [0, r(Y0 + H + 0.03), 0.1], [0.3, None], size=0.3)]
for k, (mk, sx) in enumerate(zip(MK, (-1, 1))):
    a = 1.0 + k * 1.1
    acts += [{"do": "show", "part": mk, "t": [r(a), r(a + 0.05)]}, {"do": "click", "at": [sx * WH_X, r(Y0 + WH_Y), 0.02], "t": [r(a), r(a + 0.7)]},
             tool("pencil", [r(sx * WH_X + 0.04), r(Y0 + WH_Y + 0.05), 0.08], [r(a - 0.2), r(a + 0.9)], tilt=150, size=0.12)]
step("paso-8", 3.6, "wall", st, acts, use=("bare", "wall"),
     zoom=[{"in": "back", "at": [r(-T / 2), r(WH_Y - H / 2), r(-WH_X)], "radius": 0.025, "t": [0.8, 3.6], "view": [0.2, -0.5, -1]}])

# --- 9 dos tornillos de pared (no incluidos) por los agujeros
st = floor(PARTS, **vis(D7 + MK)); st["blanket"] = {"visible": False}; st["unit"] = dict(ON_WALL)
s_, a_ = run(WS, 0.4, 1.4, dur=1.2, turns=5, dist=0.05); st.update(s_)
a_.append(tool("screwdriver-cross", [0, r(Y0 + 0.1), 0.16], [0.3, None], tilt=-40, size=0.14))
step("paso-9", 3.6, "wall", st, a_, use=("bare", "wall"), notes=[{"type": "warning", "text": "notes.wall-screws"}])

END = floor(PARTS, **vis(D7 + WS)); END["blanket"] = {"visible": False}; END["unit"] = dict(ON_WALL)
step("fin", 14, "done", END, [], use=("bare", "wall"))

product = {
    "id": "ikea-00611128", "added": "2026-12-17T09:30:00Z", "brand": "IKEA", "name": "RAGGBERG", "reference": "00611128", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/raggberg-perchero-estante-pino-00611128/",
    "manual": "AA-2550269-3",
    "dimensions": {"width_cm": 40, "depth_cm": 21, "height_cm": 17},
    "assembly": {"people": 1, "wallFix": True, "tools": ["tools.screwdriver-cross", "tools.level", "tools.pencil"], "difficulty": 1},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.05, 1.0, 1.0], "target": [0, 0, 0.07]},
        "work": {"pos": [0.55, 0.45, 0.6], "target": [0, 0.08, 0.1]},
        "work2": {"pos": [-0.55, 0.45, 0.6], "target": [0, 0.08, 0.1]},
        "back": {"pos": [-0.3, 0.55, -0.5], "target": [0, 0.07, 0.08]},
        "front": {"pos": [0.35, 0.35, 0.9], "target": [0, 0.08, 0.25]},
        "wall": {"pos": [0.35, 1.75, 0.75], "target": [0, 1.5, 0.1]},
        "done": {"pos": [0.55, 1.65, 0.75], "target": [0, 1.48, 0.1], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
# paso 9: el manual compara el tipo de cabeza, redonda (sí) / avellanada (no): un trozo de trasera con cada tornillo apretado, visto de lado
def head_example(name, x, screw):
    return node(name, "group", [x, EX_Y, 0], visible=False, children=[
        node(f"{name}-wood", "gen:box", [0, -0.01, -0.01], params={"w": 0.04, "h": 0.02, "d": 0.02}), node(f"{name}-s", screw)])
model += [head_example("ex-head-ok", -30.0, "lib:wall-screw"), head_example("ex-head-no", -29.7, "lib:wall-screw-countersunk")]
sino(steps[-2], "ex-head-ok", "ex-head-no", [0, -0.001, 0], 0.011, [0.35, -0.25, -1])
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
