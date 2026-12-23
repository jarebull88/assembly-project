"""Genera products/ikea-20532743/product.json (NÄMMARÖ pantalla para privacidad, 140 × 80 × 50).

Uso: python3 scripts/products/ikea-20532743.py products/ikea-20532743/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí. Los gestos salen de nammaro_module.py.

Manual AA-2342046-2 (14 pasos, sin herramientas aparte). Tumbada sobre una superficie blanda: un tornillo 10094481 flojo en un extremo de cada
varilla (1); un listón con etiqueta (2); 19 veces tres separadores y un listón (3); los tres últimos separadores y el otro listón con etiqueta (4);
los tornillos del otro extremo, flojos (5). Los dos pies: espigas en los cuatro soportes, con la cara de dentro hacia fuera (6); tuerca de barril y
tornillo 105092 por la suela, flojo (7); cada soporte gira media vuelta sobre su tornillo (8); se empujan y se aprietan (9); un taco entre los dos
soportes (10) y dos tornillos 105092 con tuerca de casquillo, flojos (11). Cada pie entra entre los listones 5 y 6 desde su lado (12) y se
aprietan sus tornillos (13); de pie, se aprietan los seis de las varillas (14).
Coordenadas de `body` (de pie): x a lo ancho, y arriba, z a través. Los pies son grupos con el origen en el suelo. Las secciones, a ojo.
"""
import math, sys
import nammaro_module as m
from nammaro_module import node, box, r, merge, vis, step, put, tighten, zm, slide, out, P, D832, UP
from flat_tools import tool
from sino import sino, flush_screw_sino

# ---------------- medidas ----------------
W, H, N, G = 0.80, 1.40, 21, 0.018                     # ancho, alto, listones y largo de los separadores
SW = (W - (N - 1) * G) / N; SD = 0.028                  # ancho y fondo de un listón
Y0 = 0.04; YC, SL = (Y0 + H) / 2, H - Y0                # los listones no llegan al suelo
RODS = (1.204, 0.72, 0.236)                             # altura de las tres varillas
X = lambda k: -W / 2 + SW / 2 + k * (SW + G)            # centro del listón k (0 = izquierda)
FX = -(X(4) + X(5)) / 2                                 # cada pie va en el hueco entre los listones 5 y 6
FT, CT = 0.028, 0.022                                   # cara de arriba de la base; grosor de un soporte
SINK, LOOSE = 0.003, 0.005                              # cabeza a ras; cuánto asoma el tornillo flojo
ZF = SD / 2 + CT                                        # cara de fuera de los soportes
RS, RC, R105, SLV, NUT = ("lib:ikea-" + c for c in ("10094481", "10092975", "105092", "124404", "113107"))

m.hw.clear(); m.DRILL.clear(); m.DIR.clear(); DIR = m.DIR
def part(id_, use, pos, rot, d):
    DIR[id_] = d; return node(id_, use, pos, rot=rot)
def slat(k):
    kids = [box(f"s{k}-b", [0, 0, 0], SW, SL, SD)]
    if k in (0, N - 1): kids.append(box(f"s{k}-tag", [(1 if k == 0 else -1) * (SW / 2 + 0.0002), -SL / 2 + 0.075, 0], 0.0006, 0.10, 0.02, material="soft"))   # etiqueta, en la cara de dentro
    return node(f"s{k}", "group", [X(k), YC, 0], children=kids)
