"""Genera products/ikea-80458207/product.json (pasos, modelo y cámaras).

Uso: python3 scripts/products/ikea-80458207.py products/ikea-80458207/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.
"""
import json, re, sys
from flat_tools import tool, people, fit_tools, widen, POSES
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

H, D, T = 2.364, 0.58, 0.018
def side(s):
    sg = -1 if s == 'l' else 1          # l en -x, r en +x
    inner = -sg * 0.0092
    holes = [node(f"side-{s}-holes-{k}", "gen:hole-row", [inner, 0.12, z], rot=[0, -90 * sg, 0], params={"count": 68, "pitch": 0.032, "r": 0.0025}) for k, z in (("f", 0.543), ("b", 0.037))]
    return node(f"hinge-{s}", "group", [0.499 * sg, 0, 0], children=[
        node(f"side-{s}", "group", [-0.009 * sg, 0, 0], children=[node(f"side-{s}-panel", "gen:box", [0, H / 2, D / 2], params={"w": T, "h": H, "d": D})] + holes)])

def board(id, pos, w, h, d):
    return node(id, "group", pos, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d})])

pair = lambda base, use, xl, rest, mirror=True, rotl=None: [
    node(f"{base}-l", use, [-xl, *rest], rot=rotl),
    node(f"{base}-r", use, [xl, *rest], rot=([0, 180, 0] if mirror else rotl)),
]
HW = {
    "feet": ["foot-fl", "foot-fr", "foot-bl", "foot-br"],
    "clips-back": ["clip-l", "clip-r"], "plinth-back": ["plinth-back"], "plinth-front": ["plinth-front"],
    "clips-front": ["fclip-l", "fclip-r"], "brackets": ["brk-l", "brk-r"], "cf-r": ["cf-r"], "cf-l": ["cf-l"],
    "top": ["top"], "top-fittings": ["tf-l", "tf-r"], "dowels": ["dw-l", "dw-r"], "spacers": ["ws-l", "ws-r"],
    "washers": ["wa-l", "wa-r"], "wscrews": ["wsc-l", "wsc-r"], "covers": ["cov-l", "cov-r"], "bottom": ["bottom"],
}
model = [
    node("wall", "gen:box", [0, 1.35, -0.032], params={"w": 2.6, "h": 2.7, "d": 0.02, "outline": False}, material="soft", visible=False),
    node("wardrobe", "group", children=[
        node("frame", "group", children=[side('l'), side('r'),
            node("back", "gen:box", [0, 1.21, 0.0015], params={"w": 0.962, "h": 2.28, "d": 0.003}),
            node("strap-1", "gen:box", [0, 0.6, -0.018], params={"w": 1.02, "h": 0.05, "d": 0.046}, material="dark", visible=False),
            node("strap-2", "gen:box", [0, 1.75, -0.018], params={"w": 1.02, "h": 0.05, "d": 0.046}, material="dark", visible=False)]),
        node("top", "group", [0, 2.355, 0.29], children=[node("top-board", "gen:box", params={"w": 0.962, "h": T, "d": 0.56})] + [
            node(f"top-pin-{k}", "gen:pin", [0.481 * sx, 0, dz], rot=[0, 0, -90 * sx], params={"r": 0.0035, "len": 0.012})
            for k, (sx, dz) in enumerate([(-1, -0.19), (-1, 0.19), (1, -0.19), (1, 0.19)])]),
        board("bottom", [0, 0.08, 0.29], 0.962, T, 0.56),
        board("plinth-front", [0, 0.036, 0.545], 0.962, 0.066, 0.016),
        node("plinth-back", "group", [0, 0.036, 0.075], children=[node("plinth-back-board", "gen:box", params={"w": 0.898, "h": 0.066, "d": 0.016})] + [
            # ranura vertical en cada extremo: por ella entra la lengüeta ondulada de la pata
            node(f"plinth-back-slot-{k}", "gen:box", [0.4455 * sx, 0, 0], params={"w": 0.0072, "h": 0.0662, "d": 0.005, "outline": False}, material="dark")
            for k, sx in enumerate([-1, 1])]),
        # slotZ: sentido de deslizamiento en el marco de la pata (hacia el borde delantero o trasero del lateral)
        node("foot-fl", "lib:ikea-10108698", [-0.466, 0.04, 0.53], params={"slotZ": 1}), node("foot-fr", "lib:ikea-10108698", [0.466, 0.04, 0.53], rot=[0, 180, 0], params={"slotZ": -1}),
        node("foot-bl", "lib:ikea-10108698", [-0.466, 0.04, 0.075], params={"slotZ": -1}), node("foot-br", "lib:ikea-10108698", [0.466, 0.04, 0.075], rot=[0, 180, 0], params={"slotZ": 1}),
        *pair("clip", "lib:ikea-10042526", 0.466, [0.045, 0.088], mirror=False),
        *pair("fclip", "lib:ikea-10120505", 0.44, [0.05, 0.53]),
        *pair("brk", "lib:ikea-10046278", 0.25, [0.069, 0.075], mirror=False),
        node("cf-l", "lib:ikea-10042612", [-0.454, 2.31, 0.025]), node("cf-r", "lib:ikea-10042625", [0.454, 2.31, 0.025]),
        *pair("cov", "lib:ikea-10042610", 0.454, [2.31, 0.041], mirror=False),
        *pair("tf", "lib:ikea-10042543", 0.3, [2.338, 0.53]),
        *pair("dw", "lib:ikea-101349", 0.466, [0.085, 0.53], mirror=False),
        *pair("ws", "lib:ikea-10046275", 0.442, [2.306, 0.005], mirror=False, rotl=[-90, 0, 0]),
        *pair("wa", "lib:ikea-100823", 0.442, [2.306, 0.0266], mirror=False, rotl=[90, 0, 0]),
        *[node(f"wsc-{k}", "lib:wall-screw", [x, 2.306, 0.0295], rot=[90, 0, 0]) for k, x in (("l", -0.442), ("r", 0.442))],
        node("allen", "lib:ikea-10094315", [0.466, 0.079, 0.53], visible=False),
    ]),
]
# piezas sueltas para el paso de comprobar la caja
show = [("show-foot", "lib:ikea-10108698", [0.05, 0.1, 1.0], None), ("show-clip", "lib:ikea-10042526", [0.22, 0.075, 1.0], None),
        ("show-fclip", "lib:ikea-10120505", [0.36, 0.044, 1.0], None), ("show-brk", "lib:ikea-10046278", [0.5, 0.04, 1.0], None),
        ("show-cf-l", "lib:ikea-10042612", [0.66, 0.073, 1.0], None), ("show-cf-r", "lib:ikea-10042625", [0.84, 0.073, 1.0], None),
        ("show-cov", "lib:ikea-10042610", [1.02, 0.0715, 0.98], None),
        ("show-tf", "lib:ikea-10042543", [0.05, 0.075, 1.3], None), ("show-ws", "lib:ikea-10046275", [0.22, 0.0, 1.3], None),
        ("show-wa", "lib:ikea-100823", [0.36, 0.0, 1.3], None), ("show-dw", "lib:ikea-101349", [0.5, 0.01, 1.3], [0, 0, 90]),
        ("show-screw", "lib:ikea-100402", [0.66, 0.012, 1.3], [0, 0, 90]), ("show-sleeve", "lib:ikea-100644", [0.84, 0.015, 1.3], [0, 0, 90]),
        ("show-allen", "lib:ikea-10094315", [1.0, 0.006, 1.36], [-90, 0, 0])]
