"""Genera products/ikea-20611127/product.json (pasos, modelo y cámaras).

Uso: python3 scripts/products/ikea-20611127.py products/ikea-20611127/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.
"""
import json, re, sys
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

def side(s):  # s = 'a' (+x) o 'b' (-x)
    sg = 1 if s == 'a' else -1
    inner, outer = -0.009 * sg, 0.009 * sg
    ch = [node(f"side-{s}-panel", "gen:box", [0, 0.228, 0], params={"w": 0.018, "h": 0.444, "d": 0.35})]
    for k, (y, z) in enumerate([(0.166, 0.166), (0.166, -0.166), (0.398, -0.166)], 1):
        ch.append(node(f"bolt-{s}{k}", "lib:ikea-118331", [inner, y, z], rot=[0, 0, 90 * sg]))
    for k, z in enumerate([0.14, -0.14], 1):
        ch.append(node(f"glide-{s}{k}", "lib:ikea-153548", [0, 0.006, z], rot=[0, 90, 0]))
    for k, z in enumerate([0.12, -0.12], 1):
        ch.append(node(f"screw-{s}{k}", "lib:ikea-100214", [outer, 0.441, z], rot=[0, 0, -90 * sg]))
    ch.append(node(f"tool-{s}", "group", [outer, 0.441, 0.12], rot=[0, 0, -90 * sg], visible=False, children=[
        # la llave con el brazo corto en el tornillo y el largo metido en el canal del mango (palanca)
        node(f"key-{s}", "lib:ikea-100092", [-0.07, 0.022, 0], rot=[0, 0, -90]),
        node(f"handle-{s}", "lib:ikea-121030", [-0.05, 0.022, 0]),
    ]))
    return node(f"side-{s}", "group", [0.291 * sg, 0, 0], children=ch)

def board(id, pos, h, dowel_y, cam_y, tag):
    ch = [node(f"{id}-board", "gen:box", params={"w": 0.564, "h": h, "d": 0.018})]
    ch += [node(f"dowel-{tag}1", "lib:ikea-101345", [0.282, dowel_y, 0], rot=[0, 0, 90]),
           node(f"dowel-{tag}2", "lib:ikea-101345", [-0.282, dowel_y, 0], rot=[0, 0, 90])]
    for k, x in enumerate([0.248, -0.248], 1):
        ch.append(node(f"cam-{tag}{k}", "lib:ikea-106720", [x, cam_y, 0], rot=[180, 0, 0], children=[
            node(f"sd-{tag}{k}", "lib:screwdriver-flat", visible=False)]))
    return node(id, "group", pos, children=ch)

slat_z = [-0.1374 + k * 0.03925 for k in range(8)]
model = [
    node("blanket", "gen:box", [0, 0.001, 0], params={"w": 1.6, "h": 0.002, "d": 1.0, "outline": False}, material="soft", visible=False),
    node("bench", "group", children=[
        side('a'), side('b'),
        node("shelf", "group", children=[
            board("shelf-front", [0, 0.195, 0.166], 0.07, 0.015, -0.035, 'f'),
            board("shelf-back", [0, 0.195, -0.166], 0.07, 0.015, -0.035, 'b'),
            node("slats", "group", children=[node(f"slat-{k+1}", "gen:box", [0, 0.205, z], params={"w": 0.564, "h": 0.03, "d": 0.02}) for k, z in enumerate(slat_z)] + [
                node("rods", "group", children=[node(f"rod-{k+1}", "gen:cylinder", [x, 0.205, -0.163], params={"r": 0.005, "h": 0.326, "axis": "z", "hole": True}) for k, x in enumerate([-0.2, 0, 0.2])])]),
        ]),
        board("apron", [0, 0.412, -0.166], 0.04, 0.01, -0.02, 'a'),
        node("top", "group", [0, 0.441, 0], children=[node("top-board", "gen:box", params={"w": 0.564, "h": 0.018, "d": 0.35})] + [
            node(f"top-d{k+1}", "lib:ikea-101345", [x, 0, z], rot=[0, 0, 90]) for k, (x, z) in enumerate([(0.282, 0.1), (0.282, -0.1), (-0.282, 0.1), (-0.282, -0.1)])]),
        node("show-bolt", "lib:ikea-118331", [-0.45, 0.009, 0.32], rot=[0, 0, 90], scale=2.5, visible=False),
        node("show-dowel", "lib:ikea-101345", [-0.58, 0.01, 0.32], rot=[0, 0, 90], scale=2.5, visible=False),
        node("show-cam", "lib:ikea-106720", [-0.7, 0.03, 0.32], scale=2.5, visible=False),
        node("show-screw", "lib:ikea-100214", [0.4, 0.0125, 0.32], rot=[0, 0, 90], scale=2.5, visible=False),
        node("show-glide", "lib:ikea-153548", [0.62, 0.015, 0.32], scale=2.5, visible=False),
        node("show-key", "lib:ikea-100092", [0.42, 0.006, 0.5], rot=[-90, 0, 0], scale=2.5, visible=False),
        node("show-handle", "lib:ikea-121030", [0.64, 0.015, 0.47], rot=[-90, 0, 0], scale=2.5, visible=False),
    ]),
]