slats = [slat(k) for k in range(N)]
gaps = [node(f"sp{k}", "group", [(X(k) + X(k + 1)) / 2, 0, 0], children=[node(f"sp{k}-{j}", RC, [0, y, 0], rot=[0, 0, 90]) for j, y in enumerate(RODS)]) for k in range(N - 1)]
rods = [node(f"rod{j}", "lib:nammaro-screen-rod", [0, y, 0], rot=[0, 0, 90]) for j, y in enumerate(RODS)]
ends = [part(f"e{s}{j}", RS, [sx * (W / 2 - SINK), y, 0], [0, 0, -90 * sx], (-sx, 0, 0)) for s, sx in (("r", 1), ("l", -1)) for j, y in enumerate(RODS)]
HB = (0.048, 0.157)                                     # agujeros de los soportes, desde su base
def foot(s, sx):
    kids = [node(f"bar-{s}", "lib:nammaro-screen-foot", [0, 0, 0])]
    for f, sz in (("f", 1), ("b", -1)):
        i = f"{s}{f}"
        kids.append(node(f"cl-{i}", "group", [0, FT, sz * (SD + CT) / 2], rot=[0, 0 if sz > 0 else 180, 0], children=[
            node(f"cl-{i}-b", "lib:nammaro-screen-clamp", [0, 0, 0]),
            *[part(f"dw-{i}{k}", D832, [u, 0, 0], None, (0, 1, 0)) for k, u in enumerate((-0.017, 0.017))],
            part(f"nu-{i}", NUT, [0, 0.030, -CT / 2 + 0.003], [-90, 90, 0], (0, 0, 1))]))
        kids.append(part(f"bf-{i}", R105, [0, 0.004 + SINK, sz * (SD + CT) / 2], [180, 0, 0], (0, 1, 0)))
    kids.append(node(f"in-{s}", "group", [0, FT + 0.104, 0], children=[box(f"in-{s}-b", [0, 0, 0], G - 0.0006, 0.136, SD)]))
    for k, y in enumerate(HB):
        kids += [part(f"bc-{s}{k}", R105, [0, FT + y, ZF - SINK], [90, 0, 0], (0, 0, -1)), part(f"sl-{s}{k}", SLV, [0, FT + y, -ZF + SINK], [-90, 0, 0], (0, 0, 1))]
    return node(f"ft-{s}", "group", [sx * FX, 0, 0], children=kids)
FS = (("l", -1), ("r", 1)); CL = ["lf", "lb", "rf", "rb"]
body = node("body", "group", children=[*rods, *ends, *slats, *gaps, foot("l", -1), foot("r", 1)])
S = [f"s{k}" for k in range(N)]; SP = [f"sp{k}" for k in range(N - 1)]; ROD = ["rod0", "rod1", "rod2"]
ER, EL = [f"er{j}" for j in range(3)], [f"el{j}" for j in range(3)]
BF = [f"bf-{i}" for i in CL]; BC = [f"bc-{s}{k}" for s in "lr" for k in (0, 1)]; SV = [f"sl-{s}{k}" for s in "lr" for k in (0, 1)]
DW, NU = [f"dw-{i}{k}" for i in CL for k in (0, 1)], [f"nu-{i}" for i in CL]
BAR, INS, CLS = ["bar-l", "bar-r"], ["in-l", "in-r"], [f"cl-{i}" for i in CL]
ALL = ROD + ER + EL + S + SP + ["ft-l", "ft-r"] + BAR + CLS + INS + DW + NU + BF + BC + SV
def show(id_, use, x, y=0.007, rot=[0, 0, 90]): return node(id_, use, [x, y, 0.46], rot=rot, visible=False)
m.model[:] = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 2.3, "h": 0.002, "d": 1.9, "outline": False}, material="soft", visible=False),
    node("tilt", "group", children=[body]),
    show("show-105", R105, -0.62), show("show-481", RS, -0.50), show("show-404", SLV, -0.44), show("show-d", D832, -0.36), show("show-n", NUT, -0.30, 0.006), show("show-sp", RC, -0.24, 0.009, None),
    show("show-z1", "lib:ikea-100001", -0.08, 0.004, [90, 0, 0]), show("show-z2", "lib:ikea-100001", 0.06, 0.004, [90, 0, 0])]
states = {"bare": {"nodes": vis(ALL, False)}}

# ---------------- posturas ----------------
LIE = {"pos": [YC, SD / 2 + 0.003, 0], "rot": [-90, 0, 90]}          # tumbada: lo de arriba, a la izquierda; el listón 1, delante
HIGH = {"pos": [YC, 0.262, 0], "rot": [-90, 0, 90]}                   # lo mismo, en alto: los pies sobresalen por debajo
ZERO = {"pos": [0, 0, 0], "rot": [0, 0, 0]}
FLOOR = {"rot": [-90, 90, 0]}                                          # un pie de lado, con la suela hacia quien monta
foot_at = {"l": {"pos": [-0.29, 0.0305, 0.16], **FLOOR}, "r": {"pos": [0.29, 0.0305, 0.16], **FLOOR}}
def pose(shown, at=LIE):
    return merge_({"blanket": {"visible": True}, "body": dict(at)}, vis(shown))
