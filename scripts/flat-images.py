"""
Prepara las ilustraciones planas (generadas con Gemini, ver docs/ilustraciones-prompts.md) para la web:
quita el fondo blanco (solo el que toca el borde: el relleno blanco de la pieza se queda), borra manchas
sueltas (marca de agua), lleva el naranja de las personas al exacto de la interfaz (#EB6B47), recorta, escala y
guarda en WebP con transparencia en public/flat/. Los avisos (warn-*) son escenas: conservan el fondo blanco
y el cuadrado, solo se ajusta el naranja y se escalan.

Uso: python3 scripts/flat-images.py <carpeta con los PNG originales>
Los originales se llaman como el archivo de salida (tool-hammer.png, person-lift.png, warn-wall-ok.png…).
Requiere numpy, scipy y Pillow.
"""
import json, sys
from pathlib import Path
import numpy as np
from PIL import Image
from scipy import ndimage

OUT = Path(__file__).resolve().parent.parent / "public" / "flat"
SIZE = {"tool": 512, "person": 768, "warn": 640}   # lado mayor (herramientas, avisos) o alto (personas), en px
ORANGE = np.array((235, 107, 71), np.float32)   # #EB6B47, el naranja de «ahora» de la interfaz

def orange(rgb):
    """las siluetas salen de Gemini en naranjas parecidos pero no iguales: lleva al naranja exacto los píxeles
    naranjas (R − B alto), mezclando en proporción en los bordes con el negro o el blanco para conservar el suavizado"""
    c = rgb[..., 0] - rgb[..., 2]
    ref = np.median(c[c > 120]) if (c > 120).any() else 200.0
    w = np.clip((c / ref - 0.25) / 0.6, 0, 1)[..., None]
    return rgb * (1 - w) + ORANGE * w


def process(src: Path):
    name = src.stem
    rgb = np.asarray(Image.open(src).convert("RGB")).astype(np.float32)
    if name.startswith("warn-"):   # escena completa sobre blanco: solo naranja exacto, blancos limpios y escala
        rgb = orange(np.where(rgb.min(axis=2)[..., None] > 240, 255, rgb))
        im = Image.fromarray(np.clip(rgb, 0, 255).astype(np.uint8), "RGB")
        if im.size[0] > SIZE["warn"]: im = im.resize((SIZE["warn"], round(im.size[1] * SIZE["warn"] / im.size[0])), Image.LANCZOS)
        im.save(OUT / f"{name}.webp", "WEBP", quality=88, method=6)
        return name, {"w": im.size[0], "h": im.size[1]}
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
    if name.startswith("person-"): rgb = orange(rgb)   # naranja exacto de la interfaz
    ys, xs = np.nonzero(fg)
    pad = 6
    y0, y1 = max(0, ys.min() - pad), min(fg.shape[0], ys.max() + pad + 1)
    x0, x1 = max(0, xs.min() - pad), min(fg.shape[1], xs.max() + pad + 1)
    rgba = np.dstack([np.clip(rgb, 0, 255), alpha[..., None] * 255]).astype(np.uint8)[y0:y1, x0:x1]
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
