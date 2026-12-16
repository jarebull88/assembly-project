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


# «No la cuelgues» (KALLAX 2x3 y 2x4): de pie en el suelo y fijada a la pared (sí) / colgada sin tocar el suelo (no).
# Una miniatura de la estantería contra un trozo de pared y de suelo, en vertical y en horizontal.
HANG_LIFT = 0.45
HANG_VIEW = [0.55, -0.25, -1]

def shelf_parts(node, name, w, h, cols, rows, T, t, D):
    """cajas de una estantería simplificada de w × h (centrada en x, apoyada en y = 0)"""
    r = lambda v: round(v, 4)
    cw, ch = (w - 2 * T) / cols, (h - 2 * T) / rows
    b = lambda i, px, py, bw, bh: node(f"{name}-{i}", "gen:box", [px, py, 0], params={"w": r(bw), "h": r(bh), "d": D})
    parts = [b("l", -w / 2 + T / 2, h / 2, T, h), b("r", w / 2 - T / 2, h / 2, T, h),
             b("t", 0, h - T / 2, w - 2 * T, T), b("b", 0, T / 2, w - 2 * T, T)]
    parts += [b(f"s{k}", 0, T + (k + 1) * ch, w - 2 * T, t) for k in range(rows - 1)]
    parts += [b(f"d{k}", -w / 2 + T + (k + 1) * cw, h / 2, t, h - 2 * T) for k in range(cols - 1)]
    return parts

def room(node, name, x, D, unit):
    """un trozo de suelo y de pared con `unit` dentro"""
    return node(name, "group", [x, EX_Y, 0], visible=False, children=[
        node(f"{name}-floor", "gen:box", [0, -0.01, 0.25], params={"w": 2.0, "h": 0.02, "d": 1.3}, material="soft"),
        node(f"{name}-wall", "gen:box", [0, 1.0, -D / 2 - 0.01], params={"w": 2.0, "h": 2.0, "d": 0.02}, material="soft"),
        unit])

def hang_sino(steps, model, node, dims, rows, step_ids=("paso-14", "paso-14h"), split=2.6, cols=2):
    """dims = (W, H, T, t, D): ancho, alto de pie, grosor de las tablas exteriores, de las interiores y fondo;
    rows: filas de la estantería (la 2x3 tiene 3; la 2x4, 4) y cols: columnas (2; la 3x4 tiene 3); step_ids: paso de pie y paso en horizontal.
    En cada paso los dos círculos van los primeros `split` segundos (después, el detalle de la escuadra) y la nota
    notes.wall-fix pasa a ser notes.no-hang"""
    W, H, T, t, D = dims
    r = lambda v: round(v, 4)
    def mini_room(name, x, nc, nr, lift, portrait=True):
        """estantería simplificada contra un trozo de pared y de suelo; `lift` = cuánto queda despegada del suelo"""
        w, h = (W, H) if portrait else (H, W)
        return room(node, name, x, D, node(f"{name}-unit", "group", [0, lift, 0], children=shelf_parts(node, name, w, h, nc, nr, T, t, D)))
    model.extend([mini_room("ex-hang-ok", 3.0, cols, rows, 0), mini_room("ex-hang-no", 6.0, cols, rows, HANG_LIFT),
                  mini_room("ex-hang-okh", 9.0, rows, cols, 0, False), mini_room("ex-hang-noh", 12.0, rows, cols, HANG_LIFT, False)])
    for st_ in steps:
        if st_["id"] not in step_ids: continue
        k = "" if st_["id"] == step_ids[0] else "h"
        h_ = H if not k else W
        st_["notes"] = [{"type": "warning", "text": "notes.no-hang"} if n["text"] == "notes.wall-fix" else n for n in st_.get("notes", [])]
        for z in st_.get("zoom", []): z["t"] = [split, st_["duration"]]
        cy, rad = r((h_ + HANG_LIFT) / 2), r((h_ + HANG_LIFT) / 2 + 0.22)   # mismo encuadre en los dos: se ve el suelo
        sino(st_, f"ex-hang-ok{k}", f"ex-hang-no{k}", [0, cy, 0], rad, HANG_VIEW, t=[0, split])


# «No la gires apoyada en una esquina» (estructuras inferiores): al levantar o girar la KALLAX, no apoyarla en una
# esquina del suelo (no) sino mantenerla despegada (sí). Una KALLAX 2x2 girada 35° sobre su esquina inferior derecha.
TILT_VIEW = [0.3, -0.2, -1]
TILT_LIFT = 0.18

def tilt_sino(step, model, node, dims, split=2.8, angle=35, cols=2, rows=2, w=0.765, h=0.765, prefix="ex-tilt"):
    """dims = (T, t, D): grosor de las tablas exteriores e interiores y fondo.
    La estantería de ejemplo tiene cols × rows huecos y w × h de medida (por defecto una 2x2); `prefix` distingue los
    ejemplos cuando un producto lo usa en dos pasos (4x4 y horizontal)"""
    T, t, D = dims
    k = max(w, h) / 0.765                       # el encuadre crece con la estantería
    def ex(name, x, lift):
        pivot = node(f"{name}-pivot", "group", [0, lift, 0], rot=[0, 0, -angle],
                     children=[node(f"{name}-unit", "group", [-w / 2, 0, 0], children=shelf_parts(node, name, w, h, cols, rows, T, t, D))])
        return room(node, name, x, D, pivot)
    ok, no = f"{prefix}-ok", f"{prefix}-no"
    off = 0.0 if prefix == "ex-tilt" else 18.0
    model.extend([ex(ok, 3.0 + off, TILT_LIFT * k), ex(no, 6.0 + off, 0)])
    sino(step, ok, no, [round(-0.12 * k, 4), round(0.5 * k, 4), 0], round(0.85 * k, 4), TILT_VIEW, t=[0, split])
    # el consejo de levantar con cuidado (notes.carry) pasa a incluir lo de la esquina (notes.tilt)
    step["notes"] = [{"type": "info", "text": "notes.tilt"} if n["text"] == "notes.carry" else n for n in step.get("notes", [])]