def merge_(st, d): merge(st, d); return st
def feet(shown):
    """los dos pies sueltos, de lado sobre la manta"""
    st = pose(["ft-l", "ft-r", *shown], ZERO)
    for s in "lr": st[f"ft-{s}"].update(foot_at[s])
    return st
def back_out(st, ids, d): merge(st, {i: {"visible": True, "pos": out(i, d)} for i in ids})
def pair(s, t, no=False, prefix="ex-loose", use=RS):
    """cabeza que asoma / a ras: sí y no (o al revés, al apretar)"""
    a, b = (0.005, -SINK + 0.0005) if not no else (-SINK + 0.0005, 0.005)
    flush_screw_sino(s, m.model, node, use, x={"ex-loose": -36.0, "ex-tight": -33.0, "ex-loose5": -30.0, "ex-tight5": -27.0}[prefix], when=[r(v) for v in t], ok_depth=-a, sunk=-b, prefix=prefix)
def rel(icon, at, t, size=0.16): return tool(icon, at, t, size=size)

# --- comprobar piezas
st = pose(ALL, ZERO); merge(st, vis(["show-105", "show-481", "show-404", "show-d", "show-n", "show-sp", "show-z1", "show-z2"]))
merge(st, vis(ER + EL + SP + DW + NU + BF + BC + SV, False))
for k in range(1, N - 1): st[f"s{k}"].update({"pos": [-0.25, 0.0135, r(-0.80 + 0.034 * k)], "rot": [0, 0, 90]})
st["s0"].update({"pos": [-0.25, 0.0135, -0.04], "rot": [0, 0, 90]}); st[f"s{N - 1}"].update({"pos": [-0.25, 0.0135, 0.01], "rot": [0, 0, -90]})
for j in range(3): st[f"rod{j}"].update({"pos": [-0.53, 0.007, r(0.09 + 0.05 * j)], "rot": [0, 0, 90]})
st["ft-l"].update({"pos": [0.62, 0.003, -0.52]}); st["ft-r"].update({"pos": [0.74, 0.003, -0.52]})
for q, i in enumerate(CL): st[f"cl-{i}"].update({"pos": [0, 0.012, r(0.50 + 0.22 * (q % 2))], "rot": [-90, 0, 0]})
for q, s in enumerate("lr"): st[f"in-{s}"].update({"pos": [0.12 if q else 0.24, 0.015, 0.0 if q else 0.18], "rot": [90, 0, 0]})
step("piezas", 8, "parts", st, [{"do": "highlight", "part": p, "t": [r(0.3 + 1.05 * k), r(1.35 + 1.05 * k)]} for k, p in enumerate(([f"s{k}" for k in range(1, N - 1)], ["s0", f"s{N - 1}"], ROD, BAR, CLS, INS))],
     parts=[("s1", 19), ("s0", 2), ("rod0", 3), ("bar-l", 2), ("cl-lf", 4), ("in-l", 2), ("bf-lf", 8), ("er0", 6), ("sl-l0", 4), ("dw-lf0", 8), ("nu-lf", 4), ("sp0-0", 60), ("show-z1", 2)], notes=["no-tools"])
m.steps[-1]["inventory"] = True
# --- 1 un tornillo flojo en un extremo de cada varilla
st = pose(ROD); acts = []
for j, i in enumerate(ER): acts += put(st, i, 0.6 + 0.9 * j, dist=0.10, end=LOOSE)
s = step("paso-1", 5.6, "rods", st, acts, parts=[("rod0", 3), ("er0", 3)], zoom=[zm("er1", [0.5, 3.6], [0.45, 0.35, 0.85], at=LIE, radius=0.045)], notes=["loose"])
for id_, x, d in (("ex-rod-ok", -80.0, 0.006), ("ex-rod-no", -79.0, 0.0)):
    m.model.append(node(id_, "group", [x, 12, 0], visible=False, children=[node(f"{id_}-r", "lib:nammaro-screen-rod", [0, -0.394, 0]), node(f"{id_}-s", RS, [0, d, 0])]))
