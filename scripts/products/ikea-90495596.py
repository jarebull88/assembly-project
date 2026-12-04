"""Genera products/ikea-90495596/product.json (KALLAX estructura inferior 76x39x18: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-90495596.py products/ikea-90495596/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2703667-1 (11 pasos): la estructura (pasos 1–3) y encima una KALLAX de 77 cm de ancho
ya montada (1x2 en horizontal, 2x2 o 2x4 de pie; el manual dibuja la 2x2 y aquí se dibuja la 2x4,
la estantería 80275887) con un taco atornillado en cada esquina de abajo. Es el mismo montaje que el
tutorial 4x4 de la estructura de 146 cm (ikea-40501892.py), del que sale este script.
Coordenadas: x a lo ancho, y arriba, z hacia delante; la trasera (z = −0,195) contra la pared.
"""
import json, math, re, sys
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

def board(id, pos, w, h, d, visible=None):
    return node(id, "group", pos, visible=visible, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d})])

# ================= estructura =================
LEG, LH = 0.044, 0.168                 # pata de 44 × 44 mm; con el perno, alto total 18 cm
LX, LZ = 0.361, 0.173                  # ejes de las patas (ancho total 76,6 cm, fondo 39 cm)
RH, RT = 0.04, 0.022                   # travesaños: 40 mm de alto, 22 mm de grueso, enrasados arriba y fuera
RY = LH - RH / 2
BL = 0.05                              # brazos de las escuadras de esquina
CORNERS = {"fl": (-1, 1), "fr": (1, 1), "bl": (-1, -1), "br": (1, -1)}
BRACE_ROT = {(1, 1): None, (1, -1): [0, 90, 0], (-1, 1): [0, -90, 0], (-1, -1): [0, 180, 0]}

def long_side(name, sz):
    kids = [board(f"leg-{name}l", [-LX, LH / 2, sz * LZ], LEG, LH, LEG), board(f"leg-{name}r", [LX, LH / 2, sz * LZ], LEG, LH, LEG),
            board(f"rail-{name}", [0, RY, sz * (0.195 - RT / 2)], 2 * (LX - LEG / 2), RH, RT)]
    for c, (sx, sz_) in CORNERS.items():
        if sz_ == sz:
            kids.append(node(f"brace-{c}", "lib:frame-corner-brace", [sx * LX, RY, sz * LZ], rot=BRACE_ROT[(sx, sz)]))
    return node(f"side-{name}", "group", children=kids)

# tornillos 116654 en diagonal: un grupo orientado (su +Y hacia dentro) y el tornillo dentro, que gira en su eje
CS = {}
for c, (sx, sz) in CORNERS.items():
    ay = round(math.degrees(math.atan2(-sz, sx)), 2)
    CS[c] = {"pos": [r(sx * (LX - BL / 2)), RY, r(sz * (LZ - BL / 2))], "rot": [0, ay, 90]}
cs_nodes = [node(f"cs-{c}", "group", v["pos"], rot=v["rot"], children=[node(f"cs-{c}-s", "lib:ikea-116654")]) for c, v in CS.items()]
bolts = [node(f"bolt-{c}", "lib:ikea-157732", [sx * LX, LH, sz * LZ]) for c, (sx, sz) in CORNERS.items()]
# destornillador para los tornillos de esquina (oculto): toma la pose del grupo del tornillo
sdf = node("sdf-tool", "group", CS["fl"]["pos"], rot=CS["fl"]["rot"], visible=False, children=[node("sdf", "lib:screwdriver-cross")])
frame = node("frame", "group", children=[
    long_side("f", 1), long_side("b", -1),
    board("rail-l", [-(LX + LEG / 2 - RT / 2), RY, 0], RT, RH, 2 * (LZ - LEG / 2)),
    board("rail-r", [LX + LEG / 2 - RT / 2, RY, 0], RT, RH, 2 * (LZ - LEG / 2)),
    *cs_nodes, *bolts, sdf])

# ================= KALLAX (ya montada; solo tablas y herrajes que se tocan) =================
T, t, D, C = 0.038, 0.015, 0.39, 0.335
ZB = -D / 2
SZ = [0.17, -0.17]                      # tornillos de unión cerca de los cantos, sobre las patas
CB_Q = 0.188                            # cara de abajo de la 4x4 (apoyada en los tacos)
CB_H = 0.196                            # cara de abajo de la horizontal (escuadra + taco)

