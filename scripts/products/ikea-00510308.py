"""Genera products/ikea-00510308/product.json (NÄMMARÖ mesa de exterior, 75 × 63 × 75).

Uso: python3 scripts/products/ikea-00510308.py products/ikea-00510308/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí. Los gestos salen de nammaro_module.py.

Manual AA-2307895-1 (3 pasos). Tablero ya armado, con sus travesaños y una escuadra de chapa en cada esquina. En cada pata, una tuerca
de barril 116562 por la testa y una varilla 124419 por el chaflán (1); las patas entran en las esquinas del tablero boca abajo, con la
varilla por el agujero de la escuadra (2); arandela 106675 y tuerca 114577 con la llave 128632, y se le da la vuelta (3).
Coordenadas (de pie): x a lo largo (75), y arriba, z a través (63). Cada pata es un grupo girado 45°: su +z local mira al centro de la mesa.
"""
import math, sys
import nammaro_module as m
from nammaro_module import node, box, r, merge, vis, step, put, slide, tool

W, D, LEG, TY0, TY1 = 0.75, 0.63, 0.045, 0.726, 0.75
END, AH, AT, SET = 0.05, 0.06, 0.02, 0.004                      # tablas del borde; travesaños: alto, grosor y retranqueo
SY = 0.699                                                      # altura de la varilla
LX, LZ = W / 2 - LEG / 2, D / 2 - LEG / 2
ty, tt = (TY0 + TY1) / 2, TY1 - TY0
sw, sg = 0.06, (W - 10 * 0.06) / 9
CORNERS = (("a", -1, 1), ("b", 1, 1), ("c", 1, -1), ("d", -1, -1))
theta = {k: r(math.degrees(math.atan2(-sx, -sz))) for k, sx, sz in CORNERS}
kids = [*[box(f"top-b{k}", [0, ty, sz * (D - END) / 2], W, tt, END) for k, sz in enumerate((-1, 1))],
        *[box(f"top-s{k}", [-W / 2 + sw / 2 + k * (sw + sg), ty - (0 if k in (0, 9) else 0.001), 0], sw, tt - (0 if k in (0, 9) else 0.002), D - 2 * END) for k in range(10)],
        box("top-t", [0, TY0 - 0.0075, 0], W - 0.09, 0.015, 0.04),
        *[box(f"top-x{k}", [0, TY0 - AH / 2, sz * (D / 2 - SET - AT / 2)], W - 2 * LEG, AH, AT) for k, sz in enumerate((-1, 1))],
        *[box(f"top-z{k}", [sx * (W / 2 - SET - AT / 2), TY0 - AH / 2, 0], AT, AH, D - 2 * LEG) for k, sx in enumerate((-1, 1))]]
IN = SET + AT - LEG / 2                                         # la esquina de los travesaños cae 1,5 mm hacia dentro del centro de la pata
ZP = IN * math.sqrt(2)                                          # lo mismo en diagonal (z local de la pata)
kids += [node(f"plate-{k}", "lib:nammaro-corner-plate", [sx * (LX - IN), SY, sz * (LZ - IN)], rot=[0, theta[k], 0]) for k, sx, sz in CORNERS]
top = node("top", "group", [0, 0, 0], children=kids)
FACE = ZP + (0.055 * math.sqrt(0.5) + 0.002)                    # cara de dentro de la escuadra, en el z local de la pata
m.hw.clear(); m.DRILL.clear(); m.DIR.clear()
legs, sets, HW = [], [], []
for k, sx, sz in CORNERS:
    p, rot = [sx * LX, 0, sz * LZ], [0, theta[k], 0]
    legs.append(node(f"leg-{k}", "group", p, rot=rot, children=[node(f"leg-{k}-b", "lib:nammaro-table-leg", rot=[0, -45, 0]),
        node(f"bn-{k}", "lib:ikea-116562", [0, SY + 0.017, 0], rot=[0, -90, 0]), node(f"st-{k}", "lib:ikea-124419", [0, SY, 0.029], rot=[90, 0, 0])]))
    sets.append(node(f"set-{k}", "group", p, rot=rot, children=[node(f"wa-{k}", "lib:ikea-106675", [0, SY, FACE], rot=[90, 0, 0]), node(f"nu-{k}", "lib:ikea-114577", [0, SY, FACE + 0.002], rot=[90, 0, 0])]))
    m.DIR[f"bn-{k}"] = (0, -1, 0); m.DIR[f"st-{k}"] = m.DIR[f"wa-{k}"] = m.DIR[f"nu-{k}"] = (0, 0, -1); HW += [f"{h}-{k}" for h in ("bn", "st", "wa", "nu")]
KS = [k for k, *_ in CORNERS]; LEGS = [f"leg-{k}" for k in KS]
show = lambda id_, use, x, y=0.006, rot=[0, 0, 90]: node(id_, use, [x, y, 0.50], rot=rot, visible=False)
m.model[:] = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.9, "h": 0.002, "d": 1.5, "outline": False}, material="soft", visible=False),
    node("body", "group", children=[top, *legs, *sets]),
    show("show-st", "lib:ikea-124419", -0.26), show("show-bn", "lib:ikea-116562", -0.15, 0.008), show("show-wa", "lib:ikea-106675", -0.10, 0.002, None),
    show("show-nu", "lib:ikea-114577", -0.05, 0.002, None), show("show-key", "lib:ikea-128632", 0.03, 0.002, None)]
