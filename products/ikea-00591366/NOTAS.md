# BOLLPOJKE escritorio 90x55 (00591366)

Manual AA-2571590-4 (14 viñetas, ya borrado). Primer escritorio: tablero, estante con trasera baja y dos patas en X ya montadas (cada una con un travesaño arriba); dos riostras negras.

- **Pasos:** 1 dos espigas en la trasera · 2 trasera sobre el estante · 3 seis espigas en las testas y vuelta · 4 cuatro pernos 118331 en los travesaños · 5 boca abajo: estante entre las patas y 4 excéntricas cortas 102509 (sí/no: la larga 123509 no) · 6 dos tornillos 100212 por fuera hasta la trasera (llave en Z) · 7 tablero boca abajo con 4 pernos 118331 · 8 una espiga en cada travesaño · 9 el conjunto baja sobre el tablero, 4 excéntricas largas 123509 · 10 seis pernos largos 105330 (4 por los travesaños y 2 por el estante y la trasera) · 11 riostras: perno 128574 por dentro y tuerca 117056 por fuera · 12 pletinas con 4 tornillos 105307 · 13 apretar con las dos llaves · 14 conteras 107271 y vuelta entre dos.
- **Herrajes nuevos** (`library/parts/ikea-bollpojke.ts`): 102509, 123509 (excéntrica larga con cuello de 8 mm, de las fotos de Jorge; `camLock` admite ahora `long` y `tone`), 101350, 100212, 128574, 117056, 105307, 105330, 107271, llave 100002 y riostra 10129189 (parámetros dx, dy, dz).
- **Patas:** listones con los extremos cortados en horizontal con el generador nuevo `gen:prism` (perfil en el plano YZ). No se perforan (solo las cajas `gen:box`).
- **Trasera del estante:** con la muesca para cables en el canto de arriba (hacia el 20 % del largo, 5 × 1,6 cm) y a unos 10,5 cm del borde de atrás del estante (medido con los agujeros de los dibujos de los pasos 2 y 10). Es un `gen:prism` con `axis: "z"` (no se perfora). En el paso 1 va tumbada sobre su cara, con las espigas en el canto de abajo.
- **Riostras:** van del cruce de cada pata hacia el centro, en el plano de la pata; la pletina queda a media profundidad del estante, unos 8 cm por dentro del travesaño (agujeros medidos en el dibujo del paso 10).
- **Pernos largos de las patas:** dos por travesaño, a 3,5 cm a cada lado del centro, donde los listones no tapan el agujero (más hacia las puntas, la pata pasa justo por encima y el agujero no se ve). El paso 11 lleva un círculo de detalle con el agujero antes de que entre el perno.
- **Dos personas:** el manual no lo dice con texto; lo dice el pictograma de la página 2 (dos personas sí, una sola tachada).
- **Medidas:** las del plano (90 × 55 × 75; patas de 74 × 52 por fuera; estante con la cara de abajo a 65 cm). Grosores, posiciones de herrajes y largo de las riostras son aproximados (no salen en el plano).
- **Pendiente:**
  - Los sí/no de los pasos 11 y 13 del manual (cómo asienta el ojo de la riostra) no están: no se entienden bien en el dibujo.
  - Los rebajes de las esquinas de delante del estante no están modelados.
  - Sin acabados ni vinculación.
