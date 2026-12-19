"""Genera products/ikea-60282186/product.json (LACK estantería de pared 30x190: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-60282186.py products/ikea-60282186/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2699147-2: un fondo de 30 × 190 cm con siete estantes de 5 cm (hueco de 25,9 cm entre ellos) que se fijan por detrás con
dos tornillos largos 104323 cada uno (llave en Z 100001). Dos montajes: vertical (placa 120942 arriba, por detrás, atornillada al estante de
arriba con dos tornillos largos y dos tornillos de pared) y horizontal (tres placas con tres tornillos cortos 109053 cada una y un tornillo
de pared por placa, entre dos personas).
Coordenadas: la pared es el plano z = 0 (el cuarto delante, z > 0), y arriba. La estantería (grupo `unit`) cuelga con su fondo en z = 0.
Dudas del montaje (la placa, el tornillo de pared) en NOTAS.md.
"""
import json, math, re, sys
from flat_tools import tool, people, fit_tools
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
BW, BT, ST, SD = 0.30, 0.019, 0.05, 0.261       # fondo (ancho, grosor), grosor y fondo de los estantes
GAP = 0.259                                     # hueco entre estantes
PITCH = ST + GAP
H = 7 * ST + 6 * GAP                            # 1,904 m
SC = [r(H - ST / 2 - PITCH * i) for i in range(7)]       # centro de cada estante (0 = el de arriba)
COMP = [r(SC[i] - PITCH / 2) for i in range(6)]          # centro de cada hueco entre estantes
SX = 0.105                                      # los dos tornillos de cada estante
TOPY = 1.889                                    # el estante de arriba se atornilla por la placa, 15 mm por debajo de su canto (la placa sobresale 5 mm)
# agujeros redondos de la placa (x, y de la forma; en el mundo la y sale invertida): simétricos respecto al centro, con la cruz en (0, +13)
PH = {"A": (-0.082, 0.013), "B": (-0.098, -0.013), "C": (0.0, -0.013), "D": (0.098, 0.013), "E": (0.082, -0.013)}
Y0 = 0.1                                        # altura del suelo a la estantería colgada en vertical
YH = 1.45                                       # altura de las manos de las dos personas en horizontal
YB = 1.3                                        # altura del fondo (el tablero de abajo) al colgarla en horizontal
PLH = [0, 3, 6]                                 # estantes con placa en horizontal: los dos de los extremos y el del medio
ZC = BT + SD / 2
PD = [-1, -1, 1]                                # hacia dónde sobresale cada placa de su estante (en y local): las de los extremos, hacia dentro; la del medio, como la del estante de arriba
PO = 0.013                                      # la placa (40 mm) deja 18 mm del canto del estante (50 mm) al descubierto y sobresale 8 mm por el otro lado: su fila de agujeros A-D queda justo fuera, junto al lateral

shelves = []
for i in range(7):
    sy = SC[i]; z = BT + SD / 2
    kids = [node(f"sl-{i}-{j}", "lib:ikea-104323", [sx * SX, 0 if i else r(TOPY - sy), r(-z)], rot=[-90, 0, 0]) for j, sx in ((1, -1), (2, 1))]
    shelves.append(node(f"shelf-{i}", "gen:box", [0, sy, z], params={"w": BW, "h": ST, "d": SD}, children=kids))
back = node("back", "gen:box", [0, H / 2, BT / 2], params={"w": BW, "h": H, "d": BT})
plates = [node("plate-top", "lib:ikea-120942", [0, TOPY, 0], rot=[-90, 0, 0], visible=False)]
# en horizontal las placas van sobre el canto de los estantes (x = +0,15), a lo largo de su fondo, y los tornillos cortos entran en el canto
def plate_pt(k, hx, hy):
    """punto (y, z) local de un agujero de la placa k: con d = -1 la fila A-D (hy = +13) queda en -y; con d = +1 se gira la placa"""
    d = PD[k]; py = SC[PLH[k]] + d * PO
    return (r(py - hy), r(ZC + hx)) if d < 0 else (r(py + hy), r(ZC - hx))
