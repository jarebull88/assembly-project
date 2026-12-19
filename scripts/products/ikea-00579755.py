"""Genera products/ikea-00579755/product.json (BILLY librería con mesa plegable 80x33/112x106: modelo, cámaras y pasos).

Uso: python3 scripts/products/ikea-00579755.py products/ikea-00579755/product.json
Editar este script y regenerar; no editar el JSON a mano. Los textos (i18n) no se tocan aquí.

Manual AA-2568861-4 (37 viñetas, dos bolsas de herrajes). Tres conjuntos:
- La librería fija (bolsa 1, viñetas 1–15): una BILLY de 80 × 28 × 106 sin tableros abajo. Arriba, un hueco cerrado
  (tablero superior, balda fija y un fondo de tablero entre los dos, viñetas 1–5); abajo, solo un zócalo atrás. Cada
  lateral lleva por dentro una guía curva (ranura) por la que corren los rodillos de la mesa. Se fija a la pared con
  dos escuadras 102591 bajo la balda fija, la placa 103693 y su tapa 102220.
- El módulo con ruedas (bolsa 2, viñetas 16–30): dos laterales, dos baldas fijas, un travesaño delante con dos ruedas
  con freno, una trasera de cartón con 12 tacos, dos ruedas fijas atrás y, debajo, un brazo con una rueda giratoria.
- La mesa (viñetas 31–37): dos tableros unidos por dos bisagras por debajo. El delantero es el techo del módulo; el
  trasero lleva dos placas con rodillo que entran en las guías de la librería. Al empujar el módulo hacia dentro, los
  rodillos bajan por la guía y el tablero trasero queda colgando detrás del módulo (paso «cerrar»).
Coordenadas: x a lo ancho, y arriba, z hacia delante; la librería de pie con su trasera en z = −0,14 (la pared).
Los herrajes van colgados de la tabla en la que se ponen, así que viajan con ella.
"""
import json, math, re, sys
from flat_tools import tool, fit_tools, people, widen
from sino import cam_holes_sino, sino, wall_screw_sino, EX_Y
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

def euler(ex, ey):
    """rotación (grados, orden XYZ de three.js) que lleva el eje +X de la pieza a `ex` y el +Y a `ey`"""
    ez = [ex[1] * ey[2] - ex[2] * ey[1], ex[2] * ey[0] - ex[0] * ey[2], ex[0] * ey[1] - ex[1] * ey[0]]
    m = [[ex[i], ey[i], ez[i]] for i in range(3)]          # columnas = imágenes de los ejes
    y = math.asin(max(-1, min(1, m[0][2])))
    if abs(m[0][2]) < 0.9999:
        x = math.atan2(-m[1][2], m[2][2]); z = math.atan2(-m[0][1], m[0][0])
    else:
        x = math.atan2(m[2][1], m[1][1]); z = 0
    a = [round(math.degrees(v)) % 360 for v in (x, y, z)]
    a = [v - 360 if v > 180 else v for v in a]
    return None if a == [0, 0, 0] else a

X, Y, Z = (1, 0, 0), (0, 1, 0), (0, 0, 1)
NX, NY, NZ = (-1, 0, 0), (0, -1, 0), (0, 0, -1)
def neg(v): return tuple(-c for c in v)

# ---------------- medidas ----------------
T = 0.018
# librería fija
W, D, H = 0.80, 0.28, 1.06
XS, XI = r(W / 2 - T / 2), r(W / 2 - T)
WB = r(W - 2 * T)
Y_TOP = r(H - T / 2)
Y_CSH = r(H - T - 0.239 - T / 2)                  # balda fija: hueco de arriba de 23,9 cm
CB_H = 0.239                                      # fondo del hueco, entre la balda y el tablero superior
Y_CB, Z_CB = r(Y_CSH + T / 2 + CB_H / 2), r(-D / 2 + T / 2)
Y_PL, H_PL, Z_PL = 0.045, 0.068, r(-D / 2 + 0.02 + T / 2)   # zócalo atrás, delante del rebaje del rodapié
NOTCH = [0.07, 0.02]
Z_WALL = r(-D / 2)
BZ = [0.06, -0.06]                                # pernos y excéntricas de los tableros (z)
DZ = [0.1, -0.1]                                  # espigas de los tableros
CAM_IN = 0.034
# módulo con ruedas (origen: en el suelo, en el centro de su planta; delante = +z)
WM, DM = 0.73, 0.29
XMS, XMI = r(WM / 2 - T / 2), r(WM / 2 - T)
WMI = r(WM - 2 * T)
YM0, YM1 = 0.03, 0.725                            # laterales del módulo (la mesa encima, a 74,3 cm)
Y_MSH = r(YM1 - 0.31 - T / 2)                     # huecos de 31 y 29,8 cm
Y_BSH = r(Y_MSH - T - 0.298)
DMS, Z_MSH = 0.28, 0.005                          # baldas: enrasadas delante, paran en la trasera
Y_RL, H_RL, Z_RL = r((YM0 + Y_BSH - T / 2) / 2), r(Y_BSH - T / 2 - YM0), r(DM / 2 - 0.02 - T / 2)
MBACK_Z, MBACK_T = r(-DM / 2 + 0.007), 0.003
MBACK_Y0, MBACK_Y1 = 0.035, r(YM1 - 0.012)
# mesa (origen del grupo: eje de las bisagras, bajo la junta de los dos tableros)
WT, LR = 0.74, 0.51                               # ancho de la mesa y fondo del tablero trasero (el delantero = DM)
YHA = r(YM1 - 0.004)                              # eje de las bisagras: 4 mm bajo los tableros
HZ_OPEN, HZ_CLOSED = 0.61, -0.10                  # eje de las bisagras con la mesa abierta y recogida
ZM_OPEN = r(HZ_OPEN + DM / 2)
ROLL = (r(-LR + 0.02), -0.014)                     # rodillo respecto al eje de las bisagras (z, y)
# guía curva de los laterales: del extremo de arriba (mesa abierta) al de abajo (tablero trasero colgando)
GA = (r(HZ_OPEN + ROLL[0]), r(YHA + ROLL[1]))
GB = (r(HZ_CLOSED - ROLL[1]), r(YHA + ROLL[0]))
GROOVE_HALF = 0.012

def groove_pt(th):
    return (GA[0] - (GA[0] - GB[0]) * math.sin(th), GB[1] + (GA[1] - GB[1]) * math.cos(th))

def groove_profile():
    """banda de la ranura (perfil [[z, y]]) con los extremos redondeados"""
    n = 24
    c = [groove_pt(i / n * math.pi / 2) for i in range(n + 1)]
    def normal(i):
        a, b = c[max(0, i - 1)], c[min(n, i + 1)]
        dz, dy = b[0] - a[0], b[1] - a[1]; L = math.hypot(dz, dy)
        return (-dy / L, dz / L)
    left = [(p[0] + normal(i)[0] * GROOVE_HALF, p[1] + normal(i)[1] * GROOVE_HALF) for i, p in enumerate(c)]
    right = [(p[0] - normal(i)[0] * GROOVE_HALF, p[1] - normal(i)[1] * GROOVE_HALF) for i, p in enumerate(c)]
    def cap(p, nrm, sign):
        a0 = math.atan2(nrm[1], nrm[0])
        return [(p[0] + GROOVE_HALF * math.cos(a0 - sign * k * math.pi / 8), p[1] + GROOVE_HALF * math.sin(a0 - sign * k * math.pi / 8)) for k in range(1, 8)]
    pts = left + cap(c[-1], normal(n), 1) + right[::-1] + cap(c[0], (-normal(0)[0], -normal(0)[1]), 1)
    return [[r(z), r(y)] for z, y in pts]
GROOVE = groove_profile()

def box(id, pos, w, h, d, children=None, rot=None, material=None):
    return node(id, "group", pos, rot=rot, children=[node(f"{id}-board", "gen:box", params={"w": w, "h": h, "d": d}, material=material)] + (children or []))

def dowels_x(b, half, pts, use="lib:ikea-101351"):
    """espigas en las testas (±x) del tablero b; pts = [(y, z)] en cada testa"""
    return [node(f"dw-{b}-{'l' if ex < 0 else 'r'}{i+1}", use, [ex * half, y, z], rot=[0, 0, 90]) for ex in (-1, 1) for i, (y, z) in enumerate(pts)]

def cam(id, pos, face, window):
    """excéntrica con la tapa en la cara de normal `face` y la ventana hacia `window`"""
    return node(id, "lib:ikea-119253", pos, rot=euler(window, face))

def bolt(id, pos, out):
    """perno 118331 que sale de la tabla hacia `out`"""
    return node(id, "lib:ikea-118331", pos, rot=euler(X if out[0] == 0 else Y, out))

def screw(id, pos, out, use="lib:ikea-100358"):
    """tornillo con la cabeza hacia `out` (la rosca entra en la tabla en el sentido contrario)"""
    return node(id, use, pos, rot=euler(X if out[0] == 0 else Y, out))