H = {  # herrajes reales
    "bolts": [f"bolt-{s}{k}" for s in "ab" for k in (1, 2, 3)],
    "glides": [f"glide-{s}{k}" for s in "ab" for k in (1, 2)],
    "dowels": [f"dowel-{t}{k}" for t in "fba" for k in (1, 2)],
    "top-dowels": [f"top-d{k}" for k in (1, 2, 3, 4)],
    "cams-rails-a": ["cam-f1", "cam-b1"], "cam-apron-a": ["cam-a1"], "cams-b": ["cam-f2", "cam-b2", "cam-a2"],
    "screws-b": ["screw-b1", "screw-b2"], "screws-a": ["screw-a1", "screw-a2"],
}
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}
states = {
    "bare": {"nodes": vis(sum(H.values(), []), False)},
    **{f"hw-{k}": {"nodes": vis(v)} for k, v in H.items()},
    "on-side": {"nodes": {"bench": {"pos": [-0.225, 0.302, 0], "rot": [0, 0, -90]}, "blanket": {"visible": True}}},
    "flat-sides": {"nodes": {"side-a": {"pos": [-0.225, 0.011, 0.2], "rot": [0, 0, -90]}, "side-b": {"pos": [0.225, 0.011, -0.2], "rot": [0, 0, 90]},
                             "shelf": {"visible": False}, "apron": {"visible": False}, "top": {"visible": False}, "blanket": {"visible": True}}},
}
ALL_SIDE = ["bare", "hw-bolts", "hw-glides", "hw-dowels", "on-side"]

def cam_seq(cam, x, y_final, t0):
    """excéntrica: aparece, entra, destornillador, gira, se retira el destornillador (2,1 s)"""
    sd = "sd-" + cam[4:]
    return [
        {"do": "show", "part": cam, "t": [t0, t0 + 0.3]},
        {"do": "highlight", "part": cam, "t": [t0, t0 + 2.2]},
        {"do": "insert", "part": cam, "to": [x, y_final, 0], "t": [t0 + 0.3, t0 + 0.8]},
        {"do": "show", "part": sd, "t": [t0 + 0.8, t0 + 1.0]},
        {"do": "screw", "part": cam, "axis": "y", "turns": 0.5, "t": [t0 + 1.05, t0 + 1.8]},
        {"do": "hide", "part": sd, "t": [t0 + 1.85, t0 + 2.05]},
    ]
def cam_state(cam, x, y_final):
    return {cam: {"pos": [x, r(y_final - 0.03), 0]}}

