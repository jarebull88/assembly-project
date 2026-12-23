/**
 * Herrajes del banco con respaldo NÄMMARÖ (manual AA-2308984-2, página 3). Hechos desde los dibujos del manual.
 * Convención: eje principal en +Y; el origen es la cara que apoya (bajo la cabeza), vástago hacia −Y.
 */
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { hexHole, lathe, screwThread, topMark } from '../shapes';
import { boltHoles } from './ikea-nammaro';
import { barrelNut, neiden } from './ikea-neiden';

const mm = 0.001;
function flatHead(r: number, h: number, hex: number) {
  const g = styledMesh(lathe([[0, 0], [r, 0], [r, h * 0.5], [r * 0.85, h], [0, h]], 36), { tone: 'metal', edges: 40 });
  g.add(topMark(hexHole(hex), h + 0.0001));
  return g;
}
/** taladro del vástago y rebaje de la cabeza (solo se ve si la cabeza va hundida en la madera) */
const holesOf = (len: number, r: number) => boltHoles(len, r);
const nut = neiden.find(e => e.id === 'lib:ikea-100514')!;

export const nammaroBench = [
  define({
    id: 'lib:ikea-106581', category: 'hardware', ikeaCode: '106581',
    description: 'Tornillo largo M6 × 100 mm con rosca en la mitad inferior y punta afilada, cabeza plana Ø14 con hueco hexagonal (el más largo del banco NÄMMARÖ; entra en una tuerca de barril 113107). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = flatHead(7 * mm, 2.5 * mm, 2.4 * mm);
      g.add(styledMesh(lathe([[0, 0], [3 * mm, 0], [3 * mm, -50 * mm], [0, -50 * mm]], 20), { tone: 'metal', edges: 40 }));
      g.add(screwThread(2.4 * mm, 3 * mm, -100 * mm, -50.5 * mm, 1 * mm, 'metal', 4 * mm));
      return g;
    },
    holes: () => holesOf(0.1, 0.0034),
  }),
  define({
    id: 'lib:ikea-105089', category: 'hardware', ikeaCode: '105089',
    description: 'Perno corto M6 × 55 mm, con rosca en casi todo el vástago, cabeza plana Ø14 con hueco hexagonal y punta roma (con la arandela 10089384 o con una tuerca de barril 113107). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = flatHead(7 * mm, 2.5 * mm, 2.4 * mm);
      g.add(styledMesh(lathe([[0, 0], [3 * mm, 0], [3 * mm, -12 * mm], [0, -12 * mm]], 20), { tone: 'metal', edges: 40 }));
      g.add(screwThread(2.4 * mm, 3 * mm, -55 * mm, -12.5 * mm, 1 * mm, 'metal', 2 * mm));
      return g;
    },
    holes: () => holesOf(0.055, 0.0032),
  }),
  define({ ...nut, id: 'lib:ikea-113107', ikeaCode: '113107', build: () => barrelNut({ H: 12.5 }), description: 'Tuerca de barril Ø10 × 12,5 mm (más corta que la 113153): ranura para destornillador plano en la cara de arriba y un agujero roscado que la atraviesa. Origen en la cara de arriba, cuerpo hacia −Y; el agujero roscado va en X' }),
  define({
    id: 'lib:ikea-10089384', category: 'hardware', ikeaCode: '10089384',
    description: 'Arandela plana de acero Ø18 × 2 mm con agujero de Ø7. Origen en la cara de abajo, eje Y',
    build: () => styledMesh(lathe([[3.5 * mm, 0], [9 * mm, 0], [9 * mm, 2 * mm], [3.5 * mm, 2 * mm]], 32), { tone: 'metal', edges: 40 }),
    holes: () => [],
  }),
];