# ================= librería fija =================
def bu_side(s):
    sx = -1 if s == "l" else 1
    out = (-sx, 0, 0)
    bolts = [bolt(f"bo-{s}-{b}{i+1}", [-sx * T / 2, y, z], out) for b, y in (("t", Y_TOP), ("c", Y_CSH)) for i, z in enumerate(BZ)]
    # el fondo del hueco y el zócalo: pernos a lo alto (son tablas de canto)
    bolts += [bolt(f"bo-{s}-k{i+1}", [-sx * T / 2, r(Y_CB + dy), Z_CB], out) for i, dy in enumerate([0.05, -0.05])]
    bolts += [bolt(f"bo-{s}-p1", [-sx * T / 2, r(Y_PL - 0.012), Z_PL], out)]
    groove = node(f"side-{s}-groove", "gen:prism", [-sx * r(T / 2 + 0.0004), 0, 0], params={"pts": GROOVE, "w": 0.0008, "tone": "dark", "outline": False, "edges": False})
    return node(f"side-{s}", "group", [sx * XS, 0, 0], children=[node(f"side-{s}-board", "gen:box", [0, H / 2, 0], params={"w": T, "h": H, "d": D, "notch": NOTCH}), groove] + bolts)

def end_cams(b, ys, zs, face, half=WB / 2):
    """excéntricas cerca de cada testa (ventana hacia el lateral)"""
    return [cam(f"cm-{b}-{'l' if ex < 0 else 'r'}{i+1}", [ex * r(half - CAM_IN), y, z], face, (ex, 0, 0))
            for ex in (-1, 1) for i, (y, z) in enumerate(zip(ys, zs))]

C_BX = [-0.2, 0.2]                                # pernos del hueco (fondo con el tablero y la balda)
C_DX = [-0.3, 0.0, 0.3][::2]                      # espigas del fondo en sus cantos largos
top = box("top", [0, Y_TOP, 0], WB, T, D,
          dowels_x("top", WB / 2, [(0, z) for z in DZ]) + end_cams("top", [-T / 2] * 2, BZ, NY)
          + [bolt(f"bo-c-t{i+1}", [x, -T / 2, Z_CB], NY) for i, x in enumerate(C_BX)])
csh = box("csh", [0, Y_CSH, 0], WB, T, D,
          dowels_x("csh", WB / 2, [(0, z) for z in DZ]) + end_cams("csh", [-T / 2] * 2, BZ, NY)
          + [bolt(f"bo-c-c{i+1}", [x, T / 2, Z_CB], Y) for i, x in enumerate(C_BX)])
cback = box("cback", [0, Y_CB, Z_CB], WB, CB_H, T,
            dowels_x("cback", WB / 2, [(0.07, 0), (-0.07, 0)])
            + [node(f"dw-cback-{e}{i+1}", "lib:ikea-101351", [x, ey * CB_H / 2, 0]) for e, ey in (("t", 1), ("b", -1)) for i, x in enumerate(C_DX)]
            + end_cams("cback", [0.05, -0.05], [T / 2] * 2, Z)
            + [cam(f"cm-cback-{e}{i+1}", [x, ey * r(CB_H / 2 - CAM_IN), T / 2], Z, (0, ey, 0)) for e, ey in (("t", 1), ("b", -1)) for i, x in enumerate(C_BX)])
plinth = box("plinth", [0, Y_PL, Z_PL], WB, H_PL, T,
             dowels_x("plinth", WB / 2, [(0.018, 0)]) + end_cams("plinth", [-0.012], [T / 2], Z))

# fijación a la pared: escuadra 102591 bajo la balda fija (dos tornillos 100358), placa 103693 y tornillo de pared, tapa 102220
BRK_X = [-0.28, 0.28]
BRK_Y = r(Y_CSH - T / 2 - 0.002)
brk_nodes = []
for i, x in enumerate(BRK_X):
    brk_nodes.append(node(f"brk-{i+1}", "lib:ikea-102591", [x, r(BRK_Y - Y_CSH), Z_WALL], rot=[0, 0, 90]))
    brk_nodes += [screw(f"brs-{i+1}{j+1}", [r(x + dx), r(-T / 2 - 0.002), r(Z_WALL + dz)], NY) for j, (dx, dz) in enumerate([(-0.018, 0.017), (0.018, 0.017)])]
csh["children"] += brk_nodes
WALL_HW = []
for i, x in enumerate(BRK_X):
    hy = r(BRK_Y - 0.021)
    WALL_HW += [node(f"pl-{i+1}", "lib:ikea-103693", [x, hy, r(Z_WALL + 0.002)]),
                node(f"ws-{i+1}", "lib:wall-screw", [x, r(hy + 0.005), r(Z_WALL + 0.003)], rot=[90, 0, 0]),
                node(f"cov-{i+1}", "lib:ikea-102220", [x, BRK_Y, Z_WALL], rot=[0, 0, 90])]

bu = node("bu", "group", children=[bu_side("l"), bu_side("r"), top, csh, cback, plinth])

# ================= módulo con ruedas =================
def mu_side(s):
    sx = -1 if s == "l" else 1
    out, inward = (-sx, 0, 0), (-sx, 0, 0)
    bolts = [bolt(f"mbo-{s}-{b}{i+1}", [-sx * T / 2, y, r(Z_MSH + z)], out) for b, y in (("m", Y_MSH), ("b", Y_BSH)) for i, z in enumerate(BZ)]
    bolts += [bolt(f"mbo-{s}-r1", [-sx * T / 2, Y_RL, Z_RL], out)]
    yc = r((YM0 + YM1) / 2)
    top_dw = [node(f"dw-m{s}-{i+1}", "lib:ikea-101351", [0, r(YM1 - yc), z]) for i, z in enumerate(DZ)]
    top_cm = [cam(f"cm-m{s}-{i+1}", [-sx * T / 2, r(YM1 - CAM_IN - yc), z], inward, Y) for i, z in enumerate([0.09, -0.09])]
    return node(f"m{s}", "group", [sx * XMS, yc, 0], children=[node(f"m{s}-board", "gen:box", params={"w": T, "h": r(YM1 - YM0), "d": DM})]
                + [dict(b, pos=[b["pos"][0], r(b["pos"][1] - yc), b["pos"][2]]) for b in bolts] + top_dw + top_cm)

msh = box("msh", [0, Y_MSH, Z_MSH], WMI, T, DMS, dowels_x("msh", WMI / 2, [(0, z) for z in DZ]) + end_cams("msh", [T / 2] * 2, BZ, Y, WMI / 2))
bsh = box("bsh", [0, Y_BSH, Z_MSH], WMI, T, DMS, dowels_x("bsh", WMI / 2, [(0, z) for z in DZ]) + end_cams("bsh", [T / 2] * 2, BZ, Y, WMI / 2))
CAST_X = [-0.33, 0.33]
rail_kids = dowels_x("rail", WMI / 2, [(0.016, 0), (-0.016, 0)], "lib:ikea-101343") + end_cams("rail", [0], [-T / 2], NZ, WMI / 2)
for i, x in enumerate(CAST_X):
    rail_kids += [node(f"cast-{i+1}", "lib:ikea-10117892", [x, 0, T / 2])]
    rail_kids += [screw(f"cs-{i+1}{j+1}", [x, dy, r(T / 2 + 0.002)], Z, "lib:ikea-120925") for j, dy in enumerate([0.009, -0.009])]
# brazo con la rueda giratoria: en la cara de atrás del travesaño, hacia atrás bajo la balda de abajo
ARM_LEN = r(Z_RL - T / 2 - (-DM / 2 + 0.03) - 0.014)
rail_kids += [node("arm", "lib:ikea-10121345", [0, 0, -T / 2], rot=[0, 0, 0], params={"len": ARM_LEN, "drop": Y_RL})]
rail_kids += [screw(f"as-{j+1}", [dx, dy, r(-T / 2 - 0.002)], NZ) for j, (dx, dy) in enumerate([(-0.013, 0.011), (0.013, 0.011), (-0.013, -0.011), (0.013, -0.011)])]
rail = box("rail", [0, Y_RL, Z_RL], WMI, H_RL, T, rail_kids)
mback = node("mback", "group", [0, r((MBACK_Y0 + MBACK_Y1) / 2), MBACK_Z], children=[node("mback-board", "gen:box", params={"w": r(WM - 0.016), "h": r(MBACK_Y1 - MBACK_Y0), "d": MBACK_T}, material="soft")])
PLUG_XY = [(x, y) for y in (Y_BSH, Y_MSH) for x in (-0.3, -0.18, -0.06, 0.06, 0.18, 0.3)]
PLUGS = [node(f"plug-{i+1}", "lib:ikea-151706", [x, y, r(MBACK_Z - MBACK_T / 2)], rot=[-90, 0, 0]) for i, (x, y) in enumerate(PLUG_XY)]
PEGS = [node(f"peg-{i+1}", "lib:ikea-151705", [x, y, r(MBACK_Z - MBACK_T / 2 - 0.0016)], rot=[-90, 0, 0]) for i, (x, y) in enumerate(PLUG_XY)]
# ruedas fijas atrás: chapa contra el lateral, pestaña bajo la balda de abajo
FW = []
for i, (s, sx) in enumerate((("l", -1), ("r", 1))):
    x, y, z = r(sx * XMI), r(Y_BSH - T / 2), r(-DM / 2 + 0.035)
    FW += [node(f"fw-{s}", "lib:ikea-10118206", [x, y, z], rot=None if sx < 0 else [0, 180, 0]),
           screw(f"fws-{s}1", [r(x - sx * 0.013), r(y - 0.002), z], NY),
           screw(f"fws-{s}2", [r(x - sx * 0.002), r(y - 0.008), r(z - 0.01 * -sx)], (-sx, 0, 0))]