sino(s, "ex-rod-ok", "ex-rod-no", [0, -0.006, 0], 0.026, [0.35, -0.35, -1], t=[3.6, 5.6])
# --- 2 las varillas pasan por un listón con etiqueta hasta hacer tope
top = S[N - 1]; st = pose(ROD + [top]); back_out(st, ER, LOOSE); acts = []
for j in range(3):
    t = 2.0 + 0.5 * j
    for i in (ROD[j], ER[j]):
        p = st[i].get("pos") or P(i); st[i] = {**st[i], "pos": [r(p[0] + 0.55), p[1], p[2]]}; acts.append({"do": "move", "part": i, "to": p, "t": [r(t), r(t + 1.4)]})
    acts.append({"do": "highlight", "part": [ROD[j]], "t": [r(t), r(t + 1.5)]})
s = step("paso-2", 5.2, "rods", st, acts, parts=[("s0", 1), ("rod0", 3)], zoom=[zm(top, [2.0, 5.2], [-0.75, 0.0, 0.65], at=LIE, radius=0.085)], notes=["tag-in"])
s["zoom"][0]["at"] = [0, -0.56, 0]
def tags(s, ok_tag, t):
    """listón con etiqueta / sin etiqueta"""
    if not any(n["id"] == "ex-tag" for n in m.model):
        for id_, x, k in (("ex-tag", -70.0, True), ("ex-plain", -69.0, False)):
            kids = [box(f"{id_}-w", [0, 0, 0], 0.30, SD, SW), *([box(f"{id_}-t", [0.085, 0, SW / 2 + 0.0002], 0.09, 0.02, 0.0006, material="soft")] if k else []),
                    node(f"{id_}-h", "gen:cylinder", [-0.10, 0, SW / 2], params={"r": 0.0042, "h": 0.0004, "axis": "z", "seg": 24, "outline": False}, material="black")]
            m.model.append(node(id_, "group", [x, 12, 0], visible=False, children=kids))
    sino(s, *(("ex-tag", "ex-plain") if ok_tag else ("ex-plain", "ex-tag")), [0, 0, 0], 0.155, [-0.35, -0.3, -1], t=t)
tags(s, True, [0, 1.9])
have = ROD + ER + [top]
# --- 3 diecinueve veces: tres separadores y un listón
def thread(st, i, t, dur):
    """la pieza entra por la punta de las varillas y corre hasta su sitio"""
    p = P(i); st[i] = {"visible": False, "pos": [-0.56, p[1], p[2]]}
    return [{"do": "show", "part": i, "t": [r(t), r(t + 0.05)]}, {"do": "move", "part": i, "to": p, "t": [r(t), r(t + dur)]}, {"do": "highlight", "part": i, "t": [r(t), r(t + dur + 0.05)]}]
st = pose(have); back_out(st, ER, LOOSE); acts = []
acts += thread(st, SP[N - 2], 2.0, 1.1) + thread(st, S[N - 2], 2.9, 1.1)
for q, k in enumerate(range(N - 3, 0, -1)):
    t = 4.1 + 0.4 * q; acts += thread(st, SP[k], t, 0.75) + thread(st, S[k], t + 0.2, 0.75)