class Cab:
    def __init__(self, p, nc, nr):
        self.p, self.nc, self.nr = p, nc, nr
        self.W = 2 * T + nc * C + (nc - 1) * t
        self.H = 2 * T + nr * C + (nr - 1) * t
        self.XS = self.W / 2 - T / 2
        self.XI = self.W / 2 - T
        self.Y0, self.Y1 = T, self.H - T

    def boards(self):
        p, W, H = self.p, self.W, self.H
        out = [board(f"{p}-bottom", [0, T / 2, 0], W, T, D), board(f"{p}-top", [0, H - T / 2, 0], W, T, D),
               board(f"{p}-side-l", [-self.XS, H / 2, 0], T, H - 2 * T, D), board(f"{p}-side-r", [self.XS, H / 2, 0], T, H - 2 * T, D)]
        for k in range(self.nr - 1):
            out.append(board(f"{p}-s{k+1}", [0, self.Y0 + (k + 1) * (C + t) - t / 2, 0], W - 2 * T, t, D))
        for row in range(self.nr):
            for k in range(self.nc - 1):
                x = -self.XI + (k + 1) * (C + t) - t / 2
                out.append(board(f"{p}-d{row+1}{k+1}", [x, self.Y0 + row * (C + t) + C / 2, 0], t, C, D))
        return out

    def screws(self):
        """tornillos de unión (por el techo y el fondo hasta la testa de los laterales)"""
        sc = {}
        for corner, (sx, top) in {"tl": (-1, True), "tr": (1, True), "bl": (-1, False), "br": (1, False)}.items():
            sc[corner] = [node(f"{self.p}-sc-{corner}{i+1}", "lib:ikea-104321", [sx * self.XS, self.H if top else 0, z], rot=None if top else [180, 0, 0]) for i, z in enumerate(SZ)]
        return sc

    BRY_OFF = 0.0275 + 0.005
    def bracket(self, name, side, end):
        """escuadra de pared 115753 junto a la cara interior de un lateral, arriba o abajo, en la trasera"""
        p, sx = self.p, (1 if side == "r" else -1)
        y = r(self.Y1 - self.BRY_OFF) if end == "top" else r(self.Y0 + self.BRY_OFF)
        pos = [sx * (self.XI - 0.002), y, ZB]
        rot = None if side == "r" else [0, 0, 180]
        screws = [node(f"{p}-bs-{name}{i+1}", "lib:ikea-100372", [sx * (self.XI - 0.002), y + dy, ZB + 0.023], rot=[0, 0, 90 * sx]) for i, dy in enumerate([0.018, -0.018])]
        return [node(f"{p}-br-{name}", "lib:ikea-115753", pos, rot=rot)] + screws + [node(f"{p}-cov-{name}", "lib:ikea-115754", pos, rot=rot)], (r(sx * (self.XI - 0.002 - 0.021)), y)

# --- 2x4 de pie sobre la estructura
KQ = Cab("q", 2, 4)
q_sc = KQ.screws()
q_disc = [node(f"q-disc-{c}{i+1}", "lib:ikea-10082310", [sx * KQ.XS, 0, z]) for c, sx in (("l", -1), ("r", 1)) for i, z in enumerate(SZ)]
for n in q_sc["bl"] + q_sc["br"]:
    n["pos"][1] = -0.008                # montados: la cabeza en el fondo del hueco del taco
Q_BR, Q_HOLE = {}, {}
for name, side in (("rt", "r"), ("lt", "l")):
    Q_BR[name], Q_HOLE[name] = KQ.bracket(name, side, "top")
q_key = node("q-key-tool", "group", [-KQ.XS, 0, SZ[0]], visible=False, children=[node("q-key", "lib:ikea-100001", rot=[0, 0, 90])])
q_sd = node("q-sd-tool", "group", [0, 1, 0], visible=False, children=[node("q-sd", "lib:screwdriver-cross")])
kq = node("kq", "group", [0, CB_Q, 0], visible=False, children=[*KQ.boards(), *sum(q_sc.values(), []), *q_disc, q_key, *sum(Q_BR.values(), []), q_sd])

# --- pared: tornillos y placas con bocallave (fuera del mueble, que se aparta para taladrar)
SLIDE = 0.005
WALL = {"q1": (Q_HOLE["rt"][0], r(Q_HOLE["rt"][1] + CB_Q), None), "q2": (Q_HOLE["lt"][0], r(Q_HOLE["lt"][1] + CB_Q), None)}
def screw_xy(k):
    x, y, rot = WALL[k]
    return (x, r(y + SLIDE)) if rot is None else (r(x - SLIDE), y)
wall_items = []
for k, (x, y, rot) in WALL.items():
    sxp, syp = screw_xy(k)
    wall_items.append(node(f"ws-{k}", "lib:wall-screw", [sxp, syp, ZB + 0.003], rot=[90, 0, 0], visible=False))
    wall_items.append(node(f"pl-{k}", "lib:ikea-103693", [x, y, ZB + 0.002], rot=rot, visible=False))