mu = node("mu", "group", [0, 0, ZM_OPEN], children=[mu_side("l"), mu_side("r"), msh, bsh, rail, mback, *PLUGS, *PEGS, *FW])

# ================= mesa =================
TB_Y = r(YM1 + T / 2 - YHA)                        # centro de los tableros respecto al eje de las bisagras
HG_X = [-0.25, 0.25]
HG_SCREWS = [(-0.016, 0.014), (0.016, 0.014), (-0.009, 0.032), (0.009, 0.032)]
def hinge_half(i, x, leaf):
    sz = 1 if leaf == 1 else -1
    kids = [node(f"hg-{i+1}{'f' if leaf == 1 else 'b'}", "lib:ikea-10081198", [x, 0, 0], params={"leaf": leaf})]
    kids += [screw(f"hs-{i+1}{'f' if leaf == 1 else 'b'}{j+1}", [r(x + dx), 0.0025, r(sz * dz)], NY) for j, (dx, dz) in enumerate(HG_SCREWS)]
    return kids
PLATE_X = r(WT / 2 - 0.025)
tr_kids = []
for i, sx in enumerate((-1, 1)):
    px, pz = r(sx * PLATE_X), r(-LR + 0.02)
    # la placa apoya bajo el tablero trasero: su cara de arriba en y = 4 mm sobre el eje
    tr_kids += [node(f"rp-{i+1}", "lib:ikea-10121019", [px, 0.004, pz], rot=None if sx > 0 else [0, 180, 0])]
for i, sx in enumerate((-1, 1)):
    px, pz = r(sx * PLATE_X), r(-LR + 0.02)
    tr_kids += [screw(f"rps-{i+1}{j+1}", [r(px + sx * dx), 0.002, r(pz + dz)], NY) for j, (dx, dz) in enumerate([(-0.015, -0.012), (-0.015, 0.012), (0.012, -0.012), (0.012, 0.012)])]
tpiv = node("tpiv", "group", children=[box("tr", [0, TB_Y, r(-LR / 2)], WT, T, LR)] + tr_kids + sum((hinge_half(i, x, 2) for i, x in enumerate(HG_X)), []))
TF_BOLTS = [bolt(f"tbo-{s}{i+1}", [sx * XMS, 0.004, r(DM / 2 + z)], NY) for s, sx in (("l", -1), ("r", 1)) for i, z in enumerate([0.09, -0.09])]
table = node("table", "group", [0, YHA, HZ_OPEN], children=[box("tf", [0, TB_Y, r(DM / 2)], WT, T, DM), *TF_BOLTS, tpiv]
             + sum((hinge_half(i, x, 1) for i, x in enumerate(HG_X)), []))

# ================= escena =================
SHOW = [  # herrajes de muestra para comprobar la caja, a escala real
    ("show-dw", "lib:ikea-101351", [-0.6, 0.004, 1.3], [0, 0, 90]),
    ("show-dws", "lib:ikea-101343", [-0.5, 0.003, 1.3], [0, 0, 90]),
    ("show-bolt", "lib:ikea-118331", [-0.38, 0.006, 1.3], [0, 0, 90]),
    ("show-cam", "lib:ikea-119253", [-0.26, 0.012, 1.3], None),
    ("show-sc", "lib:ikea-100358", [-0.16, 0.004, 1.3], [0, 0, 90]),
    ("show-m6", "lib:ikea-120925", [-0.07, 0.007, 1.3], [0, 0, 90]),
    ("show-plug", "lib:ikea-151706", [0.02, 0.005, 1.3], [0, 0, 90]),
    ("show-peg", "lib:ikea-151705", [0.1, 0.007, 1.3], [0, 0, 90]),
    ("show-key", "lib:ikea-100092", [0.2, 0.003, 1.3], [-90, 0, 0]),
    ("show-pl", "lib:ikea-103693", [0.32, 0.002, 1.3], [-90, 0, 0]),
    ("show-brk", "lib:ikea-102591", [0.45, 0.0, 1.3], [0, 0, 90]),
    ("show-cov", "lib:ikea-102220", [0.58, 0.0, 1.3], [0, 0, 90]),
    ("show-hg", "lib:ikea-10081198", [-0.55, 0.004, 1.55], None),
    ("show-rp", "lib:ikea-10121019", [-0.38, 0.03, 1.55], None),
    ("show-fw", "lib:ikea-10118206", [-0.22, 0.082, 1.55], None),
    ("show-cast", "lib:ikea-10117892", [-0.05, 0.058, 1.55], None),
    ("show-arm", "lib:ikea-10121345", [0.2, 0.058, 1.62], None),
]
model = [
    node("blanket", "gen:box", [0, 0.001, 0.3], params={"w": 3.2, "h": 0.002, "d": 2.6, "outline": False}, material="soft", visible=False),
    node("wall", "gen:box", [0, 1.2, r(Z_WALL - 0.01)], params={"w": 3.0, "h": 2.4, "d": 0.02, "outline": False}, material="soft", visible=False),
    bu, mu, table, *WALL_HW,
    *[node(i, u, p, rot=rt, visible=False, params={"len": 0.16, "drop": 0.058} if i == "show-arm" else None) for i, u, p, rt in SHOW],
    # ejemplos sueltos para los «sí / no» de las espigas (larga 101351 / corta 101343)
    node("ex-dw-long", "lib:ikea-101351", [-0.6, EX_Y, 0], rot=[0, 0, 90], visible=False),
    node("ex-dw-short", "lib:ikea-101343", [0.6, EX_Y, 0], rot=[0, 0, 90], visible=False),
]

# ---------------- utilidades ----------------
def ids_of(nodes): return [n["id"] for n in nodes]
def find(id_, nodes=None):
    for n in (nodes if nodes is not None else model):
        if n["id"] == id_: return n
        c = find(id_, n.get("children", [])) if n.get("children") else None
        if c: return c
    return None
def kids(b, prefix): return [n["id"] for n in find(b)["children"] if n["id"].startswith(prefix)]
def walk(n):
    yield n
    for c in n.get("children", []): yield from walk(c)
HW_PREFIX = ("dw-", "cm-", "bo-", "mbo-", "tbo-", "brs-", "brk-", "cast-", "cs-", "arm", "as-", "plug-", "peg-", "fw", "hg-", "hs-", "rp")
ALL_HW = [n["id"] for g in (bu, mu, table) for n in walk(g) if n["id"].startswith(HW_PREFIX) and n["use"] != "group"] + ids_of(WALL_HW)
BU_BOARDS = ["side-l", "side-r", "top", "csh", "cback", "plinth"]
MU_BOARDS = ["ml", "mr", "msh", "bsh", "rail", "mback"]
TB_BOARDS = ["tf", "tr"]
vis = lambda ids, v=True: {i: {"visible": v} for i in ids}

states = {
    "bare": {"nodes": vis(ALL_HW, False)},
    "wall": {"nodes": {"wall": {"visible": True}}},
}
def build(boards, hw=(), extra=None):
    st = {b: {"visible": b in boards} for b in BU_BOARDS + MU_BOARDS + TB_BOARDS}
    st.update(vis(hw))
    if extra: st.update(extra)
    return st

def insert_from(id_, axis, dist, t0, dur=0.7, hl=True):
    """la pieza llega desde `dist` metros en su eje (en el marco de su padre) y encaja"""
    p = list(find(id_).get("pos", [0, 0, 0])); q = list(p); q["xyz".index(axis)] = r(q["xyz".index(axis)] + dist)
    a = [{"do": "insert", "part": id_, "to": p, "t": [r(t0), r(t0 + dur)]}]
    if hl: a.append({"do": "highlight", "part": id_, "t": [r(max(0, t0 - 0.2)), r(t0 + dur + 0.3)]})
    return {id_: {"visible": True, "pos": q}}, a

