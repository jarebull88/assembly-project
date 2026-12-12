# PAX estructura 100x58x236: notas de trabajo

- **Acabados con la misma guía (`variants`):** blanco 80458207 (principal), efecto roble tinte blanco 60458208 (la referencia original de esta guía), beige grisáceo 00458206 y gris oscuro 20458205 (fotos en `media/photo*.jpg`). El 3D sigue blanco. La carpeta se llamaba `ikea-60458208`; renombrada al cambiar la principal (dic. 2026).

- **Nombre:** PAX · **Subtítulo (es):** Estructura armario, efecto roble tinte blanco, 100x58x236 cm
- **Referencia:** 60458208 (604.582.08) · **Manual:** AA-2174072-9 (24 páginas; el PDF se borra al terminar)
- **Montaje:** 2 personas, fijación a la pared obligatoria. No incluidos: destornillador plano, nivel, escalera, tornillos y tacos de pared.
- **Medidas (plano):** exterior 99,8 × 58 × 236,4 cm; interior 96,2 cm de ancho, 57,7 cm de fondo, 226 cm de alto.

## Pasos (21 viñetas → 19 pasos al unir las simétricas; + aviso de unión de dos estructuras)

1 levantar el paquete plegado · 2 despegar la cinta · 3–4 abrir los laterales (un solo paso) · 5 patas ×4 · 6 clips traseros · 7 zócalo trasero · 8 zócalo delantero · 9 clips delanteros · 10 soportes del fondo · 11–12 herrajes de esquina R y L (un solo paso) · 13 tablero superior · 14 bloquear herrajes · 15 fijaciones delanteras del tablero · 16 nivelar · 17 espigas en patas · 18 separadores de pared (máx. 22 mm) · 19 fijar a la pared · 20 tapas (clic) · 21 fondo. Página 23 (opcional): unir dos estructuras con 100402 + 100644.

## Herrajes (página 6)

10046278 ×2 · 10042543 ×2 (var. 10046300, 10046304) · 100823 ×2 · 10046275 ×2 · 100644 ×2 · 100402 ×2 · 101349 ×2 · 10042612 L ×1 (var. 10046271, 10046292) · 10042625 R ×1 (var. 10046294, 10046295) · 10094315 llave Allen ×1 · 10042610 ×2 (var. 10046296, 10046297) · 10108698 patas ×4 · 10042526 ×2 · 10120505 ×2.

## Modelado y simplificaciones

- La estructura viene plegada: los laterales cuelgan de dos «bisagras» (nodos `hinge-l`, `hinge-r`) en las esquinas traseras; el estado `folded` los deja plegados detrás de la trasera.
- Coordenadas: trasera en z = 0, frente en z = 0,58; tableros de 18 mm, trasera de 3 mm.
- **Colores de los plásticos:** la pata 10108698 es **negra** (confirmado con fotos; rehecha con nervios en estrella, pivotes de pala dentada, lengüeta de tres ondas y rueda moleteada; fondo 26 mm, por eso el clip trasero va en z = 0,088). Los herrajes de esquina L/R (10042612/10042625) están rehechos con fotos: 50 × 55 × 36 mm, agujero roscado Ø13 en x ±12, y −4 mm (separador y arandela en x ±0,442, y 2,306; la arandela apoya en el reborde, dentro de la cavidad) y pivote arriba al tablero; la tapa 10042610 se ajustó a su medida (z = 0,041). Hay fotos de esquinas en blanco y en beige: se dejan blancas. Clips, tapas y fijaciones siguen en blanco sin confirmar; se cambian en `library/parts/ikea-pax.ts`.
- Pata: sus pivotes entran por la boca de dos ranuras en bocallave del lateral y la pata se desliza en horizontal hacia el borde (delanteras hacia delante, traseras hacia atrás) y tiene una lengüeta de canto ondulado hacia el centro. Clip 10042526: placa que se engancha en la cara delantera de la pata trasera. El zócalo trasero (0,898 m) tiene una ranura vertical en cada extremo que baja sobre la lengüeta de la pata.
- Vistas de detalle en patas, clips y zócalo trasero.
- Pivotes del tablero superior (`top-pin-*`, `gen:pin`) para que se vean sus agujeros en los laterales.
- No se animan personas ni la escalera; se indican en los avisos.

## Revisión (dic. 2026)

Segunda pasada con el manual AA-2174072-9 (el mismo PDF para los tres acabados) y lo aprendido en las KALLAX:
- Ficha: referencia principal blanca con tres acabados más; herramienta «destornillador plano» (`tools.screwdriver-flat`), nivel y escalera como pide el manual (pág. 5).
- Animación: dos personas planas al levantar el paquete (paso 1, postura `lift`) y al abrir los laterales (paso 3); en la fijación a la pared (paso 17) los tornillos de pared entran por la arandela y el separador (nodos `wsc-l/r`, `lib:wall-screw`) con el destornillador plano y el nivel dibujados, cámara `wall-fix` más abierta y lupa sobre el herraje.
- Pendiente (decidir con Jorge): sí/no del manual (cinta sin tijeras, patas lo más bajas posible, tablero superior inclinado y no en vertical, tablero enrasado con los laterales); iconos de escalera y persona subida a ella; colores de clips, tapas y fijaciones (siguen en blanco, pendientes de fotos).

## Soporte del fondo 10046278 (remodelado, dic. 2026)

Dibujos de la pág. 6 y del detalle del paso 10: grapa en ⊓ con 16,5 mm entre patas (el espesor del zócalo trasero), pata de atrás en rejilla con un pivote redondo que entra en el agujero, y lengüeta en D prolongando la placa de arriba hacia delante para apoyar el fondo. **Interpretación mía:** se baja sobre el canto del zócalo trasero (antes se colocaba junto a la trasera); el fondo sube 3 mm (`y = 0,08`). Si el manual quiere decir otra cosa, se cambia en el generador (`brk-*`) y en la biblioteca.