model[1]["children"] += [node(i, u, p, rot=ro, scale=2.5, visible=False) for i, u, p, ro in show]

vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
states = {
    "bare": {"nodes": vis(sum(HW.values(), []), False)},
    "folded": {"nodes": {"hinge-l": {"rot": [0, 90, 0]}, "hinge-r": {"pos": [0.499, 0, -0.018], "rot": [0, -90, 0]}}},
    "wall": {"nodes": {"wall": {"visible": True}}},
    **{f"hw-{k}": {"nodes": vis(v)} for k, v in HW.items()},
}
ORDER = list(HW.keys())
def upto(k):  # estados acumulados hasta (sin incluir) el grupo k
    return ["bare"] + [f"hw-{g}" for g in ORDER[:ORDER.index(k)]]
down = lambda at, t, l=0.15: {"do": "arrow", "type": "straight", "at": at, "rot": [180, 0, 0], "length": l, "t": t}
up = lambda at, t, l=0.12: {"do": "arrow", "type": "straight", "at": at, "length": l, "t": t}
def seq_insert(ids, starts, finals, t0, dur=0.8, gap=0.25):
    acts, st = [], {}
    for k, (i, a, b) in enumerate(zip(ids, starts, finals)):
        s = t0 + k * (dur + gap)
        st[i] = {"visible": True, "pos": [r(x) for x in a]}
        acts += [{"do": "insert", "part": i, "to": [r(x) for x in b], "t": [r(s), r(s + dur)]}, {"do": "highlight", "part": i, "t": [r(s - 0.2), r(s + dur + 0.4)]}]
    return st, acts

