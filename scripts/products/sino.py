"""
Vistas de detalle «sí / no» del manual, comunes a los generadores: dos círculos, el correcto y el incorrecto
con aspa (`mark: "no"`), que pintan aislados (`only`) unos ejemplos sueltos colocados lejos de la escena (EX_Y).
"""
EX_Y = -50.0

def sino(step, ok, no, at, radius, view, t=None, at_no=None):
    """muestra los ejemplos `ok` y `no` en el paso y pone sus dos círculos delante de los que ya tenga"""
    step["state"] = {**step.get("state", {}), ok: {"visible": True}, no: {"visible": True}}
    def z(n, a, mark=None):
        d = {"in": n, "at": a, "radius": radius, "only": [n], "view": view}
        if mark: d["mark"] = mark
        if t: d["t"] = t
        return d
    step["zoom"] = [z(ok, at), z(no, at_no or at, "no")] + step.get("zoom", [])

# tornillo de pared: de cabeza redonda que sobresale (sí) / de cabeza plana enrasada (no)
WALL_SCREW_VIEW = [-1, -0.3, -0.45]

def wall_screw_sino(steps, model, node):
    """añade los ejemplos al modelo y los dos círculos a los pasos con la nota notes.wall-screws"""
    def example(name, x, screw, out):
        """trozo de pared con un tornillo: `out` = cuánto sobresale la cabeza"""
        return node(name, "group", [x, EX_Y, 0], visible=False, children=[
            node(f"{name}-wall", "gen:box", [0, 0, -0.01], params={"w": 0.07, "h": 0.07, "d": 0.02}, material="soft"),
            node(f"{name}-screw", screw, [0, 0, out], rot=[90, 0, 0])])
    for s in steps:
        if any(n.get("text") == "notes.wall-screws" for n in s.get("notes", [])):
            sino(s, "ex-ws-ok", "ex-ws-no", [0, 0, 0.004], 0.028, WALL_SCREW_VIEW, at_no=[0, 0, 0.002])
    model.extend([example("ex-ws-ok", -0.3, "lib:wall-screw", 0.004), example("ex-ws-no", 0.3, "lib:wall-screw-countersunk", 0.0)])

# primera divisoria (KALLAX): va en el centro del tablero superior (sí), no en el lateral (no).
# Ejemplo: la «L» del tablero superior y un lateral, de pie, con la divisoria en un sitio u otro.
DIVIDER_VIEW = [0.25, -0.3, -1]

def first_divider_sino(step, model, node, W, T, D, C, t, side_h, x=-10.0, when=None):
    """W, T, D: ancho, grosor y fondo de los tableros; C: hueco de un cubo; t: grosor de la divisoria;
    side_h: largo del lateral; `x`: dónde se colocan los ejemplos; `when`: cuándo se ven los círculos"""
    box = lambda id_, pos, w, h, d: node(id_, "gen:box", pos, params={"w": w, "h": h, "d": d})
    def example(name, x0, ok):
        xs = -W / 2 + T / 2
        div = (box(f"{name}-div", [0, side_h - C / 2, 0], t, C, D) if ok else
               box(f"{name}-div", [round(xs + T / 2 + C / 2, 4), round(side_h / 2, 4), 0], C, t, D))
        return node(name, "group", [x0, EX_Y, 0], visible=False, children=[
            box(f"{name}-top", [0, round(side_h + T / 2, 4), 0], W, T, D),
            box(f"{name}-side", [round(xs, 4), round(side_h / 2, 4), 0], T, side_h, D), div])
    model.extend([example("ex-div-ok", x, True), example("ex-div-no", x + 3, False)])
    c = [0, round(side_h * 0.42, 4), 0]
    sino(step, "ex-div-ok", "ex-div-no", c, round(max(W, side_h + T) * 0.8 + 0.1, 4), DIVIDER_VIEW, t=when)