def screw_seq(side, sign, t0):
    s1, s2, tool = f"screw-{side}1", f"screw-{side}2", f"tool-{side}"
    x0 = r(0.049 * sign)
    return [
        {"do": "show", "part": tool, "t": [t0, t0 + 0.3]},
        {"do": "highlight", "part": s1, "t": [t0 + 0.3, t0 + 2.4]},
        {"do": "screw", "part": s1, "axis": "x", "turns": 4, "advance": r(-0.04 * sign), "t": [t0 + 0.5, t0 + 2.2]},
        {"do": "screw", "part": tool, "axis": "x", "turns": 4, "advance": r(-0.04 * sign), "t": [t0 + 0.5, t0 + 2.2]},
        {"do": "move", "part": tool, "to": [x0, 0.441, -0.12], "t": [t0 + 2.4, t0 + 2.9]},
        {"do": "highlight", "part": s2, "t": [t0 + 2.9, t0 + 5.0]},
        {"do": "screw", "part": s2, "axis": "x", "turns": 4, "advance": r(-0.04 * sign), "t": [t0 + 3.1, t0 + 4.8]},
        {"do": "screw", "part": tool, "axis": "x", "turns": 4, "advance": r(-0.04 * sign), "t": [t0 + 3.1, t0 + 4.8]},
        {"do": "hide", "part": tool, "t": [t0 + 5.0, t0 + 5.3]},
    ]
def screw_state(side, sign):
    x0 = r(0.049 * sign)
    return {f"screw-{side}1": {"visible": True, "pos": [x0, 0.441, 0.12]}, f"screw-{side}2": {"visible": True, "pos": [x0, 0.441, -0.12]},
            f"tool-{side}": {"pos": [x0, 0.441, 0.12]}}

down = lambda at, t: {"do": "arrow", "type": "straight", "at": at, "rot": [180, 0, 0], "length": 0.15, "t": t}
steps = []
# --- comprobar piezas
lab = lambda text, at: {"do": "label", "text": text, "at": at, "t": [0, 10]}
steps.append({
    "id": "piezas", "duration": 10, "camera": "parts", "inventory": True, "use": ["bare"],
    "state": {
        "side-a": {"pos": [0.3, 0.009, -0.05], "rot": [0, 0, -90]}, "side-b": {"pos": [-0.3, 0.009, -0.05], "rot": [0, 0, 90]},
        "top": {"pos": [0, 0.009, -0.05]}, "shelf": {"pos": [0, -0.19, 0.42]},
        "shelf-front": {"pos": [0, 0.199, -0.74], "rot": [-90, 0, 0]}, "shelf-back": {"pos": [0, 0.199, -0.83], "rot": [-90, 0, 0]},
        "apron": {"pos": [0, 0.009, -0.5], "rot": [-90, 0, 0]},
        **vis(["show-bolt", "show-dowel", "show-cam", "show-screw", "show-glide", "show-key", "show-handle"]),
    },
    "actions": [
        {"do": "highlight", "part": ["side-a", "side-b"], "t": [0.3, 1.3]},
        {"do": "highlight", "part": "top", "t": [1.3, 2.3]},
        {"do": "highlight", "part": "slats", "t": [2.3, 3.3]},
        {"do": "highlight", "part": ["shelf-front", "shelf-back"], "t": [3.3, 4.3]},
        {"do": "highlight", "part": "apron", "t": [4.3, 5.3]},
        {"do": "highlight", "part": ["show-bolt", "show-dowel", "show-cam"], "t": [5.3, 6.8]},
        {"do": "highlight", "part": ["show-screw", "show-glide", "show-key", "show-handle"], "t": [6.8, 8.3]},
        lab("parts.side-a", [0.525, 0.03, -0.05]), lab("parts.side-a", [-0.525, 0.03, -0.05]), lab("parts.top", [0, 0.03, -0.05]),
        lab("parts.slats", [0, 0.04, 0.42]), lab("parts.shelf-front", [0, 0.02, -0.355]), lab("parts.apron", [0, 0.02, -0.52]),
    ],
    "parts": [{"part": p, "qty": q} for p, q in [("side-a", 2), ("top", 1), ("slats", 1), ("shelf-front", 2), ("apron", 1),
              ("show-bolt", 6), ("show-dowel", 10), ("show-cam", 6), ("show-screw", 4), ("show-glide", 4), ("show-key", 1), ("show-handle", 1)]],
    "notes": [{"type": "info", "text": "notes.soft-surface"}],
})
# --- 1 pernos
st = {f"bolt-{s}{k}": {"visible": True, "pos": [r((-0.034) * (1 if s == 'a' else -1)), y, z]} for s in "ab" for k, (y, z) in enumerate([(0.166, 0.166), (0.166, -0.166), (0.398, -0.166)], 1)}
acts = []
for s, sign, t0 in [("a", 1, 0.6), ("b", -1, 2.8)]:
    ids = [f"bolt-{s}{k}" for k in (1, 2, 3)]
    acts += [{"do": "screw", "part": i, "axis": "x", "turns": 3, "advance": r(0.025 * sign), "t": [t0, t0 + 1.8]} for i in ids]
    acts.append({"do": "highlight", "part": ids, "t": [t0 - 0.2, t0 + 2.0]})
    acts.append({"do": "arrow", "type": "arc", "in": f"side-{s}", "at": [r(-0.075 * sign), 0.166, 0.166], "rot": [0, 90, 0], "radius": 0.02, "from": 20, "to": 300, "thickness": 0.0025, "t": [t0 - 0.2, t0 + 2.0]})
