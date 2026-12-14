# LACK estantería de pared 30x190 (60282186)

Manual AA-2699147-2 (vertical: 3 pasos; horizontal: 5 pasos con dos personas). `source/manual.pdf` no se borra hasta que Jorge diga «publica».
Generador: `scripts/products/ikea-60282186.py`. Cuatro acabados (blanco, efecto roble tinte blanco, negro-azul, negro-marrón) en una sola guía;
dos tutoriales (`vertical`, `horizontal`) con los pasos 1 y 2 comunes (comprobar piezas y doce tornillos largos).

## Cómo está modelada
- Fondo 30 × 190,4 × 1,9 cm y siete estantes de 30 × 5 × 26,1 cm con 25,9 cm de hueco (190 cm en total). Cada estante lleva dos tornillos largos
  104323 (llave en Z 100001) desde atrás: 14 en total (12 en el paso 1 y los 2 del estante de arriba con la placa).
- Piezas nuevas (`library/parts/ikea-lack.ts`): tornillo largo 104323/104325, tornillo corto 109053 (ambos avellanados) y placa 120942 (264 × 40 × 2 mm,
  con una ranura en cada extremo y cuatro agujeros en zigzag). La llave en Z ya estaba. Icono de herramienta nuevo: `tape` (cinta métrica, dibujada por Gemini).
- En horizontal, tres placas por detrás en tres huecos entre estantes (a 18 mm de los bordes) con tres tornillos cortos cada una.

## Dudas (hecho a ojo desde los dibujos; Jorge puede corregir)
- **Placa 120942 (corregida con el dibujo isométrico de Jorge, dic. 2026):** dos ranuras en los extremos, cinco agujeros redondos simétricos respecto al centro (dos junto a cada ranura, uno por lado, y uno en el centro) y la cruz en el centro, al otro lado del agujero central.
- **Vertical:** paso 3 = sujetar, nivelar (nivel en vertical sobre el lateral) y marcar; paso 4 = atornillar. Este manual no trae el aviso del tornillo sin apretar del todo ni el sí/no de la cabeza (eso es del manual del estante pequeño), así que no se pone.
- **Vertical, paso 2:** la placa va por detrás, arriba del todo, y sobresale ~15 mm por encima del fondo: así los dos agujeros de arriba quedan accesibles por
  delante para los tornillos de pared (en el manual el dibujo de la placa se ve plano sobre el extremo).
- **Horizontal, pasos 3–5:** el tornillo de pared se mete por el hueco entre estantes, atravesando el fondo y la placa. Es una interpretación.
- **Horizontal:** el manual dice 12 tornillos largos; el estante del extremo (el 7.º) lleva sus dos tornillos largos en el paso 2 (se han puesto ahí).
- Altura de colgado, posición de los tres huecos con placa y largo de los tornillos (70 mm), a ojo.


## Montaje horizontal (dic. 2026, según las viñetas de Jorge)
- Los 14 tornillos largos van al principio (paso 1h). Las tres placas van sobre el canto de los estantes de los dos extremos y del medio (sin girar la estantería), con tres tornillos cortos cada una.
- Las placas van a lo largo del canto del estante (centradas en su fondo) pero desplazadas a un lado (pág. 11: 18 mm del canto a la vista, sobresalen 8 mm por el otro lado). Así la fila de agujeros A-D queda justo fuera, junto al lateral del estante; los tres tornillos cortos van por B, C y E, sobre el canto. Las de los extremos sobresalen hacia dentro y la del medio hacia el mismo lado que la del estante de arriba (pág. 12). Colgada con el fondo abajo, se marca y atornilla por dentro del hueco, por el agujero A.
