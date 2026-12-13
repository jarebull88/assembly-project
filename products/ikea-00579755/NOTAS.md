# BILLY librería con mesa plegable 80x33/112x106 (00579755)

Manual AA-2568861-4 (37 viñetas, dos bolsas de herrajes). Generador: `scripts/products/ikea-00579755.py`.

## Cómo está modelada

- **Librería fija** (bolsa 1, pasos 1–15): una BILLY de 80 × 28 × 106 sin tableros abajo. Arriba, un hueco cerrado
  (tablero superior, balda fija y el «fondo del hueco», un tablero de 23,9 cm entre los dos); abajo, solo el zócalo,
  atrás, delante del rebaje del rodapié. Cada lateral lleva por dentro una guía curva (ranura) para los rodillos de la
  mesa, dibujada como una banda gris (prisma fino): empieza arriba, delante, a la altura de la mesa, y baja hacia atrás.
- **Módulo con ruedas** (bolsa 2, pasos 16–30): dos laterales, dos baldas fijas (huecos de 31 y 29,8 cm), travesaño
  delante con dos ruedas con freno, trasera de cartón por ranuras con 12 tacos, dos ruedas fijas atrás y el brazo
  10121345 con su rueda giratoria.
- **Mesa** (pasos 31–37): tablero trasero (51 cm) con dos placas con rodillo y tablero delantero (el techo del módulo, 29 cm)
  unidos por dos bisagras. El grupo `table` tiene el origen en el eje de las bisagras; el tablero trasero cuelga de
  `tpiv`, que gira para plegarlo. Cada bisagra son dos nodos (`leaf` 1 y 2) para que cada ala viaje con su tablero.
- **Paso «cerrar»**: la mesa se recoge y se vuelve a abrir. Se calcula fotograma a fotograma (`fold_frames`) para que el
  rodillo siga la guía: el tablero trasero gira hasta quedar colgando detrás del módulo y el módulo entra hasta 33 cm
  de la pared (el fondo cerrado de la ficha).

## Dudas (deducidas del manual, sin fotos)

- **Brazo 10121345**: el manual solo lo enseña atornillado (paso 30). Lo he puesto detrás del travesaño de las ruedas,
  bajo la balda de abajo, con la rueda giratoria al final, atrás, como apoyo central del módulo. Su función exacta y su
  forma están por confirmar (una foto por debajo del módulo lo aclararía).
- **Forma de la guía curva**: medida a ojo de los dibujos (pasos 6, 7 y las páginas de abrir y cerrar).
- **Medidas internas** (fondo del módulo 29 cm, tablero trasero 51 cm, ancho del módulo 73 cm y de la mesa 74 cm):
  deducidas de las cotas del plano (112,4 / 107,9 / 79,9 / 54,5 / 71,9) y del fondo cerrado de 33 cm.
- **Ruedas**: las de freno, en la cara de delante del travesaño; las fijas, contra los laterales bajo la balda de abajo.
  El manual las atornilla así, pero la posición exacta de cada tornillo es aproximada.
- **Vínculo con el altillo 80x28x35 (80525278)**: por anchura y fondo (la librería fija es una BILLY de 80 × 28). No he
  comprobado que el tablero superior traiga los agujeros para los pernos del altillo.