s = step("paso-3", 12.8, "panel", st, acts, parts=[("sp0-0", 57), ("s1", 19)], zoom=[zm(f"{SP[N - 2]}-1", [2.0, 4.2], [-0.8, 0.25, 0.55], at=LIE, radius=0.06)], notes=["repeat"])
s["zoom"][0]["in"] = SP[N - 2]; s["zoom"][0]["at"] = [0, RODS[1], 0]
tags(s, False, [0, 1.9]); have += S[1:N - 1] + SP[1:]
# --- 4 los tres últimos separadores y el otro listón con etiqueta
st = pose(have); back_out(st, ER, LOOSE); acts = thread(st, SP[0], 0.5, 1.0) + thread(st, S[0], 1.6, 1.3)
s = step("paso-4", 4.4, "panel", st, acts, parts=[("sp0-0", 3), ("s0", 1)], zoom=[zm("s0", [1.6, 4.4], [-0.75, 0.15, 0.65], at=LIE, radius=0.11)], notes=["tag-out"])
s["zoom"][0]["at"] = [0, -0.555, 0]; have += [SP[0], S[0]]
# --- 5 los tornillos del otro extremo, flojos
st = pose(have); back_out(st, ER, LOOSE); acts = []
for j, i in enumerate(EL): acts += put(st, i, 0.5 + 0.9 * j, dist=0.10, end=LOOSE)
s = step("paso-5", 5.5, "panel", st, acts, parts=[("el0", 3)], zoom=[zm("el1", [0.4, 3.5], [-0.8, 0.25, 0.55], at=LIE)], notes=["loose"]); pair(s, [3.5, 5.5])
have += EL
# --- 6 dos espigas en la base de cada soporte, puestos con la cara de dentro hacia fuera
AT = {"pos": foot_at["r"]["pos"], **FLOOR}               # para orientar los círculos de los pies
GAP = 0.024                                              # lo que queda entre soporte y base mientras el tornillo está flojo
def spread(st, d, turned):
    for i in CL:
        p = P(f"cl-{i}"); st[f"cl-{i}"].update({"pos": [0, r(p[1] + d), p[2]], "rot": [0, (180 if i[1] == "f" else 0) if turned else (0 if i[1] == "f" else 180), 0]})
st = feet(CLS); spread(st, GAP, True); acts = []
for k, i in enumerate(DW): acts += put(st, i, 0.5 + 0.35 * k, dur=0.55, turns=0, dist=0.08)
step("paso-6", 4.4, "feet", st, acts, parts=[("cl-lf", 4), ("dw-lf0", 8)], zoom=[zm("cl-lf", [0.4, 4.4], [-0.45, -0.8, 0.5], at=AT, radius=0.07)], notes=["flat-out"])
# --- 7 tuerca de barril y tornillo 105092 por la suela, flojo
st = feet(CLS + DW + BAR); spread(st, GAP, True); acts = []
for s_ in "lr":
    st[f"bar-{s_}"].update({"pos": [0, -0.16, 0]}); acts += [{"do": "move", "part": f"bar-{s_}", "to": [0, 0, 0], "t": [2.2, 3.2]}, {"do": "highlight", "part": f"bar-{s_}", "t": [2.2, 3.4]}]
for k, i in enumerate(NU): acts += put(st, i, 0.4 + 0.35 * k, dur=0.6, turns=0, dist=0.06)
for k, i in enumerate(BF): acts += put(st, i, 3.6 + 0.8 * k, dist=0.12, end=GAP)
acts.append(rel("allen-z", [-0.08, 0.11, 0.27], [3.5, None]))
s = step("paso-7", 8.8, "feet", st, acts, parts=[("nu-lf", 4), ("bar-l", 2), ("bf-lf", 4)], zoom=[zm("cl-lf", [0.3, 2.2], [-0.45, -0.3, 0.85], at=AT, radius=0.055), zm("bf-lf", [3.5, 7.0], [-0.45, -0.85, 0.35], at=AT, radius=0.05)], notes=["loose-turn"])
s["zoom"][0]["at"] = [0, 0.03, 0]; pair(s, [7.0, 8.8], prefix="ex-loose5", use=R105)
# --- 8 cada soporte gira media vuelta
st = feet(CLS + DW + BAR + NU); spread(st, GAP, True); back_out(st, BF, GAP); acts = []
for k, i in enumerate(CL):
    t = 0.5 + 0.75 * k; c = f"cl-{i}"; a, b = (180, 0) if i[1] == "f" else (0, 180)
    acts += [{"do": "rotate", "part": c, "axis": "y", "from": a, "to": b, "t": [r(t), r(t + 1.1)]}, {"do": "highlight", "part": c, "t": [r(t), r(t + 1.2)]}]