SHOW = [  # herrajes de muestra para comprobar la caja (más grandes)
    ("show-bolt", "lib:ikea-157732", [-0.62, 0.012, 0.95], [0, 0, 90], 2.5),
    ("show-cs", "lib:ikea-116654", [-0.45, 0.013, 0.95], [0, 0, 90], 2.5),
    ("show-bs", "lib:ikea-100372", [-0.19, 0.01, 0.95], [0, 0, 90], 2.5),
    ("show-disc", "lib:ikea-10082310", [0.17, 0.04, 0.95], None, 2.5),
    ("show-key", "lib:ikea-100001", [0.33, 0.006, 1.0], [-90, 0, 0], 2.5),
    ("show-br", "lib:ikea-115753", [0.5, 0.07, 0.95], None, 2.5),
    ("show-cov", "lib:ikea-115754", [0.68, 0.07, 0.95], None, 2.5),
    ("show-pl", "lib:ikea-103693", [0.82, 0.004, 0.95], [-90, 0, 0], 2.5),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.75], params={"w": 2.4, "h": 0.002, "d": 2.2, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, ZB - 0.0105], params={"w": 3.2, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    node("unit", "group", children=[frame, kq]),
    *wall_items,
    *[node(i, u, p, rot=rt, scale=s, visible=False) for i, u, p, rt, s in SHOW],
    node("pen-tool", "group", visible=False, children=[node("pen", "lib:pencil")]),
    node("lvl-tool", "group", visible=False, children=[node("lvl", "lib:level")]),
]

# ---------------- utilidades ----------------
def find(id_, nodes=model):
    for n in nodes:
        if n["id"] == id_: return n
        f = find(id_, n.get("children", []))
        if f: return f
    return None
vis = lambda ids_, v=True: {i: {"visible": v} for i in ids_}
idl = lambda ns: [n["id"] for n in ns]

# la obra por partes
RAILS_SHORT = ["rail-l", "rail-r"]
CS_IDS = [f"cs-{c}" for c in CORNERS]
BOLT_IDS = idl(bolts)
FRAME_DONE = {}                                                   # estructura terminada (por defecto)
Q_HW = idl(q_disc + sum(Q_BR.values(), []))
WALL_Q = ["ws-q1", "ws-q2", "pl-q1", "pl-q2"]

LYING_Q = {"kq": {"visible": True, "pos": [0, r(-ZB + 0.002), r(0.42 + KQ.H)], "rot": [-90, 0, 0]}, "blanket": {"visible": True}}
states = {
    "frame-bare": {"nodes": vis(RAILS_SHORT + CS_IDS + BOLT_IDS, False)},
    "kq": {"nodes": {"kq": {"visible": True}}},
    "wall": {"nodes": {"wall": {"visible": True}}},
    "q-done": {"nodes": {"kq": {"visible": True}, **vis(WALL_Q)}},
}

def screw_seq(cab, ids_, t0, out=False, per=1.6):
    """tornillos de unión con la llave en Z (dentro del grupo del mueble): entran girando o, con out, salen y desaparecen"""
    p = cab["id"][1]                 # 'q' o 'h'
    kt = f"{p}-key-tool"
    st, acts = {kt: {"visible": True}}, []
    for k, i in enumerate(ids_):
        n = find(i); pos = n["pos"]; top = n.get("rot") is None
        a = t0 + k * per
        if not out:
            adv = -0.04 if top else 0.04                     # los de arriba entran hacia −Y; los de abajo, hacia +Y
            start = [pos[0], r(pos[1] - adv), pos[2]]
            st[i] = {"visible": True, "pos": start}
        else:
            adv = 0.04 if top else -0.04
            start = pos
            st[i] = {"visible": True}
        acts += [
            {"do": "lay", "part": kt, "to": {"pos": start, "rot": n.get("rot", [0, 0, 0])}, "t": [a, a + 0.2]},
            {"do": "screw", "part": i, "axis": "y", "turns": -5 if out else 5, "advance": adv, "t": [a + 0.25, a + per - 0.15]},
            {"do": "screw", "part": kt, "axis": "y", "turns": -5 if out else 5, "advance": adv, "t": [a + 0.25, a + per - 0.15]},
            {"do": "highlight", "part": i, "t": [a, a + per]},
        ]
        if out: acts.append({"do": "hide", "part": i, "t": [a + per - 0.15, a + per]})
    first = find(ids_[0])
    st[kt].update({"pos": st[ids_[0]].get("pos", first["pos"]), "rot": first.get("rot", [0, 0, 0])})
    acts.append({"do": "hide", "part": kt, "t": [t0 + len(ids_) * per, t0 + len(ids_) * per + 0.3]})
    return st, acts