steps.append({"id": "paso-1", "duration": 5.5, "camera": "flat", "use": ["bare", "flat-sides"], "state": st, "actions": acts,
              "parts": [{"part": "bolt-a1", "qty": 6}]})
# --- 2 regletas
st = {f"glide-{s}{k}": {"visible": True, "pos": [0, -0.044, z]} for s in "ab" for k, z in enumerate([0.14, -0.14], 1)}
acts = []
for s, t0 in [("a", 0.6), ("b", 2.2)]:
    for k, z in enumerate([0.14, -0.14], 1):
        acts.append({"do": "insert", "part": f"glide-{s}{k}", "to": [0, 0.006, z], "t": [t0, t0 + 1.0]})
        acts.append({"do": "arrow", "type": "straight", "in": f"side-{s}", "at": [0, -0.13, z], "length": 0.06, "thickness": 0.004, "t": [t0 - 0.3, t0 + 1.0]})
    acts.append({"do": "highlight", "part": [f"glide-{s}1", f"glide-{s}2"], "t": [t0 - 0.2, t0 + 1.4]})
steps.append({"id": "paso-2", "duration": 4.5, "camera": "flat", "use": ["bare", "hw-bolts", "flat-sides"], "state": st, "actions": acts,
              "parts": [{"part": "glide-a1", "qty": 4}]})
# --- 3 espigas en largueros y travesaño
st = {"side-a": {"visible": False}, "side-b": {"visible": False}, "slats": {"visible": False}, "top": {"visible": False}, "blanket": {"visible": True},
      "shelf-front": {"pos": [0, 0.011, 0.15], "rot": [-90, 0, 0]}, "shelf-back": {"pos": [0, 0.011, 0], "rot": [-90, 0, 0]},
      "apron": {"pos": [0, 0.011, -0.15], "rot": [-90, 0, 0]}}
acts = []
for t, y, t0 in [("f", 0.015, 0.6), ("b", 0.015, 1.4), ("a", 0.01, 2.2)]:
    for k, x in enumerate([0.282, -0.282], 1):
        st[f"dowel-{t}{k}"] = {"visible": True, "pos": [r(x + 0.05 * (1 if x > 0 else -1)), y, 0]}
        acts.append({"do": "insert", "part": f"dowel-{t}{k}", "to": [x, y, 0], "t": [t0, t0 + 0.7]})
    acts.append({"do": "highlight", "part": [f"dowel-{t}1", f"dowel-{t}2"], "t": [t0 - 0.2, t0 + 1.0]})
steps.append({"id": "paso-3", "duration": 4, "camera": "flat3", "use": ["bare"], "state": st, "actions": acts,
              "parts": [{"part": "dowel-f1", "qty": 6}]})
