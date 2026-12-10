# KALLAX estantería 77x41: notas de trabajo

- **Nombre:** KALLAX · **Subtítulo (es):** Estantería, blanco, 77x41 cm
- **Referencia:** 90301555 (903.015.55) · **Manual:** AA-2731180-2 (20 páginas; el PDF se borra al terminar)
- **Acabados con la misma guía (`variants`):** blanco 90301555 (principal), efecto roble tinte blanco 40395877 y negro-marrón 40311873 (fotos en `media/photo-*.jpg`). El 3D sigue blanco.
- **Medidas** (plano `media/dimensions.png`): 76,5 × 41 × 39 cm, huecos de 33,5 cm. Es una KALLAX 2x1 (dos huecos) pensada **para colgar en la pared en horizontal**.
- **Montaje:** dos personas (el manual dibuja dos al marcar y al colgarla), fijación a la pared siempre. No incluidos: destornillador de estrella, destornillador plano, lápiz, nivel, tornillos y tacos de pared. El manual **no dibuja martillo**: las espigas entran sin él.
- **Relacionado (`related`):** ninguno por ahora (Jorge no indicó referencias con las que encaje).

## Un solo tutorial (9 viñetas + piezas + fin)

El manual no trae variantes de colocación, así que no hay `tutorials`. Pasos 1–5 tumbada boca arriba (techo + lateral, divisoria con 2 espigas, otro lateral con 2 tornillos, 2 espigas más en el otro extremo de la divisoria, fondo con 4 tornillos) y 6–9 como el tutorial «colgada» de la 2x2: escuadras (paso 6), marcar entre dos (7), tornillos de pared (8) y placas + tapas (9).

## Piezas

2 laterales, tablero superior e inferior (2) y 1 divisoria. 4 espigas 101339, 8 pernos 104321/104322, 4 tornillos 100372, 2 placas 103693, 2 escuadras 115753, 2 tapas 115754/118225/118673/123773, 1 llave en Z 100001. Todos los herrajes ya estaban en la biblioteca. Sin fieltros.

## Revisión del manual

- Avisos del principio (pág. 8): pared, dos personas, alfombra. Cubiertos por «Antes de empezar» (`people: 2`, `wallFix`).
- Sí/no del tornillo de pared (pág. 18): `wall_screw_sino` (paso 8). No trae el aviso de la primera divisoria ni «no la cuelgues».
- Herramientas de la pág. 8: destornillador plano, destornillador de estrella, lápiz y nivel.

## Simplificaciones

- Generador `scripts/products/ikea-90301555.py`, sacado del de la 2x2 (`ikea-20275814.py`) quitando la balda, la segunda divisoria, los fieltros y el tutorial del suelo. Dificultad forzada a 2 (Fácil).
- Las espigas van a ±10 cm del centro, como en el resto de KALLAX; en el manual no se ve la posición exacta.
