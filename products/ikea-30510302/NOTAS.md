# NÄMMARÖ banco con respaldo de exterior (30510302)

- Manual AA-2308984-2 (en `source/`, sin subir; se borra con «publica»). 12 pasos + comprobación de piezas + fin = 14. Una persona; herramienta extra: destornillador plano.
- **Primera aproximación:** varios dibujos del manual (pasos 2 a 5) no quedan del todo claros; el reparto de piezas (asiento con travesaño delantero, respaldo, lateral izquierdo suelto con reposabrazos y pata delantera, lateral derecho ya armado) sale de los dibujos y de los recuentos de herrajes (4×106581, 6×117794, 4×105089, 4×128995, 8×113107, 2×10089384). Pendiente de que Jorge corrija el orden y la forma de los laterales.
- No se modelan los giros del banco de los pasos 3 a 11 (en el manual va tumbado de lado); solo el asiento boca abajo del paso 1.
- Herrajes nuevos en `library/parts/ikea-nammaro-bench.ts` (106581, 105089, 113107, 10089384). La tuerca de barril (`barrelNut` en `ikea-neiden.ts`) es hueca, con rosca por dentro y cara plana con ranura, hecha desde fotos de Jorge.