# --- 4 balda
steps.append({"id": "paso-4", "duration": 5, "camera": "shelf", "use": ["bare", "hw-dowels"],
    "state": {"side-a": {"visible": False}, "side-b": {"visible": False}, "apron": {"visible": False}, "top": {"visible": False}, "blanket": {"visible": True},
              "shelf": {"pos": [0, -0.158, 0]}, "shelf-front": {"pos": [0, 0.195, 0.3]}, "shelf-back": {"pos": [0, 0.195, -0.3]}},
    "actions": [
        {"do": "insert", "part": "shelf-front", "to": [0, 0.195, 0.166], "t": [0.8, 2.6]},
        {"do": "insert", "part": "shelf-back", "to": [0, 0.195, -0.166], "t": [0.8, 2.6]},
        {"do": "highlight", "part": "rods", "t": [0.5, 2.9]},
        {"do": "arrow", "type": "straight", "in": "shelf", "at": [0.12, 0.25, 0.46], "rot": [-90, 0, 0], "length": 0.1, "t": [0.3, 2.6]},
        {"do": "arrow", "type": "straight", "in": "shelf", "at": [-0.12, 0.25, -0.46], "rot": [90, 0, 0], "length": 0.1, "t": [0.3, 2.6]},
    ],
    "parts": [{"part": "shelf-front", "qty": 2}, {"part": "slats", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.rods-flush"}]})
# --- 5 balda sobre el lateral
steps.append({"id": "paso-5", "duration": 4.5, "camera": "side", "use": ALL_SIDE,
    "state": {"side-b": {"visible": False}, "apron": {"visible": False}, "top": {"visible": False}, "shelf": {"pos": [-0.3, 0, 0]}},
    "actions": [
        {"do": "insert", "part": "shelf", "to": [0, 0, 0], "t": [0.8, 3.0]},
        {"do": "highlight", "part": ["bolt-a1", "bolt-a2", "dowel-f1", "dowel-b1"], "t": [0.4, 3.3]},
        down([0.16, 0.85, 0.05], [0.3, 3.0]),
    ]})
# --- 6 excéntricas en la balda
st = {"side-b": {"visible": False}, "apron": {"visible": False}, "top": {"visible": False}}
st.update(cam_state("cam-f1", 0.248, -0.035)); st.update(cam_state("cam-b1", 0.248, -0.035))
steps.append({"id": "paso-6", "duration": 4.8, "camera": "cams-a", "use": ALL_SIDE, "state": st,
    "actions": cam_seq("cam-f1", 0.248, -0.035, 0.3) + cam_seq("cam-b1", 0.248, -0.035, 2.5),
    "parts": [{"part": "cam-f1", "qty": 2}]})
# --- 7 travesaño
steps.append({"id": "paso-7", "duration": 4.5, "camera": "side", "use": ALL_SIDE + ["hw-cams-rails-a"],
    "state": {"side-b": {"visible": False}, "top": {"visible": False}, "apron": {"pos": [-0.3, 0.412, -0.166]}},
    "actions": [
        {"do": "insert", "part": "apron", "to": [0, 0.412, -0.166], "t": [0.8, 3.0]},
        {"do": "highlight", "part": ["bolt-a3", "dowel-a1"], "t": [0.4, 3.3]},
        down([0.19, 0.85, -0.3], [0.3, 3.0]),
    ],
    "parts": [{"part": "apron", "qty": 1}]})
# --- 8 excéntrica del travesaño
st = {"side-b": {"visible": False}, "top": {"visible": False}}; st.update(cam_state("cam-a1", 0.248, -0.02))
steps.append({"id": "paso-8", "duration": 3, "camera": "cams-a", "use": ALL_SIDE + ["hw-cams-rails-a"], "state": st,
    "actions": cam_seq("cam-a1", 0.248, -0.02, 0.4), "parts": [{"part": "cam-a1", "qty": 1}]})
# --- 9 espigas en el tablero
st = {"side-a": {"visible": False}, "side-b": {"visible": False}, "shelf": {"visible": False}, "apron": {"visible": False}, "blanket": {"visible": True},
      "top": {"pos": [0, 0.011, 0]}}
acts = []
for k, (x, z) in enumerate([(0.282, 0.1), (0.282, -0.1), (-0.282, 0.1), (-0.282, -0.1)], 1):
    st[f"top-d{k}"] = {"visible": True, "pos": [r(x + 0.05 * (1 if x > 0 else -1)), 0, z]}
    t0 = 0.6 if x > 0 else 1.6
    acts.append({"do": "insert", "part": f"top-d{k}", "to": [x, 0, z], "t": [t0, t0 + 0.7]})
acts += [{"do": "highlight", "part": ["top-d1", "top-d2"], "t": [0.4, 1.6]}, {"do": "highlight", "part": ["top-d3", "top-d4"], "t": [1.4, 2.6]}]
steps.append({"id": "paso-9", "duration": 3.5, "camera": "flat3", "use": ["bare"], "state": st, "actions": acts,
              "parts": [{"part": "top-d1", "qty": 4}]})
# --- 10 tablero sobre el lateral
steps.append({"id": "paso-10", "duration": 4.5, "camera": "side", "use": ALL_SIDE + ["hw-cams-rails-a", "hw-cam-apron-a", "hw-top-dowels"],
    "state": {"side-b": {"visible": False}, "top": {"pos": [-0.3, 0.441, 0]}},
    "actions": [
        {"do": "insert", "part": "top", "to": [0, 0.441, 0], "t": [0.8, 3.0]},
        {"do": "highlight", "part": ["top-d1", "top-d2"], "t": [0.4, 3.3]},
        down([0.36, 0.85, 0.1], [0.3, 3.0]),
    ],
    "parts": [{"part": "top", "qty": 1}]})
# --- 11 segundo lateral
steps.append({"id": "paso-11", "duration": 4.5, "camera": "side", "use": ALL_SIDE + ["hw-cams-rails-a", "hw-cam-apron-a", "hw-top-dowels"],
    "state": {"side-b": {"pos": [-0.591, 0, 0]}},
    "actions": [
        {"do": "insert", "part": "side-b", "to": [-0.291, 0, 0], "t": [0.8, 3.0]},
        {"do": "highlight", "part": ["dowel-f2", "dowel-b2", "dowel-a2", "top-d3", "top-d4", "bolt-b1", "bolt-b2", "bolt-b3"], "t": [0.4, 3.3]},
        down([0.34, 1.1, 0.1], [0.3, 3.0]),
    ],
    "parts": [{"part": "side-a", "qty": 1}]})
# --- 12 excéntricas del segundo lateral
st = {}
for c, y in [("cam-f2", -0.035), ("cam-b2", -0.035), ("cam-a2", -0.02)]: st.update(cam_state(c, -0.248, y))
steps.append({"id": "paso-12", "duration": 6.8, "camera": "cams-b", "use": ALL_SIDE + ["hw-cams-rails-a", "hw-cam-apron-a", "hw-top-dowels"], "state": st,
    "actions": cam_seq("cam-f2", -0.248, -0.035, 0.3) + cam_seq("cam-b2", -0.248, -0.035, 2.4) + cam_seq("cam-a2", -0.248, -0.02, 4.5),
    "parts": [{"part": "cam-f1", "qty": 3}]})
# --- 13 tornillos por arriba
FULL = ALL_SIDE + ["hw-cams-rails-a", "hw-cam-apron-a", "hw-top-dowels", "hw-cams-b"]
steps.append({"id": "paso-13", "duration": 5.8, "camera": "screws-b", "use": FULL, "state": screw_state("b", -1),
    "actions": screw_seq("b", -1, 0.3),
    "parts": [{"part": "screw-b1", "qty": 2}, {"part": "show-key", "qty": 1}, {"part": "show-handle", "qty": 1}]})
# --- 14 dar la vuelta y tornillos del otro lateral
acts = [
    {"do": "lay", "part": "bench", "to": {"pos": [0, 0.002, 0], "rot": [0, 0, 0]}, "t": [0.5, 2.5]},
    {"do": "arrow", "type": "arc", "at": [0, 0.3, 0.3], "radius": 0.5, "from": 75, "to": 150, "thickness": 0.007, "t": [0.2, 2.5]},
] + screw_seq("a", 1, 2.8)
steps.append({"id": "paso-14", "duration": 8.4, "camera": "flip", "use": FULL + ["hw-screws-b"], "state": screw_state("a", 1), "actions": acts,
              "parts": [{"part": "screw-a1", "qty": 2}]})
# --- fin
steps.append({"id": "fin", "duration": 14, "camera": "done", "actions": [], "notes": [{"type": "warning", "text": "notes.no-stack"}]})

# vistas de detalle (círculo ampliado, como en el manual)
cz = lambda cam, t=None: {"in": cam, "at": [0, -0.004, 0], "radius": 0.03, **({"t": t} if t else {})}
ZOOM = {
    "paso-1": [{"in": "bolt-a1", "at": [0, 0.008, 0], "radius": 0.04, "t": [0, 2.6]}, {"in": "bolt-b1", "at": [0, 0.008, 0], "radius": 0.04, "t": [2.6, 5.5]}],
    "paso-2": [{"in": "glide-a1", "at": [0, 0.004, 0], "radius": 0.05, "t": [0, 2.0]}, {"in": "glide-b1", "at": [0, 0.004, 0], "radius": 0.05, "t": [2.0, 4.5]}],
    "paso-6": [cz("cam-f1", [0, 2.5]), cz("cam-b1", [2.5, 4.8])],
    "paso-8": [cz("cam-a1")],
    "paso-12": [cz("cam-f2", [0, 2.4]), cz("cam-b2", [2.4, 4.5]), cz("cam-a2", [4.5, 6.8])],
    "paso-13": [{"in": "screw-b1", "at": [0, -0.01, 0], "radius": 0.05, "t": [0, 3.0]}, {"in": "screw-b2", "at": [0, -0.01, 0], "radius": 0.05, "t": [3.0, 5.8]}],
}
for st_ in steps:
    if st_["id"] in ZOOM: st_["zoom"] = ZOOM[st_["id"]]

product = {
    "id": "ikea-20611127", "brand": "IKEA", "name": "RAGGBERG", "reference": "20611127", "category": "furniture",
    "media": {"photo": "photo.jpg", "dimensions": "dimensions.jpg"},
    "officialUrl": "https://www.ikea.com/es/es/p/raggberg-banco-zapatero-pino-20611127/",
    "manual": "AA-2550268-2",
    "dimensions": {"width_cm": 60, "depth_cm": 35, "height_cm": 45, "shelf_height_cm": 16},
    "model": model,
    "cameras": {
        "parts": {"pos": [0, 1.75, 1.35], "target": [0, 0, 0.05]},
        "flat": {"pos": [0.25, 0.85, 0.95], "target": [0, 0.02, 0]},
        "flat3": {"pos": [0.3, 0.8, 0.75], "target": [0, 0.02, -0.02]},
        "shelf": {"pos": [0.6, 0.6, 0.8], "target": [0, 0.06, 0]},
        "side": {"pos": [-0.9, 0.95, 1.25], "target": [0, 0.36, 0]},
        "cams-a": {"pos": [-0.95, 0.55, -0.7], "target": [0.03, 0.12, -0.05]},
        "cams-b": {"pos": [-1.0, 0.95, -0.7], "target": [0.03, 0.5, -0.05]},
        "screws-b": {"pos": [-0.35, 1.15, 0.75], "target": [0.15, 0.6, 0]},
        "flip": {"pos": [1.0, 0.8, 1.1], "target": [0.05, 0.28, 0]},
        "done": {"pos": [0.95, 0.7, 1.05], "target": [0, 0.22, 0], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
out = json.dumps(product, ensure_ascii=False, indent=2)
# arrays numéricos en una línea
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