steps = []
lab = lambda text, at: {"do": "label", "text": text, "at": at, "t": [0, 10]}
steps.append({"id": "piezas", "duration": 10, "camera": "parts", "inventory": True, "use": ["bare", "folded"],
    "state": {"frame": {"pos": [-0.75, 0, -1.15], "rot": [90, 0, 0]},
              "top": {"visible": True, "pos": [0.55, 0.009, -0.55]}, "bottom": {"visible": True, "pos": [0.55, 0.009, 0.12]},
              "plinth-front": {"visible": True, "pos": [0.55, 0.008, 0.58], "rot": [-90, 0, 0]}, "plinth-back": {"visible": True, "pos": [0.55, 0.008, 0.7], "rot": [-90, 0, 0]},
              **vis([s[0] for s in show])},
    "actions": [
        {"do": "highlight", "part": "frame", "t": [0.3, 1.6]}, {"do": "highlight", "part": "top", "t": [1.6, 2.6]},
        {"do": "highlight", "part": "bottom", "t": [2.6, 3.6]}, {"do": "highlight", "part": ["plinth-front", "plinth-back"], "t": [3.6, 4.6]},
        {"do": "highlight", "part": [s[0] for s in show[:7]], "t": [4.6, 6.4]}, {"do": "highlight", "part": [s[0] for s in show[7:]], "t": [6.4, 8.2]},
        lab("parts.frame", [-0.75, 0.06, 0.1]), lab("parts.top", [0.55, 0.03, -0.55]), lab("parts.bottom", [0.55, 0.03, 0.12]), lab("parts.plinth-front", [0.55, 0.03, 0.64]),
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("frame", 1), ("top", 1), ("bottom", 1), ("plinth-front", 2), ("show-foot", 4), ("show-clip", 2), ("show-fclip", 2),
              ("show-brk", 2), ("show-cf-l", 1), ("show-cf-r", 1), ("show-cov", 2), ("show-tf", 2), ("show-ws", 2), ("show-wa", 2), ("show-dw", 2),
              ("show-screw", 2), ("show-sleeve", 2), ("show-allen", 1)]],
    "notes": [{"type": "info", "text": "notes.tools"}]})
# 1 levantar el paquete
steps.append({"id": "paso-1", "duration": 5, "camera": "lift", "use": ["bare", "folded"],
    "state": {"frame": {"rot": [90, 0, 0]}, "strap-1": {"visible": True}, "strap-2": {"visible": True}},
    "actions": [{"do": "rotate", "part": "frame", "axis": "x", "to": 0, "t": [0.8, 3.6]},
                {"do": "arrow", "type": "arc", "at": [0.62, 0, 0], "rot": [0, -90, 0], "radius": 1.3, "from": 12, "to": 72, "thickness": 0.012, "t": [0.3, 3.6]}],
    "notes": [{"type": "warning", "text": "notes.two-people"}]})
