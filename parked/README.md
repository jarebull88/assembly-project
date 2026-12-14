# Aparcado

Productos que **no se publican** hasta que Jorge los autorice. Esta carpeta no la lee la web, ni `validate`, ni el build: lo que está aquí no aparece en la vista previa ni en la web pública.

- `ikea-80458207/` — PAX estructura 100x58x236 (acabados 60458208, 00458206, 20458205). Jorge no está conforme todavía (dic. 2026). Su generador sigue en `scripts/products/ikea-80458207.py` y sus herrajes en la biblioteca (`library/parts/ikea-pax.ts`).
- `ikea-00579755/` — BILLY librería con mesa plegable 80x33/112x106. Jorge pidió dejarla aparcada (dic. 2026). Ya estuvo en la vista previa, pero nunca en `production`. Su generador está en `scripts/products/ikea-00579755.py` y sus herrajes en `library/parts/ikea-billy-mesa.ts`; dudas en su `NOTAS.md`.

## Trabajar en un producto aparcado

Regenerar y revisar sin publicarlo: `python3 scripts/products/ikea-80458207.py parked/ikea-80458207/product.json` (el generador recibe la ruta de salida). Para verlo en la web mientras se mejora, copiar la carpeta a `products/` solo en una rama de trabajo, **nunca** a `main` ni a `production`.

## Publicarlo (solo cuando Jorge lo autorice)

`git mv parked/ikea-80458207 products/ikea-80458207`, `npm run validate && npm test && npm run build`, fusionar a `main` y a `production`, y actualizar `CLAUDE.md`.