step("paso-8", 4.8, "feet", st, acts, parts=[("cl-lf", 4)], zoom=[zm("cl-lf", [0.3, 4.8], [-0.6, -0.5, 0.65], at=AT, radius=0.13)], notes=["bevel-out"])
m.steps[-1]["zoom"][0]["at"] = [0, 0.08, 0]
# --- 9 los soportes entran en la base y se aprietan los tornillos
st = feet(CLS + DW + BAR + NU); spread(st, GAP, False); back_out(st, BF, GAP); acts = []
for k, i in enumerate(CL):
    t = 0.5 + 0.8 * k; c = f"cl-{i}"; b = f"bf-{i}"
    acts += [{"do": "move", "part": c, "to": P(c), "t": [r(t), r(t + 0.8)]}, {"do": "move", "part": b, "to": P(b), "t": [r(t), r(t + 0.8)]}, {"do": "screw", "part": b, "axis": "y", "turns": 4, "t": [r(t), r(t + 0.8)]}, {"do": "highlight", "part": [c, b], "t": [r(t), r(t + 0.9)]}]
acts.append(rel("allen-z", [-0.08, 0.11, 0.27], [0.4, 3.9]))
s = step("paso-9", 5.8, "feet", st, acts, parts=[("bf-lf", 4), ("show-z1", 1)], zoom=[zm("bf-lf", [0.3, 3.9], [-0.45, -0.85, 0.35], at=AT, radius=0.05)]); pair(s, [3.9, 5.8], no=True, prefix="ex-tight5", use=R105)
FEET = CLS + DW + BAR + NU + BF
# --- 10 un taco entre los dos soportes
st = feet(FEET + INS); acts = []
for k, i in enumerate(INS): acts += slide(st, i, [0, 0.22, 0], 0.5 + 0.7 * k, 1.2)
step("paso-10", 3.6, "feet", st, acts, parts=[("in-l", 2)]); FEET += INS
# --- 11 tornillos 105092 con tuerca de casquillo, flojos
st = feet(FEET); acts = []; K2 = 0.006
for k in range(4): acts += put(st, SV[k], 0.4 + 0.3 * k, dur=0.6, turns=0, dist=0.08, end=K2) + put(st, BC[k], 2.1 + 0.8 * k, dist=0.13, end=K2)
acts += [rel("allen-z", [-0.08, 0.10, -0.16], [2.0, 5.4])]
s = step("paso-11", 7.3, "feet", st, acts, parts=[("sl-l0", 4), ("bc-l0", 4)], zoom=[zm("sl-l1", [0.3, 2.0], [-0.5, -0.35, -0.8], at=AT, radius=0.05), zm("bc-l1", [2.0, 5.4], [-0.5, -0.35, 0.8], at=AT, radius=0.05)], notes=["loose"]); pair(s, [5.4, 7.3], prefix="ex-loose5", use=R105)
# --- 12 los pies entran entre los listones 5 y 6, contando desde cada lado
FULL = ["ft-l", "ft-r"] + FEET; st = pose(have + FULL, HIGH); back_out(st, ER + EL, LOOSE); back_out(st, BC + SV, K2); acts = []
five = [S[4], S[5], S[N - 5], S[N - 6]]
acts.append({"do": "highlight", "part": five[:2], "t": [0.3, 2.0]}); acts.append({"do": "highlight", "part": five[2:], "t": [2.3, 4.0]})
for k, s_ in enumerate("lr"):
    i = f"ft-{s_}"; p = P(i); t = 0.8 + 2.0 * k; st[i].update({"pos": [p[0], -0.30, 0]}); acts.append({"do": "move", "part": i, "to": p, "t": [r(t), r(t + 1.3)]})