steps[-1]["actions"] += people(-0.5, 0.5, 0.3, 1.15, 0.2, 4.4, pose=POSES["up"])
# 2 cinta
steps.append({"id": "paso-2", "duration": 4.5, "camera": "stack", "use": ["bare", "folded"],
    "state": {"strap-1": {"visible": True}, "strap-2": {"visible": True}},
    "actions": [{"do": "highlight", "part": "strap-1", "t": [0.3, 1.9]}, {"do": "move", "part": "strap-1", "by": [0, 0.25, 0], "t": [0.8, 1.7]}, {"do": "hide", "part": "strap-1", "t": [1.6, 1.9]},
                up([0.56, 0.62, -0.02], [0.3, 1.7], 0.14),
                {"do": "highlight", "part": "strap-2", "t": [2.0, 3.6]}, {"do": "move", "part": "strap-2", "by": [0, 0.25, 0], "t": [2.5, 3.4]}, {"do": "hide", "part": "strap-2", "t": [3.3, 3.6]},
                up([0.56, 1.77, -0.02], [2.0, 3.4], 0.14)],
    "notes": [{"type": "info", "text": "notes.tape"}]})
# 3 abrir los dos laterales (pasos simétricos en una sola animación)
steps.append({"id": "paso-3", "duration": 5, "camera": "unfold", "use": ["bare", "folded"],
    "actions": [{"do": "move", "part": "hinge-r", "to": [0.499, 0, 0], "t": [0.5, 0.9]},
                {"do": "rotate", "part": "hinge-r", "axis": "y", "to": 0, "t": [0.7, 2.9]},
                {"do": "rotate", "part": "hinge-l", "axis": "y", "to": 0, "t": [1.2, 3.4]},
                {"do": "arrow", "type": "arc", "at": [0.499, 1.3, 0], "rot": [90, 0, 0], "radius": 0.45, "from": 172, "to": 102, "thickness": 0.01, "t": [0.3, 2.9]},
                {"do": "arrow", "type": "arc", "at": [-0.499, 1.3, 0], "rot": [90, 0, 0], "radius": 0.45, "from": 8, "to": 78, "thickness": 0.01, "t": [0.8, 3.4]}]})
steps[-1]["actions"] += people(-0.5, 0.5, 0.45, 1.2, 0.1, None, pose=POSES["h"])
# 5 patas: encajar los pivotes en la ranura y desplazar la pata hacia abajo
F = {"foot-fl": [-0.466, 0.04, 0.53], "foot-fr": [0.466, 0.04, 0.53], "foot-bl": [-0.466, 0.04, 0.075], "foot-br": [0.466, 0.04, 0.075]}
st, acts = {}, []
for k, (i, (x, y, z)) in enumerate(F.items()):
    s0 = 0.6 + k * 1.25
    sx = 1 if x > 0 else -1
    sz = 1 if z > 0.3 else -1          # delanteras hacia el borde delantero, traseras hacia el trasero
    z0 = r(z - sz * 0.02)              # boca de la ranura en bocallave
    st[i] = {"pos": [r(x - sx * 0.035), y, z0]}
    acts += [{"do": "show", "part": i, "t": [r(s0 - 0.35), r(s0 - 0.05)]},
             {"do": "insert", "part": i, "to": [x, y, z0], "t": [r(s0), r(s0 + 0.5)]},
             {"do": "slide", "part": i, "to": [x, y, z], "t": [r(s0 + 0.6), r(s0 + 0.95)]},
             {"do": "highlight", "part": i, "t": [r(s0 - 0.2), r(s0 + 1.2)]}]
