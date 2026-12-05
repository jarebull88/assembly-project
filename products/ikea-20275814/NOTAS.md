# KALLAX estantería 77x77: notas de trabajo

- **Nombre:** KALLAX · **Subtítulo (es):** Estantería, blanco, 77x77 cm
- **Referencia:** 20275814 (202.758.14) · **Manual:** AA-1009450-15 (24 páginas; el PDF se borra al terminar)
- **Acabados con la misma guía (`variants`):** blanco 20275814 (principal), efecto roble tinte blanco 60324520, marrón efecto nogal 20653320 y negro-marrón 60275812 (fotos en `media/photo-*.jpg`). El 3D sigue blanco.
- **Relacionado (`related`):** 90495596, la estructura inferior de 76 (y con ella sus acabados, p. ej. el negro 30495599).
- **Montaje:** en el suelo, una persona; colgada en la pared, dos. Fijación a la pared siempre. No incluidos: martillo, destornillador de estrella, lápiz, nivel, tornillos y tacos de pared.

## Dos tutoriales (`tutorials`)

Pasos 1–8 comunes (se monta tumbada boca arriba) y, según el manual (págs. 17 y 21):
- **suelo** (principal): `paso-9` fieltros y ponerla de pie, `paso-10` escuadras, `paso-11` marcar, `paso-12` tornillos, `paso-13` placas y tapas, `fin`.
- **pared**: `paso-9p` de pie y escuadras, `paso-10p` sujetarla entre dos a la altura elegida y marcar, `paso-11p` tornillos (la estantería abajo, apartada), `paso-12p` colgarla con las placas y tapas, `fin-p` (enlaces `#pared-paso-10p`). Colgada a 90 cm del suelo.

## Piezas y orden

2 laterales, tablero superior e inferior, 1 balda de ancho completo y 2 divisorias (d2 arriba, d1 abajo). 14 espigas: 2 techo→d2 · 4 (lateral→balda y d2→balda) · 2 balda→d1 · 6 (extremo de la balda, d1→fondo y techo→lateral derecho). 8 tornillos de unión, 4 tornillos de escuadra, 2 escuadras, 2 placas, 2 tapas, 1 hoja de fieltros. Todos los herrajes ya estaban en la biblioteca.

## Simplificaciones

- El manual tiene 9 viñetas hasta el fondo; la 7 repite el gesto de la 5 (encajar una divisoria) y no se distingue qué pieza es en el dibujo, así que van en un paso (5); por eso la numeración de aquí acaba en el 8 y la del manual en el 9.
- Las 2 espigas techo→lateral derecho del paso 6 son una interpretación del detalle del manual (el canto de un tablero con dos espigas).
- Generador `scripts/products/ikea-20275814.py`, sacado del de la 2x4 (`ikea-80275887.py`).
- Dificultad forzada a 2 (Fácil).

## Revisión del manual (dic. 2026)

- **Personas:** la página de avisos del principio no trae el dibujo de dos personas; solo salen dos al colgarla (págs. 22 y 24). Se queda `people: 1`, así que «Antes de empezar» no saca el aviso de dos personas; el de colgarla entre dos va en el paso de la pared.
- **Avisos del principio** (pág. 8: pared y alfombra): cubiertos por «Antes de empezar». El de los tornillos de pared de cabeza redonda, ya estaba en los dos tutoriales.
- **Primera divisoria** (recuadro «i» de la pág. 12: divisoria en el lateral, tachada): sí / no en el paso 2 con `first_divider_sino` (`scripts/products/sino.py`) y la nota `notes.d2-on-top`.
- **Herramientas:** el manual dibuja también un destornillador plano (lista genérica de las KALLAX); ningún paso lo usa, así que no se pide.
- **Mejoras traídas de la 2x4:** los tornillos de unión aparecen cuando la tabla ya está puesta; el detalle del paso 1 se mira desde la cara de fuera; el detalle de la escuadra del tutorial de pared (`paso-9p`) se mira de frente (la cámara del paso mira desde arriba y la tabla lo tapaba).
