"""
Ilustraciones planas (acción "tool"): herramientas y personas dibujadas como en el manual que aparecen
flotando cuando toca usarlas; la pieza hace el gesto sola. Común a los generadores de productos.
"""
R4 = lambda v: round(v, 4)

def tool(icon, at, t, in_=None, **kw):
    """herramienta flotando en `at` durante `t` ([t0, t1]; t1 None = hasta el final del paso)"""
    a = {"do": "tool", "icon": icon, "at": [R4(v) for v in at], "t": [R4(t[0]), None if t[1] is None else R4(t[1])]}
    if in_: a["in"] = in_
    a.update({k: v for k, v in kw.items() if v is not None})
    return a

# postura de cada momento: levantar desde el suelo (en cuclillas), llevar entre dos, empujar para
# inclinar o tumbar, y sujetar en alto contra la pared (public/flat/person-<pose>.webp)
POSES = {"up": "lift", "hz": "tilt", "h": "carry", "q": "carry", "hold": "wall"}

def people(x0, x1, z, hand, t0, t1=None, reach=0.42, pose=None):
    """dos personas de pie en los costados x0 (izquierda) y x1 (derecha), con las manos a `hand` metros"""
    h = max(0.3, min(1.25, hand / 1.7))
    return [tool("person", [x0 - reach, 0, z], [t0, t1], hand=R4(h), pose=pose),
            tool("person", [x1 + reach, 0, z], [t0, t1], hand=R4(h), pose=pose, flip=True)]

def fit_tools(steps):
    """las ilustraciones sin final duran hasta el final de su paso"""
    for s in steps:
        for a in s.get("actions", []):
            if a.get("do") == "tool" and a["t"][1] is None:
                a["t"][1] = s["duration"]

def widen(cameras, names, k=1.25):
    """aleja la cámara de los pasos con personas para que se vean enteras"""
    for n in names:
        c = cameras.get(n)
        if not c: continue
        c["pos"] = [R4(t + (p - t) * k) for p, t in zip(c["pos"], c["target"])]
