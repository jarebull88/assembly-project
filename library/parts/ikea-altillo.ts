/**
 * Herrajes del altillo BILLY (manual AA-2287627-4, página 7) que no estaban en la biblioteca.
 * Convención: eje principal en +Y; el origen es el punto enrasado con la superficie donde se monta la pieza.
 * Hechos desde los dibujos del manual (sin fotos).
 */
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { crossSlot, lathe, screwThread, starMark } from '../shapes';
import { camLock, camLockHoles } from './ikea-hardware';

const mm = 0.001;

export const altillo = [
  define({
    id: 'lib:ikea-103114', category: 'hardware', ikeaCode: '103114',
    description: 'Excéntrica Ø15 × 11,5 mm con hueco en cruz (se gira con destornillador de estrella): la del tablero de arriba del altillo BILLY. Origen en la cara de la tapa, cuerpo hacia −Y',
    build: () => camLock('cross'),
    holes: () => camLockHoles(),
  }),
  define({
    id: 'lib:ikea-108001', category: 'hardware', ikeaCode: '108001',
    description: 'Perno de unión con cabeza de estrella, manguito de plástico gris de Ø9 × 12 mm bajo la cabeza y rosca de madera, 34 mm (une el altillo con la librería de abajo). Origen bajo el manguito, rosca hacia −Y; la cabeza queda a +16 mm',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [4.5 * mm, 0], [4.5 * mm, 12 * mm], [0, 12 * mm]], 28), { tone: 'soft', edges: 40 });  // manguito
      g.add(styledMesh(lathe([[0, 12 * mm], [2 * mm, 12 * mm], [2 * mm, 13 * mm], [3.6 * mm, 13 * mm], [3.6 * mm, 15.2 * mm], [2.8 * mm, 16 * mm], [0, 16 * mm]], 28), { tone: 'metal', edges: 40 }));
      g.add(starMark(1.5 * mm, 16.01 * mm));
      g.add(screwThread(2 * mm, 3.4 * mm, -22 * mm, 0, 2.6 * mm, 'metal', 5 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.022, 0], dir: [0, 1, 0], len: 0.022, r: 0.0034 }],
  }),
  define({
    id: 'lib:ikea-114667', category: 'hardware', ikeaCode: '114667',
    description: 'Tornillo de madera de cabeza ancha con arandela (Ø12) y huella de estrella, rosca fina y punta, 40 mm. Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [6 * mm, 0], [6 * mm, 1 * mm], [3 * mm, 3 * mm], [0, 3 * mm]], 32), { tone: 'metal', edges: 40 });
      const s = crossSlot(0.005, 0.0009); s.position.y = 3 * mm; g.add(s);
      g.add(styledMesh(lathe([[0, 0], [1.6 * mm, 0], [1.6 * mm, -26 * mm], [0, -26 * mm]], 16), { tone: 'metal', edges: 40 }));
      g.add(screwThread(1.5 * mm, 2.7 * mm, -40 * mm, -22 * mm, 2.4 * mm, 'metal', 5 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.04, 0], dir: [0, 1, 0], len: 0.04, r: 0.0016 }],
  }),
];