def axis_of(id_):
    """eje y sentido por el que sale la pieza de su tabla (el +Y de la pieza, en el marco del padre)"""
    rot = find(id_).get("rot") or [0, 0, 0]
    v = [0.0, 1.0, 0.0]
    for ax, ang in zip("xyz"[::-1], rot[::-1]):         # orden XYZ: se aplica primero Z, luego Y, luego X
        a = math.radians(ang); c, s = math.cos(a), math.sin(a)
        x, y, z = v
        if ax == "x": v = [x, y * c - z * s, y * s + z * c]
        elif ax == "y": v = [x * c + z * s, y, -x * s + z * c]
        else: v = [x * c - y * s, x * s + y * c, z]
    k = max(range(3), key=lambda i: abs(v[i]))
    return "xyz"[k], (1 if v[k] > 0 else -1)

def drop_in(ids_, t0, gap=0.25, dist=0.04, dur=0.45):
    """espigas o tacos que entran en sus agujeros a lo largo de su eje"""
    st, acts = {}, []
    for j, i in enumerate(ids_):
        ax, sg = axis_of(i)
        s_, a_ = insert_from(i, ax, sg * dist, t0 + j * gap, dur, hl=False); st.update(s_); acts += a_
    acts.append({"do": "highlight", "part": list(ids_), "t": [r(max(0, t0 - 0.2)), r(t0 + len(ids_) * gap + dur + 0.2)]})
    return st, acts

def screw_in(ids_, t0, gap=0.35, dist=0.012, turns=4, dur=0.8):
    """pernos y tornillos que aparecen sobre su agujero y entran girando"""
    st, acts = {}, []
    for k, i in enumerate(ids_):
        ax, sg = axis_of(i); p = find(i)["pos"]; q = list(p); q["xyz".index(ax)] = r(q["xyz".index(ax)] + sg * dist)
        st[i] = {"visible": False, "pos": q}
        a = t0 + k * gap
        acts += [{"do": "show", "part": i, "t": [r(a), r(a + 0.05)]},
                 {"do": "screw", "part": i, "axis": ax, "turns": turns, "advance": r(-sg * dist), "t": [r(a), r(a + dur)]},
                 {"do": "highlight", "part": i, "t": [r(a), r(a + dur + 0.1)]}]
    return st, acts

def cams_seq(ids_, t0, tool_at, gap=0.5):
    """las excéntricas entran en su agujero y giran media vuelta (destornillador plano al lado)"""
    st, acts = {}, []
    for j, i in enumerate(ids_):
        ax, sg = axis_of(i); p = find(i)["pos"]; q = list(p); q["xyz".index(ax)] = r(q["xyz".index(ax)] + sg * 0.03)
        st[i] = {"visible": True, "pos": q}
        a = t0 + j * gap
        acts += [{"do": "insert", "part": i, "to": p, "t": [r(a), r(a + 0.4)]},
                 {"do": "screw", "part": i, "axis": ax, "turns": 0.5, "t": [r(a + 0.45), r(a + 0.85)]}]
    acts.append({"do": "highlight", "part": list(ids_), "t": [r(t0), r(t0 + len(ids_) * gap + 0.5)]})
    acts.append(tool("screwdriver-flat", tool_at, [r(t0 + 0.3), r(t0 + len(ids_) * gap + 0.5)], tilt=160, size=0.16))
    return st, acts

def side_lying(id_, s, x, z, length):
    """lateral tumbado con la cara de dentro hacia arriba; x = centro del tablero"""
    sx = -1 if s == "l" else 1
    return {id_: {"visible": True, "pos": [r(x + (-1 if sx < 0 else 1) * 0 + (length / 2 if sx < 0 else -length / 2)), r(T / 2 + 0.002), z], "rot": [0, 0, 90 if sx < 0 else -90]}}

lie = lambda th: r(th / 2 + 0.002)
steps = []
HIDE_ALL = {"bu": {"visible": True}, "mu": {"visible": True}, "table": {"visible": True}}

# ---------------- posiciones de montaje ----------------
BU_LYING = {"bu": {"pos": [r(H / 2), r(W / 2 + 0.002), 0], "rot": [0, 0, 90]}, "blanket": {"visible": True}}
BU_C = {"bu": {"pos": [0, r(-(Y_CSH - T / 2) + 0.002), 0]}, "blanket": {"visible": True}}    # el hueco de arriba, de pie en la manta
MU_AT = 0.0
MU_LYING = {"mu": {"pos": [r((YM0 + YM1) / 2), r(WM / 2 + 0.002), MU_AT], "rot": [0, 0, 90]}, "blanket": {"visible": True}}
MU_FRONT = {"mu": {"pos": [0, 0.185, MU_AT], "rot": [90, 0, 0]}, "blanket": {"visible": True}}   # boca abajo, apoyado en las ruedas con freno
TB_FLAT = {"table": {"pos": [0, r(YM1 + T - YHA + 0.002), 0.1], "rot": [0, 0, 180]}, "blanket": {"visible": True}}
OFF = lambda *g: {k: {"visible": False} for k in g}

# --- comprobar piezas: todo tumbado sobre la manta
st = {"blanket": {"visible": True}, "bu": {"pos": [0, 0, 0]}, "mu": {"pos": [0, 0, 0]}, "table": {"pos": [0, 0, 0]}}
st.update({
    "side-l": {"pos": [-1.0, lie(T), -0.85], "rot": [0, 0, 90]}, "side-r": {"pos": [-1.0, lie(T), -0.45], "rot": [0, 0, 90]},
    "top": {"pos": [0.05, lie(T), -0.85]}, "csh": {"pos": [0.05, lie(T), -0.45]}, "cback": {"pos": [0.95, lie(T), -0.85], "rot": [90, 0, 0]},
    "plinth": {"pos": [0.95, lie(T), -0.5], "rot": [90, 0, 0]},
    "ml": {"pos": [-1.2, lie(T), 0.0], "rot": [0, 0, 90]}, "mr": {"pos": [-1.2, lie(T), 0.4], "rot": [0, 0, 90]},
    "msh": {"pos": [-0.3, lie(T), 0.0]}, "bsh": {"pos": [-0.3, lie(T), 0.35]}, "rail": {"pos": [-0.3, lie(T), 0.65], "rot": [90, 0, 0]},
    "mback": {"pos": [0.6, 0.0035, 0.2], "rot": [-90, 0, 0]},
    "tf": {"pos": [1.4, lie(T), 0.25]}, "tpiv": {"pos": [1.4, 0, 0.9]}, "tr": {"pos": [0, lie(T), 0]},
})
# los laterales tumbados: el grupo gira sobre su origen (abajo), así que se corrige la x del centro
for s_id in ("side-l", "side-r"): st[s_id]["pos"][0] = r(st[s_id]["pos"][0] + H / 2)
for s_id in ("ml", "mr"): st[s_id]["pos"] = [r(st[s_id]["pos"][0]), lie(T), st[s_id]["pos"][2]]
st.update(vis([s[0] for s in SHOW]))
INV = [("side-l", 2), ("top", 1), ("csh", 1), ("cback", 1), ("plinth", 1), ("ml", 2), ("msh", 1), ("bsh", 1), ("rail", 1), ("mback", 1), ("tf", 1), ("tr", 1),
       ("show-dw", 30), ("show-dws", 4), ("show-bolt", 32), ("show-cam", 32), ("show-sc", 36), ("show-m6", 4), ("show-plug", 12), ("show-peg", 12),
       ("show-key", 1), ("show-pl", 2), ("show-brk", 2), ("show-cov", 2), ("show-hg", 2), ("show-rp", 2), ("show-fw", 2), ("show-cast", 2), ("show-arm", 1)]
steps.append({"id": "piezas", "duration": 10, "camera": "parts", "inventory": True, "use": ["bare"], "state": st,
    "actions": [
        {"do": "highlight", "part": BU_BOARDS, "t": [0.3, 1.5]},
        {"do": "highlight", "part": MU_BOARDS, "t": [1.5, 2.7]},
        {"do": "highlight", "part": TB_BOARDS, "t": [2.7, 3.9]},
        {"do": "highlight", "part": [s[0] for s in SHOW[:12]], "t": [4.0, 5.6]},
        {"do": "highlight", "part": [s[0] for s in SHOW[12:]], "t": [5.6, 7.2]},
    ],
    "parts": [{"part": p, "qty": q} for p, q in INV],
    "notes": [{"type": "info", "text": "notes.need-tools"}]})

# ================= librería fija (bolsa 1) =================
DW = {b: kids(b, "dw-") for b in ("top", "csh", "cback", "plinth")}
CM = {b: kids(b, "cm-") for b in ("top", "csh", "cback", "plinth")}
CBO = kids("top", "bo-c-") + kids("csh", "bo-c-")
SBO = {s: kids(f"side-{s}", "bo-") for s in ("l", "r")}

