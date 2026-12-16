"""Genera products/ikea-70337819/product.json (GLADOM mesa/bandeja 45x53: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-70337819.py products/ikea-70337819/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2544923-1 (4 pasos): cuatro patas rectas que se encajan a mano en los extremos de dos cruces de tubo (una arriba,
bajo el aro, y otra abajo, junto al suelo); cada cruz se fija con un tornillo en su centro (123451, más largo, el de arriba;
122202, más corto, el de abajo), apretado con la llave Allen 100006. Después se baja el aro sobre las patas y se fija a dos
de ellas con dos tornillos 122202 más (en las otras dos solo se apoya). Por último se encaja la bandeja encima, sin tornillos.
Coordenadas: x/z horizontales, y hacia arriba; todo centrado en el eje vertical de la mesa (x = 0, z = 0).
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
TRAY_R = 0.225                                  # bandeja: 45 cm de diámetro
LEG_R = 0.195                                   # patas en un círculo de 39 cm, bajo el borde de la bandeja
LEG_RAD, BAR_RAD, BOSS_RAD, BOSS_H = 0.006, 0.005, 0.011, 0.012
TOP_X_Y, BOT_X_Y = 0.445, 0.08                  # altura de las dos cruces (estimadas, el manual no las acota)
RING_Y = LEG_H = 0.495                          # las patas llegan hasta la altura del aro
TRAY_Y = 0.50                                   # la bandeja se apoya encima
ANGLES = {"ne": 45, "nw": 135, "sw": 225, "se": 315}
LEGXZ = {k: (r(LEG_R * math.cos(math.radians(a))), r(LEG_R * math.sin(math.radians(a)))) for k, a in ANGLES.items()}
BAR_ROT = {"d1": 135, "d2": 45}                  # ne-sw y nw-se, cada barra la diagonal completa

legs = [node(f"leg-{k}", "gen:cylinder", [x, 0, z], params={"r": LEG_RAD, "h": LEG_H}) for k, (x, z) in LEGXZ.items()]
def cross(tag, y, bar_r):
    bars = [node(f"bar-{tag}-{d}", "gen:cylinder", [0, y, 0], rot=[0, deg, 0], params={"r": bar_r, "h": r(2 * LEG_R), "axis": "x"}, visible=False) for d, deg in BAR_ROT.items()]
    boss = node(f"boss-{tag}", "gen:cylinder", [0, y, 0], params={"r": BOSS_RAD, "h": BOSS_H}, visible=False)
    return bars, boss
bars_t, boss_t = cross("t", TOP_X_Y, BAR_RAD)
bars_b, boss_b = cross("b", BOT_X_Y, BAR_RAD)
sx_t = node("sx-t", "lib:ikea-123451", [0, r(TOP_X_Y + BOSS_H / 2), 0])
sx_b = node("sx-b", "lib:ikea-122202", [0, r(BOT_X_Y + BOSS_H / 2), 0])

ring = node("ring", "lib:gladom-ring", [0, RING_Y, 0], params={"r": LEG_R}, visible=False)
SR = ["ne", "sw"]                                # dos patas llevan tornillo; las otras dos solo apoyan
sring = [node(f"sr-{k}", "lib:ikea-122202", [LEGXZ[k][0], r(RING_Y + 0.001), LEGXZ[k][1]]) for k in SR]

frame = node("frame", "group", children=[*legs, *bars_t, boss_t, sx_t, *bars_b, boss_b, sx_b, ring, *sring])

TRAY_PROFILE = [[0, 0], [TRAY_R, 0], [TRAY_R, 0.008], [r(TRAY_R - 0.0075), 0.028], [r(TRAY_R - 0.02), 0.022],
                [r(TRAY_R - 0.02), 0.004], [0, 0.004]]
tray_marks = [node(f"tm-{k}", "gen:disc", [x, 0.0041, z], [-90, 0, 0], params={"r": 0.003}) for k, (x, z) in LEGXZ.items()]
tray = node("tray", "group", [0, TRAY_Y, 0], visible=False, children=[node("tray-dish", "gen:lathe", params={"pts": TRAY_PROFILE}), *tray_marks])

model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.0, "h": 0.002, "d": 1.0, "outline": False}, material="soft", visible=False),
    frame, tray,
    node("show-key", "lib:ikea-100006", [0.3, 0.003, 0.4], [-90, 0, 0], visible=False),
]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
LEGS = [f"leg-{k}" for k in ANGLES]; BARS_T = [f"bar-t-{d}" for d in BAR_ROT]; BARS_B = [f"bar-b-{d}" for d in BAR_ROT]
HW = ["sx-t", "sx-b"] + [f"sr-{k}" for k in SR]
states = {"bare": {"nodes": vis(HW, False)}}

def screw_in(id_, t0, dur=0.9, turns=5, dist=0.03):
    p = find(id_)["pos"]; q = [p[0], r(p[1] + dist), p[2]]
    st = {id_: {"visible": False, "pos": q}}
    acts = [{"do": "show", "part": id_, "t": [r(t0), r(t0 + 0.05)]}, {"do": "move", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]},
            {"do": "screw", "part": id_, "axis": "y", "turns": turns, "t": [r(t0), r(t0 + dur)]}, {"do": "highlight", "part": id_, "t": [r(t0), r(t0 + dur + 0.1)]}]
    return st, acts

steps = []
# --- comprobar piezas: las cuatro patas, las cuatro barras, el aro y la bandeja sobre la manta
st = {"blanket": {"visible": True}, "frame": {"pos": [0, 0, 0], "rot": [0, 0, 0]}}
for i, k in enumerate(ANGLES):
    st[f"leg-{k}"] = {"pos": [r(-0.42 + i * 0.09), 0.006, r(-0.1 + i * 0.03)], "rot": [0, 0, 90]}
for i, bid in enumerate(BARS_T + BARS_B):
    st[bid] = {"visible": True, "pos": [r(-0.05 + i * 0.09), 0.005, r(0.35 - i * 0.04)], "rot": [0, 0, 90]}
st["ring"] = {"visible": True, "pos": [-0.2, 0.2, 0.42], "rot": [90, 0, 0]}
st["tray"] = {"visible": True, "pos": [0.35, 0.015, -0.2], "rot": [0, 0, 0]}
st.update(vis(["show-key"]))
steps.append({"id": "piezas", "duration": 9, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [{"do": "highlight", "part": LEGS, "t": [0.3, 1.3]}, {"do": "highlight", "part": [BARS_T[0], BARS_B[0]], "t": [1.3, 2.3]},
                {"do": "highlight", "part": "ring", "t": [2.3, 3.2]}, {"do": "highlight", "part": "tray", "t": [3.2, 4.2]},
                {"do": "highlight", "part": "show-key", "t": [4.2, 5.0]}],
    "parts": [{"part": "leg-ne", "qty": 4}, {"part": BARS_T[0], "qty": 4}, {"part": "ring", "qty": 1}, {"part": "tray", "qty": 1},
              {"part": "sx-t", "qty": 1}, {"part": "sx-b", "qty": 3}, {"part": "show-key", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 las cuatro patas en los extremos de la cruz de arriba y tornillo largo en el centro
st = dict(vis(LEGS, False)); st.update(vis(BARS_T, False)); st.update(vis(BARS_B + ["boss-b", "ring", "tray"], False)); acts = []
for i, k in enumerate(ANGLES):
    p = find(f"leg-{k}")["pos"]; a = 0.3 + i * 0.5
    st[f"leg-{k}"] = {"visible": False, "pos": [p[0], r(p[1] - 0.3), p[2]]}
    acts += [{"do": "show", "part": f"leg-{k}", "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": f"leg-{k}", "to": p, "t": [r(a), r(a + 0.6)]},
             {"do": "highlight", "part": f"leg-{k}", "t": [r(a), r(a + 0.7)]}]
T1 = 2.6
for i, bid in enumerate(BARS_T):
    p = find(bid)["pos"]; a = T1 + i * 0.5
    st[bid] = {"visible": False, "pos": [p[0], r(p[1] + 0.2), p[2]]}
    acts += [{"do": "show", "part": bid, "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": bid, "to": p, "t": [r(a), r(a + 0.6)]},
             {"do": "highlight", "part": bid, "t": [r(a), r(a + 0.7)]}]
st["boss-t"] = {"visible": True}
s_, a_ = screw_in("sx-t", T1 + 2 * 0.5 + 0.3, dur=1.0, turns=6); st.update(s_); acts += a_
acts.append(tool("allen", [0.18, r(TOP_X_Y + 0.05), 0.12], [T1 + 0.9, None], tilt=-30, size=0.16))
steps.append({"id": "paso-1", "duration": r(T1 + 2 * 0.5 + 0.3 + 1.1 + 0.4), "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "leg-ne", "qty": 4}, {"part": BARS_T[0], "qty": 2}, {"part": "sx-t", "qty": 1}],
    "zoom": [{"in": "boss-t", "at": [0, 0.004, 0], "radius": 0.035, "t": [r(T1 + 1.0), r(T1 + 2.5)], "view": [0.3, -1, 0.4]}]})
D1 = LEGS + BARS_T + ["boss-t", "sx-t"]

# --- 2 la cruz de abajo, igual, con el tornillo corto
st = dict(vis(D1)); st.update(vis(BARS_B, False)); st.update(vis(["ring", "tray"], False)); acts = []
for i, bid in enumerate(BARS_B):
    p = find(bid)["pos"]; a = 0.3 + i * 0.5
    st[bid] = {"visible": False, "pos": [p[0], r(p[1] + 0.2), p[2]]}
    acts += [{"do": "show", "part": bid, "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": bid, "to": p, "t": [r(a), r(a + 0.6)]},
             {"do": "highlight", "part": bid, "t": [r(a), r(a + 0.7)]}]
st["boss-b"] = {"visible": True}
s_, a_ = screw_in("sx-b", 0.3 + 2 * 0.5 + 0.2, dur=1.0, turns=6); st.update(s_); acts += a_
acts.append(tool("allen", [0.18, r(BOT_X_Y + 0.05), 0.12], [1.3, None], tilt=-30, size=0.16))
steps.append({"id": "paso-2", "duration": r(0.3 + 2 * 0.5 + 0.2 + 1.1 + 0.4), "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": BARS_B[0], "qty": 2}, {"part": "sx-b", "qty": 1}],
    "zoom": [{"in": "boss-b", "at": [0, 0.004, 0], "radius": 0.035, "t": [0.4, 1.9], "view": [0.3, -1, 0.4]}]})
D2 = D1 + BARS_B + ["boss-b", "sx-b"]

# --- 3 el aro, encima de las patas, con dos tornillos (en las otras dos solo se apoya)
st = dict(vis(D2)); st.update(vis(["tray"], False)); st["ring"] = {"visible": False, "pos": [0, r(RING_Y + 0.25), 0]}; acts = [
    {"do": "move", "part": "ring", "to": [0, RING_Y, 0], "t": [0.3, 1.3]}, {"do": "show", "part": "ring", "t": [0.3, 0.35]},
    {"do": "highlight", "part": "ring", "t": [0.3, 1.5]}]
a = 1.6
for k in SR:
    s_, a_ = screw_in(f"sr-{k}", a, dur=0.9, turns=5); st.update(s_); acts += a_; a += 1.1
acts.append(tool("allen", [0.18, r(RING_Y + 0.05), 0.12], [1.9, None], tilt=-30, size=0.16))
steps.append({"id": "paso-3", "duration": r(a + 0.4), "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "ring", "qty": 1}, {"part": "sx-b", "qty": 2}],
    "zoom": [{"in": "sr-ne", "at": [0, 0.004, 0], "radius": 0.035, "t": [1.6, 2.9], "view": [0.3, -1, 0.4]}]})
D3 = D2 + ["ring"] + [f"sr-{k}" for k in SR]

# --- 4 la bandeja encaja encima, sin tornillos
st = dict(vis(D3)); st["tray"] = {"visible": True, "pos": [0, r(TRAY_Y + 0.22), 0]}
acts = [{"do": "move", "part": "tray", "to": [0, TRAY_Y, 0], "t": [0.4, 1.6]}, {"do": "highlight", "part": "tray", "t": [0.4, 1.8]}]
steps.append({"id": "paso-4", "duration": 2.4, "camera": "work", "use": ["bare"], "state": st, "actions": acts})

END = dict(vis(D3)); END["tray"] = {"visible": True, "pos": [0, TRAY_Y, 0]}
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare"], "state": END, "actions": [],
              "notes": [{"type": "warning", "text": "notes.fragile"}]})

product = {
    "id": "ikea-70337819", "added": "2026-12-16T12:00:00Z", "brand": "IKEA", "name": "GLADOM", "reference": "70337819", "category": "furniture",
    "media": {"photo": "photo.jpg", "dimensions": "dimensions.png"},
    "officialUrl": "https://www.ikea.com/es/es/p/gladom-mesa-bandeja-blanco-70337819/",
    "variants": [
        {"reference": "10534002", "photo": "photo-azul.jpg"},
        {"reference": "70578451", "photo": "photo-gris-verdoso.jpg"},
        {"reference": "50411990", "photo": "photo-negro.jpg"},
    ],
    "manual": "AA-2544923-1",
    "dimensions": {"width_cm": 45, "depth_cm": 45, "height_cm": 53},
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 1},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.0, 1.6, 1.0], "target": [0.0, 0.0, -0.05]},
        "work": {"pos": [1.0, 0.8, 1.05], "target": [0, 0.32, 0]},
        "done": {"pos": [1.05, 0.7, 1.0], "target": [0, 0.3, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