steps.append({"id": "paso-5", "duration": 5.9, "camera": "feet", "use": upto("feet"), "state": st, "actions": acts,
              # primero la ranura en bocallave vacía, luego la pata entrando y deslizándose (solo las de la izquierda, visibles)
              "zoom": [{"at": [-0.481, 0.045, 0.515], "radius": 0.04, "t": [0, 0.5]},
                       {"in": "foot-fl", "at": [-0.015, 0.003, 0], "radius": 0.05, "t": [0.5, 1.8]},
                       {"at": [-0.481, 0.045, 0.09], "radius": 0.04, "t": [1.8, 2.75]},
                       {"in": "foot-bl", "at": [-0.015, 0.003, 0], "radius": 0.05, "t": [2.75, 4.3]}],
              "parts": [{"part": "foot-fl", "qty": 4}], "notes": [{"type": "info", "text": "notes.feet-lowest"}]})
st, acts = seq_insert(["clip-l", "clip-r"], [[-0.466, 0.045, 0.16], [0.466, 0.045, 0.16]], [[-0.466, 0.045, 0.088], [0.466, 0.045, 0.088]], 0.6)
steps.append({"id": "paso-6", "duration": 3.4, "camera": "feet-back", "use": upto("clips-back"), "state": st, "actions": acts,
              "zoom": [{"in": "foot-bl", "at": [0.0, 0.0, 0.013], "radius": 0.055}], "parts": [{"part": "clip-l", "qty": 2}]})
steps.append({"id": "paso-7", "duration": 4.2, "camera": "feet-back", "use": upto("plinth-back"),
    "state": {"plinth-back": {"visible": True, "pos": [0, 0.42, 0.075]}},
    "actions": [{"do": "insert", "part": "plinth-back", "to": [0, 0.036, 0.075], "t": [0.8, 2.8]},
                {"do": "highlight", "part": ["foot-bl", "foot-br"], "t": [0.4, 3.0]},
                down([-0.3, 0.62, 0.075], [0.3, 2.8]), down([0.3, 0.62, 0.075], [0.3, 2.8])],
    "zoom": [{"in": "foot-bl", "at": [0.02, 0.005, 0], "radius": 0.06}],
    "parts": [{"part": "plinth-back", "qty": 1}]})
steps.append({"id": "paso-8", "duration": 4.5, "camera": "feet", "use": upto("plinth-front"),
    "state": {"plinth-front": {"visible": True, "pos": [0, 0.2, 0.78]}},
    "actions": [{"do": "insert", "part": "plinth-front", "to": [0, 0.2, 0.545], "t": [0.6, 1.8]},
                {"do": "insert", "part": "plinth-front", "to": [0, 0.036, 0.545], "t": [2.0, 3.2]},
                {"do": "highlight", "part": ["foot-fl", "foot-fr"], "t": [1.8, 3.6]},
                down([0.0, 0.42, 0.6], [1.8, 3.2], 0.12)],
    "parts": [{"part": "plinth-front", "qty": 1}], "notes": [{"type": "info", "text": "notes.plinth-side"}]})
st, acts = seq_insert(["fclip-l", "fclip-r"], [[-0.38, 0.05, 0.53], [0.38, 0.05, 0.53]], [[-0.44, 0.05, 0.53], [0.44, 0.05, 0.53]], 0.6)
steps.append({"id": "paso-9", "duration": 3.4, "camera": "feet", "use": upto("clips-front"), "state": st, "actions": acts, "parts": [{"part": "fclip-l", "qty": 2}]})
st, acts = seq_insert(["brk-l", "brk-r"], [[-0.25, 0.15, 0.075], [0.25, 0.15, 0.075]], [[-0.25, 0.069, 0.075], [0.25, 0.069, 0.075]], 0.6)
steps.append({"id": "paso-10", "duration": 3.4, "camera": "feet-back", "use": upto("brackets"), "state": st, "actions": acts,
              "zoom": [{"in": "brk-l", "at": [0, -0.006, 0.0], "radius": 0.04, "view": [1.0, -0.35, -0.6]}], "parts": [{"part": "brk-l", "qty": 2}]})