def bracket_seq(p, names, t0, per=2.6):
    """escuadras de pared: llegan a su sitio y se atornillan con 2 tornillos cada una"""
    sd = f"{p}-sd-tool"
    st, acts = {sd: {"visible": True}}, []
    for k, nm in enumerate(names):
        a = t0 + k * per
        br = find(f"{p}-br-{nm}"); bp = br["pos"]; sx = 1 if bp[0] > 0 else -1
        st[br["id"]] = {"visible": True, "pos": [r(bp[0] - sx * 0.08), bp[1], bp[2]]}
        acts += [{"do": "insert", "part": br["id"], "to": bp, "t": [a, a + 0.6]}, {"do": "highlight", "part": br["id"], "t": [a, a + per]}]
        for j in (1, 2):
            sc = find(f"{p}-bs-{nm}{j}"); q = sc["pos"]; outp = [r(q[0] - sx * 0.012), q[1], q[2]]
            st[sc["id"]] = {"visible": False, "pos": outp}
            b = a + 0.7 + (j - 1) * 0.9
            acts += [{"do": "show", "part": sc["id"], "t": [b, b + 0.1]},
                     {"do": "lay", "part": sd, "to": {"pos": outp, "rot": sc["rot"]}, "t": [b, b + 0.15]},
                     {"do": "screw", "part": sc["id"], "axis": "x", "turns": 4, "advance": r(sx * 0.012), "t": [b + 0.15, b + 0.85]},
                     {"do": "screw", "part": sd, "axis": "x", "turns": 4, "advance": r(sx * 0.012), "t": [b + 0.15, b + 0.85]}]
    first = find(f"{p}-bs-{names[0]}1"); fx = first["pos"]
    st[sd].update({"pos": [r(fx[0] - (1 if fx[0] > 0 else -1) * 0.012), fx[1], fx[2]], "rot": first["rot"]})
    acts.append({"do": "hide", "part": sd, "t": [t0 + len(names) * per, t0 + len(names) * per + 0.3]})
    return st, acts

def wall_mark(keys_, t0, level=None):
    """marcar en la pared el centro del agujero de cada escuadra: el nivel encima del mueble y el lápiz en cada agujero"""
    acts = []
    if level:
        acts += [{"do": "lay", "part": "lvl-tool", "to": {"pos": [r(v) for v in level], "rot": [0, 0, 0]}, "t": [max(0, t0 - 0.4), max(0, t0 - 0.39)]},
                 {"do": "show", "part": "lvl-tool", "t": [max(0, t0 - 0.4), max(0, t0 - 0.3)]},
                 {"do": "highlight", "part": "lvl-tool", "t": [max(0, t0 - 0.3), t0 + 0.5]}]
    for i, k in enumerate(keys_):
        x, y = WALL[k][0], WALL[k][1]; a = t0 + i * 0.9
        acts += [{"do": "lay", "part": "pen-tool", "to": {"pos": [x, y, r(ZB + 0.08)], "rot": [90, 0, 0]}, "t": [a, a + 0.01]},
                 {"do": "move", "part": "pen-tool", "to": [x, y, r(ZB - 0.0005)], "t": [a + 0.05, a + 0.35]},
                 {"do": "move", "part": "pen-tool", "to": [x, y, r(ZB + 0.08)], "t": [a + 0.55, a + 0.8]},
                 {"do": "click", "at": [x, y, ZB - 0.001], "t": [a + 0.3, a + 0.9]}]
    acts += [{"do": "show", "part": "pen-tool", "t": [t0, t0 + 0.05]}, {"do": "hide", "part": "pen-tool", "t": [t0 + len(keys_) * 0.9, t0 + len(keys_) * 0.9 + 0.1]}]
    return acts

def wall_screws(keys_, t0):
    """se aparta el conjunto, se atornillan los tornillos de pared (la cabeza fuera) y vuelve"""
    st = {f"ws-{k}": {"visible": True, "pos": [*screw_xy(k), r(ZB + 0.04)]} for k in keys_}
    acts = [{"do": "move", "part": "unit", "to": [0, 0, 0.6], "t": [t0, t0 + 1.0]}]
    for i, k in enumerate(keys_):
        a = t0 + 1.2 + i * 1.1
        acts += [{"do": "screw", "part": f"ws-{k}", "axis": "y", "turns": 5, "t": [a, a + 1.0]}, {"do": "move", "part": f"ws-{k}", "to": [*screw_xy(k), r(ZB + 0.003)], "t": [a, a + 1.0]}, {"do": "highlight", "part": f"ws-{k}", "t": [a, a + 1.2]}]
    acts.append({"do": "move", "part": "unit", "to": [0, 0, 0], "t": [t0 + 3.7, t0 + 4.7]})
    return st, acts

