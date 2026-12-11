# KALLAX estantería 112x147: notas de trabajo

- **Nombre:** KALLAX · **Subtítulo (es):** Estantería, blanco, 112x147 cm (3 columnas × 4 filas)
- **Referencia:** 10409932 (104.099.32) · **Manual:** AA-2702658-1 (32 páginas; el PDF se borra al terminar)
- **Acabados con la misma guía (`variants`):** blanco 10409932 (principal), efecto roble tinte blanco 40409935, marrón efecto nogal 60653323 y negro-marrón 20409936 (fotos en `media/photo-*.jpg`). El 3D sigue blanco.
- **Relacionado (`related`):** 40501892, la estructura inferior de 146 (y con ella sus acabados).
- **Medidas** (plano `media/dimensions.png`): 111,5 × 146,5 × 39 cm, huecos de 33,5 cm. Se modela con `W = 1,115` y las dos divisorias de cada fila a ±17,6 cm.
- **Montaje:** dos personas, fijación a la pared siempre. No incluidos: destornillador de estrella, lápiz, nivel, tornillos y tacos de pared. **El manual no dibuja martillo** (pág. 9): las espigas entran sin él.

## Dos tutoriales (`tutorials`)

Pasos 1–11 comunes (se monta tumbada boca arriba) y, según el manual (págs. 23–32):
- **de-pie** (principal): `paso-12` 4 fieltros y ponerla de pie, `paso-13` escuadras, `paso-14` marcar, `paso-15` tornillos de pared, `paso-16` placas y tapas, `fin`.
- **horizontal**: `paso-12h` 8 fieltros en un lateral, escuadras bajo el tablero de arriba en los huecos de los extremos, marcar, tornillos de pared, placas y tapas, `fin-h` (enlaces `#horizontal-paso-12h`).

## Piezas y orden

2 laterales, tablero superior e inferior (2), 3 baldas y 8 divisorias (2 por fila). **32 espigas** (101339): 4 techo→divisorias · 2+4 por balda (lateral y las dos divisorias de la fila de abajo) · 6 en los extremos de las baldas · 4 en las últimas divisorias. 8 tornillos de unión, 4 tornillos de escuadra, 2 escuadras, 2 placas, 2 tapas, 2 hojas de fieltros (4+8) y la llave en Z. Todos los herrajes ya estaban en la biblioteca.

## Revisión del manual

- Avisos del principio (pág. 9: pared, dos personas, alfombra): cubiertos por «Antes de empezar» (`people: 2`, `wallFix`).
- Sí/no del tornillo de pared (págs. 26 y 31): `wall_screw_sino` (paso 15). «No la cuelgues» (págs. 24 y 29): `hang_sino` con `cols=3` (parámetro nuevo en `sino.py`, por defecto 2: los demás productos salen byte a byte iguales).
- Herramientas de la pág. 9: destornillador de estrella, lápiz y nivel.

## Simplificaciones

- El manual tiene 11 viñetas hasta el fondo; el paso 10 dibuja «una tabla larga» con el recuadro de una esquina y el 11 gira la estructura con 6 tornillos. Aquí el paso 10 es el lateral derecho y el 11 el tablero inferior con los 6 tornillos, como en la 2x4 (`ikea-80275887`), de la que sale el generador `scripts/products/ikea-10409932.py`.
- Cada fila de divisorias se agrupa con sus espigas en un paso (como el manual: «4x» + las dos divisorias). La parte `d1-l` representa una divisoria en la comprobación de piezas (×8).
- El manual del paso 16 dice «3x» en la placa (probable errata): la lista de herrajes trae 2 placas y se usan 2.
- Dificultad forzada a 3 (Media).
