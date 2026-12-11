# KALLAX estantería 42x41: notas de trabajo

- **Nombre:** KALLAX · **Subtítulo (es):** Estantería, blanco, 42x41 cm (un solo cubo, 1x1)
- **Referencia:** 20301554 (203.015.54) · **Manual:** AA-2731124-1 (16 páginas; el PDF se borra al terminar)
- **Acabados con la misma guía (`variants`):** blanco 20301554 (principal), negro-marrón 70309840 y efecto roble tinte blanco 80395875 (fotos en `media/photo-*.jpg`). El 3D sigue blanco.
- **Relacionado (`related`):** ninguno (Jorge no indicó referencias con las que encaje).
- **Medidas** (plano `media/dimensions.png`): 41,5 × 40,7 × 39 cm, hueco de 33,5 cm. Se modela con tablas de 38,5 mm: sale 41,2 de alto (medio centímetro de más, sin consecuencia).
- **Montaje:** dos personas (el manual dibuja dos al marcar y al colgarla), fijación a la pared siempre. No incluidos: destornillador de estrella, destornillador plano, lápiz, nivel, tornillos y tacos de pared. El manual no dibuja martillo (no hay espigas).

## Un solo tutorial (7 viñetas + piezas + fin)

El manual solo trae el montaje colgado en la pared, así que no hay `tutorials`. Pasos 1–3 tumbada (techo + lateral con 2 tornillos, tablero inferior con 2, otro lateral con 4) y 4–7 como el tutorial «colgada» de la 2x1: escuadras (4), marcar entre dos (5), tornillos de pared (6) y placas + tapas (7).

## Piezas

2 laterales y tablero superior e inferior (2). 8 pernos 104321/104322, 4 tornillos 100372, 2 placas 103693, 2 escuadras 115753, 2 tapas 115754/118225/118673/123773, 1 llave en Z 100001. Sin espigas ni divisorias. Todos los herrajes ya estaban en la biblioteca.

## Revisión del manual

- Avisos del principio (pág. 8: pared, dos personas, alfombra): cubiertos por «Antes de empezar» (`people: 2`, `wallFix`).
- Sí/no del tornillo de pared (pág. 15): `wall_screw_sino` (paso 6).
- Herramientas de la pág. 8: destornillador plano, destornillador de estrella, lápiz y nivel.

## Simplificaciones

- Generador `scripts/products/ikea-20301554.py`, sacado del de la 2x1 (`ikea-90301555.py`) quitando la divisoria y las espigas. Dificultad forzada a 1 (Muy fácil).