def plates(keys_, t0):
    st, acts = {}, []
    for i, k in enumerate(keys_):
        x, y, rot = WALL[k]; sx_, sy_ = screw_xy(k); a = t0 + i * 2.2
        st[f"pl-{k}"] = {"visible": True, "pos": [sx_, sy_, r(ZB + 0.06)]}
        acts += [{"do": "insert", "part": f"pl-{k}", "to": [sx_, sy_, r(ZB + 0.002)], "t": [a, a + 0.6]},
                 {"do": "move", "part": f"pl-{k}", "to": [x, y, r(ZB + 0.002)], "t": [a + 0.7, a + 1.1]},
                 {"do": "highlight", "part": [f"pl-{k}", f"ws-{k}"], "t": [a, a + 2.0]}]
    return st, acts

def covers(p, names, t0):
    st, acts = {}, []
    for i, nm in enumerate(names):
        cv = find(f"{p}-cov-{nm}"); cp = cv["pos"]; sx = 1 if cp[0] > 0 else -1
        st[cv["id"]] = {"visible": True, "pos": [cp[0], cp[1], r(cp[2] + 0.12)]}
        a = t0 + i * 0.9
        acts += [{"do": "insert", "part": cv["id"], "to": cp, "t": [a, a + 0.7]},
                 {"do": "click", "in": f"k{p}", "at": [r(cp[0] - sx * 0.02), r(cp[1] + 0.03), r(cp[2] + 0.02)], "t": [a + 0.6, a + 1.2]}]
    return st, acts

def merge(*ds):
    out = {}
    for d in ds:
        for k, v in d.items():
            out[k] = {**out.get(k, {}), **v}
    return out

# personas (pasos que el manual dibuja con dos): una a cada lado, mirando al mueble
PEOPLE = []
def pair(name, x0, x1, z, hand, reach=0.22, spread=0.14):
    """dos personas en los costados x0 (izquierda) y x1 (derecha) del mueble, con las manos a `hand` de altura"""
    pa = node(f"pp-{name}-a", "lib:person", [x0 - reach, 0, z], rot=[0, 90, 0], params={"hand": r(hand), "reach": reach, "spread": spread}, visible=False)
    pb = node(f"pp-{name}-b", "lib:person", [x1 + reach, 0, z], rot=[0, -90, 0], params={"hand": r(hand), "reach": reach, "spread": spread}, visible=False)
    PEOPLE.extend([pa, pb])
    return [pa["id"], pb["id"]]
def show_people(ids_, t0, t1=None):
    acts = [{"do": "show", "part": i, "t": [t0, t0 + 0.3]} for i in ids_]
    if t1 is not None: acts += [{"do": "hide", "part": i, "t": [t1, t1 + 0.3]} for i in ids_]
    return acts

steps = []

# --- comprobar piezas: los dos laterales largos (con sus patas), los travesaños cortos y los herrajes
st = {"side-f": {"pos": [0, 0, 0.62]}, "side-b": {"pos": [0, 0, 0.62]}, "blanket": {"visible": True},
      "rail-l": {"visible": True, "pos": [-0.25, r(RT / 2 + 0.002), 0.42], "rot": [0, 90, 90]}, "rail-r": {"visible": True, "pos": [0.25, r(RT / 2 + 0.002), 0.42], "rot": [0, 90, 90]}}
st["side-b"]["pos"] = [0, 0, 0.2]
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 9, "camera": "parts", "inventory": True, "use": ["frame-bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": ["side-f", "side-b"], "t": [0.3, 1.5]},
        {"do": "highlight", "part": RAILS_SHORT, "t": [1.5, 2.7]},
        {"do": "highlight", "part": ["show-bolt", "show-cs", "show-disc"], "t": [3.0, 4.8]},
        {"do": "highlight", "part": ["show-bs", "show-key", "show-br", "show-cov", "show-pl"], "t": [4.8, 6.6]},
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("side-f", 2), ("rail-l", 2), ("show-bolt", 4), ("show-cs", 4), ("show-disc", 4),
              ("show-bs", 4), ("show-key", 1), ("show-br", 2), ("show-cov", 2), ("show-pl", 2)]],
    "notes": [{"type": "info", "text": "notes.which-kallax"}]})

