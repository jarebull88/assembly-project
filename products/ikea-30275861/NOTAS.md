# KALLAX estantería 147x147: notas de trabajo

- **Nombre:** KALLAX · **Subtítulo (es):** Estantería, blanco, 147x147 cm (4 columnas × 4 filas)
- **Referencia:** 30275861 (302.758.61) · **Manual:** AA-2703512-1 (36 páginas; el PDF se borra al terminar)
- **Acabados con la misma guía (`variants`):** blanco 30275861 (principal), efecto roble tinte blanco 10324513 y negro-marrón 10275862 (fotos en `media/photo-*.jpg`). El 3D sigue blanco.
- **Relacionado (`related`):** 40501892, la estructura inferior de 146 (y con ella sus acabados).
- **Medidas** (plano `media/dimensions.png`): 147 × 146,5 × 39 cm, huecos de 33,5 cm. Se modela con `W = 1,47` y las tres divisorias de cada fila a 0 y ±35,2 cm.
- **Montaje:** dos personas, fijación a la pared siempre. No incluidos: martillo, destornillador de estrella, lápiz, nivel, tornillos y tacos de pared. El manual dibuja el martillo en las espigas.

## Dos tutoriales (`tutorials`)

Pasos 1–12 comunes (se monta tumbada boca arriba; el 12 pega los fieltros y la pone de pie) y, según cómo se fije a la pared (el manual trae las dos, págs. 28–32 y 33–36):
- **laterales** (principal): `paso-13` escuadras de plástico 115753 en los huecos de arriba, `paso-14` marcar, `paso-15` tornillos de pared, `paso-16` placas y tapas, `fin`.
- **arriba**: escuadras de acero **10091413** sobre el tablero superior. `paso-13b` apoyarlas y marcar, `paso-14b` tornillos de pared por la aleta, `paso-15b` 2 tornillos de unión en el tablero superior (estantería apartada), `paso-16b` acercarla a la pared y apretar, `fin-b` (enlaces `#arriba-paso-13b`).

## Piezas y orden

2 laterales, tablero superior e inferior (2), 3 baldas y 12 divisorias (3 por fila). **42 espigas** (101339): 6 techo→divisorias · 2+6+2 por balda (lateral, las tres divisorias y el otro lateral) · 6 en las últimas divisorias. 8 tornillos de unión (104321, 2 + 6), 4 tornillos de escuadra (100372), 2 escuadras de plástico (115753), 2 placas (103693), 2 tapas, 3 hojas de fieltros (10 en uso), 2 escuadras de acero (10091413, **nueva en la biblioteca**) y la llave en Z.

## Revisión del manual

- Avisos del principio (pág. 9: pared, dos personas, alfombra): cubiertos por «Antes de empezar» (`people: 2`, `wallFix`).
- Sí/no del tornillo de pared (págs. 30 y 34): `wall_screw_sino` (pasos 15 y 14b). «No la cuelgues» (pág. 28): `hang_sino` con 4 columnas y 4 filas en el paso 13.
- **Escuadra 10091413:** acero de 40 × 70 mm con una aleta de 22 mm. Modelada con la ranura central abierta por delante (para que la estantería entre bajo la cabeza del tornillo) y dos ranuras largas; la forma exacta del manual no queda del todo clara en el dibujo de la pág. 11 (si Jorge aporta fotos, afinarla).

## Simplificaciones

- El manual tiene 19 viñetas hasta el fondo; aquí son 11 pasos como en la 3x4 (`ikea-10409932`), de la que sale el generador: cada fila de divisorias se agrupa con sus espigas y el lateral derecho y el tablero inferior van en dos pasos.
- Dificultad forzada a 3 (Media).
- Sin tutorial «en horizontal»: es cuadrada y el manual no lo trae.
