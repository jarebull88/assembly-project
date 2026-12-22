"""Genera products/ikea-00594930/product.json (NÄMMARÖ respaldo de sofá exterior, 77 cm).

Uso: python3 scripts/products/ikea-00594930.py products/ikea-00594930/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2317113-1 (3 pasos): respaldo boca abajo y un soporte sobre cada poste con un perno 114575 por detrás (1); se le da la
vuelta y otros dos pernos por delante (2); de pie se aprietan los cuatro (3). El manual dibuja la versión estrecha, sin poste en medio;
el montaje es el mismo. Las pletinas y los tornillos de madera son para fijarlo al módulo, que va en otro manual.
Coordenadas (de pie): x a lo ancho, y arriba, z hacia delante; z = 0 es la cara de atrás de los soportes. Medidas del plano
(77 × 12 × 56); los perfiles, medidos sobre él.
"""
import math, sys
import nammaro_module as m
from nammaro_module import node, box, r, merge, vis, step, put, tighten, tl, zm, slide
from sino import loose_screw_sino, flush_screw_sino

B575 = "lib:ikea-114575"
X, PW = 0.374, 0.022                                  # centro y ancho de los postes de los lados
POST = [[0, 0.56], [0.058, 0.56], [0.12, 0.23], [0.0985, 0.15], [0.0775, 0.148]]          # perfil [z, y]
MID = [[0, 0.56], [0.058, 0.56], [0.12, 0.23], [0.1125, 0.202], [0.0673, 0.202]]
LEGP = [[0, 0], [0.027, 0], [0.0775, 0.148], [0.038, 0.358], [0, 0.358]]
A = math.atan2(0.062, 0.33); B = math.atan2(0.0215, 0.08)                                 # inclinación de arriba y de la parte de abajo
prism = lambda id_, x, pts, w: node(id_, "gen:prism", [x, 0, 0], params={"pts": pts, "w": w})
def disc(id_, x, z, y, deg, rad=0.0076):
    """agujero dibujado en la cara de un prisma (el motor solo perfora tablas rectas)"""
    c, s = math.cos(math.radians(deg)), math.sin(math.radians(deg)); h = 0.0006
    return node(id_, "gen:cylinder", [x, y - c * h / 2, z - s * h / 2], rot=[deg, 0, 0], params={"r": rad, "h": h, "seg": 24, "outline": False}, material="dark")
def slat(id_, x, w, s, h):
    """lama a `s` metros del borde de arriba, algo metida en el canto de los postes"""
    y, z = 0.56 - (s + h / 2) * math.cos(A), 0.058 + (s + h / 2) * math.sin(A)
    return box(id_, [x, y - 0.013 * math.sin(A), z - 0.013 * math.cos(A)], w, h, 0.018, rot=[r(-math.degrees(A)), 0, 0])
RY, FY, FZ = 0.343, 0.18, 0.12 - 0.05 * 0.0215 / 0.08                                     # pernos: por detrás (y) y por delante (y, z)
FD = (0, math.sin(B), -math.cos(B))                                                       # hacia dónde entra el de delante
IN = X - PW / 2                                                                           # hueco entre postes
kids = [prism("post-l", -X, POST, PW), prism("post-r", X, POST, PW), prism("post-m", 0, MID, 0.045), slat("sl-top", 0, 2 * IN, 0.0, 0.05)]
cx, w = (IN + 0.0225) / 2, IN - 0.0225
kids += [slat(f"sl-{e}{k}", sx * cx, w, 0.07 + 0.07 * k, 0.0475) for e, sx in (("l", -1), ("r", 1)) for k in range(4)]
bz = 0.12 - (0.23 - 0.176) * 0.0215 / 0.08
kids.append(box("bar", [0, 0.176 + 0.015 * math.sin(B), bz - 0.015 * math.cos(B)], 2 * IN, 0.05, 0.022, rot=[r(math.degrees(B)), 0, 0]))
for e, sx in (("l", -1), ("r", 1)):
    kids += [disc(f"hf-{e}", sx * X, FZ, FY, 90 + math.degrees(B)), disc(f"hb-{e}", sx * X, (0.56 - RY) * 0.0775 / 0.412, RY, 90 - math.degrees(A), 0.0045)]