# --- 1 travesaños cortos: entran desde dentro y bajan hasta que los ganchos encajan en las escuadras
st = vis(CS_IDS + BOLT_IDS, False); acts = []
for k, (rid, sx) in enumerate((("rail-l", -1), ("rail-r", 1))):
    p = find(rid)["pos"]; a = 0.4 + k * 1.6
    up = [r(p[0] - sx * 0.05), r(p[1] + 0.035), p[2]]; over = [p[0], r(p[1] + 0.035), p[2]]
    st[rid] = {"visible": True, "pos": up}
    acts += [{"do": "move", "part": rid, "to": over, "t": [a, a + 0.6]}, {"do": "insert", "part": rid, "to": p, "t": [a + 0.7, a + 1.2]},
             {"do": "highlight", "part": rid, "t": [a, a + 1.5]}]
steps.append({"id": "paso-1", "duration": 4.2, "camera": "frame", "use": [], "state": st, "actions": acts, "parts": [{"part": "rail-l", "qty": 2}],
    "notes": [{"type": "info", "text": "notes.hooks"}]})

# --- 2 un tornillo en cada esquina, en diagonal hasta la pata
st = vis(BOLT_IDS, False); acts = []; per = 1.5
for k, c in enumerate(CORNERS):
    a = 0.4 + k * per; g = CS[c]
    st[f"cs-{c}-s"] = {"pos": [0, 0.014, 0]}
    if k == 0: st["sdf-tool"] = {"visible": True, "pos": g["pos"], "rot": g["rot"]}
    gp = g["pos"]; d = (-CORNERS[c][0] * 0.014 / math.sqrt(2), -CORNERS[c][1] * 0.014 / math.sqrt(2))
    start = [r(gp[0] + d[0]), gp[1], r(gp[2] + d[1])]
    acts += [{"do": "lay", "part": "sdf-tool", "to": {"pos": start, "rot": g["rot"]}, "t": [a, a + 0.2]},
             {"do": "show", "part": f"cs-{c}", "t": [a, a + 0.05]},
             {"do": "screw", "part": f"cs-{c}-s", "axis": "y", "turns": 5, "advance": -0.014, "t": [a + 0.25, a + per - 0.15]},
             {"do": "move", "part": "sdf-tool", "to": gp, "t": [a + 0.25, a + per - 0.15]},
             {"do": "screw", "part": "sdf", "axis": "y", "turns": 5, "t": [a + 0.25, a + per - 0.15]},
             {"do": "highlight", "part": f"cs-{c}", "t": [a, a + per]}]
    st[f"cs-{c}"] = {"visible": k == 0}
acts.append({"do": "hide", "part": "sdf-tool", "t": [0.4 + 4 * per, 0.4 + 4 * per + 0.3]})
steps.append({"id": "paso-2", "duration": r(0.8 + 4 * per), "camera": "frame-in", "use": [], "state": st, "actions": acts, "parts": [{"part": "cs-fl-s", "qty": 4}]})

# --- 3 un perno nivelador en cada pata (a mano)
st, acts = {}, []
for k, b in enumerate(bolts):
    p = b["pos"]; a = 0.4 + k * 0.6
    st[b["id"]] = {"pos": [p[0], r(p[1] + 0.03), p[2]]}
    acts += [{"do": "screw", "part": b["id"], "axis": "y", "turns": 8, "advance": -0.03, "t": [a, a + 1.4]}, {"do": "highlight", "part": b["id"], "t": [a, a + 1.6]}]
steps.append({"id": "paso-3", "duration": 4.2, "camera": "frame", "use": [], "state": st, "actions": acts, "parts": [{"part": "show-bolt", "qty": 4}],
    "notes": [{"type": "info", "text": "notes.level"}]})

# ================= la KALLAX encima =================
Q_BOT = idl(q_sc["bl"] + q_sc["br"])
Q_DISC = idl(q_disc)
Q_WB = idl(sum(Q_BR.values(), []))
Q_COV = ["q-cov-rt", "q-cov-lt"]
Q_BARE = merge(vis(Q_DISC + Q_WB, False), {i: {"pos": [find(i)["pos"][0], 0, find(i)["pos"][2]]} for i in Q_BOT})
# --- 4q tumbada: quitar los 4 tornillos del tablero de abajo
st = merge(LYING_Q, Q_BARE); s_, a_ = screw_seq(kq, Q_BOT, 0.4, out=True); st = merge(st, s_)
steps.append({"id": "paso-4q", "duration": r(1.0 + 4 * 1.6), "camera": "lying-q", "use": [], "state": st, "actions": a_,
    "notes": [{"type": "info", "text": "notes.lying"}]})
