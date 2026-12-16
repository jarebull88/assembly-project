# GLADOM mesa/bandeja 45x53 (70337819 · 10534002 · 70578451 · 50411990)

Manual AA-2544923-1 (4 pasos; `source/manual.pdf`, no se borra hasta que Jorge diga «publica»). Principal: 70337819 (blanco); variantes
10534002 (azul claro), 70578451 (gris verdoso oscuro) y 50411990 (negro). Generador: `scripts/products/ikea-70337819.py`.

- **Estructura:** cuatro patas rectas en círculo de 39 cm (bajo el borde de la bandeja, de 45 cm), con dos cruces de tubo (dos barras
  cada una, diagonal completa de pata a pata) fijadas por su centro con un tornillo: la de arriba (123451, más larga) justo bajo el aro,
  y la de abajo (122202) cerca del suelo. El aro se baja sobre las cuatro patas y se fija a dos de ellas con dos tornillos 122202 más
  (en las otras dos solo se apoya). La bandeja se encaja encima, sin tornillos.
- **Alturas de las cruces y el aro:** el manual no las acota; están estimadas a ojo (cruz de arriba a 44,5 cm, de abajo a 8 cm, aro y
  patas hasta 49,5 cm, bandeja de 2,8 cm de borde hasta los 53 cm totales). Si Jorge tiene el plano con cotas exactas, ajustar.
- **Qué dos patas llevan el tornillo del aro:** elegidas a ojo (las opuestas «ne» y «sw» en el código); el manual no distingue cuáles.
- Piezas nuevas (`library/parts/ikea-gladom.ts`): tornillo 123451 (M6×30, más largo), tornillo 122202 (M6×16, más corto, mismo perfil de
  cabeza: el manual avisa de no confundirlos) y `lib:gladom-ring` (aro de tubo, un toro). La llave Allen reutiliza `lib:ikea-100006`
  (ya en la biblioteca, de la KNARREVIK). La bandeja es un `gen:lathe` con el perfil a ojo de la foto (plato con el borde algo realzado).
- Sin aviso de dos personas ni de fijación a la pared: mesa pequeña y ligera, una persona.