# Agujeros de las excéntricas hacia dentro (BILLY, paso 3): un trozo de lateral tumbado con dos tableros de pie;
# los agujeros de las excéntricas miran uno al otro (sí) o hacia fuera (no). Los ejemplos van visibles en el modelo
# (lejos, en EX_Y) para que el motor perfore los agujeros con las excéntricas, que el paso esconde.
CAM_HOLES_VIEW = [0.6, -0.45, -1]

def cam_holes_sino(step, model, node, cam, T, x=-20.0, cam_in=0.034, when=None):
    """cam: herraje de la excéntrica (su agujero entra en −y); T: grosor de las tablas"""
    r = lambda v: round(v, 4)
    L, Hb, D, X = 0.34, 0.12, 0.14, 0.15
    hidden = {}
    def example(name, x0, ok):
        kids = [node(f"{name}-side", "gen:box", [0, r(T / 2), 0], params={"w": L, "h": T, "d": D})]
        for sx in (-1, 1):
            lr = "l" if sx < 0 else "r"
            kids.append(node(f"{name}-b{lr}", "gen:box", [sx * X, r(T + Hb / 2), 0], params={"w": T, "h": Hb, "d": D}))
            face = -sx if ok else sx                       # cara de dentro (hacia el centro) o de fuera
            for i, z in enumerate((0.04, -0.04)):
                n = f"{name}-cm{lr}{i}"; hidden[n] = {"visible": False}
                kids.append(node(n, cam, [r(sx * X + face * T / 2), r(T + cam_in), z], rot=[0, 0, -90 * face]))
        return node(name, "group", [x0, EX_Y, 0], children=kids)
    model.extend([example("ex-cam-ok", x, True), example("ex-cam-no", x + 3, False)])
    sino(step, "ex-cam-ok", "ex-cam-no", [0, r(T + Hb * 0.45), 0], 0.2, CAM_HOLES_VIEW, t=when)
    step["state"].update(hidden)


# Cabeza del tornillo enrasada con la madera (sí) / hundida (no): «no lo aprietes de más» (KRONÖREN).
# Un taco de madera cortado por la mitad con el tornillo dentro, para que se vea dónde queda la cabeza.
FLUSH_VIEW = [0.35, -0.35, -1]

def flush_screw_sino(step, model, node, screw, x=-30.0, sunk=0.004, when=None, prefix="ex-flush", ok_depth=0.0):
    """`screw`: herraje (cabeza en el origen, vástago hacia −Y); `sunk`: cuánto se hunde en el ejemplo incorrecto.
    Si el modelo ya tiene los ejemplos (otro paso los usa), solo añade los círculos"""
    ok, no = f"{prefix}-ok", f"{prefix}-no"
    def example(name, x0, depth):
        return node(name, "group", [x0, EX_Y, 0], visible=False, children=[
            node(f"{name}-wood", "gen:box", [0, -0.02, -0.01], params={"w": 0.05, "h": 0.04, "d": 0.02}),
            node(f"{name}-screw", screw, [0, round(-depth, 4), 0.0])])
    if not any(n["id"] == ok for n in model):
        model.extend([example(ok, x, ok_depth), example(no, x + 0.3, sunk)])
    sino(step, ok, no, [0, -0.004, 0], 0.03, FLUSH_VIEW, t=when)


# «Este tornillo sí, este no» (el manual dibuja los dos parecidos, uno tachado): los dos tornillos sueltos, de pie.
CHOICE_VIEW = [0.2, -0.15, -1]

def screw_choice_sino(step, model, node, ok_use, no_use, x=-40.0, when=None, prefix="ex-pick"):
    """`ok_use`/`no_use`: herrajes (cabeza en el origen, vástago hacia −Y); se encuadran por su mitad"""
    ok, no = f"{prefix}-ok", f"{prefix}-no"
    if not any(n["id"] == ok for n in model):
        model.extend([node(ok, "group", [x, EX_Y, 0], visible=False, children=[node(f"{ok}-s", ok_use)]),
                      node(no, "group", [x + 0.3, EX_Y, 0], visible=False, children=[node(f"{no}-s", no_use)])])
    sino(step, ok, no, [0, -0.03, 0], 0.05, CHOICE_VIEW, t=when)


# «No lo aprietes del todo» (KRONÖREN, pasos 4, 5 y 7): sí = la cabeza asoma unos milímetros; no = hundida.
def loose_screw_sino(step, model, node, screw, x=-36.0, proud=0.004, sunk=0.004, when=None, prefix="ex-loose"):
    flush_screw_sino(step, model, node, screw, x=x, sunk=sunk, when=when, prefix=prefix, ok_depth=-proud)