# --- 5q los tacos, con los mismos tornillos
st = merge(LYING_Q, vis(Q_WB, False), vis(Q_BOT, False)); acts = []
for k, i in enumerate(Q_DISC):
    p = find(i)["pos"]
    st[i] = {"visible": True, "pos": [p[0], -0.06, p[2]]}
    acts.append({"do": "insert", "part": i, "to": p, "t": [0.3 + k * 0.3, 0.9 + k * 0.3]})
acts.append({"do": "highlight", "part": Q_DISC, "t": [0.3, 2.2]})
s_, a_ = screw_seq(kq, Q_BOT, 2.3); st = merge(st, s_); acts += a_
steps.append({"id": "paso-5q", "duration": r(2.6 + 4 * 1.6), "camera": "lying-q", "use": [], "state": st, "actions": acts,
    "parts": [{"part": "q-disc-l1", "qty": 4}, {"part": "show-key", "qty": 1}]})
# --- 6q encima de la estructura
st = merge(LYING_Q, vis(Q_WB, False))
acts = [{"do": "lay", "part": "kq", "to": {"pos": [0, r(CB_Q + 0.05), 0], "rot": [0, 0, 0]}, "t": [0.4, 2.8]},
        {"do": "move", "part": "kq", "to": [0, CB_Q, 0], "t": [3.0, 4.0]}, {"do": "hide", "part": "blanket", "t": [4.0, 4.2]},
        *show_people(pair("q", -KQ.W / 2, KQ.W / 2, 0, CB_Q + 0.95), 2.7),
        {"do": "highlight", "part": BOLT_IDS, "t": [3.0, 4.4]}]
steps.append({"id": "paso-6q", "duration": 4.8, "camera": "lift-q", "use": [], "state": st, "actions": acts,
    "notes": [{"type": "warning", "text": "notes.two-people"}, {"type": "info", "text": "notes.carry"}]})
# --- 7q escuadras de pared
st = merge({"kq": {"visible": True}}, vis(Q_COV, False)); s_, a_ = bracket_seq("q", ["rt", "lt"], 0.5); st = merge(st, s_)
steps.append({"id": "paso-7q", "duration": r(0.8 + 2 * 2.6), "camera": "brackets-q", "use": ["wall"], "state": st, "actions": a_,
    "parts": [{"part": "q-br-rt", "qty": 2}, {"part": "q-bs-rt1", "qty": 4}], "notes": [{"type": "warning", "text": "notes.wall-fix"}]})
Q_WALLED = merge({"kq": {"visible": True}}, vis(Q_COV, False))
steps.append({"id": "paso-8q", "duration": 3.4, "camera": "brackets-q", "use": ["wall"], "state": dict(Q_WALLED), "actions": wall_mark(["q1", "q2"], 0.5, level=[0, CB_Q + KQ.H, 0]),
    "notes": [{"type": "info", "text": "notes.mark"}]})
st = merge(Q_WALLED); s_, a_ = wall_screws(["q1", "q2"], 0.3); st = merge(st, s_)
steps.append({"id": "paso-9q", "duration": 5.4, "camera": "wall-q", "use": ["wall"], "state": st, "actions": a_,
    "notes": [{"type": "warning", "text": "notes.wall-screws"}]})
st = merge(Q_WALLED, vis(["ws-q1", "ws-q2"])); s_, a_ = plates(["q1", "q2"], 0.4); st = merge(st, s_)
steps.append({"id": "paso-10q", "duration": r(0.4 + 2 * 2.2 + 0.4), "camera": "plate-q", "use": ["wall"], "state": st, "actions": a_,
    "parts": [{"part": "pl-q1", "qty": 2}]})
st = merge(Q_WALLED, vis(["ws-q1", "ws-q2", "pl-q1", "pl-q2"])); s_, a_ = covers("q", ["rt", "lt"], 0.4); st = merge(st, s_)
steps.append({"id": "paso-11q", "duration": 2.8, "camera": "plate-q", "use": ["wall"], "state": st, "actions": a_,
    "parts": [{"part": "q-cov-rt", "qty": 2}]})
steps.append({"id": "fin-q", "duration": 14, "camera": "done-q", "use": ["q-done"], "state": {}, "actions": [],
    "notes": [{"type": "info", "text": "notes.which-kallax"}]})