step("paso-12", 5.0, "attach", st, acts, parts=[("bar-l", 2)], zoom=[zm("cl-lf", [0.3, 5.0], [-0.55, 0.35, 0.75], at=HIGH, radius=0.15)], notes=["count"])
m.steps[-1]["zoom"][0]["at"] = [0, 0.10, 0]
# --- 13 se aprietan los tornillos de los pies, por los dos lados
st = pose(have + FULL, HIGH); back_out(st, ER + EL, LOOSE); back_out(st, BC + SV, K2); acts = []
for k in range(4): acts += tighten(BC[k], 0.6 + 0.6 * k) + tighten(SV[k], 3.0 + 0.5 * k)
acts += [rel("allen-z", [0.52, 0.42, 0.30], [0.5, 2.9]), rel("allen-z", [0.62, 0.12, 0.36], [2.9, 5.0])]
s = step("paso-13", 6.8, "attach", st, acts, parts=[("bc-l0", 4), ("sl-l0", 4), ("show-z1", 1)], zoom=[zm("bc-l1", [0.5, 2.9], [-0.35, 0.45, 0.8], at=HIGH, radius=0.05), zm("sl-l1", [2.9, 5.0], [-0.45, 0.2, -0.85], at=HIGH, radius=0.05)]); pair(s, [5.0, 6.8], no=True, prefix="ex-tight5", use=R105)
FULL += BC + SV
# --- 14 se pone de pie y se aprietan los seis tornillos de las varillas
STAND = {"pos": [0, 0, 0], "rot": [0, 90, 0]}             # de pie, con el frente hacia +x
st = pose(have + FULL, HIGH); back_out(st, ER + EL, LOOSE); acts = []; t0 = 0.4
for a, y, t1, e in ((20, 0.27, 0.8, "in"), (45, 0.54, 1.3, "linear"), (70, 0.69, 1.8, "linear"), (90, 0.72, 2.2, "out")):
    acts.append({"do": "lay", "part": "tilt", "to": {"pos": [r(-0.262 * a / 90), y, 0], "rot": [0, 0, -a]}, "t": [t0, t1], "ease": e}); t0 = t1
for k, i in enumerate(EL + ER): acts += tighten(i, 2.7 + 0.6 * k)
acts += [rel("allen-z", [0.08, 0.80, 0.50], [2.6, 4.5]), rel("allen-z", [0.08, 0.80, -0.52], [4.5, 6.3])]
s = step("paso-14", 8.2, "stand", st, acts, parts=[("el0", 6), ("show-z1", 1)], zoom=[zm("el1", [2.6, 4.5], [-0.75, 0.25, 0.65], at=STAND), zm("er1", [4.5, 6.3], [0.75, 0.25, 0.65], at=STAND)]); pair(s, [6.3, 8.2], no=True, prefix="ex-tight")
END_ = {"blanket": {"visible": False}, "body": dict(UP)}; merge(END_, vis(have + FULL)); step("fin", 14, "done", END_, [])

m.write({
    "id": "ikea-20532743", "added": "2026-12-23T12:30:00Z", "brand": "IKEA", "name": "NÄMMARÖ", "reference": "20532743", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/nammaro-pantalla-privacidad-tinte-marron-claro-interior-exterior-20532743/",
    "manual": "AA-2342046-2",
    "dimensions": {"width_cm": 80, "depth_cm": 50, "height_cm": 140},
    "assembly": {"people": 1, "wallFix": False, "tools": [], "difficulty": 2},
    "model": m.model,
    "cameras": {
        "parts": {"pos": [0.0, 2.5, 1.45], "target": [0.0, 0, -0.10]},
        "rods": {"pos": [-1.0, 1.35, 1.75], "target": [0.0, 0.0, -0.02]},
        "panel": {"pos": [-0.95, 1.3, 1.75], "target": [0.02, 0.0, 0.10]},
        "feet": {"pos": [-0.42, 0.72, 1.12], "target": [0.0, 0.02, 0.10]},
        "attach": {"pos": [1.05, 1.35, 1.75], "target": [0.12, 0.16, 0.03]},
        "stand": {"pos": [3.3, 1.55, 2.0], "target": [0.0, 0.60, 0]},
        "done": {"pos": [1.7, 1.4, 3.1], "target": [0, 0.60, 0], "autoRotate": 12},
    },
    "states": states, "steps": m.steps,
}, sys.argv[1])