st, acts = seq_insert(["cf-r", "cf-l"], [[0.39, 2.31, 0.025], [-0.39, 2.31, 0.025]], [[0.454, 2.31, 0.025], [-0.454, 2.31, 0.025]], 0.6, dur=1.0, gap=0.3)
acts += [{"do": "label", "text": "lib.ikea-10042625", "at": [0.454, 2.36, 0.03], "t": [0.4, 4.2]}, {"do": "label", "text": "lib.ikea-10042612", "at": [-0.454, 2.36, 0.03], "t": [1.7, 4.2]}]
steps.append({"id": "paso-11", "duration": 4.4, "camera": "corners", "use": upto("cf-r"), "state": st, "actions": acts, "parts": [{"part": "cf-r", "qty": 1}, {"part": "cf-l", "qty": 1}]})
steps.append({"id": "paso-13", "duration": 5.5, "camera": "top", "use": upto("top"),
    "state": {"top": {"visible": True, "pos": [0, 1.9, 0.42], "rot": [-28, 0, 0]}, "cf-l": {"pos": [-0.454, 2.298, 0.025]}, "cf-r": {"pos": [0.454, 2.298, 0.025]}},
    "actions": [{"do": "lay", "part": "top", "to": {"pos": [0, 2.355, 0.305], "rot": [0, 0, 0]}, "t": [0.8, 3.2]},
                {"do": "slide", "part": "top", "to": [0, 2.355, 0.29], "t": [3.5, 4.2]},
                {"do": "highlight", "part": "top", "t": [0.5, 4.5]},
                up([0.62, 1.75, 0.45], [0.3, 3.0], 0.25)],
    "parts": [{"part": "top", "qty": 1}], "notes": [{"type": "warning", "text": "notes.top-panel"}]})
CF = ["cf-l", "cf-r"]
steps.append({"id": "paso-14", "duration": 3.6, "camera": "corners", "use": upto("top") + ["hw-top"],
    "state": {"cf-l": {"pos": [-0.454, 2.298, 0.025]}, "cf-r": {"pos": [0.454, 2.298, 0.025]}},
    "actions": [{"do": "move", "part": "cf-l", "to": [-0.454, 2.31, 0.025], "t": [0.8, 1.6]}, {"do": "move", "part": "cf-r", "to": [0.454, 2.31, 0.025], "t": [0.8, 1.6]},
                {"do": "highlight", "part": CF, "t": [0.5, 2.2]},
                up([-0.39, 2.17, 0.05], [0.3, 1.8], 0.1), up([0.39, 2.17, 0.05], [0.3, 1.8], 0.1)]})
steps.append({"id": "paso-15", "duration": 3.6, "camera": "top-front", "use": upto("top-fittings"),
    "state": {"tf-l": {"visible": True, "rot": [-90, 0, 0]}, "tf-r": {"visible": True, "rot": [-90, 180, 0]}},
    "actions": [{"do": "rotate", "part": "tf-l", "axis": "x", "to": 0, "t": [0.6, 1.6]}, {"do": "rotate", "part": "tf-r", "axis": "x", "to": 0, "t": [0.6, 1.6]},
                {"do": "highlight", "part": ["tf-l", "tf-r"], "t": [0.4, 2.2]}],
    "parts": [{"part": "tf-l", "qty": 2}]})
steps.append({"id": "paso-16", "duration": 4.6, "camera": "level", "use": upto("dowels") + ["wall"],
    "actions": [{"do": "show", "part": "allen", "t": [0.4, 0.7]},
                {"do": "screw", "part": "allen", "axis": "y", "turns": 2, "t": [1.0, 3.4]},
                {"do": "highlight", "part": "foot-fr", "t": [0.8, 3.6]},
                {"do": "hide", "part": "allen", "t": [3.8, 4.2]},
                up([0.38, 0.13, 0.6], [0.8, 3.4], 0.08), down([0.38, 0.13, 0.6], [0.8, 3.4], 0.08)],
    "parts": [{"part": "allen", "qty": 1}], "notes": [{"type": "info", "text": "notes.level"}]})