# --- 1 16 espigas en los tres tableros del hueco de arriba
L1 = {"top": {"pos": [-0.55, lie(T), -0.25]}, "csh": {"pos": [0.35, lie(T), -0.25]}, "cback": {"pos": [-0.1, lie(T), 0.25], "rot": [-90, 0, 0]}}
st = build(["top", "csh", "cback"]); st.update(L1); st["blanket"] = {"visible": True}; acts = []
t0 = 0.4
for k, b in enumerate(("top", "csh", "cback")):
    s_, a_ = drop_in(DW[b], t0, gap=0.12); st.update(s_); acts += a_
    t0 += len(DW[b]) * 0.12 + 0.5
steps.append({"id": "paso-1", "duration": r(t0 + 0.6), "camera": "c-flat", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-dw", "qty": 16}],
    "notes": [{"type": "info", "text": "notes.long-dowels"}]})
sino(steps[-1], "ex-dw-long", "ex-dw-short", [0, 0, 0], 0.024, [-0.2, -0.6, -1])
DONE = sum(DW.values(), [])

# --- 2 cuatro pernos: dos en el tablero de arriba (por la cara de abajo) y dos en la balda fija
L2 = dict(L1); L2["top"] = {"pos": [-0.55, lie(T), -0.25], "rot": [180, 0, 0]}
st = build(["top", "csh", "cback"], DONE); st.update(L2); st["blanket"] = {"visible": True}
acts = [{"do": "rotate", "part": "top", "axis": "x", "from": 0, "to": 180, "t": [0.2, 1.0]}]
st["top"] = {"pos": L2["top"]["pos"], "rot": [0, 0, 0]}
s_, a_ = screw_in(CBO, 1.3, gap=0.5); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0.2, 0.2, -0.1], [1.2, None], tilt=-20))
steps.append({"id": "paso-2", "duration": 4.4, "camera": "c-flat", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-bolt", "qty": 4}],
    "zoom": [{"in": "bo-c-c1", "at": [0, 0.004, 0], "radius": 0.03, "t": [2.4, 4.4], "view": [-0.3, -1, -0.6]}]})
DONE += CBO

# --- 3 el fondo del hueco, de canto sobre la balda fija
st = build(["csh", "cback"], DONE); st.update(BU_C); acts = []
s_, a_ = insert_from("cback", "y", 0.18, 0.4, 1.2); st.update(s_); acts += a_
steps.append({"id": "paso-3", "duration": 2.4, "camera": "c-box", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "cback", "qty": 1}]})

# --- 4 entre dos, el tablero de arriba baja sobre el fondo
st = build(["csh", "cback", "top"], DONE); st.update(BU_C); acts = []
s_, a_ = insert_from("top", "y", 0.3, 1.0, 1.4); st.update(s_); acts += a_
acts += people(-W / 2, W / 2, 0.0, r(H - Y_CSH + 0.3), 0.0, pose="carry")
steps.append({"id": "paso-4", "duration": 3.2, "camera": "c-people", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "top", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.flush"}]})

# --- 5 cuatro excéntricas en el fondo del hueco; se tumba sobre un lado
C_CAMS = [i for i in CM["cback"] if i.startswith(("cm-cback-t", "cm-cback-b"))]
st = build(["csh", "cback", "top"], DONE); st.update(BU_C)
s_, a_ = cams_seq(C_CAMS, 0.4, [0.12, r(Y_CB - Y_CSH + 0.1), 0.15]); st.update(s_)
a_ += [{"do": "lay", "part": "bu", "to": BU_LYING["bu"], "t": [3.2, 4.8]}]
steps.append({"id": "paso-5", "duration": 5.2, "camera": "c-box", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-cam", "qty": 4}],
    "zoom": [{"in": "cm-cback-b1", "at": [0, 0, 0], "radius": 0.03, "t": [0.4, 2.8], "view": [-0.2, -0.3, -1]}],
    "notes": [{"type": "info", "text": "notes.cams"}]})
DONE += C_CAMS

# --- 6 catorce pernos en los dos laterales (cara de dentro)
st = build(["side-l", "side-r"], DONE); st["blanket"] = {"visible": True}
st["side-l"] = {"pos": [r(H / 2 - 0.55), lie(T), -0.2], "rot": [0, 0, 90]}
st["side-r"] = {"pos": [r(-H / 2 + 0.55), lie(T), 0.25], "rot": [0, 0, -90]}
order = SBO["l"] + SBO["r"]
s_, a_ = screw_in(order, 0.4, gap=0.3); st.update(s_)
a_.append(tool("screwdriver-cross", [0.75, 0.18, -0.1], [0.3, None], tilt=-20))
steps.append({"id": "paso-6", "duration": r(0.4 + 14 * 0.3 + 1.0), "camera": "sides", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-bolt", "qty": 14}]})
DONE += order
C_BOX = ["top", "csh", "cback"]

# --- 7 el hueco de arriba baja sobre el lateral izquierdo tumbado
st = build(["side-l"] + C_BOX, DONE); st.update(BU_LYING); acts = []
for k, b in enumerate(C_BOX):
    s_, a_ = insert_from(b, "x", 0.16, 0.4, 1.2, hl=k == 0); st.update(s_); acts += a_
acts.append({"do": "highlight", "part": C_BOX, "t": [0.2, 1.9]})
steps.append({"id": "paso-7", "duration": 2.6, "camera": "lying", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "top", "qty": 1}, {"part": "csh", "qty": 1}, {"part": "cback", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.cam-holes"}]})
cam_holes_sino(steps[-1], model, node, "lib:ikea-119253", T)

# --- 8 dos espigas en las testas del zócalo
st = build(["plinth"], DONE); st["blanket"] = {"visible": True}; st["plinth"] = {"pos": [0, lie(T), 0.1], "rot": [-90, 0, 0]}
s_, a_ = drop_in(DW["plinth"], 0.5, gap=0.6); st.update(s_)
steps.append({"id": "paso-8", "duration": 2.4, "camera": "plinth", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-dw", "qty": 2}]})
sino(steps[-1], "ex-dw-long", "ex-dw-short", [0, 0, 0], 0.024, [-0.2, -0.6, -1])
DONE += DW["plinth"]

# --- 9 el zócalo, de canto en el extremo de abajo del lateral
st = build(["side-l", "plinth"] + C_BOX, DONE); st.update(BU_LYING)
s_, a_ = insert_from("plinth", "x", 0.16, 0.4, 1.2); st.update(s_)
steps.append({"id": "paso-9", "duration": 2.2, "camera": "lying", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "plinth", "qty": 1}]})

# --- 10 siete excéntricas del lado del lateral de abajo
CAMS_L = [i for b in ("top", "csh", "cback", "plinth") for i in CM[b] if f"cm-{b}-l" in i]
st = build(["side-l", "plinth"] + C_BOX, DONE); st.update(BU_LYING)
s_, a_ = cams_seq(CAMS_L, 0.4, [0.2, 0.3, 0.25], gap=0.4); st.update(s_)
steps.append({"id": "paso-10", "duration": 4.2, "camera": "lying", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-cam", "qty": 7}],
    "zoom": [{"in": "cm-plinth-l1", "at": [0, 0, 0], "radius": 0.03, "view": [-0.5, -0.6, -1]}]})
DONE += CAMS_L

# --- 11 el otro lateral, encima
FRAME = ["side-l", "plinth", "side-r"] + C_BOX
st = build(FRAME, DONE); st.update(BU_LYING)
s_, a_ = insert_from("side-r", "x", 0.2, 0.4, 1.4); st.update(s_)
steps.append({"id": "paso-11", "duration": 2.4, "camera": "lying", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "side-l", "qty": 1}]})

# --- 12 las siete excéntricas que faltan
CAMS_R = [i for b in ("top", "csh", "cback", "plinth") for i in CM[b] if f"cm-{b}-r" in i]
st = build(FRAME, DONE); st.update(BU_LYING)
s_, a_ = cams_seq(CAMS_R, 0.4, [0.2, 0.55, 0.25], gap=0.4); st.update(s_)
steps.append({"id": "paso-12", "duration": 4.2, "camera": "lying", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-cam", "qty": 7}]})
DONE += CAMS_R
BU_DONE = list(DONE)

# --- 13 de pie contra la pared: dos escuadras bajo la balda fija, dos tornillos cada una
BRS = kids("csh", "brs-")
st = build(FRAME, BU_DONE); st.update(BU_LYING); acts = [{"do": "lay", "part": "bu", "to": {"pos": [0, 0, 0], "rot": [0, 0, 0]}, "t": [0.3, 2.0]}, {"do": "hide", "part": "blanket", "t": [2.0, 2.1]}]
for k in range(2):
    s_, a_ = insert_from(f"brk-{k+1}", "y", -0.05, 2.4 + k * 1.6, 0.5); st.update(s_); acts += a_
    s_, a_ = screw_in([f"brs-{k+1}1", f"brs-{k+1}2"], 2.9 + k * 1.6, gap=0.5); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [r(BRK_X[0] + 0.15), r(BRK_Y - 0.12), -0.05], [2.4, None], tilt=180, size=0.16))
steps.append({"id": "paso-13", "duration": 6.4, "camera": "brk", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "show-brk", "qty": 2}, {"part": "show-sc", "qty": 4}],
    "zoom": [{"in": "brk-2", "at": [0, 0, 0.016], "radius": 0.045, "t": [4.0, 6.4], "view": [-0.3, 0.6, -1]}]})
BU_DONE += ids_of([n for n in brk_nodes])
BU_STAND = build(FRAME, BU_DONE)

# --- 14 placa en cada escuadra y tornillo de pared (no incluido)
st = dict(BU_STAND); acts = []
for k in range(2):
    a = 0.4 + k * 1.8
    s_, a_ = insert_from(f"pl-{k+1}", "z", 0.05, a, 0.5); st.update(s_); acts += a_
    p = find(f"ws-{k+1}")["pos"]
    st[f"ws-{k+1}"] = {"visible": True, "pos": [p[0], p[1], r(p[2] + 0.05)]}
    acts += [{"do": "move", "part": f"ws-{k+1}", "to": p, "t": [r(a + 0.6), r(a + 1.5)]},
             {"do": "screw", "part": f"ws-{k+1}", "axis": "y", "turns": 5, "t": [r(a + 0.6), r(a + 1.5)]},
             {"do": "highlight", "part": f"ws-{k+1}", "t": [r(a + 0.5), r(a + 1.6)]}]
acts.append(tool("screwdriver-flat", [r(BRK_X[0] + 0.22), r(BRK_Y - 0.05), 0.02], [0.9, None], tilt=60, size=0.16))
steps.append({"id": "paso-14", "duration": 4.4, "camera": "wall-br", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "show-pl", "qty": 2}],
    "notes": [{"type": "warning", "text": "notes.wall-fix"}, {"type": "warning", "text": "notes.wall-screws"}]})