panel = node("panel", "group", [0, 0, 0], children=kids)
def leg(id_, sx):
    x = sx * X; t = 0.036
    return node(id_, "group", [0, 0, 0], children=[prism(f"{id_}-b", x, LEGP, PW), disc(f"{id_}-h", x, 0, RY, 90),
        disc(f"{id_}-i", x, FZ + FD[2] * t + 0.0008, FY + FD[1] * t, 90 - math.degrees(A), 0.0045),
        disc(f"{id_}-f", x, 0.027 + 0.045 * 0.0505 / 0.148, 0.045, 108.8, 0.0025), disc(f"{id_}-g", x, 0, 0.045, 90, 0.0045)])
m.SINK = 0.0017                                                                            # a ras, pero por encima del agujero dibujado
hw = []; m.DIR.clear()
def bolt(id_, head, rot, d):
    m.DIR[id_] = d; hw.append(node(id_, B575, [head[k] + d[k] * m.SINK for k in range(3)], rot=rot))
for e, sx in (("l", -1), ("r", 1)):
    bolt(f"b1{e}", (sx * X, RY, 0), [-90, 0, 0], (0, 0, 1))
    bolt(f"b2{e}", (sx * X, FY, FZ), [r(90 + math.degrees(B)), 0, 0], FD)

show = lambda id_, use, x, y=0.006, rot=[0, 0, 90]: node(id_, use, [x, y, 0.42], rot=rot, visible=False)
m.model[:] = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.7, "h": 0.002, "d": 1.4, "outline": False}, material="soft", visible=False),
    node("body", "group", children=[panel, leg("leg-l", -1), leg("leg-r", 1), *hw]),
    show("show-b", B575, -0.3), show("show-106", "lib:ikea-106655", -0.18, 0.005), show("show-114", "lib:ikea-114574", -0.1, 0.005),
    show("show-br", "lib:ikea-10089542", 0.0, 0.026, None), show("show-zkey", "lib:ikea-100001", 0.2, 0.004, [90, 0, 0])]
m.PARTS[:] = ["panel", "leg-l", "leg-r"]
HW = [n["id"] for n in hw]
states = {"bare": {"nodes": vis(HW, False)}}

UP = {"pos": [0, 0.003, -0.05], "rot": [0, 0, 0]}
FACE = r(90 + math.degrees(A))                                                             # apoyado en la cara de delante
DOWN = {"pos": [0, 0.058 * math.cos(A) + 0.56 * math.sin(A) + 0.003, -0.32], "rot": [FACE, 0, 0]}
REAR = {"pos": [0, 0.003, 0.25], "rot": [-90, 0, 0]}                                        # tumbado sobre los soportes

# --- comprobar piezas
st = {"blanket": {"visible": True}, "body": {"pos": [0, 0, 0], "rot": [0, 0, 0]}}
merge(st, vis([n["id"] for n in m.model if n["id"].startswith("show-")]))
st["panel"] = {"pos": [0, 0.003, 0.02], "rot": [-90, 0, 0]}
for e, sx in (("l", -1), ("r", 1)): st[f"leg-{e}"] = {"pos": [r(sx * 0.12), 0.003, 0.12], "rot": [-90, 0, 0]}
step("piezas", 7, "parts", st, [{"do": "highlight", "part": p, "t": [r(0.3 + 1.2 * k), r(1.5 + 1.2 * k)]} for k, p in enumerate(("panel", ["leg-l", "leg-r"], ["show-br", "show-106", "show-114"]))],
     parts=[("panel", 1), ("leg-r", 2), ("b1l", 4), ("show-106", 2), ("show-114", 2), ("show-br", 2), ("show-zkey", 1)], notes=["joiner"])