st, acts = seq_insert(["dw-l", "dw-r"], [[-0.466, 0.16, 0.53], [0.466, 0.16, 0.53]], [[-0.466, 0.085, 0.53], [0.466, 0.085, 0.53]], 0.6)
steps.append({"id": "paso-17", "duration": 3.4, "camera": "level-both", "use": upto("dowels") + ["wall"], "state": st, "actions": acts, "parts": [{"part": "dw-l", "qty": 2}]})
acts, st = [], {}
for k, (i, x) in enumerate([("ws-l", -0.442), ("ws-r", 0.442)]):
    s = 0.6 + k * 1.5
    st[i] = {"visible": True, "pos": [x, 2.306, 0.05]}
    acts += [{"do": "insert", "part": i, "to": [x, 2.306, 0.005], "t": [s, s + 1.2]}, {"do": "screw", "part": i, "axis": "y", "turns": 3, "t": [s, s + 1.2]},
             {"do": "highlight", "part": i, "t": [s - 0.2, s + 1.5]}]
acts.append({"do": "label", "text": "labels.max-22", "at": [0.442, 2.36, 0.0], "t": [2.2, 4.4]})
steps.append({"id": "paso-18", "duration": 4.6, "camera": "corners", "use": upto("spacers") + ["wall"], "state": st, "actions": acts,
              "parts": [{"part": "ws-l", "qty": 2}], "notes": [{"type": "info", "text": "notes.spacer"}]})
st, acts = seq_insert(["wa-l", "wa-r"], [[-0.442, 2.306, 0.12], [0.442, 2.306, 0.12]], [[-0.442, 2.306, 0.0266], [0.442, 2.306, 0.0266]], 0.6)
# los tornillos de pared entran por la arandela y el separador, hasta la pared; el destornillador plano se dibuja junto al primero
for k, (i, x) in enumerate([("wsc-l", -0.442), ("wsc-r", 0.442)]):
    a0 = 2.3 + k * 1.4
    st[i] = {"visible": True, "pos": [x, 2.306, 0.1]}
    acts += [{"do": "move", "part": i, "to": [x, 2.306, 0.0295], "t": [a0, a0 + 1.1]}, {"do": "screw", "part": i, "axis": "y", "turns": 4, "t": [a0, a0 + 1.1]},
             {"do": "highlight", "part": i, "t": [a0 - 0.1, a0 + 1.3]}]
acts += [tool("screwdriver-flat", [-0.3, 2.28, 0.2], [2.1, None], tilt=60, size=0.3), tool("level", [0, 2.42, 0.29], [0.1, None], size=0.4)]
steps.append({"id": "paso-19", "duration": 5.4, "camera": "wall-fix", "use": upto("washers") + ["wall"], "state": st, "actions": acts,
              "zoom": [{"in": "cf-r", "at": [-0.012, -0.004, 0.03], "radius": 0.045}], "parts": [{"part": "wa-l", "qty": 2}, {"part": "wsc-l", "qty": 2}], "notes": [{"type": "warning", "text": "notes.wall-fix"}]})
st, acts = seq_insert(["cov-l", "cov-r"], [[-0.454, 2.31, 0.12], [0.454, 2.31, 0.12]], [[-0.454, 2.31, 0.041], [0.454, 2.31, 0.041]], 0.6)
acts += [{"do": "click", "at": [-0.454, 2.37, 0.06], "t": [1.4, 2.2]}, {"do": "click", "at": [0.454, 2.37, 0.06], "t": [2.45, 3.25]}]
steps.append({"id": "paso-20", "duration": 3.8, "camera": "corners", "use": upto("covers") + ["wall"], "state": st, "actions": acts, "parts": [{"part": "cov-l", "qty": 2}]})
steps.append({"id": "paso-21", "duration": 4.2, "camera": "bottom", "use": upto("bottom") + ["wall"],
    "state": {"bottom": {"visible": True, "pos": [0, 0.55, 0.29]}},
    "actions": [{"do": "insert", "part": "bottom", "to": [0, 0.08, 0.29], "t": [0.8, 2.8]},
                {"do": "highlight", "part": ["brk-l", "brk-r"], "t": [2.2, 3.6]},
                down([0.0, 0.8, 0.5], [0.3, 2.8]),
                {"do": "click", "at": [0.3, 0.12, 0.56], "t": [2.8, 3.8]}],
    "parts": [{"part": "bottom", "qty": 1}]})
