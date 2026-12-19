"""Genera products/ikea-90449905/product.json (LACK mesa de centro 90x55x45: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-90449905.py products/ikea-90449905/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-472482-3 (8 viñetas). Tablero de 90 × 55 × 5 cm con cuatro patas de 5 × 5 × 40 cm que se enroscan en tornillos dobles
115980. La balda (2 cm) descansa sobre cuatro escuadras de plástico 120298 atornilladas a la cara de dentro de las patas (con 108530),
que se marcan con la plantilla de chapa 120938; después la balda se atornilla a las escuadras con cuatro 109041. Como en el manual,
la mesa está boca abajo (patas hacia arriba) todo el tiempo; se gira 180° para marcar las otras dos patas y al final se da la vuelta.
Coordenadas: la mesa de pie, x a lo ancho, y arriba, z hacia delante. Todo cuelga del grupo `tbl` (origen en el suelo, centro).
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
W, D, TH, LEG_H, LEGW = 0.90, 0.55, 0.05, 0.40, 0.05
H = LEG_H + TH
LX, LZ = 0.4225, 0.2475                       # centro de las patas (3 mm metidas); el hueco entre las de los dos lados mide 79,5 cm
XIN = r(LX - LEGW / 2)                        # cara de dentro de las patas
SW, ST, SD = 0.793, 0.02, 0.51                # balda: sus extremos llegan hasta las patas (la orejeta de la escuadra queda por debajo)
SH_Y = 0.21                                   # centro de la balda: abajo a 20 cm del suelo
BR_Y = r(SH_Y - ST / 2 - 0.008)               # centro de la orejeta de la escuadra: la cara de arriba de su soporte (8 mm más arriba) es donde apoya la balda
CORNERS = {"1": (-1, 1), "2": (1, 1), "3": (1, -1), "4": (-1, -1)}
NEAR, FAR = ["3", "4"], ["1", "2"]            # con la mesa boca abajo, las patas 3 y 4 quedan delante (hacia la cámara)

def bracket_set(k, sx):
    """escuadra de plástico, su tornillo largo y la plantilla, colgados de la pata k (origen de la pata: arriba, y = 0,40)"""
    yb = r(BR_Y - LEG_H)
    return [node(f"br-{k}", "lib:ikea-120298", [-sx * LEGW / 2, yb, 0], rot=[0, -90 * sx, 0]),
            node(f"bs-{k}", "lib:ikea-108530", [-sx * (LEGW / 2 + 0.003), r(yb - 0.002), 0], rot=[0, 0, 90 * sx]),
            node(f"tp-{k}", "lib:ikea-120938", [-sx * LEGW / 2, r(-LEG_H - 0.001), 0], rot=[0, -90 * sx, 0])] + \
           [node(f"mk-{k}", "gen:disc", [-sx * (LEGW / 2 + 0.0004), r(yb - 0.002), 0], rot=[0, -90 * sx, 0], params={"r": 0.002}, visible=False)]

top_kids = [node("top-board", "gen:box", params={"w": W, "h": TH, "d": D})]
top_kids += [node(f"sc-{k}", "lib:ikea-115980", [sx * LX, -TH / 2, sz * LZ]) for k, (sx, sz) in CORNERS.items()]
top = node("top", "group", [0, r(LEG_H + TH / 2), 0], children=top_kids)
legs = [node(f"leg-{k}", "group", [sx * LX, LEG_H, sz * LZ],
             children=[node(f"leg-{k}-body", "gen:box", [0, r(-LEG_H / 2), 0], params={"w": LEGW, "h": LEG_H, "d": LEGW})] + bracket_set(k, sx))
        for k, (sx, sz) in CORNERS.items()]
shelf = node("shelf", "group", [0, SH_Y, 0], children=[node("shelf-board", "gen:box", params={"w": SW, "h": ST, "d": SD})]
             + [node(f"ss-{k}", "lib:ikea-109041", [sx * r(XIN - 0.012), r(SH_Y - ST / 2 - 0.003 - SH_Y), sz * LZ], rot=[0, 0, 180]) for k, (sx, sz) in CORNERS.items()])
tbl = node("tbl", "group", children=[top, *legs, shelf])

SHOW = [  # herrajes de muestra para comprobar la caja, a escala real
    ("show-ds", "lib:ikea-115980", [-0.62, 0.006, 0.66], [0, 0, 90]),
    ("show-s1", "lib:ikea-108530", [-0.52, 0.004, 0.66], [0, 0, 90]),
    ("show-s3", "lib:ikea-109041", [-0.44, 0.004, 0.66], [0, 0, 90]),
    ("show-br", "lib:ikea-120298", [-0.35, 0.011, 0.66], [-90, 0, 0]),
    ("show-tp", "lib:ikea-120938", [-0.15, 0.002, 0.62], [-90, 0, 0]),
]
model = [node("blanket", "gen:box", [0, 0.001, 0.15], params={"w": 1.9, "h": 0.002, "d": 1.5, "outline": False}, material="soft", visible=False),
         tbl, *[node(i, u, p, rot=rt, visible=False) for i, u, p, rt in SHOW]]

# ---------------- utilidades ----------------
def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
SC = [f"sc-{k}" for k in CORNERS]; LG = [f"leg-{k}" for k in CORNERS]
MK = [f"mk-{k}" for k in CORNERS]
MKN = [f"mk-{k}" for k in NEAR]; MKF = [f"mk-{k}" for k in FAR]
BR = [f"br-{k}" for k in CORNERS]; BS = [f"bs-{k}" for k in CORNERS]; TP = [f"tp-{k}" for k in CORNERS]
SS = [f"ss-{k}" for k in CORNERS]
HW = SC + LG + BR + BS + TP + MK + SS + ["shelf"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
states = {"bare": {"nodes": vis(HW, False)}}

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
        acts.append({"do": "screw", "part": i, "axis": ax, "turns": turns, "advance": r(-sg * dist), "t": [r(a), r(a + dur)]})
        acts.append({"do": "highlight", "part": i, "t": [r(a), r(a + dur + 0.1)]})
    return st, acts

# ---------------- posiciones de la mesa ----------------
FLIP0 = {"pos": [0, r(H + 0.002), 0], "rot": [180, 0, 0]}        # boca abajo, patas arriba
FLIP1 = {"pos": [0, r(H + 0.002), 0], "rot": [180, 180, 0]}      # lo mismo, girada 180° sobre sí misma
MID = {"pos": [0, 0.277, 0], "rot": [90, 180, 0]}                # de canto, a mitad de la vuelta
UP1 = {"pos": [0, 0, 0], "rot": [0, 180, 0]}                     # de pie (simétrica: igual que sin girar)
UPRIGHT = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
pose = lambda p: {"tbl": p, "blanket": {"visible": True}}

steps = []
# --- comprobar piezas
st = {"blanket": {"visible": True}, "tbl": {"pos": [0, 0, 0]}, "top": {"pos": [-0.2, 0.027, -0.3]},
      "shelf": {"visible": True, "pos": [-0.2, 0.012, 0.27], "rot": [0, 0, 0]}}
for i, k in enumerate(CORNERS):
    st[f"leg-{k}"] = {"visible": True, "pos": [0.55, 0.027, r(-0.43 + 0.07 * i)], "rot": [0, 0, 90]}
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 7, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [{"do": "highlight", "part": ["top", "shelf"], "t": [0.3, 1.5]}, {"do": "highlight", "part": LG, "t": [1.5, 2.7]},
                {"do": "highlight", "part": [s[0] for s in SHOW[:3]], "t": [2.7, 3.9]}, {"do": "highlight", "part": [s[0] for s in SHOW[3:]], "t": [3.9, 5.2]}],
    "parts": [{"part": "top", "qty": 1}, {"part": "shelf", "qty": 1}, {"part": "leg-1", "qty": 4}, {"part": "show-ds", "qty": 4}, {"part": "show-s1", "qty": 4},
              {"part": "show-s3", "qty": 4}, {"part": "show-br", "qty": 4}, {"part": "show-tp", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# --- 1 cuatro tornillos dobles en las esquinas (boca abajo)
st = pose(FLIP0); st.update(vis(SC, False)); acts = []
for k, sc in enumerate(SC):
    p = find(sc, find("top")["children"])["pos"]; a = 0.4 + k * 1.3
    st[sc] = {"visible": False, "pos": [p[0], r(p[1] - 0.04), p[2]]}
    acts += [{"do": "show", "part": sc, "t": [r(a), r(a + 0.05)]},
             {"do": "screw", "part": sc, "axis": "y", "turns": 6, "advance": 0.04, "t": [r(a), r(a + 1.1)]},
             {"do": "highlight", "part": sc, "t": [r(a), r(a + 1.2)]}]
steps.append({"id": "paso-1", "duration": 6.0, "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-ds", "qty": 4}],
    "zoom": [{"in": "sc-1", "at": [0, 0.01, 0], "radius": 0.035, "t": [0.4, 2.0], "view": [-0.5, -0.5, -1]}]})
D1 = SC

# --- 2 las patas, enroscadas a mano
st = pose(FLIP0); st.update(vis(D1)); acts = []
for k, lg in enumerate(LG):
    p = find(lg)["pos"]; a = 0.4 + k * 1.7
    st[lg] = {"visible": False, "pos": [p[0], r(p[1] - 0.2), p[2]]}
    acts += [{"do": "show", "part": lg, "t": [r(a), r(a + 0.05)]},
             {"do": "move", "part": lg, "to": [p[0], r(p[1] - 0.035), p[2]], "t": [r(a), r(a + 0.5)]},
             {"do": "screw", "part": lg, "axis": "y", "turns": 6, "advance": 0.035, "t": [r(a + 0.5), r(a + 1.5)]},
             {"do": "highlight", "part": lg, "t": [r(a), r(a + 1.6)]}]
steps.append({"id": "paso-2", "duration": r(0.4 + 4 * 1.7 + 0.4), "camera": "work", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "leg-1", "qty": 4}]})
D2 = D1 + LG

def wsx(k, yawed):
    """signo en x de la pata k en el mundo (la mesa girada 180° cambia el lado)"""
    return -CORNERS[k][0] if yawed else CORNERS[k][0]

def mark_step(sid, ks, p, prev, yawed, end=None):
    """la plantilla se engancha en el pie de la pata, un destornillador marca un punto por su agujerito y se quita"""
    st = pose(p); st.update(vis(prev)); acts = []; zooms = []
    for n, k in enumerate(ks):
        tp = f"tp-{k}"; a = 0.4 + n * 3.0; sx = wsx(k, yawed)
        pp = list(find(tp, find(f"leg-{k}")["children"])["pos"]); q = [pp[0], r(pp[1] - 0.14), pp[2]]     # llega y se retira a lo largo de la pata, por el lado del pie
        st[tp] = {"visible": False, "pos": q}
        acts += [{"do": "show", "part": tp, "t": [r(a), r(a + 0.05)]},
                 {"do": "move", "part": tp, "to": pp, "t": [r(a), r(a + 0.7)]},
                 {"do": "highlight", "part": tp, "t": [r(a), r(a + 2.2)]}]
        mk = f"mk-{k}"; ta = a + 1.0
        acts += [{"do": "show", "part": mk, "t": [r(ta), r(ta + 0.05)]}, {"do": "highlight", "part": mk, "t": [r(ta), r(a + 2.8)]}]
        acts.append(tool("screwdriver-cross", [r(sx * 0.5), r(0.56), r(0.25 * (1 if yawed == (k in FAR) else 1))], [r(a + 0.8), r(a + 2.0)], tilt=-20, size=0.14))
        acts += [{"do": "move", "part": tp, "to": q, "t": [r(a + 2.1), r(a + 2.7)]}, {"do": "hide", "part": tp, "t": [r(a + 2.7), r(a + 2.8)]}]
        zooms.append({"in": tp, "at": [0, 0.175, 0], "radius": 0.05, "t": [r(a), r(a + 2.8)], "view": [sx, -0.35, -0.15]})
    dur = r(0.4 + len(ks) * 3.0 + 0.4)
    if end:
        acts += [{"do": "lay", "part": "tbl", "to": end, "t": [r(dur), r(dur + 1.6)], "ease": "linear"}]; dur = r(dur + 1.8)
    return {"id": sid, "duration": dur, "camera": "work", "use": ["bare"], "state": st, "actions": acts, "zoom": zooms,
            "parts": [{"part": "show-tp", "qty": 1}]}

def bracket_step(sid, ks, p, prev, yawed):
    st = pose(p); st.update(vis(prev)); acts = []; zooms = []
    for n, k in enumerate(ks):
        sx = wsx(k, yawed); a = 0.4 + n * 2.6
        br = f"br-{k}"; pp = list(find(br, find(f"leg-{k}")["children"])["pos"])
        st[br] = {"visible": False, "pos": [r(pp[0] - CORNERS[k][0] * 0.06), pp[1], pp[2]]}         # llega desde el centro de la mesa
        acts += [{"do": "show", "part": br, "t": [r(a), r(a + 0.05)]},
                 {"do": "move", "part": br, "to": pp, "t": [r(a), r(a + 0.6)]},
                 {"do": "highlight", "part": br, "t": [r(a), r(a + 2.0)]}]
        s_, a_ = screw_in([f"bs-{k}"], a + 0.8, turns=5, dist=0.015); st.update(s_); acts += a_
        acts.append(tool("screwdriver-cross", [r(sx * 0.5), r(0.56), 0.25], [r(a + 0.8), r(a + 1.9)], tilt=-20, size=0.14))
        zooms.append({"in": br, "at": [0, 0, 0.008], "radius": 0.05, "t": [r(a), r(a + 2.2)], "view": [sx, -0.35, -0.15]})
    dur = r(0.4 + len(ks) * 2.6 + 0.4)
    return {"id": sid, "duration": dur, "camera": "work", "use": ["bare"], "state": st, "actions": acts, "zoom": zooms,
            "parts": [{"part": "show-br", "qty": len(ks)}, {"part": "show-s1", "qty": len(ks)}],
            "notes": [{"type": "info", "text": "notes.long-screw"}]}

# hay que tener a mano los hijos de la pata al buscar la plantilla, la escuadra y la marca
def find_in_leg(k, id_):
    return next(c for c in find(f"leg-{k}")["children"] if c["id"] == id_)

# --- 3 marcar las dos patas de delante con la plantilla
steps.append(mark_step("paso-3", NEAR, FLIP0, D2, False))
# --- 4 escuadras de plástico en las marcas
steps.append(bracket_step("paso-4", NEAR, FLIP0, D2 + MKN, False))
D4 = D2 + MKN + [f"br-{k}" for k in NEAR] + [f"bs-{k}" for k in NEAR]
# --- 5 se gira la mesa 180° y se marcan las otras dos patas
steps.append(mark_step("paso-5", FAR, FLIP1, D4, True, None))
s5 = steps[-1]; s5["state"].update(pose(FLIP0)); s5["actions"] = [{"do": "lay", "part": "tbl", "to": FLIP1, "t": [0.0, 1.6], "ease": "linear"}] + \
    [dict(a, t=[r(a["t"][0] + 1.8), r(a["t"][1] + 1.8)]) if a.get("t") else a for a in s5["actions"]]
for z in s5["zoom"]: z["t"] = [r(z["t"][0] + 1.8), r(z["t"][1] + 1.8)]
s5["duration"] = r(s5["duration"] + 1.8)
# --- 6 escuadras de las otras dos patas
steps.append(bracket_step("paso-6", FAR, FLIP1, D4 + MKF, True))
D6 = D2 + MK + BR + BS

# --- 7 la balda se desliza entre las patas, apoyada en los soportes de las cuatro escuadras
st = pose(FLIP1); st.update(vis(D6)); st["shelf"] = {"visible": True}
s_, a_ = insert_from("shelf", "z", -0.8, 0.4, 1.6); st.update(s_)
steps.append({"id": "paso-7", "duration": 3.2, "camera": "work", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "shelf", "qty": 1}],
    "zoom": [{"in": "br-4", "at": [0, 0, 0.008], "radius": 0.05, "t": [0.4, 3.0], "view": [1, -0.35, -0.15]}]})
D7 = D6 + ["shelf"]

# --- 8 cuatro tornillos cortos, a través de la ranura del soporte de cada escuadra, a la balda
st = pose(FLIP1); st.update(vis(D7)); acts = []; zooms = []
s_, a_ = screw_in(SS, 0.4, gap=0.9, turns=4, dist=0.015); st.update(s_); acts += a_
for n, k in enumerate("1234"):
    sx = wsx(k, True)
    zooms.append({"in": f"ss-{k}", "at": [0, -0.004, 0], "radius": 0.035, "t": [r(0.4 + n * 0.9 - 0.2), r(0.4 + n * 0.9 + 1.1)], "view": [sx, -0.35, -0.15]})
acts.append(tool("screwdriver-cross", [0.25, 0.62, 0.3], [0.4, None], tilt=-20, size=0.14))
steps.append({"id": "paso-8", "duration": 4.6, "camera": "work", "use": ["bare"], "state": st, "actions": acts, "zoom": zooms,
    "parts": [{"part": "show-s3", "qty": 4}],
    "notes": [{"type": "info", "text": "notes.short-screw"}]})
D8 = D7 + SS

# --- 9 se le da la vuelta (un solo giro continuo) y se pone de pie
st = pose(FLIP1); st.update(vis(D8))
acts = [{"do": "lay", "part": "tbl", "to": MID, "t": [0.5, 1.2], "ease": "linear"}, {"do": "lay", "part": "tbl", "to": UP1, "t": [1.2, 1.9], "ease": "linear"}]
steps.append({"id": "paso-9", "duration": 3.2, "camera": "work", "use": ["bare"], "state": st, "actions": acts})

END = {"tbl": UPRIGHT}; END.update(vis(D8))
steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare"], "state": END, "actions": []})

product = {
    "id": "ikea-90449905", "added": "2026-12-14T14:20:00Z", "brand": "IKEA", "name": "LACK", "reference": "90449905", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/lack-mesa-centro-blanco-90449905/",
    "variants": [
        {"reference": "50319029", "photo": "photo-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/lack-mesa-centro-efecto-roble-tinte-blanco-50319029/"},
        {"reference": "40104294", "photo": "photo-negro-marron.webp", "officialUrl": "https://www.ikea.com/es/es/p/lack-mesa-centro-negro-marron-40104294/"},
    ],
    "manual": "AA-472482-3",
    "dimensions": {"width_cm": 90, "depth_cm": 55, "height_cm": 45},
    "assembly": {"people": 1, "wallFix": False, "tools": ["tools.screwdriver"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.0, 2.4, 1.0], "target": [0.0, 0, -0.08]},
        "work": {"pos": [1.0, 0.85, 1.2], "target": [0, 0.2, 0]},
        "done": {"pos": [1.2, 0.7, 1.5], "target": [0, 0.2, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
