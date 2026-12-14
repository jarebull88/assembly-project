/**
 * Herrajes de la mesita KNARREVIK (manual AA-2547696-1, página 6). Hechos desde los dibujos del manual.
 * Convención: eje principal en +Y; el origen es el punto enrasado con la superficie donde se monta la pieza.
 */
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { hexHole, lathe, screwThread, topMark } from '../shapes';
import { allenKey } from './ikea-hardware';

const mm = 0.001;

export const knarrevik = [
  define({
    id: 'lib:ikea-10118490', category: 'hardware', ikeaCode: '10118490',
    description: 'Tornillo de rosca métrica M6 × 12 mm con cabeza plana ancha Ø12 y hueco hexagonal (variante 10118469; une cada pata al borde del tablero y de la balda; se aprieta con la llave Allen 100006). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [6 * mm, 0], [6 * mm, 1.3 * mm], [5.4 * mm, 2.2 * mm], [0, 2.2 * mm]], 36), { tone: 'black', edges: 40 });
      g.add(topMark(hexHole(2.2 * mm), 2.2 * mm + 0.0002));
      g.add(screwThread(2.6 * mm, 3 * mm, -12 * mm, 0, 1 * mm, 'black', 1 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.012, 0], dir: [0, 1, 0], len: 0.012, r: 0.003 }],
  }),
  define({
    id: 'lib:ikea-100006', category: 'tool', ikeaCode: '100006',
    description: 'Llave Allen en L, varilla hexagonal con codo curvo (la de la KNARREVIK). Origen en la punta del brazo largo (+Y, 70 mm); brazo corto hacia +X',
    build: () => allenKey(),
  }),
];