steps.append({"id": "fin", "duration": 14, "camera": "done", "actions": [], "notes": [{"type": "info", "text": "notes.join-frames"}]})

renum = {}
k = 0
for st_ in steps:
    if st_["id"].startswith("paso-"):
        k += 1
        renum[st_["id"]] = f"paso-{k}"
        st_["id"] = renum[st_["id"]]

product = {
    "id": "ikea-80458207", "added": "2026-12-12T13:46:59Z", "brand": "IKEA", "name": "PAX", "reference": "80458207", "category": "furniture",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/pax-estructura-armario-blanco-80458207/",
    # otras referencias con el mismo manual (solo cambia el acabado); el 3D sigue blanco
    "variants": [
        {"reference": "60458208", "photo": "photo-roble.webp", "officialUrl": "https://www.ikea.com/es/es/p/pax-estructura-armario-efecto-roble-tinte-blanco-60458208/"},
        {"reference": "00458206", "photo": "photo-beige.webp", "officialUrl": "https://www.ikea.com/es/es/p/pax-estructura-armario-beige-grisaceo-00458206/"},
        {"reference": "20458205", "photo": "photo-gris-oscuro.webp", "officialUrl": "https://www.ikea.com/es/es/p/pax-estructura-armario-gris-oscuro-20458205/"},
    ],
    "manual": "AA-2174072-9",
    "dimensions": {"width_cm": 100, "depth_cm": 58, "height_cm": 236},
    "assembly": {"people": 2, "wallFix": True, "tools": ["tools.screwdriver-flat", "tools.level", "tools.ladder"]},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.2, 3.5, 3.0], "target": [0.05, 0, 0.12]},
        "lift": {"pos": [3.6, 2.1, 4.4], "target": [0, 0.85, 0.7]},
        "stack": {"pos": [2.5, 1.7, 3.8], "target": [0, 1.15, 0]},
        "unfold": {"pos": [2.6, 2.3, 4.4], "target": [0, 1.1, 0.25]},
        "feet": {"pos": [0.95, 0.55, 1.55], "target": [0, 0.08, 0.32]},
        "feet-back": {"pos": [0.55, 0.75, 1.35], "target": [0, 0.06, 0.12]},
        "corner-r": {"pos": [0.05, 1.95, 1.0], "target": [0.42, 2.3, 0.06]},
        "corner-l": {"pos": [-0.05, 1.95, 1.0], "target": [-0.42, 2.3, 0.06]},
        "corners": {"pos": [0, 1.8, 1.5], "target": [0, 2.24, 0.08]},
        "wall-fix": {"pos": [0, 2.05, 2.3], "target": [0, 2.22, 0.1]},
        "top": {"pos": [1.7, 1.9, 2.6], "target": [0, 1.95, 0.3]},
        "top-front": {"pos": [0.3, 1.8, 1.6], "target": [0, 2.32, 0.5]},
        "level": {"pos": [0.15, 0.62, 1.25], "target": [0.42, 0.09, 0.52]},
        "level-both": {"pos": [0.6, 0.6, 1.7], "target": [0, 0.08, 0.5]},
        "bottom": {"pos": [1.0, 1.2, 1.8], "target": [0, 0.3, 0.3]},
        "done": {"pos": [3.3, 2.1, 4.7], "target": [0, 1.15, 0.3], "autoRotate": 10},
    },
    "states": states, "steps": steps,
}
widen(product["cameras"], ["lift", "unfold"], 1.12)
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
