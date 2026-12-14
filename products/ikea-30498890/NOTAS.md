# LACK mueble TV 120x35x36 (30498890)

Manual AA-2248458-3 (10 viñetas). OJO: no es el mismo manual que el LACK mueble TV de 90 cm (`ikea-00625521`, que tiene balda con escuadras y plantilla): este es una
base (tablero de abajo con cuatro patas de 10 cm) y una caja (tablero de arriba con dos laterales de 5,5 cm), con más herrajes. `source/manual.pdf` no se borra
hasta que Jorge diga «publica». Generador: `scripts/products/ikea-30498890.py`. Dos acabados (blanco y negro-marrón 20498937) en una sola guía.

## Cómo está modelado
- Pasos 1–2: la base de pie (espiga en cada pata, el tablero de abajo baja sobre las patas y se atornilla con cuatro 104323 y la llave Allen 100092).
- Pasos 3–7 con el mueble boca abajo (como el manual): cuatro pernos 115312 en el tablero de arriba, los dos laterales sobre los pernos, cuatro excéntricas 130620
  (en las caras de dentro de los laterales), dos escuadras de pared 115753 con dos 100372 cada una y la base boca abajo sobre los laterales con cuatro 104323 más.
- Pasos 8–10: de pie junto a la pared, marcas con lápiz, dos tornillos de pared y dos placas 103693 con sus tapas 115754 (como en el otro mueble TV).
- Piezas nuevas (`library/parts/ikea-lack.ts`): 115312 (perno con manguito, misma forma que el 118331) y 130620 (excéntrica, igual que la 106720); el tornillo 104323 se hizo
  para la estantería de pared.

## Dudas
- Posición de los pernos (a 10 cm del centro de cada lateral), de las excéntricas (en la cara de dentro, a 3,4 cm del tablero) y de las escuadras (a 46 cm del centro): a ojo.
- La viñeta 7 pone la base con las patas hacia arriba; aquí baja desde arriba en esa posición y se atornilla desde el lado de las patas.
