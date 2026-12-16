# GLADOM mesa/bandeja 45x53 (70337819 · 10534002 · 70578451 · 50411990)

Manual AA-2544923-1 (4 pasos; `source/manual.pdf`, no se borra hasta que Jorge diga «publica»). Principal: 70337819 (blanco); variantes
10534002 (azul claro), 70578451 (gris verdoso oscuro) y 50411990 (negro). Generador: `scripts/products/ikea-70337819.py`.

- **Estructura** (rehecha tras la revisión de Jorge): dos bastidores, cada uno con dos patas opuestas soldadas a una barra arriba y otra
  abajo, que vienen plegados y se abren en cruz como una tijera (paso 1). El cruce de las barras de arriba se fija con el 123451 (largo)
  y el de abajo con un 122202 (corto). El aro se apoya en las muescas de los extremos de las barras de arriba, por dentro de las patas,
  y se atornilla por sus dos orejetas (sobre los extremos de una misma barra) con dos 122202. La bandeja, de chapa fina con el borde
  levantado, se encaja encima del aro, dentro de las patas, sin tornillos.
- **Medidas estimadas** (el manual no las acota): patas en un círculo de 43 cm hasta 53 cm de alto, barras de arriba a 49 cm y de
  abajo a 7 cm, aro de 40 cm, bandeja de 41 cm con 3 cm de borde.
- Piezas nuevas (`library/parts/ikea-gladom.ts`): tornillo 123451 (M6×30, más largo), tornillo 122202 (M6×16, más corto, mismo perfil de
  cabeza: el manual avisa de no confundirlos) y `lib:gladom-ring` (aro de tubo con dos orejetas). La llave Allen reutiliza `lib:ikea-100006`
  (ya en la biblioteca, de la KNARREVIK). La bandeja es un `gen:lathe` (chapa de 1,2 mm con el borde levantado).
- Sin aviso de dos personas ni de fijación a la pared: mesa pequeña y ligera, una persona.
