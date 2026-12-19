"""Genera products/ikea-50578555/product.json (SONHULT mesa nido, juego de 2: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-50578555.py products/ikea-50578555/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2544762-3: dos mesas, una cuadrada (55 x 55) y una rectangular (70 x 40), con dos juegos de cuatro patas (largas y cortas).
Cada pata lleva un clip 10080526 por la ranura de su punta; después se une al tablero con un tornillo 10080955 y una arandela 10084775
(por la cara de arriba, con la llave Allen 108490), con el tablero de lado; se pone de pie. Dos formas de montar según qué patas lleva cada tablero:
  a) cuadrada con patas largas (45 cm) y rectangular con las cortas (38 cm): es la de la foto, la rectangular se mete bajo la cuadrada;
  b) cuadrada con las cortas y rectangular con las largas: la cuadrada se mete bajo la rectangular.
Coordenadas: x a lo ancho, y arriba, z hacia delante. Cada mesa es un grupo `tb-<t>` (origen en el suelo, centro) con su tablero `top-<t>`
y las ocho patas posibles (4 largas L + 4 cortas S, de las que solo se usan las del montaje elegido).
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

# ---------------- medidas ----------------
ST = 0.025                                   # grosor del tablero
LEN = {"L": 0.425, "S": 0.355}               # patas largas (mesa de 45) y cortas (mesa de 38)
SIZE = {"sq": (0.55, 0.55), "rc": (0.70, 0.40)}
IX = 0.055                                   # tornillos y patas a 55 mm de los bordes
CORN = {"1": (-1, 1), "2": (1, 1), "3": (1, -1), "4": (-1, -1)}
CFG = {"a": {"sq": "L", "rc": "S"}, "b": {"sq": "S", "rc": "L"}}      # patas de cada mesa en cada montaje
T = ("sq", "rc")
H = lambda t, c: r(LEN[CFG[c][t]] + ST)      # alto de la mesa
LX = {t: r(SIZE[t][0] / 2 - IX) for t in T}; LZ = {t: r(SIZE[t][1] / 2 - IX) for t in T}
SINK = 0.018                                 # la punta de la pata entra 18 mm en un rebaje del tablero (página 7)
CL_IN = [0.0114, -0.024, 0.0]                # el clip en su sitio: placa perpendicular a la pata en la ranura (a 24 mm de la punta), pestaña hacia arriba
CL_PRE = [0, 0, -90]                         # para meterlo: placa pegada a la pata, la lengüeta en la ranura
TOPA = {t: r(H(t, "a") - ST / 2) for t in T}  # altura del tablero (centro) en el montaje a (el del modelo por defecto)

def table(t):
    w, d = SIZE[t]
    top = node(f"top-{t}", "group", [0, TOPA[t], 0], children=[node(f"board-{t}", "lib:sonhult-top", params={"w": w, "d": d, "t": ST, "ix": IX, "iz": IX})]
               + [node(f"wa-{t}-{k}", "lib:ikea-10084775", [sx * LX[t], ST / 2, sz * LZ[t]]) for k, (sx, sz) in CORN.items()]
               + [node(f"sc-{t}-{k}", "lib:ikea-10080955", [sx * LX[t], ST / 2 + 0.001, sz * LZ[t]]) for k, (sx, sz) in CORN.items()])
    legs = []
    for L in ("L", "S"):
        used = CFG["a"][t] == L
        for k, (sx, sz) in CORN.items():
            # la pata gira para que su ranura y la aleta del clip miren al centro del tablero
            legs.append(node(f"lg-{t}-{L}-{k}", "lib:sonhult-leg", [sx * LX[t], r(LEN[L] + SINK), sz * LZ[t]], rot=[0, round(math.degrees(math.atan2(sz, -sx))), 0], params={"length": r(LEN[L] + SINK)}, visible=None if used else False,
                             children=[node(f"cl-{t}-{L}-{k}", "lib:ikea-10080526", CL_IN)]))
    return node(f"tb-{t}", "group", children=[top, *legs])

DONE_A = {"sq": [-0.14, 0, 0], "rc": [0.22, 0, 0]}
model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.9, "h": 0.002, "d": 1.3, "outline": False}, material="soft", visible=False),
    table("sq"), table("rc"),
    node("show-sc", "lib:ikea-10080955", [0.0, 0.004, 0.5], [0, 0, 90], visible=False),
    node("show-wa", "lib:ikea-10084775", [0.07, 0.003, 0.5], [0, 0, 0], visible=False),
    node("show-cl", "lib:ikea-10080526", [0.14, 0.004, 0.5], [0, 0, 0], visible=False),
    node("show-key", "lib:ikea-108490", [0.24, 0.003, 0.5], [-90, 0, 0], visible=False),
]
model[1]["pos"] = DONE_A["sq"]; model[2]["pos"] = DONE_A["rc"]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
CLIPS = [f"cl-{t}-{L}-{k}" for t in T for L in "LS" for k in CORN]
LEGS = [f"lg-{t}-{L}-{k}" for t in T for L in "LS" for k in CORN]
SCS = [f"sc-{t}-{k}" for t in T for k in CORN]; WAS = [f"wa-{t}-{k}" for t in T for k in CORN]
legs_of = lambda t, c: [f"lg-{t}-{CFG[c][t]}-{k}" for k in CORN]
states = {"bare": {"nodes": {**vis(CLIPS + LEGS + SCS + WAS, False)}}}

# ---------------- poses de cada mesa ----------------
YAW = 40                                      # de lado, con la cara de arriba algo girada hacia nosotros
def side(t, c, xc=0.0, zc=0.0):
    """mesa de lado, con la cara de arriba hacia −x girada hacia la cámara y las patas hacia atrás; el tablero centrado en (xc, zc)"""
    h = H(t, c) - ST / 2; a = math.radians(YAW)
    return {"pos": [r(xc + h * math.cos(a)), r(SIZE[t][0] / 2 + 0.002), r(zc - h * math.sin(a))], "rot": [0, YAW, 90]}
def up(t, x, z=0.0): return {"pos": [x, 0, z], "rot": [0, 0, 0]}
def flat(t, c, x, z=0.0): return {"pos": [x, r(H(t, c) + 0.002), z], "rot": [180, 0, 0]}    # el tablero boca abajo sobre la manta
def tops(c): return {f"top-{t}": {"pos": [0, r(H(t, c) - ST / 2), 0]} for t in T}

steps = []
# --- comprobar piezas
st = {"blanket": {"visible": True}, "tb-sq": {"pos": [0, 0, 0]}, "tb-rc": {"pos": [0, 0, 0]},
      "top-sq": {"pos": [-0.32, 0.0145, -0.3], "rot": [0, 0, 0]}, "top-rc": {"pos": [0.38, 0.0145, -0.3], "rot": [0, 0, 0]}}
st.update(vis([f"lg-sq-L-{k}" for k in CORN] + [f"lg-sq-S-{k}" for k in CORN]))
for i, k in enumerate(CORN):
    st[f"lg-sq-L-{k}"].update({"pos": [-0.5, 0.013, r(-0.02 + 0.045 * i)], "rot": [0, 0, 90]})
    st[f"lg-sq-S-{k}"].update({"pos": [0.0, 0.013, r(-0.02 + 0.045 * i)], "rot": [0, 0, 90]})
st.update(vis([s for s in ("show-sc", "show-wa", "show-cl", "show-key")]))
st.update({f"cl-sq-{L}-{k}": {"visible": False} for L in "LS" for k in CORN})
steps.append({"id": "piezas", "duration": 9, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [{"do": "highlight", "part": ["top-sq", "top-rc"], "t": [0.3, 1.5]}, {"do": "highlight", "part": [f"lg-sq-L-{k}" for k in CORN], "t": [1.5, 2.6]},
                {"do": "highlight", "part": [f"lg-sq-S-{k}" for k in CORN], "t": [2.6, 3.7]},
                {"do": "highlight", "part": ["show-sc", "show-wa", "show-cl", "show-key"], "t": [3.7, 5.2]}],
    "parts": [{"part": "top-sq", "qty": 1}, {"part": "top-rc", "qty": 1}, {"part": "lg-sq-L-1", "qty": 4}, {"part": "lg-sq-S-1", "qty": 4},
              {"part": "show-sc", "qty": 8}, {"part": "show-wa", "qty": 8}, {"part": "show-cl", "qty": 8}, {"part": "show-key", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 un clip en la ranura de la punta de cada pata, y se gira hacia arriba (las ocho patas, tumbadas sobre la manta)
base = {"blanket": {"visible": True}, "tb-sq": {"pos": [0, 0, 0]}, "tb-rc": {"pos": [0, 0, 0]},
        "top-sq": {"pos": [-0.32, 0.0145, -0.34], "rot": [0, 0, 0]}, "top-rc": {"pos": [0.38, 0.0145, -0.34], "rot": [0, 0, 0]}}
st = dict(base); acts = []
LAYP = {}
for i, k in enumerate(CORN):
    LAYP[f"lg-sq-L-{k}"] = {"pos": [-0.5, 0.013, r(-0.05 + 0.055 * i)], "rot": [0, 0, 90]}
    LAYP[f"lg-sq-S-{k}"] = {"pos": [0.02, 0.013, r(-0.05 + 0.055 * i)], "rot": [0, 0, 90]}
n = 0
for L in "LS":
    for k in CORN:
        lg = f"lg-sq-{L}-{k}"; cl = f"cl-sq-{L}-{k}"; a = 0.4 + n * 1.0; n += 1
        st[lg] = {"visible": True, **LAYP[lg]}
        st[cl] = {"visible": False, "pos": [r(CL_IN[0] + 0.03), CL_IN[1], 0.0], "rot": CL_PRE}
        acts += [{"do": "show", "part": cl, "t": [r(a), r(a + 0.05)]},
                 {"do": "lay", "part": cl, "to": {"pos": CL_IN, "rot": CL_PRE}, "t": [r(a), r(a + 0.45)], "ease": "linear"},
                 {"do": "lay", "part": cl, "to": {"pos": CL_IN, "rot": [0, 0, 0]}, "t": [r(a + 0.5), r(a + 0.9)], "ease": "inOut"},
                 {"do": "highlight", "part": cl, "t": [r(a), r(a + 0.95)]}]
steps.append({"id": "paso-1", "duration": r(0.4 + 8 * 1.0 + 0.5), "camera": "legs", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-cl", "qty": 8}],
    "zoom": [{"in": f"lg-sq-L-{k}", "at": [0.014, -0.022, 0], "radius": 0.038, "t": [r(0.3 + i * 1.0), r(1.4 + i * 1.0)], "view": [0.35, -0.55, -0.75]} for i, k in enumerate(list(CORN)[:2])]})

def clean_states(c, active=None):
    """patas, tornillos y arandelas de las mesas ya montadas, visibles; las demás ocultas"""
    return {}

# ---------------- montar una mesa: el tablero de lado, las patas, las arandelas y los tornillos, y ponerla de pie ----------------
def assemble(sid, t, c, other_t, other_state, xc=0.0):
    """other_state: estado de la otra mesa (grupo, tablero, patas visibles…)"""
    h = H(t, c); sd = side(t, c, xc)
    st = {"blanket": {"visible": True}, f"tb-{t}": sd, f"top-{t}": {"pos": [0, r(h - ST / 2), 0]}}
    st.update(other_state)
    st.update(vis([f"cl-{t}-{CFG[c][t]}-{k}" for k in CORN]))      # las patas ya llevan su clip
    acts = []; zooms = []
    a0 = 0.5
    for n_, k in enumerate(["4", "1", "2", "3"]):      # empieza por la pata cuya pestaña mira a la cámara
        sx, sz = CORN[k]; a = a0 + n_ * 1.9
        lg = f"lg-{t}-{CFG[c][t]}-{k}"; wa = f"wa-{t}-{k}"; sc = f"sc-{t}-{k}"
        lp = find(lg, find(f"tb-{t}")["children"])["pos"]; wp = find(wa, find(f"top-{t}")["children"])["pos"]; sp = find(sc, find(f"top-{t}")["children"])["pos"]
        st[lg] = {"visible": False, "pos": [lp[0], r(lp[1] - 0.14), lp[2]]}
        st[wa] = {"visible": False, "pos": [wp[0], r(wp[1] + 0.07), wp[2]]}
        st[sc] = {"visible": False, "pos": [sp[0], r(sp[1] + 0.09), sp[2]]}
        acts += [{"do": "show", "part": lg, "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": lg, "to": lp, "t": [r(a), r(a + 0.7)]},
                 {"do": "highlight", "part": lg, "t": [r(a), r(a + 1.2)]},
                 {"do": "show", "part": wa, "t": [r(a + 0.6), r(a + 0.65)]}, {"do": "move", "part": wa, "to": wp, "t": [r(a + 0.6), r(a + 0.95)]},
                 {"do": "show", "part": sc, "t": [r(a + 0.95), r(a + 1.0)]}, {"do": "move", "part": sc, "to": sp, "t": [r(a + 0.95), r(a + 1.45)]},
                 {"do": "screw", "part": sc, "axis": "y", "turns": 4, "t": [r(a + 0.95), r(a + 1.7)]}, {"do": "highlight", "part": sc, "t": [r(a + 0.95), r(a + 1.8)]}]
    tend = a0 + 4 * 1.9 + 0.3
    acts.append({"do": "lay", "part": f"tb-{t}", "to": up(t, 0.0), "t": [r(tend), r(tend + 1.5)], "ease": "inOut"})
    acts.append(tool("allen", [-0.35, 0.55, 0.6], [r(a0 + 0.9), r(tend)], tilt=-30, size=0.16))
    # la pestaña del clip entra en el agujerito del tablero (página 7), y luego el tornillo
    zooms.append({"in": f"lg-{t}-{CFG[c][t]}-4", "at": [0.02, -0.02, 0.0], "radius": 0.035, "t": [r(a0 + 0.1), r(a0 + 1.2)], "view": [0.14, -0.64, 0.71]})
    zooms.append({"in": f"sc-{t}-4", "at": [0, -0.01, 0], "radius": 0.06, "t": [r(a0 + 1.2), r(a0 + 2.6)], "view": [0.6, -0.3, -0.7]})
    return {"id": sid, "duration": r(tend + 2.2), "camera": "side", "use": ["bare"], "state": st, "actions": acts, "zoom": zooms,
            "parts": [{"part": f"lg-{t}-{CFG[c][t]}-1", "qty": 4}, {"part": "show-wa", "qty": 4}, {"part": "show-sc", "qty": 4}, {"part": "show-key", "qty": 1}]}

def done_table(t, c, x, z=0.0):
    """una mesa ya terminada y de pie en x"""
    s = {f"tb-{t}": up(t, x, z), f"top-{t}": {"pos": [0, r(H(t, c) - ST / 2), 0]}}
    s.update(vis(legs_of(t, c) + [f"cl-{t}-{CFG[c][t]}-{k}" for k in CORN] + [f"sc-{t}-{k}" for k in CORN] + [f"wa-{t}-{k}" for k in CORN]))
    return s
def waiting_table(t, c, x, z=0.0):
    """un tablero tumbado boca abajo sobre la manta, aún sin patas"""
    return {f"tb-{t}": flat(t, c, x, z), f"top-{t}": {"pos": [0, r(H(t, c) - ST / 2), 0]}}

def tutorial(c, first, second, k_):
    """pasos del montaje c (a o b): primero la mesa `first`, luego `second`, y se mete una bajo la otra"""
    steps.append(assemble(f"paso-2{c}", first, c, second, waiting_table(second, c, 0.85 if second == "rc" else -0.85), 0.0))
    steps.append(assemble(f"paso-3{c}", second, c, first, done_table(first, c, -0.85 if first == "sq" else 0.85), 0.0))
    # --- 4 la mesa baja se mete bajo la alta
    if c == "a":      # la rectangular entra por un extremo bajo la cuadrada
        s = {"blanket": {"visible": False}, **done_table("sq", c, DONE_A["sq"][0]), **done_table("rc", c, 0.65)}
        acts = [{"do": "lay", "part": "tb-rc", "to": up("rc", DONE_A["rc"][0]), "t": [0.5, 2.4], "ease": "inOut"}, {"do": "highlight", "part": "tb-rc", "t": [0.4, 2.6]}]
        cam = "nest-a"
    else:             # la cuadrada entra por un lado bajo la rectangular
        s = {"blanket": {"visible": False}, **done_table("rc", c, 0.0), **done_table("sq", c, 0.0, 0.8)}
        acts = [{"do": "lay", "part": "tb-sq", "to": up("sq", 0.0, 0.07), "t": [0.5, 2.4], "ease": "inOut"}, {"do": "highlight", "part": "tb-sq", "t": [0.4, 2.6]}]
        cam = "nest-b"
    steps.append({"id": f"paso-4{c}", "duration": 3.6, "camera": cam, "use": ["bare"], "state": s, "actions": acts})
    end = {"blanket": {"visible": False}, **done_table("rc", c, 0.0 if c == "b" else DONE_A["rc"][0], 0.0), **done_table("sq", c, 0.0 if c == "b" else DONE_A["sq"][0], 0.07 if c == "b" else 0.0)}
    steps.append({"id": f"fin-{c}", "duration": 14, "camera": cam.replace("nest", "done"), "use": ["bare"], "state": end, "actions": [],
                  "notes": [{"type": "warning", "text": "notes.fragile"}]})
tutorial("a", "sq", "rc", 0)
tutorial("b", "rc", "sq", 1)

product = {
    "id": "ikea-50578555", "added": "2026-12-16T10:30:00Z", "brand": "IKEA", "name": "SONHULT", "reference": "50578555", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "variants": [{"reference": "30578556", "photo": "photo-nogal.webp"}],
    "manual": "AA-2544762-3",
    "dimensions": {"width_cm": 70, "depth_cm": 55, "height_cm": 45},
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 1},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.05, 1.55, 1.25], "target": [-0.05, 0, -0.12]},
        "legs": {"pos": [-0.05, 1.3, 0.75], "target": [-0.05, 0.0, -0.12]},
        "side": {"pos": [0.5, 0.95, 1.75], "target": [-0.05, 0.3, 0.0]},
        "nest-a": {"pos": [0.9, 0.65, 1.5], "target": [0.1, 0.2, 0.0]},
        "nest-b": {"pos": [1.1, 0.7, 1.5], "target": [0.0, 0.2, 0.2]},
        "done-a": {"pos": [0.95, 0.6, 1.2], "target": [0.1, 0.2, 0.0], "autoRotate": 12},
        "done-b": {"pos": [1.05, 0.6, 1.2], "target": [0.0, 0.2, 0.05], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
    "tutorials": [
        {"id": "a", "steps": ["piezas", "paso-1", "paso-2a", "paso-3a", "paso-4a", "fin-a"]},
        {"id": "b", "steps": ["piezas", "paso-1", "paso-2b", "paso-3b", "paso-4b", "fin-b"]},
    ],
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
