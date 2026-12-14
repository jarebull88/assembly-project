# LACK estante de pared 30x26 (50282177)

Manual AA-200208-15 (2 pasos: marcar con nivel y lápiz dos puntos a 225 mm, atornillar dos tornillos de pared y colgar el estante). Los tornillos
y tacos de pared no vienen incluidos, así que no hay lista de herrajes. `source/manual.pdf` no se borra hasta que Jorge diga «publica».
Generador: `scripts/products/ikea-50282177.py`.

## Cómo está modelado
- Pieza nueva `lib:lack-wall-shelf` (`library/parts/ikea-lack.ts`): bloque 30 × 26 × 5 cm con dos huecos en la cara de atrás (a 225 mm uno de otro)
  cerrados por una placa con ranura de ojo de cerradura: agujero grande abajo y ranura hacia arriba, de modo que el estante entra por el agujero
  y se baja 18 mm hasta que cuelga del extremo de arriba de la ranura. Usa `boxUnion` (ahora en `library/shapes.ts`).
- Pasos: comprobar piezas, marcar (con círculos sí/no del estante recto o torcido), tornillos de pared (círculos sí/no de la cabeza que sobresale)
  y colgar (con un detalle desde la pared de cómo la cabeza entra y el estante baja).
- Cuatro acabados (blanco, efecto roble tinte blanco, negro-marrón, rojo): una sola guía con `variants`. El rojo no tiene enlace a la ficha.

## Dudas
- La forma exacta de la placa de ojo de cerradura y la profundidad del hueco, a ojo desde el dibujo del manual.