plates += [node(f"plate-{k}", "lib:ikea-120942", [0.15, r(SC[c] + PD[k] * PO), r(ZC)], rot=[-90 if PD[k] < 0 else 90, 0, -90], visible=False) for k, c in enumerate(PLH)]
shorts = []
for k, c in enumerate(PLH):
    for j, (hx, hy) in enumerate((PH["B"], PH["C"], PH["E"])):     # los tres de la fila que queda sobre el canto del estante
        y, z = plate_pt(k, hx, hy); shorts.append(node(f"ss-{k}-{j}", "lib:ikea-109053", [0.152, y, z], rot=[0, 0, -90], visible=False))
unit = node("unit", "group", children=[back, *shelves, *plates, *shorts])

# tornillos de pared (en el mundo): arriba, vertical y en horizontal
def wall_screw(id_, x, y, z): return node(id_, "lib:wall-screw", [x, y, z], rot=[90, 0, 0], visible=False)
VX = [PH["B"][0], PH["E"][0]]                    # los dos agujeros de arriba, accesibles por encima del estante
VWS = [wall_screw(f"ws-v{j+1}", x, r(Y0 + TOPY - PH["B"][1]), 0.0) for j, x in enumerate(VX)]
HWS = []
for k, c in enumerate(PLH):
    # por el agujero A, que asoma junto al lateral del estante, por dentro del hueco
    y, z = plate_pt(k, *PH["A"]); HWS.append(wall_screw(f"ws-h{k+1}", r(0.952 - y), r(YB + z), 0.0))
SHOW = [
    ("show-sl", "lib:ikea-104323", [-0.3, 0.004, 0.72], [0, 0, 90]),
    ("show-ss", "lib:ikea-109053", [-0.18, 0.004, 0.72], [0, 0, 90]),
    ("show-key", "lib:ikea-100001", [-0.08, 0.003, 0.72], [-90, 0, 0]),
    ("show-pl", "lib:ikea-120942", [0.25, 0.002, 0.72], [0, 0, 0]),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 2.1, "h": 0.002, "d": 2.2, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.4, -0.012], params={"w": 5.0, "h": 2.8, "d": 0.02, "outline": False}, material="soft", visible=False),
    unit, *VWS, *HWS,
    *[node(i, u, p, rot=rt, visible=False) for i, u, p, rt in SHOW],
]

def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
SH = [f"shelf-{i}" for i in range(7)]
SL = [f"sl-{i}-{j}" for i in range(7) for j in (1, 2)]
SLN = [f"sl-{i}-{j}" for i in range(1, 7) for j in (1, 2)]; SL0 = ["sl-0-1", "sl-0-2"]
PLS = ["plate-top"] + [f"plate-{k}" for k in range(3)]
SS = [n["id"] for n in shorts]
HW = SL + PLS + SS + [w["id"] for w in VWS + HWS]
states = {"bare": {"nodes": vis(HW, False)}, "wall": {"nodes": {"wall": {"visible": True}}}}
SIDE = {"pos": [-0.952, 0.152, 0.14], "rot": [180, 0, -90]}      # de canto sobre la manta, como el manual: el fondo de pie hacia nosotros y los estantes como aletas hacia atrás
LYING = {"pos": [-0.952, 0.282, 0], "rot": [90, 0, -90]}         # tumbada con el fondo hacia arriba y los estantes colgando (un solo giro desde SIDE)
HUNG_V = {"pos": [0, Y0, 0], "rot": [0, 0, 0]}
HUNG_H = {"pos": [0.952, YB, 0.15], "rot": [-90, 0, 90]}      # el fondo hace de tablero de abajo, perpendicular a la pared, con los estantes de pie y la placa contra la pared
UNIT_LY = {"unit": LYING, "blanket": {"visible": True}}
UNIT_SD = {"unit": SIDE, "blanket": {"visible": True}}
TURN = {"do": "lay", "part": "unit", "to": LYING, "t": [0.0, 1.5], "ease": "linear"}     # se gira: de canto a boca abajo