# --- 15 la tapa encaja en cada escuadra
st = dict(BU_STAND); st.update(vis(["pl-1", "pl-2", "ws-1", "ws-2"])); acts = []
for k in range(2):
    s_, a_ = insert_from(f"cov-{k+1}", "z", 0.05, 0.4 + k * 0.9, 0.6); st.update(s_); acts += a_
steps.append({"id": "paso-15", "duration": 2.4, "camera": "wall-br", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "show-cov", "qty": 2}]})
WALL_DONE = ids_of(WALL_HW)
BU_FIX = dict(BU_STAND); BU_FIX.update(vis(WALL_DONE))

# ================= módulo con ruedas (bolsa 2) =================
MDW = {b: kids(b, "dw-") for b in ("ml", "mr", "msh", "bsh", "rail")}
MCM = {b: kids(b, "cm-") for b in ("msh", "bsh", "rail", "ml", "mr")}
MBO = {s: kids(f"m{s}", "mbo-") for s in ("l", "r")}
MU_ONLY = {"bu": {"visible": False}}

def mside_lying(s, x, z):
    sx = -1 if s == "l" else 1
    return {f"m{s}": {"pos": [x, lie(T), z], "rot": [0, 0, 90 if sx < 0 else -90]}}

# --- 16 diez espigas: dos en el canto de arriba de un lateral y cuatro en cada balda fija
st = build(["ml", "msh", "bsh"], extra=MU_ONLY); st["blanket"] = {"visible": True}; st["mu"] = {"pos": [0, 0, 0]}
st.update(mside_lying("l", 0.0, -0.45)); st.update({"msh": {"pos": [0, lie(T), 0.0]}, "bsh": {"pos": [0, lie(T), 0.4]}})
acts = []; t0 = 0.4
for b in ("ml", "msh", "bsh"):
    s_, a_ = drop_in(MDW[b], t0, gap=0.15); st.update(s_); acts += a_
    t0 += len(MDW[b]) * 0.15 + 0.5
steps.append({"id": "paso-16", "duration": r(t0 + 0.6), "camera": "m-flat", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-dw", "qty": 10}],
    "notes": [{"type": "info", "text": "notes.long-dowels"}]})
sino(steps[-1], "ex-dw-long", "ex-dw-short", [0, 0, 0], 0.024, [-0.2, -0.6, -1])
MDONE = MDW["ml"] + MDW["msh"] + MDW["bsh"]