m.PARTS[:] = ["top", *LEGS]
states = {"bare": {"nodes": vis(HW, False)}}
UP = {"pos": [0, 0, 0], "rot": [0, 0, 0]}; FLIP = {"pos": [0, TY1 + 0.003, 0], "rot": [180, 0, 0]}
def at(k, local, pose_):
    """punto del grupo de la pata `k` en el mundo"""
    sx, sz = next((a, b) for q, a, b in CORNERS if q == k); t = math.radians(theta[k]); x, y, z = local
    return m.world([sx * LX + x * math.cos(t) + z * math.sin(t), y, sz * LZ - x * math.sin(t) + z * math.cos(t)], pose_)
def zoom(i, t, side, radius):
    return {"in": i, "at": [0, 0, 0], "radius": radius, "t": [r(v) for v in t], "view": [r(-v) for v in side]}

# --- comprobar piezas
LAY = lambda x, z0: {"pos": [r(x), 0.0255, r(z0)], "rot": [90, -135, 0]}                       # tumbada a lo largo de z, con el chaflán arriba y la testa hacia +z
st = {"blanket": {"visible": True}, "body": dict(UP)}
merge(st, vis([n["id"] for n in m.model if n["id"].startswith("show-")])); st["top"] = {"pos": [-0.42, TY1 + 0.003, -0.16], "rot": [180, 0, 0]}
for k, i in enumerate(LEGS): st[i] = LAY(0.14 + 0.13 * k, -0.50)
step("piezas", 7, "parts", st, [{"do": "highlight", "part": p, "t": [r(0.3 + 1.2 * k), r(1.5 + 1.2 * k)]} for k, p in enumerate(("top", LEGS, ["show-key"]))],
     parts=[("top", 1), ("leg-a", 4), ("st-a", 4), ("bn-a", 4), ("wa-a", 4), ("nu-a", 4), ("show-key", 1)], notes=["need-tools"])
m.steps[-1]["inventory"] = True
# --- 1 en cada pata: tuerca de barril por la testa y varilla por el chaflán
st = m.pose(LEGS, at=UP); acts = []
XS = (-0.30, -0.10, 0.10, 0.30)
for x, k in zip(XS, KS):
    j = KS.index(k); st[f"leg-{k}"] = {**LAY(x, -0.36), "visible": True}
    acts += put(st, f"bn-{k}", 0.5 + 0.25 * j, dur=0.9, turns=0, dist=0.09) + put(st, f"st-{k}", 2.6 + 0.35 * j, dur=1.1, turns=7, dist=0.09)
acts.append(tool("screwdriver-flat", [XS[0] + 0.10, 0.12, 0.50], [2.3, None], size=0.2))
step("paso-1", 5.4, "legs", st, acts, parts=[("bn-a", 4), ("st-a", 4)],
     zoom=[zoom("bn-a", [0.4, 2.5], [-0.75, 0.75, 0.55], 0.05), zoom("st-a", [2.5, 5.4], [-0.75, 0.6, 0.35], 0.06)], notes=["mark"])
# --- 2 las patas en las esquinas del tablero, boca abajo
D2 = [f"{h}-{k}" for k in KS for h in ("bn", "st")]
st = m.pose(["top", *LEGS], D2, at=FLIP); acts = []
for j, (k, sx, sz) in enumerate(CORNERS): acts += slide(st, f"leg-{k}", [sx * 0.13, 0, sz * 0.13], 0.4 + 0.35 * j, 1.1)
step("paso-2", 3.9, "work", st, acts, parts=[("leg-a", 4)], zoom=[zoom("st-c", [0.3, 3.9], [-0.55, 0.75, -0.55], 0.075)])
# --- 3 arandela y tuerca con la llave; se le da la vuelta
st = m.pose(["top", *LEGS], D2, at=FLIP); acts = []
for j, k in enumerate(KS): acts += put(st, f"wa-{k}", 0.4 + 0.2 * j, dur=0.7, turns=0, dist=0.05) + put(st, f"nu-{k}", 1.9 + 0.45 * j, dur=1.2, turns=6, dist=0.045)
w = at("c", [0, SY, FACE], FLIP); acts.append(tool("wrench", [w[0] - 0.10, w[1] + 0.16, w[2] + 0.02], [1.8, 4.7], size=0.2))
acts += [{"do": "lay", "part": "body", "to": {"pos": [0, 0.36, -0.36], "rot": [90, 0, 0]}, "t": [5.0, 5.9], "ease": "in"}, {"do": "lay", "part": "body", "to": UP, "t": [5.9, 6.8], "ease": "out"}]
step("paso-3", 7.8, "work", st, acts, parts=[("wa-a", 4), ("nu-a", 4), ("show-key", 1)], zoom=[zoom("wa-c", [0.3, 1.85], [-0.6, 0.65, -0.45], 0.05), zoom("nu-c", [1.85, 4.8], [-0.6, 0.65, -0.45], 0.05)])
END_ = {"blanket": {"visible": False}, "body": dict(UP)}; merge(END_, vis(m.PARTS + HW))
step("fin", 14, "done", END_, [])

m.write({
    "id": "ikea-00510308", "added": "2026-12-22T15:45:00Z", "brand": "IKEA", "name": "NÄMMARÖ", "reference": "00510308", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "manual": "AA-2307895-1",
    "dimensions": {"width_cm": 75, "depth_cm": 63, "height_cm": 75},
    "assembly": {"people": 1, "wallFix": False, "tools": ["tools.screwdriver-flat"], "difficulty": 1},
    "model": m.model,
    "cameras": {
        "parts": {"pos": [0.0, 2.1, 1.6], "target": [0, 0, 0.02]},
        "legs": {"pos": [-0.75, 0.85, 1.25], "target": [0, 0.0, 0.08]},
        "work": {"pos": [-1.15, 1.55, 1.75], "target": [0, 0.36, 0]},
        "done": {"pos": [-1.25, 1.3, 1.9], "target": [0, 0.36, 0], "autoRotate": 12},
    },
    "states": states, "steps": m.steps,
}, sys.argv[1])
