# KALLAX estantería 77x147: notas de trabajo

- **Nombre:** KALLAX · **Subtítulo (es):** Estantería, blanco, 77x147 cm
- **Referencia:** 80275887 (802.758.87) · **Manual:** AA-2703431-1 (36 páginas; el PDF se borra al terminar)
- **Montaje:** el manual dibuja dos personas; fijación a la pared obligatoria. No incluidos: martillo, destornillador de estrella, lápiz, nivel, y tornillos y tacos de pared.
- **Acabados con la misma guía (`variants`):** blanco 80275887 (principal), efecto roble tinte blanco 00324518, marrón efecto nogal 90653326, negro-marrón 20275885. Fotos en `media/photo-*.jpg`; el 3D sigue blanco.
- **Medidas (plano):** 76,5 × 39 × 146,5 cm; huecos de 33,5 cm. Deducido: tablas exteriores de 38 mm, interiores de 15 mm y fieltros de 4 mm (2 × 3,8 + 1,5 + 2 × 33,7 = 76,5; 4 × 33,5 + 3 × 1,5 + 2 × 3,8 + 0,4 = 146,5).

## Dos tutoriales (`tutorials`)

El manual trae los pasos 15–19 en dos versiones: **de pie** (4 fieltros debajo, escuadras en los dos huecos de arriba) y **en horizontal** (8 fieltros en un lateral, escuadras bajo el tablero de arriba en los huecos de los extremos). La ficha muestra un modelo 3D y botones por tutorial; los pasos 1–14 y la comprobación de piezas son comunes.

- De pie: `piezas`, `paso-1`…`paso-14`, `paso-15`…`paso-19`, `fin`.
- En horizontal: los mismos comunes y `paso-15h`…`paso-19h`, `fin-h` (enlaces `#horizontal-paso-3`).

## Piezas y orden de montaje

Dentro: **3 baldas de ancho completo** (s1–s3, de abajo arriba) y **4 trozos de divisoria** (d1–d4) entre ellas. Se monta tumbada boca arriba: techo + lateral izquierdo (2 tornillos), d4 con 2 espigas en el techo, s3 con 2 espigas en el lateral, 2 espigas que **atraviesan la balda** y entran en las dos divisorias (arriba y abajo), d3, y así hasta d1; 8 espigas (6 en los extremos de las baldas y 2 en d1), lateral derecho, tablero inferior y 6 tornillos.

## Herrajes (páginas 10–11)

104321 tornillo de unión ×8 (var. 104322) · 101339 espiga ×22 · 100001 llave en Z ×1 · 100372 tornillo de escuadra ×4 · 103693 placa con bocallave ×2 · 115753 escuadra de pared ×2 · 115754 tapa ×2 (var. 118673, 118225, 119509, 118814, 121184, 123773) · 10002300 fieltros ×2 hojas de 4 (var. 10050334). Modelados en `library/parts/ikea-kallax.ts` solo desde el manual: si Jorge aporta fotos, afinar escuadra, tapa y placa.

## Simplificaciones

- La escuadra de arriba a la derecha se usa en los dos tutoriales (mismo sitio); la de arriba a la izquierda es solo de pie y la de abajo a la derecha, solo en horizontal.
- Tornillos de pared y placas van fuera del mueble (en la pared) porque en el paso 18 el mueble se aparta para taladrar.
- No se anima el martillo ni el lápiz; se citan en los avisos y en las herramientas.
- En los pasos finales las espigas se ocultan (quedan dentro y sus aristas asomarían por las caras).
- Dificultad forzada a 3 (Medio): el cálculo daba Difícil por las dos personas y las cuatro herramientas.

## Revisión del manual (dic. 2026)

- **Avisos del principio** (pág. 9: pared, dos personas sí / una persona no, alfombra): cubiertos por «Antes de empezar».
- **«No la cuelgues»** (págs. 27 y 32: recuadro con la estantería colgada tachada, de pie y en horizontal): sí/no en los pasos 16 y 16h con `hang_sino` (`scripts/products/sino.py`, el mismo de la 2x3), y la nota `notes.no-hang` en lugar de `wall-fix`.
- **Recuadro del paso 1** (pág. 13: dedo en el agujero, uno tachado): lo cubre la nota «Los agujeros de los tornillos quedan hacia fuera…»; no se hace sí/no.
- **Sin cambios** en el resto: martillo, nivel, lápiz, personas a escala, tornillos que aparecen cuando toca y círculo del paso 1 desde fuera ya estaban.