# --- 17 cinco pernos en ese lateral
st = build(["ml"], MDONE, MU_ONLY); st["blanket"] = {"visible": True}; st["mu"] = {"pos": [0, 0, 0]}; st.update(mside_lying("l", 0.0, 0.0))
s_, a_ = screw_in(MBO["l"], 0.4, gap=0.4); st.update(s_)
a_.append(tool("screwdriver-cross", [0.3, 0.18, -0.05], [0.3, None], tilt=-20))
steps.append({"id": "paso-17", "duration": 3.4, "camera": "m-side", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-bolt", "qty": 5}]})
MDONE += MBO["l"]

# --- 18 las dos baldas fijas, de canto sobre el lateral tumbado
st = build(["ml", "msh", "bsh"], MDONE, MU_ONLY); st.update(MU_LYING); acts = []
for k, b in enumerate(("msh", "bsh")):
    s_, a_ = insert_from(b, "x", 0.16, 0.4 + k * 0.8, 1.1); st.update(s_); acts += a_
steps.append({"id": "paso-18", "duration": 2.8, "camera": "m-lying", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "msh", "qty": 1}, {"part": "bsh", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.cam-holes"}]})

# --- 19 cuatro espigas cortas en el travesaño de las ruedas
st = build(["rail"], MDONE, MU_ONLY); st["blanket"] = {"visible": True}; st["mu"] = {"pos": [0, 0, 0]}; st["rail"] = {"pos": [0, lie(T), 0.1], "rot": [-90, 0, 0]}
s_, a_ = drop_in(MDW["rail"], 0.5, gap=0.3); st.update(s_)
steps.append({"id": "paso-19", "duration": 2.6, "camera": "rail", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-dws", "qty": 4}],
    "notes": [{"type": "info", "text": "notes.short-dowels"}]})
sino(steps[-1], "ex-dw-short", "ex-dw-long", [0, 0, 0], 0.024, [-0.2, -0.6, -1])
MDONE += MDW["rail"]

# --- 20 una rueda con freno en cada extremo del travesaño, con dos tornillos y la llave Allen
CAST = ["cast-1", "cast-2"]; CS = kids("rail", "cs-")
st = build(["rail"], MDONE, MU_ONLY); st["blanket"] = {"visible": True}; st["mu"] = {"pos": [0, 0, 0]}; st["rail"] = {"pos": [0, r(H_RL / 2 + 0.002 + 0.06), 0.1], "rot": [0, 0, 0]}
acts = []
for k, c in enumerate(CAST):
    s_, a_ = insert_from(c, "z", 0.06, 0.4 + k * 1.6, 0.5); st.update(s_); acts += a_
    s_, a_ = screw_in(CS[k * 2:k * 2 + 2], 1.0 + k * 1.6, gap=0.4, turns=5); st.update(s_); acts += a_
acts.append(tool("allen", [0.0, 0.16, 0.3], [0.9, None], tilt=-30))
steps.append({"id": "paso-20", "duration": 4.4, "camera": "rail-up", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-cast", "qty": 2}, {"part": "show-m6", "qty": 4}, {"part": "show-key", "qty": 1}],
    "zoom": [{"in": "cast-2", "at": [0, -0.01, 0.02], "radius": 0.05, "t": [2.0, 4.4], "view": [-0.6, -0.3, -1]}]})
MDONE += CAST + CS

# --- 21 el travesaño con las ruedas entra en el extremo de abajo del lateral
st = build(["ml", "msh", "bsh", "rail"], MDONE, MU_ONLY); st.update(MU_LYING)
s_, a_ = insert_from("rail", "x", 0.16, 0.4, 1.2); st.update(s_)
steps.append({"id": "paso-21", "duration": 2.4, "camera": "m-lying", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "rail", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.brake-out"}]})

# --- 22 cinco excéntricas del lado del lateral de abajo
MCAMS_L = [i for b in ("msh", "bsh", "rail") for i in MCM[b] if f"cm-{b}-l" in i]
st = build(["ml", "msh", "bsh", "rail"], MDONE, MU_ONLY); st.update(MU_LYING)
s_, a_ = cams_seq(MCAMS_L, 0.4, [0.0, 0.25, 0.3], gap=0.45); st.update(s_)
steps.append({"id": "paso-22", "duration": 3.6, "camera": "m-lying", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-cam", "qty": 5}]})
MDONE += MCAMS_L

# --- 23 dos espigas en el canto de arriba del otro lateral
st = build(["mr"], MDONE, MU_ONLY); st["blanket"] = {"visible": True}; st["mu"] = {"pos": [0, 0, 0]}; st.update(mside_lying("r", 0.0, 0.0))
s_, a_ = drop_in(MDW["mr"], 0.5, gap=0.5); st.update(s_)
steps.append({"id": "paso-23", "duration": 2.2, "camera": "m-side", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-dw", "qty": 2}]})
MDONE += MDW["mr"]

# --- 24 cinco pernos en ese lateral
st = build(["mr"], MDONE, MU_ONLY); st["blanket"] = {"visible": True}; st["mu"] = {"pos": [0, 0, 0]}; st.update(mside_lying("r", 0.0, 0.0))
s_, a_ = screw_in(MBO["r"], 0.4, gap=0.4); st.update(s_)
a_.append(tool("screwdriver-cross", [0.3, 0.18, -0.05], [0.3, None], tilt=-20))
steps.append({"id": "paso-24", "duration": 3.4, "camera": "m-side", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-bolt", "qty": 5}]})
MDONE += MBO["r"]

# --- 25 el otro lateral, encima
MFRAME = ["ml", "msh", "bsh", "rail", "mr"]
st = build(MFRAME, MDONE, MU_ONLY); st.update(MU_LYING)
s_, a_ = insert_from("mr", "x", 0.2, 0.4, 1.4); st.update(s_)
steps.append({"id": "paso-25", "duration": 2.4, "camera": "m-lying", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "ml", "qty": 1}]})

# --- 26 las cinco excéntricas que faltan
MCAMS_R = [i for b in ("msh", "bsh", "rail") for i in MCM[b] if f"cm-{b}-r" in i]
st = build(MFRAME, MDONE, MU_ONLY); st.update(MU_LYING)
s_, a_ = cams_seq(MCAMS_R, 0.4, [0.0, 0.95, 0.3], gap=0.45); st.update(s_)
steps.append({"id": "paso-26", "duration": 3.6, "camera": "m-lying", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-cam", "qty": 5}]})
MDONE += MCAMS_R

# --- 27 boca abajo: la trasera entra por las ranuras de los laterales hasta el tope
st = build(MFRAME + ["mback"], MDONE, MU_ONLY); st.update(MU_LYING); acts = [{"do": "lay", "part": "mu", "to": MU_FRONT["mu"], "t": [0.3, 1.8]}]
s_, a_ = insert_from("mback", "y", -0.75, 2.2, 1.8); st.update(s_); acts += a_
st["mback"]["visible"] = False; acts.append({"do": "show", "part": "mback", "scale": 1, "t": [2.0, 2.2]})
steps.append({"id": "paso-27", "duration": 4.6, "camera": "m-front", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "mback", "qty": 1}],
    "notes": [{"type": "info", "text": "notes.back-stop"}]})
MFR = MFRAME + ["mback"]

# --- 28 dos ruedas fijas atrás, con dos tornillos cada una
st = build(MFR, MDONE, MU_ONLY); st.update(MU_FRONT); acts = []
for k, s in enumerate("lr"):
    s_, a_ = insert_from(f"fw-{s}", "z", -0.06, 0.4 + k * 1.8, 0.5); st.update(s_); acts += a_
    s_, a_ = screw_in([f"fws-{s}1", f"fws-{s}2"], 1.0 + k * 1.8, gap=0.5); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0.0, 0.5, 0.2], [0.9, None], tilt=-20))
steps.append({"id": "paso-28", "duration": 4.6, "camera": "m-front", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-fw", "qty": 2}, {"part": "show-sc", "qty": 4}],
    "zoom": [{"in": "fw-r", "at": [0.01, -0.03, 0], "radius": 0.05, "t": [2.2, 4.6], "view": [-0.4, -1, 0.5]}]})
MDONE += ids_of(FW)

# --- 29 doce tacos con su pasador a través de la trasera
st = build(MFR, MDONE, MU_ONLY); st.update(MU_FRONT); acts = []
for k, (pl, pg) in enumerate(zip(ids_of(PLUGS), ids_of(PEGS))):
    s_, a_ = insert_from(pl, "z", -0.05, 0.4 + k * 0.12, 0.35, hl=False); st.update(s_); acts += a_
    s_, a_ = insert_from(pg, "z", -0.05, 2.4 + k * 0.12, 0.35, hl=False); st.update(s_); acts += a_
acts.append({"do": "highlight", "part": ids_of(PLUGS + PEGS), "t": [0.3, 4.4]})
steps.append({"id": "paso-29", "duration": 4.8, "camera": "m-front", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-plug", "qty": 12}, {"part": "show-peg", "qty": 12}],
    "zoom": [{"in": "plug-3", "at": [0, -0.002, 0], "radius": 0.06, "t": [1.0, 4.8], "view": [-0.3, -1, 0.25]}]})
MDONE += ids_of(PLUGS + PEGS)

# --- 30 el brazo con la rueda giratoria, detrás del travesaño, con cuatro tornillos
AS = kids("rail", "as-")
st = build(MFR, MDONE, MU_ONLY); st.update(MU_FRONT); acts = []
s_, a_ = insert_from("arm", "z", -0.05, 0.4, 0.7); st.update(s_); acts += a_
s_, a_ = screw_in(AS, 1.3, gap=0.4); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0.15, 0.45, 0.3], [1.2, None], tilt=-20))
steps.append({"id": "paso-30", "duration": 3.8, "camera": "m-bottom", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-arm", "qty": 1}, {"part": "show-sc", "qty": 4}],
    "zoom": [{"in": "arm", "at": [0, -0.005, -0.015], "radius": 0.04, "t": [1.2, 3.8], "view": [0.5, -0.6, 1]}]})
MDONE += ["arm"] + AS

# ================= mesa =================
RP = ["rp-1", "rp-2"]; RPS = kids("tpiv", "rps-")
HGB = kids("tpiv", "hg-"); HSB = kids("tpiv", "hs-"); HGF = kids("table", "hg-"); HSF = kids("table", "hs-")
TB_ONLY = {"bu": {"visible": False}, "mu": {"visible": False}}

# --- 31 dos placas con rodillo en las esquinas de atrás del tablero trasero (boca abajo)
st = build(["tr"], extra=TB_ONLY); st.update(TB_FLAT); acts = []
for k, p in enumerate(RP):
    s_, a_ = insert_from(p, "y", -0.05, 0.4 + k * 2.0, 0.5); st.update(s_); acts += a_
    s_, a_ = screw_in(RPS[k * 4:k * 4 + 4], 1.0 + k * 2.0, gap=0.3); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0.0, 0.25, -0.3], [0.9, None], tilt=-20))
steps.append({"id": "paso-31", "duration": 4.8, "camera": "t-flat", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "tr", "qty": 1}, {"part": "show-rp", "qty": 2}, {"part": "show-sc", "qty": 8}],
    "zoom": [{"in": "rp-2", "at": [0.02, -0.01, 0], "radius": 0.045, "t": [2.4, 4.8], "view": [1, -0.6, 0.4]}],
    "notes": [{"type": "info", "text": "notes.plate-edge"}]})
TDONE = RP + RPS

# --- 32 el tablero delantero, junto al trasero
st = build(["tr", "tf"], TDONE, TB_ONLY); st.update(TB_FLAT)
s_, a_ = insert_from("tf", "z", 0.25, 0.4, 1.2); st.update(s_)
steps.append({"id": "paso-32", "duration": 2.2, "camera": "t-flat", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "tf", "qty": 1}]})

# --- 33 dos bisagras sobre la junta, con ocho tornillos cada una
st = build(["tr", "tf"], TDONE, TB_ONLY); st.update(TB_FLAT); acts = []
for k in range(2):
    a = 0.4 + k * 3.2
    for h in (HGF[k], HGB[k]):
        s_, a_ = insert_from(h, "y", -0.05, a, 0.5, hl=h == HGF[k]); st.update(s_); acts += a_
    s_, a_ = screw_in(HSF[k * 4:k * 4 + 4] + HSB[k * 4:k * 4 + 4], a + 0.7, gap=0.28); st.update(s_); acts += a_
acts.append(tool("screwdriver-cross", [0.0, 0.25, 0.3], [1.0, None], tilt=-20))
steps.append({"id": "paso-33", "duration": 7.6, "camera": "t-flat", "use": ["bare"], "state": st, "actions": acts,
    "parts": [{"part": "show-hg", "qty": 2}, {"part": "show-sc", "qty": 16}],
    "zoom": [{"in": "hg-2f", "at": [0, 0.003, 0], "radius": 0.055, "t": [3.6, 7.6], "view": [0.3, -1, 0.5]}]})
TDONE += HGF + HGB + HSF + HSB

# --- 34 cuatro pernos en el tablero delantero (bajo él irá el módulo)
st = build(["tr", "tf"], TDONE, TB_ONLY); st.update(TB_FLAT)
s_, a_ = screw_in(ids_of(TF_BOLTS), 0.4, gap=0.4); st.update(s_)
a_.append(tool("screwdriver-cross", [0.2, 0.2, 0.5], [0.3, None], tilt=-20))
steps.append({"id": "paso-34", "duration": 3.0, "camera": "t-flat", "use": ["bare"], "state": st, "actions": a_,
    "parts": [{"part": "show-bolt", "qty": 4}],
    "notes": [{"type": "warning", "text": "notes.hinge-fingers"}]})
