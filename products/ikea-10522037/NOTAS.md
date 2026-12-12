# BILLY librería 40x28x106: notas de trabajo

- **Nombre:** BILLY · **Subtítulo (es):** Librería, blanco, 40x28x106 cm
- **Referencia principal:** 10522037 (blanco). **Acabados:** efecto roble 20477379, marrón efecto nogal 10508625, negro efecto roble 30477331 (fotos en `media/photo-*.jpg`; la foto de la ficha `photo.png` es la blanca).
- **Manual:** AA-2287622-4 (16 páginas; el PDF está en `source/`, ignorado por git, y se borra al terminar).
- **Medidas** (plano `media/dimensions.png`): 40 × 28 × 106 cm, interior 36 cm de ancho, balda fija arriba a 13 cm, rejilla de agujeros para baldas (mín. 3 cm, máx. 67 cm entre baldas), zócalo de 9 cm con escotadura de 8 cm en los laterales.
- **Herramientas (pág. 6):** destornillador plano, de estrella, lápiz y **martillo**. Superficie blanda (alfombra). Aviso de fijar a la pared (dos escuadras 106989).
- **Relacionado:** sin indicar.

## Piezas (pág. 7)

118331 ×8 (perno, ya está en la biblioteca) · 101351 ×12 (espiga con estrías en hélice: nueva) · **151705 ×2** (tapón de cabeza plana en disco con vástago hendido: nuevo) · **151706 ×2** (tapón con cabeza de ranura en cruz y vástago con aletas: nuevo) · 119081 ×8 (excéntrica, nueva; no es la 106720/119250) · **131372 ×8** (soporte de balda metálico: nuevo, hay fotos) · 109041 ×2 (tornillo de pared de cabeza redonda) · 100823 ×4 (arandela, ya está) · 106989 ×2 (escuadra de acero en L con dos ojales: nueva).

## Pasos del manual (13 viñetas)

1 doce espigas 101351 en los cantos de tres tablas (travesaños) · 2 ocho pernos 118331 en los dos laterales (con destornillador) · 3 los tres travesaños se encajan de pie sobre el lateral tumbado (con la espiga hacia arriba y sus agujeros en su sitio: sí/no del manual) · 4 cuatro excéntricas 119081 y se giran · 5 el otro lateral se baja sobre las espigas · 6 cuatro excéntricas más · 7 el fondo (hoja fina) se desliza por la ranura de atrás; se ponen los 2 tapones 151705 y 151706 en la tapa de abajo; se gira la librería · 8 marcar con lápiz la pared (avisos «no la vuelques») · 9 dos escuadras 106989 con arandela y tornillo · 10 las escuadras entran en la pared · 11 tornillos de pared 109041 con la arandela · 12 ocho soportes 131372 en los agujeros de los laterales · 13 las baldas se bajan sobre los soportes.

## Soporte de balda 131372 (fotos aportadas por Jorge; no se suben)

Metal cincado. Disco central de unos Ø 9,2 mm con la cara de arriba en cono (embudo), un pivote en la cara de abajo (corto, Ø 3,5), un vástago largo y delgado en horizontal (Ø 3,5 mm, con un resalte de ajuste cerca de la punta) que entra en el agujero del lateral, y un tallo con facetas (hexagonal, con el canto superior biselado) que sube en vertical y sobre el que apoya la balda. Los tres brazos forman una «T». Dibujo del manual (pág. 7): cabeza cilíndrica con un tope redondo y una patilla en gancho debajo.

## Modelo y animación (dic. 2026, con Opus)

- Generador `scripts/products/ikea-10522037.py`. Laterales de 18 mm con dos filas de 22 agujeros (`gen:hole-row`, paso 32 mm, desde 14 cm sobre la balda de abajo); tableros de 364 × 270 mm entre laterales, enrasados delante; zócalo metido 12 mm; fondo de 3 mm en la ranura, a 7 mm de la trasera.
- **Los herrajes cuelgan de su tabla** (espigas y excéntricas en sus tableros, pernos en los laterales), así que viajan con ella: el paso 1 pone las espigas con los tableros tumbados en la manta y el paso 2 los pernos con los laterales tumbados; del 3 al 7 la librería está tumbada sobre el lateral izquierdo (como la KALLAX 1x4) y al final del 7 se pone de pie.
- Pared en z = −0,143. Escuadra 106989: aleta contra la pared con arandela y tornillo de pared; brazo bajo el tablero de arriba con arandela y tornillo 109041 hacia arriba.
- Baldas en los agujeros 5 y 15 (a 39 y 71 cm); apoyan en el cono del soporte y su tallo entra en un agujero de debajo de la balda.
- Una persona (el manual no dibuja dos), fijación a la pared; dificultad 2 (Fácil).

## Piezas nuevas en la biblioteca (`library/parts/ikea-billy.ts`)

101351 espiga en hélice · 119081 excéntrica (cuerpo de la 106720) · 131372 soporte de balda (desde las fotos) · 151705 pasador de disco · 151706 taco con aletas · 109041 tornillo · 106989 escuadra en L. Nombres en `src/i18n/*.json → lib.*`.

## Hecho después

- Sí/no del paso 3 (agujeros de las excéntricas hacia dentro / hacia fuera): `cam_holes_sino` en `scripts/products/sino.py`, con un lateral y dos tableros de ejemplo.
- Escotadura de abajo atrás de los laterales (7 × 2 cm, a la altura del zócalo): `notch` de `gen:box` (`NOTCH` en el generador); el motor sigue perforando los agujeros en la tabla en L.

## Pendiente

- Fotos de la escuadra 106989, de los tacos 151705/151706 y de la espiga 101351 para afinarlos.
