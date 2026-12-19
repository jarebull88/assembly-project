"""Pasa a WebP las imágenes de products/*/media/ y parked/*/media/ (fotos y planos) y cambia sus nombres en los
generadores (scripts/products/*.py) y en los product.json. Idempotente: solo toca los .png/.jpg/.jpeg que queden.

    python3 scripts/compress-media.py          # convierte y renombra
    python3 scripts/compress-media.py --dry    # solo cuenta lo que ahorraría

Fotos: WebP con pérdida (calidad 80), lado mayor como mucho 1000 px. Planos de medidas (dimensions*): calidad 88, que
deja el texto limpio. Los productos nuevos: guardar ya en WebP o pasar este script al añadirlos.
"""
import glob, io, os, re, sys
from pathlib import Path
from PIL import Image

ROOT = Path(__file__).resolve().parent.parent
DRY = "--dry" in sys.argv
MAX = 1000

files = sorted(f for d in ("products", "parked") for f in glob.glob(str(ROOT / d / "*" / "media" / "*"))
               if f.lower().endswith((".png", ".jpg", ".jpeg")))
before = after = 0
renames = {}
for f in files:
    im = Image.open(f)
    if im.mode in ("RGBA", "LA", "P") and ("transparency" in im.info or im.mode != "P"):
        im = im.convert("RGBA")
        bg = Image.new("RGBA", im.size, (255, 255, 255, 255)); bg.alpha_composite(im); im = bg
    im = im.convert("RGB")
    if max(im.size) > MAX: im.thumbnail((MAX, MAX), Image.LANCZOS)
    name = Path(f).name
    q = 88 if name.startswith("dimensions") else 80
    buf = io.BytesIO(); im.save(buf, "WEBP", quality=q, method=6)
    out = Path(f).with_suffix(".webp")
    before += os.path.getsize(f); after += buf.tell()
    renames[name] = out.name
    if not DRY:
        out.write_bytes(buf.getvalue()); os.remove(f)

print(f"{len(files)} imágenes: {before / 1e6:.2f} MB → {after / 1e6:.2f} MB")
if DRY or not renames: sys.exit(0)

# nombres en los generadores y en los product.json (solo cadenas "nombre.ext" exactas de media)
pat = re.compile(r'"([A-Za-z0-9_-]+\.(?:png|jpe?g))"')
targets = glob.glob(str(ROOT / "scripts" / "products" / "*.py")) + glob.glob(str(ROOT / "products" / "*" / "product.json")) + glob.glob(str(ROOT / "parked" / "*" / "product.json"))
for t in targets:
    s = Path(t).read_text()
    n = pat.sub(lambda m: f'"{renames.get(m.group(1), m.group(1))}"', s)
    if n != s: Path(t).write_text(n)
