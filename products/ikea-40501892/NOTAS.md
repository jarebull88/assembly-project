# KALLAX estructura inferior 146x39x18: notas de trabajo

- **Nombre:** KALLAX · **Subtítulo (es):** Estructura inferior, blanco, 146x39x18 cm
- **Referencia:** 40501892 (405.018.92) · **Manual:** AA-2703663-1 (32 páginas; el PDF se borra al terminar)
- **Acabados con la misma guía (`variants`):** blanco 40501892 (principal) y negro 00501889 (`media/photo-negro.png`). El 3D sigue blanco.
- **Montaje:** el manual dibuja dos personas para subir la KALLAX y fijación a la pared obligatoria. No incluidos: destornillador de estrella, lápiz, nivel, y tornillos y tacos de pared. La llave en Z (100001) sí viene.
- **Medidas:** 146 × 39 × 18 cm. Deducido de la foto: patas de 44 × 44 mm (16,8 cm + el perno), travesaños de 40 × 22 mm enrasados arriba y por fuera.

## Dos tutoriales (`tutorials`)

La estructura sirve para las KALLAX de 147 cm de ancho y el manual trae dos montajes después de los pasos 1–3 (la estructura):

- **horizontal** (principal, págs. 17–24): KALLAX 4x1, 4x2 o 4x3 en horizontal (se dibuja la 4x2, es decir, la estantería 77x147 de `ikea-80275887` girada). Se preparan 4 escuadras en Z con taco; se quitan los 4 tornillos de unión de los extremos que quedan abajo y se vuelven a poner atravesando el ala de la escuadra, con la chapa y el taco debajo del mueble. Pasos `paso-4h`…`paso-11h`, `fin-h`.
- **4x4** (págs. 25–32): se quitan los 4 tornillos del tablero de abajo y se vuelven a poner atravesando un taco en cada esquina. Pasos `paso-4q`…`paso-11q`, `fin-q` (enlaces `#4x4-paso-5q`).

En los dos, la KALLAX se baja sobre la estructura y los tacos asientan en las cabezas de los pernos niveladores de las patas. Después, fijación a la pared como en la KALLAX (escuadras 115753, placas 103693 y tapas).

## Piezas y herrajes (págs. 12–13)

Madera: 2 laterales largos que ya traen las patas (y las escuadras de esquina), 2 travesaños cortos con ganchos en los extremos.
Herrajes: 157732 perno nivelador ×4 (var. 131399) · 100372 tornillo de escuadra ×4 · 10082290 tornillo corto avellanado ×4 · 116654 tornillo de esquina ×4 · 10081882 escuadra en Z ×4 (var. 10081773, 10172380) · 10082310 taco ×4 · 115754 tapa ×2 (var. 118225, 123773) · 100001 llave en Z ×1 · 115753 escuadra de pared ×2 · 103693 placa con bocallave ×2.
Nuevos en `library/parts/ikea-kallax-frame.ts` (solo desde el manual; si Jorge aporta fotos, afinar taco, escuadra en Z y perno): 157732, 10082290, 116654, 10081882, 10082310 y la escuadra de esquina del bastidor (`lib:frame-corner-brace`, sin código: viene puesta).

## Simplificaciones

- La KALLAX se dibuja ya montada y solo con las tablas y los herrajes que se tocan. Sus tornillos de unión van a 17 cm del centro (cerca de los cantos, encima de las patas), no a 12 cm como en `ikea-80275887`.
- Los ganchos de los travesaños y las ranuras de las escuadras de esquina no se modelan; el gesto (meter por dentro y bajar) sí se anima.
- El tornillo de esquina entra en diagonal: va dentro de un grupo orientado y gira en su eje.
- Al atornillar a la pared se aparta el conjunto entero (estructura y KALLAX, grupo `unit`).
- Dificultad forzada a 2 (Fácil): la estructura es sencilla; lo laborioso es subir la KALLAX entre dos.

## Revisión del manual (dic. 2026)

Revisada con su manual AA-2703665-1 (32 págs.; Jorge lo aportó después de pasar por error el de la de 76) y con el de la de 76 (AA-2703667-1), que comparten pasos.
- **Avisos del principio** (pág. 11: pared, dos personas sí / una no): cubiertos por «Antes de empezar». Este manual no dibuja la alfombra; la pantalla la sigue mostrando porque al tumbar la KALLAX conviene igualmente.
- **«No la apoyes en una esquina»** (recuadros «i» de las págs. 20, horizontal con una 4x2, y 27, la 4x4): sí/no en `paso-7h` y `paso-6q` con `tilt_sino` (`scripts/products/sino.py`), cada uno con la forma de su manual; la nota `notes.tilt` sustituye a `notes.carry`.
- **Sí/no del tornillo de pared** (págs. 23 y 30): ya estaba.
- **Paso 2** (común): el destornillador de estrella es la ilustración plana, junto a cada esquina; los tornillos de unión aparecen cuando toca; la cámara de subir la KALLAX se aleja.
- El resto de pasos de los dos tutoriales coincide con el manual (escuadras en Z con taco, tornillos de unión con la llave en Z, escuadras de pared 2 o 3, marcar, tornillos, placas y tapas).
