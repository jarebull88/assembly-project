# KALLAX estructura inferior 76x39x18: notas de trabajo

- **Nombre:** KALLAX · **Subtítulo (es):** Estructura inferior, blanco, 76x39x18 cm
- **Referencia:** 90495596 (904.955.96) · **Manual:** AA-2703667-1 (24 páginas; el PDF se borra al terminar)
- **Acabados con la misma guía (`variants`):** blanco 90495596 (principal) y negro 30495599 (`media/photo-negro.png`). El 3D sigue blanco.
- **Relacionado (`related`):** 80275887, la KALLAX 2x4 de pie (77x147). Jorge lo indicó así; la base sirve para las KALLAX de 77 cm de ancho (2x4 y 2x2 de pie, 1x2 en horizontal).
- **Montaje:** dos personas para subir la KALLAX y fijación a la pared. No incluidos: destornillador de estrella, lápiz, nivel, tornillos y tacos de pared. La llave en Z (100001) sí viene.

## Pasos (11, un solo tutorial)

Es el mismo montaje que el tutorial 4x4 de la estructura de 146 cm (`ikea-40501892`), y el generador `scripts/products/ikea-90495596.py` sale de aquel:
1–3 estructura (travesaños cortos con ganchos, un tornillo 116654 en diagonal por esquina, pernos 157732 en las patas) · 4 quitar los 4 tornillos de abajo de la KALLAX tumbada · 5 un taco 10082310 en cada esquina con los mismos tornillos · 6 subirla entre dos · 7 escuadras de pared · 8 marcar · 9 tornillos de pared · 10 placas · 11 tapas.
La viñeta informativa de la pág. 16 (qué KALLAX encajan y el tornillo largo) va como aviso en la comprobación de piezas.

## Piezas (pág. 12–13)

Madera: 2 laterales con las patas (y las escuadras de esquina puestas) y 2 travesaños cortos.
Herrajes, todos ya en la biblioteca: 157732 ×4 · 100372 ×4 · 116654 ×4 · 100001 ×1 · 10082310 ×4 · 115753 ×2 · 103693 ×2 · 115754 ×2.

## Simplificaciones

- El manual dibuja la KALLAX 2x2; aquí se dibuja la 2x4 (la relacionada).
- Medidas de patas y travesaños como en la de 146 (44 × 44 mm, travesaños de 40 × 22 mm); ancho 76,6 cm para que las patas queden bajo los tacos.
- Dificultad forzada a 2 (Fácil).

## Revisión del manual (dic. 2026)

El manual AA-2703667-1 (24 págs.) es el de las dos estructuras inferiores (76 y 146): Jorge indicó que es el mismo.
- **Avisos del principio** (pág. 11: pared, dos personas sí / una no): cubiertos por «Antes de empezar». Este manual no dibuja la alfombra; la pantalla la sigue mostrando porque al tumbar la KALLAX (pasos 4–5) también conviene.
- **Recuadro «i» de la pág. 19** (girar o levantar la KALLAX apoyada en una esquina, tachado / despegada del suelo): sí/no en el paso 6 con `tilt_sino` (`scripts/products/sino.py`); la nota `notes.tilt` sustituye a `notes.carry` en ese paso. Es el aviso «no girar el mueble apoyado en una esquina» que estaba pendiente.
- **Paso 2** (pág. 14): el destornillador de estrella ya no es un modelo 3D sino la ilustración plana, junto a cada esquina.
- **Mejoras de las otras KALLAX:** los tornillos de unión aparecen cuando toca (no antes); la cámara de «subir la KALLAX» se aleja para que las dos personas se vean enteras.