m.steps[-1]["inventory"] = True
# --- 1 boca abajo: un soporte sobre cada poste y un perno en cada uno, sin apretar
st = m.pose(["panel", "leg-l", "leg-r"], at=DOWN); acts = slide(st, "leg-l", [0, 0, -0.16], 0.4, 1.1) + slide(st, "leg-r", [0, 0, -0.16], 0.8, 1.1)
for k, i in enumerate(("b1l", "b1r")): acts += put(st, i, 2.2 + 1.0 * k, dist=0.09, end=m.LOOSE)
s = step("paso-1", 6.1, "down", st, acts, parts=[("leg-r", 2), ("b1l", 2)], zoom=[zm("b1l", [2.2, 4.4], [-0.45, 0.35, -0.8], at=DOWN)], notes=["knee", "loose"])
loose_screw_sino(s, m.model, node, B575, when=[4.4, 6.1])
# --- 2 se le da la vuelta y otros dos pernos por delante
st = m.pose(["panel", "leg-l", "leg-r"], loose=["b1l", "b1r"], at=DOWN)
acts = [{"do": "lay", "part": "body", "to": {"pos": [0, 0.06, -0.05], "rot": [0, 0, 0]}, "t": [0.3, 1.2], "ease": "in"}, {"do": "lay", "part": "body", "to": REAR, "t": [1.2, 2.1], "ease": "out"}]
for k, i in enumerate(("b2l", "b2r")): acts += put(st, i, 2.6 + 1.0 * k, dist=0.09, end=m.LOOSE)
s = step("paso-2", 6.5, "rear", st, acts, parts=[("b2l", 2)], zoom=[zm("b2l", [2.6, 4.8], [-0.45, -0.35, 0.8], at=REAR)], notes=["loose"])
loose_screw_sino(s, m.model, node, B575, when=[4.8, 6.5])
# --- 3 de pie, se aprietan los cuatro
st = m.pose(["panel", "leg-l", "leg-r"], loose=HW, at=REAR); acts = [{"do": "lay", "part": "body", "to": UP, "t": [0.3, 1.5], "ease": "inOut"}]
ORDER = ["b2l", "b2r", "b1r", "b1l"]
for k, i in enumerate(ORDER): acts += tighten(i, 2.0 + 0.7 * k)
acts += [tl("allen-z", "b2l", [-0.10, 0.02, 0.06], [1.9, 2.7], at=UP), tl("allen-z", "b2r", [0.10, 0.02, 0.06], [2.7, 3.4], at=UP), tl("allen-z", "b1r", [0.10, 0.05, -0.06], [3.4, 4.1], at=UP), tl("allen-z", "b1l", [-0.10, 0.05, -0.06], [4.1, 4.8], at=UP)]
s = step("paso-3", 6.6, "up", st, acts, parts=[("b2l", 4), ("show-zkey", 1)], zoom=[zm("b2l", [1.9, 3.4], [-0.45, 0.1, 0.9], at=UP), zm("b1r", [3.4, 4.8], [0.45, 0.2, -0.9], at=UP)])
flush_screw_sino(s, m.model, node, B575, when=[4.9, 6.6], sunk=-0.004, ok_depth=m.SINK, prefix="ex-tight")
END = {"blanket": {"visible": False}, "body": {"pos": [0, 0.001, -0.05], "rot": [0, 0, 0]}}; merge(END, vis(m.PARTS + HW))
step("fin", 14, "done", END, [])

m.write({
    "id": "ikea-00594930", "added": "2026-12-22T13:30:00Z", "addon": True, "brand": "IKEA", "name": "NÄMMARÖ", "reference": "00594930", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "manual": "AA-2317113-1",
    "related": ["10510299"],
    "dimensions": {"width_cm": 77, "depth_cm": 12, "height_cm": 56},
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 1},
    "model": m.model,
    "cameras": {
        "parts": {"pos": [0.0, 1.75, 1.45], "target": [0, 0, -0.02]},
        "down": {"pos": [-0.75, 0.95, 1.15], "target": [0, 0.05, 0.02]},
        "rear": {"pos": [-0.75, 1.0, 1.2], "target": [0, 0.1, 0.0]},
        "up": {"pos": [-0.75, 0.7, 1.25], "target": [0, 0.27, 0]},
        "done": {"pos": [-0.85, 0.72, 1.45], "target": [0, 0.25, 0], "autoRotate": 12},
    },
    "states": states, "steps": m.steps,
}, sys.argv[1])