# vistas de detalle
ZOOM = {
    "paso-1": [{"in": "rail-r", "at": [0, 0.01, 0.15], "radius": 0.06}],
    "paso-2": [{"in": "cs-fl", "at": [0, 0, 0], "radius": 0.05, "t": [0.4, 1.9]}],
    "paso-3": [{"in": "bolt-fr", "at": [0, 0.006, 0], "radius": 0.04}],
    "paso-4q": [{"in": Q_BOT[0], "at": [0, -0.004, 0], "radius": 0.05, "t": [0.4, 2.0]}],
    "paso-5q": [{"in": "q-disc-l1", "at": [0, -0.008, 0], "radius": 0.05, "t": [2.3, 3.9]}],
    "paso-6q": [{"in": "bolt-br", "at": [0, 0.01, 0], "radius": 0.05, "t": [3.0, 4.8]}],
    "paso-7q": [{"in": "q-br-rt", "at": [-0.01, 0, 0.02], "radius": 0.06}],
    "paso-10q": [{"in": "q-br-rt", "at": [-0.021, 0, 0.004], "radius": 0.05, "t": [0, 2.4]}],
}
for st_ in steps:
    if st_["id"] in ZOOM: st_["zoom"] = ZOOM[st_["id"]]

model.extend(PEOPLE)
# --- vistas de detalle «sí / no» del manual (ejemplos sueltos, lejos de la escena, que solo se ven en el círculo)
EX_Y = -50.0
def example(name, x, screw, out):
    """trozo de pared con un tornillo: `out` = cuánto sobresale la cabeza"""
    return node(name, "group", [x, EX_Y, 0], visible=False, children=[
        node(f"{name}-wall", "gen:box", [0, 0, -0.01], params={"w": 0.07, "h": 0.07, "d": 0.02}, material="soft"),
        node(f"{name}-screw", screw, [0, 0, out], rot=[90, 0, 0])])
EXAMPLES = [example("ex-ws-ok", -0.3, "lib:wall-screw", 0.004), example("ex-ws-no", 0.3, "lib:wall-screw-countersunk", 0.0)]
EX_VIEW = [-1, -0.3, -0.45]
for st_ in steps:
    if any(n.get("text") == "notes.wall-screws" for n in st_.get("notes", [])):
        st_["state"] = {**st_.get("state", {}), "ex-ws-ok": {"visible": True}, "ex-ws-no": {"visible": True}}
        st_["zoom"] = [{"in": "ex-ws-ok", "at": [0, 0, 0.004], "radius": 0.028, "only": ["ex-ws-ok"], "view": EX_VIEW},
                       {"in": "ex-ws-no", "at": [0, 0, 0.002], "radius": 0.028, "only": ["ex-ws-no"], "view": EX_VIEW, "mark": "no"}] + st_.get("zoom", [])
model.extend(EXAMPLES)

product = {
    "id": "ikea-90495596", "brand": "IKEA", "name": "KALLAX", "reference": "90495596", "category": "storage",
    "media": {"photo": "photo.png"},
    "officialUrl": "https://www.ikea.com/es/es/p/kallax-estructura-inferior-blanco-90495596/",
    # otra referencia con el mismo manual (solo cambia el acabado); el 3D sigue blanco
    "variants": [{"reference": "30495599", "photo": "photo-negro.png", "officialUrl": "https://www.ikea.com/es/es/p/kallax-estructura-inferior-negro-30495599/"}],
    # va con la KALLAX 2x4 (77x147) de pie: 77 de ancho, como la base
    "related": ["80275887"],
    "manual": "AA-2703667-1",
    "dimensions": {"width_cm": 76, "depth_cm": 39, "height_cm": 18},
    "assembly": {"people": 2, "wallFix": True, "tools": ["tools.screwdriver", "tools.pencil", "tools.level"], "difficulty": 2},
    "model": model,
    "cameras": {
        "parts": {"pos": [0, 2.4, 2.3], "target": [0, 0, 0.6]},
        "frame": {"pos": [0.85, 0.8, 1.15], "target": [0, 0.06, 0]},
        "frame-in": {"pos": [0.05, 0.8, 0.85], "target": [-0.2, 0.08, 0]},
        "lying-q": {"pos": [1.0, 1.4, 2.7], "target": [0, 0.2, 1.3]},
        "lift-q": {"pos": [2.6, 1.8, 3.8], "target": [0, 0.9, 0.2]},
        "brackets-q": {"pos": [0, 1.4, 1.5], "target": [0, 1.5, -0.15]},
        "wall-q": {"pos": [1.7, 1.7, 3.4], "target": [0, 0.95, 0.2]},
        "plate-q": {"pos": [0.02, 1.45, 0.42], "target": [0.31, 1.56, -0.18]},
        "done-q": {"pos": [2.3, 1.5, 3.4], "target": [0, 0.82, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
for st_ in steps:
    st_["id"] = re.sub(r'^(paso-\d+)q$', r'\1', st_["id"]).replace("fin-q", "fin")
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