TDONE += ids_of(TF_BOLTS)

# ================= todo junto =================
ALL_DONE = BU_DONE + WALL_DONE + MDONE + TDONE
TB_OPEN = {"table": {"pos": [0, YHA, HZ_OPEN], "rot": [0, 0, 0]}}
LIFT = 0.05

# --- 35 la mesa entra en la librería: los rodillos de las placas en la guía curva de cada lateral
st = dict(BU_FIX); st.update(build(FRAME + TB_BOARDS, ALL_DONE, {"mu": {"visible": False}})); st.update(vis(WALL_DONE))
st["table"] = {"pos": [0, r(YHA + 0.35), r(HZ_OPEN + 0.55)], "rot": [0, 0, 0]}
acts = [{"do": "move", "part": "table", "to": [0, YHA, HZ_OPEN], "t": [0.4, 2.6], "ease": "inOut"},
        {"do": "highlight", "part": RP, "t": [1.6, 3.6]}]
steps.append({"id": "paso-35", "duration": 4.2, "camera": "rollers", "use": ["bare", "wall"], "state": st, "actions": acts,
    "parts": [{"part": "tr", "qty": 1}],
    "zoom": [{"in": "rp-1", "at": [0.034, -0.018, 0], "radius": 0.05, "t": [2.4, 4.2], "view": [-1, 0.45, -0.5]}]})

# --- 36 el módulo rueda hasta debajo de la mesa y la mesa baja sobre él
st = build(FRAME + TB_BOARDS + MFR, ALL_DONE); st.update(vis(WALL_DONE))
st["mu"] = {"pos": [0.0, 0, r(ZM_OPEN + 0.7)], "rot": [0, 0, 0], "visible": True}
acts = [{"do": "move", "part": "table", "to": [0, r(YHA + LIFT), HZ_OPEN], "t": [0.3, 0.9]}, {"do": "move", "part": "mu", "to": [0, 0, ZM_OPEN], "t": [1.0, 2.8], "ease": "inOut"},         {"do": "move", "part": "table", "to": [0, YHA, HZ_OPEN], "t": [3.0, 3.8]}, {"do": "highlight", "part": ["tf"], "t": [2.8, 4.1]}]
steps.append({"id": "paso-36", "duration": 4.6, "camera": "open", "use": ["bare", "wall"], "state": st, "actions": acts,
    "zoom": [{"in": "tbo-r1", "at": [0, -0.02, 0], "radius": 0.05, "t": [2.6, 3.4], "view": [-0.6, -0.5, -1]}]})

# --- 37 las cuatro excéntricas de arriba de los laterales del módulo
TOP_CAMS = kids("ml", "cm-") + kids("mr", "cm-")
st = build(FRAME + TB_BOARDS + MFR, [i for i in ALL_DONE if i not in TOP_CAMS]); st.update(vis(WALL_DONE))
s_, a_ = cams_seq(TOP_CAMS, 0.4, [0.5, 0.75, 0.95], gap=0.5); st.update(s_)
steps.append({"id": "paso-37", "duration": 3.4, "camera": "top-cams", "use": ["bare", "wall"], "state": st, "actions": a_,
    "parts": [{"part": "show-cam", "qty": 4}],
    "zoom": [{"in": "cm-mr-1", "at": [0, 0, 0], "radius": 0.03, "view": [1, -0.3, -0.5]}]})
END = build(FRAME + TB_BOARDS + MFR, ALL_DONE); END.update(vis(WALL_DONE))

# --- recoger y sacar la mesa: los rodillos bajan por la guía y el tablero trasero queda colgando detrás del módulo
def fold_frames(n=10):
    fr = []
    for i in range(n + 1):
        a = -90 * i / n; ar = math.radians(a)
        dz, dy = ROLL
        yr = YHA + dy * math.cos(ar) - dz * math.sin(ar)
        ct = max(-1, min(1, (yr - GB[1]) / (GA[1] - GB[1])))
        zg = GA[0] - (GA[0] - GB[0]) * math.sin(math.acos(ct))
        hz = zg - (dy * math.sin(ar) + dz * math.cos(ar))
        fr.append((r(a), r(hz)))
    return fr
FR = fold_frames()
acts, t = [], 0.6
seg = 0.35
def go(frames, t):
    out = []
    for (a0, z0), (a1, z1) in zip(frames, frames[1:]):
        out += [{"do": "rotate", "part": "tpiv", "axis": "x", "from": a0, "to": a1, "t": [r(t), r(t + seg)], "ease": "linear"},
                {"do": "move", "part": "table", "to": [0, YHA, z1], "t": [r(t), r(t + seg)], "ease": "linear"},
                {"do": "move", "part": "mu", "to": [0, 0, r(z1 + DM / 2)], "t": [r(t), r(t + seg)], "ease": "linear"}]
        t += seg
    return out, t
a_, t = go(FR, t); acts += a_
acts.append({"do": "highlight", "part": ["tr"], "t": [0.4, r(t)]})
t += 1.2
a_, t = go(FR[::-1], t); acts += a_
steps.append({"id": "cerrar", "duration": r(t + 1.2), "camera": "fold", "use": ["bare", "wall"], "state": dict(END), "actions": acts})

steps.append({"id": "fin", "duration": 14, "camera": "done", "use": ["bare", "wall"], "state": dict(END), "actions": []})

product = {
    "id": "ikea-00579755", "added": "2026-12-13T23:43:37Z", "brand": "IKEA", "name": "BILLY", "reference": "00579755", "category": "storage",
    "media": {"photo": "photo.webp", "dimensions": "dimensions.webp"},
    "officialUrl": "https://www.ikea.com/es/es/p/billy-libreria-con-mesa-plegable-blanco-00579755/",
    # la librería fija es una BILLY de 80 × 28: el altillo de 80 × 28 va encima
    "related": ["80525278"],
    "manual": "AA-2568861-4",
    "dimensions": {"width_cm": 80, "depth_cm": 33, "height_cm": 106},
    "assembly": {"people": 2, "wallFix": True, "tools": ["tools.screwdriver-flat", "tools.screwdriver"], "difficulty": 4},
    "model": model,
    "cameras": {
        "parts": {"pos": [0.2, 4.6, 3.9], "target": [0.1, 0, 0.3]},
        "c-flat": {"pos": [0.0, 2.0, 1.9], "target": [-0.1, 0, 0.0]},
        "c-box": {"pos": [1.2, 1.1, 1.6], "target": [0, 0.15, -0.05]},
        "c-people": {"pos": [1.6, 1.8, 3.2], "target": [0, 0.45, 0]},
        "sides": {"pos": [0.0, 2.4, 1.9], "target": [0, 0, 0.05]},
        "lying": {"pos": [1.6, 1.9, 2.2], "target": [0, 0.3, 0]},
        "plinth": {"pos": [0.3, 0.9, 1.0], "target": [0, 0, 0.1]},
        "brk": {"pos": [1.3, 0.6, 2.0], "target": [0, 0.65, -0.05]},
        "wall-br": {"pos": [0.6, 0.55, 0.9], "target": [0, 0.76, -0.12]},
        "m-flat": {"pos": [0.0, 1.9, 1.7], "target": [0, 0, 0.0]},
        "m-side": {"pos": [0.0, 1.5, 1.3], "target": [0, 0, 0]},
        "m-lying": {"pos": [1.3, 1.5, 1.7], "target": [0, 0.25, 0]},
        "rail": {"pos": [0.3, 0.8, 0.9], "target": [0, 0, 0.1]},
        "rail-up": {"pos": [0.5, 0.5, 0.9], "target": [0, 0.06, 0.1]},
        "m-front": {"pos": [1.2, 1.4, -1.0], "target": [0, 0.15, 0.3]},
        "m-bottom": {"pos": [0.5, 0.6, -1.0], "target": [0, 0.12, 0.15]},
        "t-flat": {"pos": [0.9, 1.4, 1.5], "target": [0, 0, 0.0]},
        "rollers": {"pos": [1.4, 1.3, 1.9], "target": [0, 0.6, 0.25]},
        "open": {"pos": [2.0, 1.5, 2.4], "target": [0, 0.5, 0.35]},
        "top-cams": {"pos": [1.7, 1.4, 2.3], "target": [0, 0.6, 0.6]},
        "fold": {"pos": [2.4, 1.3, 1.6], "target": [0, 0.45, 0.25]},
        "done": {"pos": [2.2, 1.5, 2.8], "target": [0, 0.5, 0.35], "autoRotate": 12},
    },
    "states": states,
    "steps": steps,
}
widen(product["cameras"], ["c-people"])
wall_screw_sino(product["steps"], model, node)
fit_tools(product["steps"])
out = json.dumps(product, ensure_ascii=False, indent=2)
out = re.sub(r'\[\s+([-\d.,\s]+?)\s+\]', lambda m: '[' + ', '.join(x.strip() for x in m.group(1).split(',')) + ']', out)
open(sys.argv[1], 'w').write(out + '\n')