def screw_in(ids_, t0, gap=0.5, dist=0.012, turns=3, dur=0.7, axis_y=True):
    """tornillos que aparecen fuera de su agujero (por detrás) y entran girando"""
    st, acts = {}, []
    for k, i in enumerate(ids_):
        p = find(i)["pos"]; q = [p[0], p[1], r(p[2] - dist)]
        st[i] = {"visible": False, "pos": q}
        a = t0 + k * gap
        acts += [{"do": "show", "part": i, "t": [r(a), r(a + 0.05)]},
                 {"do": "move", "part": i, "to": p, "t": [r(a), r(a + dur)]},
                 {"do": "screw", "part": i, "axis": "y", "turns": turns, "t": [r(a), r(a + dur)]},
                 {"do": "highlight", "part": i, "t": [r(a), r(a + dur + 0.1)]}]
    return st, acts

steps = []
# --- comprobar piezas
st = {"blanket": {"visible": True}, "unit": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "back": {"pos": [-0.6, 0.012, 0], "rot": [90, 0, 0]}}
for i in range(7):
    st[f"shelf-{i}"] = {"pos": [r(-0.1 + 0.34 * (i % 4)), 0.027, -0.5 if i < 4 else -0.1], "rot": [0, 0, 0]}
st.update(vis(PLS[:0]))
for k in range(3): st[f"plate-{k}"] = {"visible": True, "pos": [r(-0.1 + 0.34 * k), 0.004, 0.45], "rot": [0, 0, 0]}
st.update(vis([s[0] for s in SHOW]))
steps.append({"id": "piezas", "duration": 9, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [{"do": "highlight", "part": "back", "t": [0.3, 1.5]}, {"do": "highlight", "part": SH, "t": [1.5, 2.8]},
                {"do": "highlight", "part": ["plate-0", "plate-1", "plate-2"], "t": [2.8, 3.9]}, {"do": "highlight", "part": ["show-sl", "show-ss", "show-key"], "t": [3.9, 5.2]}],
    "parts": [{"part": "back", "qty": 1}, {"part": "shelf-0", "qty": 7}, {"part": "show-pl", "qty": 3}, {"part": "show-sl", "qty": 14},
              {"part": "show-ss", "qty": 9}, {"part": "show-key", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.need-tools"}, {"type": "warning", "text": "notes.wall-load"}]})

# --- 1 los estantes se acercan al fondo y se atornillan, de dos en dos, con la llave en Z (en vertical el de arriba lleva sus tornillos en el paso siguiente, con la placa)
def paso1(sid, longs_in):
    st = dict(UNIT_SD); st.update(vis([i for i in SL if i not in longs_in], False)); acts = []
    for i in range(7):
        sh = f"shelf-{i}"; pp = find(sh)["pos"]; a = 0.3 + i * 0.4
        st[sh] = {"pos": [pp[0], pp[1], r(pp[2] + 0.14)]}
        acts += [{"do": "move", "part": sh, "to": pp, "t": [r(a), r(a + 0.8)]}, {"do": "highlight", "part": sh, "t": [r(a), r(a + 1.0)]}]
    T1 = 3.8; zooms = []; sh_ = sorted({int(i.split("-")[1]) for i in longs_in})
    for n, i in enumerate(sh_):
        ids = [f"sl-{i}-1", f"sl-{i}-2"]; a = T1 + n * 1.5
        s_, a_ = screw_in(ids, a, gap=0.0, turns=6, dist=0.025, dur=1.1); st.update(s_); acts += a_
        zooms.append({"in": f"shelf-{i}", "at": [0, 0, r(-(BT + SD / 2))], "radius": 0.09, "t": [r(a - 0.2), r(a + 1.3)], "view": [0.2, -0.3, -1]})
    acts.append(tool("allen-z", [0.4, 0.5, 0.45], [T1 - 0.2, None], tilt=-20, size=0.16))
    steps.append({"id": sid, "duration": r(T1 + len(sh_) * 1.5 + 0.6), "camera": "lie", "use": ["bare"], "state": st, "actions": acts,
        "parts": [{"part": "show-sl", "qty": len(longs_in)}, {"part": "show-key", "qty": 1}]})
paso1("paso-1", SLN)
paso1("paso-1h", SL)
D1 = SLN

# --- 2v la placa por detrás, arriba del todo, con dos tornillos largos por sus ranuras
st = dict(UNIT_SD); st.update(vis(D1))
pp = find("plate-top")["pos"]
st["plate-top"] = {"visible": False, "pos": [pp[0], pp[1], r(pp[2] - 0.08)]}
T0 = 1.8        # tras el giro
acts = [TURN, {"do": "show", "part": "plate-top", "t": [T0, T0 + 0.05]}, {"do": "move", "part": "plate-top", "to": pp, "t": [T0, T0 + 0.8]}, {"do": "highlight", "part": "plate-top", "t": [T0, T0 + 1.8]}]
s_, a_ = screw_in(SL0, T0 + 1.1, gap=0.8, turns=5); st.update(s_); acts += a_
acts.append(tool("allen-z", [0.9, 0.55, 0.0], [T0 + 1.0, None], tilt=-20, size=0.16))
steps.append({"id": "paso-2v", "duration": 6.2, "camera": "lie", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-pl", "qty": 1}, {"part": "show-sl", "qty": 2}],
    "zoom": [{"in": "plate-top", "at": [0, 0.003, 0], "radius": 0.07, "t": [T0, 6.0], "view": [-0.3, -1, 0.3]}]})
D2V = D1 + SL0 + ["plate-top"]

# --- 3v se sujeta en la pared, se nivela con el nivel puesto en vertical sobre el lateral y se marcan con lápiz los dos agujeros de arriba de la placa
st = {"unit": HUNG_V, "blanket": {"visible": False}}; st.update(vis(D2V)); acts = []
for j, ws in enumerate([w["id"] for w in VWS]):
    p = find(ws)["pos"]; a = 1.8 + j * 1.2
    acts += [tool("pencil", [p[0] + 0.1, p[1] - 0.05, 0.14], [r(a - 0.4), r(a + 0.9)], tilt=150, size=0.14),
             {"do": "click", "at": [p[0], p[1], -0.0015], "t": [r(a), r(a + 0.8)]}]
acts += [tool("tape", [-0.3, r(Y0 + 1.2), 0.2], [0.0, 0.9], size=0.34),
         tool("level", [-0.2, r(Y0 + 0.95), 0.2], [0.5, None], tilt=90, size=0.5)]
zooms = [{"in": w["id"], "at": [0, 0, 0.004], "radius": 0.05, "t": [r(1.4 + j * 1.2), r(2.8 + j * 1.2)], "view": [0.2, -0.4, -1]} for j, w in enumerate(VWS)]
steps.append({"id": "paso-3v", "duration": 4.6, "camera": "wall-v", "use": ["bare", "wall"], "state": st, "actions": acts, "zoom": zooms})

# --- 4v dos tornillos de pared, uno en cada marca, por los agujeros de la placa
st = {"unit": HUNG_V, "blanket": {"visible": False}}; st.update(vis(D2V)); acts = []
for j, ws in enumerate([w["id"] for w in VWS]):
    p = find(ws)["pos"]; a = 0.4 + j * 1.5
    st[ws] = {"visible": False, "pos": [p[0], p[1], r(p[2] + 0.04)]}
    acts += [{"do": "show", "part": ws, "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": ws, "to": p, "t": [r(a), r(a + 0.9)]},
             {"do": "screw", "part": ws, "axis": "y", "turns": 4, "t": [r(a), r(a + 0.9)]}, {"do": "highlight", "part": ws, "t": [r(a), r(a + 1.0)]}]
acts.append(tool("screwdriver-flat", [0.25, r(Y0 + TOPY + 0.08), 0.14], [0.3, None], tilt=60, size=0.16))
steps.append({"id": "paso-4v", "duration": 3.6, "camera": "wall-top", "use": ["bare", "wall"], "state": st, "actions": acts,
    "zoom": [{"in": VWS[1]["id"], "at": [0, 0, 0.004], "radius": 0.04, "t": [1.8, 3.6], "view": [0.3, -0.3, -1]}]})

# --- 2h tres placas sobre el canto de los estantes de los extremos y del medio, cada una con tres tornillos cortos (sin girar la estantería)
st = dict(UNIT_SD); st.update(vis(SL)); acts = []
t0 = 0.4
for k in range(3):
    pk = f"plate-{k}"; pp = find(pk)["pos"]; a = t0 + k * 2.8
    st[pk] = {"visible": False, "pos": [r(pp[0] + 0.08), pp[1], pp[2]]}
    acts += [{"do": "show", "part": pk, "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": pk, "to": pp, "t": [r(a), r(a + 0.7)]}, {"do": "highlight", "part": pk, "t": [r(a), r(a + 2.2)]}]
    for j in range(3):
        i = f"ss-{k}-{j}"; q = find(i)["pos"]; b = a + 0.9 + j * 0.45
        st[i] = {"visible": False, "pos": [r(q[0] + 0.02), q[1], q[2]]}
        acts += [{"do": "show", "part": i, "t": [r(b), r(b + 0.05)]}, {"do": "move", "part": i, "to": q, "t": [r(b), r(b + 0.5)]},
                 {"do": "screw", "part": i, "axis": "x", "turns": 3, "advance": -0.02, "t": [r(b), r(b + 0.5)]}, {"do": "highlight", "part": i, "t": [r(b), r(b + 0.6)]}]
acts.append(tool("screwdriver-cross", [0.5, 0.65, 0.0], [1.2, None], tilt=-20, size=0.16))
steps.append({"id": "paso-2h", "duration": r(t0 + 3 * 2.8 + 0.4), "camera": "lie", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-pl", "qty": 3}, {"part": "show-ss", "qty": 9}],
    "zoom": [{"in": f"plate-{k}", "at": [0, 0.003, 0], "radius": 0.08, "t": [r(t0 + k * 2.8), r(t0 + k * 2.8 + 2.7)], "view": [-0.3, -1, 0.3]} for k in range(3)]})
D2HALL = SL + [f"plate-{k}" for k in range(3)] + SS

def hung_state(extra=0):
    st = {"unit": HUNG_H, "blanket": {"visible": False}}; st.update(vis(D2HALL))
    for j in range(extra): st[f"ws-h{j+1}"] = {"visible": True}
    return st
HW_P = [find(w["id"])["pos"] for w in HWS]
# --- 3h entre dos se sujeta en la pared, se pone el nivel encima y se marca con el lápiz, por dentro del hueco y junto al lateral del estante, por el agujero de cada placa
acts = people(-0.95, 0.95, 0.1, YH, 0.0, None, reach=0.3, pose="wall")
acts.append(tool("level", [0.0, r(YB + 0.32), 0.15], [0.2, None], size=0.5))
for k, p in enumerate(HW_P):
    a = 1.4 + k * 1.2; sx = 1 if p[0] > 0.952 - SC[PLH[k]] else -1      # el lápiz, del lado del hueco
    acts += [tool("pencil", [r(p[0] + sx * 0.09), r(p[1] + 0.06), 0.12], [r(a - 0.3), r(a + 0.9)], tilt=150 if sx > 0 else 30, size=0.14),
             {"do": "click", "at": [p[0], p[1], -0.0015], "t": [r(a), r(a + 0.8)]}]
zooms = [{"in": w["id"], "at": [0, 0, 0.004], "radius": 0.05, "t": [r(1.1 + k * 1.2), r(2.4 + k * 1.2)], "view": [0.1, -0.35, -1]} for k, w in enumerate(HWS)]
steps.append({"id": "paso-3h", "duration": 5.4, "camera": "wall-h", "use": ["bare", "wall"], "state": hung_state(), "actions": acts, "zoom": zooms})

# --- 4h un tornillo de pared en cada marca, por el agujero del estante
st = hung_state(); acts = []
for k, w in enumerate(HWS):
    p = HW_P[k]; a = 0.4 + k * 1.6
    st[w["id"]] = {"visible": False, "pos": [p[0], p[1], r(p[2] + 0.04)]}
    acts += [{"do": "show", "part": w["id"], "t": [r(a), r(a + 0.05)]}, {"do": "move", "part": w["id"], "to": p, "t": [r(a), r(a + 0.9)]},
             {"do": "screw", "part": w["id"], "axis": "y", "turns": 4, "t": [r(a), r(a + 0.9)]}, {"do": "highlight", "part": w["id"], "t": [r(a), r(a + 1.0)]}]
acts.append(tool("screwdriver-flat", [r(HW_P[0][0] + 0.12), r(HW_P[0][1] + 0.1), 0.15], [0.3, None], tilt=60, size=0.16))
steps.append({"id": "paso-4h", "duration": 5.4, "camera": "wall-h", "use": ["bare", "wall"], "state": st, "actions": acts,
    "zoom": [{"in": HWS[0]["id"], "at": [0, 0, 0.004], "radius": 0.05, "t": [0.3, 2.0], "view": [0.1, -0.35, -1]}]})

steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare", "wall"], "state": {"unit": HUNG_V, "blanket": {"visible": False}, **vis(D2V), **vis([w["id"] for w in VWS])}, "actions": []})
steps.append({"id": "fin-h", "duration": 14, "camera": "done-h", "use": ["bare", "wall"], "state": {"unit": HUNG_H, "blanket": {"visible": False}, **vis(D2HALL), **vis([w["id"] for w in HWS])}, "actions": []})

COMMON = ["piezas", "paso-1"]
product = {
    "id": "ikea-60282186", "added": "2026-12-14T17:00:00Z", "brand": "IKEA", "name": "LACK", "reference": "60282186", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/lack-estanteria-pared-blanco-60282186/",
    "variants": [
        {"reference": "60430592", "photo": "photo-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/lack-estanteria-pared-efecto-roble-tinte-blanco-60430592/"},
        {"reference": "00592870", "photo": "photo-negro-azul.webp", "officialUrl": "https://www.ikea.com/es/es/p/lack-estanteria-pared-negro-azul-00592870/"},
        {"reference": "80430591", "photo": "photo-negro-marron.webp", "officialUrl": "https://www.ikea.com/es/es/p/lack-estanteria-pared-negro-marron-80430591/"},
    ],
    "manual": "AA-2699147-2",
    "dimensions": {"width_cm": 30, "depth_cm": 28, "height_cm": 190},
    "assembly": {"people": 2, "wallFix": True, "tools": ["tools.screwdriver", "tools.allen-z", "tools.pencil", "tools.level", "tools.tape"], "difficulty": 3},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.2, 3.9, 1.7], "target": [0.2, 0, 0.1]},
        "lie": {"pos": [0.9, 1.8, 2.7], "target": [0, 0.15, 0]},
        "wall-top": {"pos": [0.45, 2.45, 0.95], "target": [0, 1.98, 0.05]},
        "wall-v": {"pos": [0.9, 1.3, 3.9], "target": [0, 1.05, 0.0]},
        "wall-h": {"pos": [0.5, 1.75, 2.6], "target": [0, 1.4, 0.0]},
        "done": {"pos": [1.6, 1.3, 2.6], "target": [0, 1.05, 0.1], "autoRotate": 12},
        "done-h": {"pos": [1.4, 1.8, 2.8], "target": [0, 1.4, 0.1], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
    "tutorials": [
        {"id": "vertical", "steps": COMMON + ["paso-2v", "paso-3v", "paso-4v", "fin"]},
        {"id": "horizontal", "steps": ["piezas", "paso-1h", "paso-2h", "paso-3h", "paso-4h", "fin-h"]},
    ],
}
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
