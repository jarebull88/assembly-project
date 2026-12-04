"""
Prepara las ilustraciones planas (generadas con Gemini, ver docs/ilustraciones-prompts.md) para la web:
quita el fondo blanco (solo el que toca el borde: el relleno blanco de la pieza se queda), borra manchas
sueltas (marca de agua), iguala el gris de las personas al de las herramientas, recorta, escala y guarda en WebP con transparencia en public/flat/.

Uso: python3 scripts/flat-images.py <carpeta con los PNG originales>
Los originales se llaman como el archivo de salida (tool-hammer.png, person-lift.png…).
Requiere numpy, scipy y Pillow.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(__file__).resolve().parent.parent / "public" / "flat"
SIZE = {"tool": 512, "person": 768}   # lado mayor (herramientas) o alto (personas), en px
INK, GREY, WHITE = (29, 27, 24), (205, 199, 187), (255, 255, 255)   # tinta, gris cálido de las herramientas, blanco

def retone(rgb):
    """lleva el gris de la imagen (el más frecuente entre los medios tonos) al gris cálido de las herramientas,
    y el negro a la tinta, interpolando por luminancia para conservar el suavizado de los bordes"""
    L = rgb.mean(axis=2)
    mid = L[(L > 80) & (L < 235)]
    if mid.size == 0: return rgb
    g = float(np.bincount(mid.astype(int)).argmax())
    xs, out = [0, 35, g, 245, 256], np.empty_like(rgb)
    for c in range(3):
        out[..., c] = np.interp(L, xs, [INK[c], INK[c], GREY[c], WHITE[c], WHITE[c]])
    return out


def process(src: Path):
    name = src.stem
    rgb = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    lo = rgb.min(axis=2)
    white = lo > 228
    lab, _ = ndimage.label(white)
    border = set(np.unique(np.concatenate([lab[0], lab[-1], lab[:, 0], lab[:, -1]]))) - {0}
    bg = np.isin(lab, list(border))
    fg = ~bg
    # solo la figura principal (fuera marcas de agua y motas)
    flab, n = ndimage.label(fg)
    if n > 1:
        sizes = ndimage.sum(fg, flab, range(1, n + 1))
        keep = [i + 1 for i, s in enumerate(sizes) if s > sizes.max() * 0.02]
        fg = np.isin(flab, keep)
    # borde suave de 1 px
    alpha = ndimage.gaussian_filter(fg.astype(np.float32), 0.6)
    alpha = np.clip(alpha * 1.6, 0, 1) * (ndimage.binary_dilation(fg, iterations=1))
    # blancos limpios y grises tal cual
    rgb = np.where(lo[..., None] > 240, 255, rgb)
    if name.startswith("person-"): rgb = retone(rgb)   # mismo gris que las herramientas
    ys, xs = np.nonzero(fg)
    pad = 6
    y0, y1 = max(0, ys.min() - pad), min(fg.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(fg.shape[1], xs.max() + pad + 1)
    rgba = np.dstack([rgb, alpha[..., None] * 255]).astype(np.uint8)[y0:y1, x0:x1]
    im = Image.fromarray(rgba, "RGBA")
    kind = name.split("-")[0]
    w, h = im.size
    k = SIZE[kind] / (h if kind == "person" else max(w, h))
    if k < 1: im = im.resize((round(w * k), round(h * k)), Image.LANCZOS)
    im.save(OUT / f"{name}.webp", "WEBP", quality=90, method=6)
    return name, {"w": im.size[0], "h": im.size[1]}

if __name__ == "__main__":
    OUT.mkdir(parents=True, exist_ok=True)
    meta = dict(process(p) for p in sorted(Path(sys.argv[1]).glob("*.png")))
    for k, v in meta.items(): print(k, v, f"{(OUT / (k + '.webp')).stat().st_size // 1024} KB")
