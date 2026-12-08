# KALLAX estantería 42x147: notas de trabajo

- **Nombre:** KALLAX · **Subtítulo (es):** Estantería, blanco, 42x147 cm
- **Referencia:** 00275848 (002.758.48) · **Manual:** AA-2702863-1 (28 páginas; el PDF se borra al terminar)
- **Medidas (plano):** 41,5 × 39 × 146,5 cm, huecos de 33,5 cm. Tablas exteriores de 38 mm, baldas de 15 mm y fieltros de 4 mm, como el resto de KALLAX.
- **Relacionado (`related`):** 40501892, la estructura inferior de 146 (y su acabado negro): en horizontal la 1x4 mide 147 de ancho.
- **Acabados con la misma guía (`variants`):** blanco 00275848 (principal), efecto roble tinte blanco 40324516, marrón efecto nogal 80653322 y negro-marrón 40275846 (fotos en `media/photo-*.jpg`). El 3D sigue blanco.
- **Montaje:** una persona; fijación a la pared. No incluidos: destornillador de estrella, lápiz, nivel, tornillos y tacos de pared.

## Distinta de las KALLAX anchas

Sin espigas ni divisorias: las 3 baldas van con **pernos 118331** (12, en los laterales) y **excéntricas 119250** (12, en la cara de abajo de las baldas). La excéntrica tiene el mismo dibujo que la 106720 de RAGGBERG: las dos usan `camLock()` de `library/parts/ikea-hardware.ts`.

## Dos tutoriales (`tutorials`)

Pasos 1–6 comunes, montada tumbada sobre el lateral izquierdo (que es la postura en horizontal): pernos, baldas, el otro lateral, excéntricas, tableros de los extremos y 8 tornillos de unión.
- **de-pie** (principal): `paso-7` fieltros y levantarla, `paso-8` 2 escuadras (una en cada lateral, en el hueco de arriba), `paso-9` marcar, `paso-10` tornillos, `paso-11` placas y tapas, `fin`.
- **horizontal**: `paso-7h` 8 fieltros en el lateral de abajo, `paso-8h` 3 escuadras bajo el tablero de arriba (en 3 de los 4 huecos), `paso-9h`…`paso-11h`, `fin-h` (enlaces `#horizontal-paso-8h`).
La caja trae 3 escuadras, 3 placas, 3 tapas y 6 tornillos de escuadra: de pie sobran 1 de cada y 2 tornillos.

## Simplificaciones

- En el paso 1 solo se animan los 6 pernos del lateral de abajo; los del otro lateral llegan ya puestos con él en el paso 3 (el texto dice 6 en cada uno).
- Las excéntricas van en la cara de abajo de las baldas (en el manual no se distingue la cara); de pie no se ven.
- Generador `scripts/products/ikea-00275848.py`, sacado del de la 2x4 (`ikea-80275887.py`).
- Dificultad forzada a 2 (Fácil).

## Revisión del manual (dic. 2026)

- **Avisos del principio** (pág. 9: pared y alfombra): cubiertos por «Antes de empezar»; el sí/no del tornillo de pared (págs. 21 y 26) ya estaba. Este manual no dibuja dos personas ni la divisoria (no tiene divisorias): no hay sí/no nuevos.
- **Destornillador de estrella en el paso 1** (pág. 12): añadido junto a los pernos.
- **Excéntricas (pág. 15):** el manual dibuja la tapa con ranura y un destornillador plano: la 119250 se modela con ranura (`camLock('slot')`, el cuerpo es el mismo que el del CAD de cruz) y en el paso 4 sale el destornillador plano; el plano entra en las herramientas necesarias.
- **Nota de agujeros del paso 5:** sin la mención a las espigas (esta KALLAX no las lleva).
- **Mejoras traídas de la 2x4:** los tornillos de unión (y las excéntricas) aparecen cuando les toca, no antes; el detalle del paso 6 se mira desde la cara de fuera (antes salía en blanco).
