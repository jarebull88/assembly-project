/**
 * Herrajes del respaldo NÄMMARÖ (manual AA-2317113-1, página 3). Hechos desde los dibujos del manual.
 * Convención: eje principal en +Y; el origen es la cara que apoya (bajo la cabeza), vástago hacia −Y.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { crossSlot, hexHole, lathe, screwThread, topMark } from '../shapes';
import { boltHoles } from './ikea-nammaro';

const mm = 0.001;

export const nammaroBack = [
  define({
    id: 'lib:ikea-114575', category: 'hardware', ikeaCode: '114575',
    description: 'Perno corto M6 × 50 mm con rosca en todo el vástago, cabeza plana Ø14 con hueco hexagonal y punta roma (une cada soporte con el respaldo). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [7 * mm, 0], [7 * mm, 1.25 * mm], [5.95 * mm, 2.5 * mm], [0, 2.5 * mm]], 36), { tone: 'metal', edges: 40 });
      g.add(topMark(hexHole(2.4 * mm), 2.6 * mm));
      g.add(screwThread(2.4 * mm, 3 * mm, -50 * mm, 0, 1 * mm, 'metal', 2 * mm));
      return g;
    },
    holes: () => boltHoles(0.05, 0.0032),
  }),
  define({
    id: 'lib:ikea-106655', category: 'hardware', ikeaCode: '106655',
    description: 'Tornillo de madera de cabeza avellanada con huella de cruz, 4 × 52 mm (para fijar el respaldo al módulo). Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [4 * mm, 0], [4 * mm, -0.5 * mm], [1.6 * mm, -3.2 * mm], [0, -3.2 * mm]], 28), { tone: 'metal', edges: 40 });
      const s = crossSlot(5 * mm, 0.9 * mm); s.position.y = 0.0002; g.add(s);
      g.add(screwThread(1.5 * mm, 2.2 * mm, -52 * mm, -2.8 * mm, 1.7 * mm, 'metal', 4 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.052, 0], dir: [0, 1, 0], len: 0.052, r: 0.002 }],
  }),
  define({
    id: 'lib:ikea-10089542', category: 'hardware', ikeaCode: '10089542',
    description: 'Pletina de acero de 3 mm para fijar el respaldo al módulo: gancho en C en un extremo, pletina con un agujero avellanado y ala hacia arriba en el otro; 30 mm de ancho. Origen bajo la pletina, en el lado del gancho',
    build: () => {
      const t = 3, w = 30, s = new THREE.Shape(), r = 4;           // perfil en mm: x a lo largo, y arriba
      s.moveTo(18, -26); s.lineTo(r, -26); s.quadraticCurveTo(0, -26, 0, -26 + r); s.lineTo(0, t - r); s.quadraticCurveTo(0, t, r, t);
      s.lineTo(58 - r, t); s.quadraticCurveTo(58, t, 58, t + r); s.lineTo(58, 30); s.lineTo(58 + t, 30); s.lineTo(58 + t, r); s.quadraticCurveTo(58 + t, 0, 58 + t - r, 0);
      s.lineTo(t + 1, 0); s.quadraticCurveTo(t, 0, t, -1); s.lineTo(t, -26 + t + 1); s.quadraticCurveTo(t, -26 + t, t + 1, -26 + t); s.lineTo(18, -26 + t); s.closePath();
      const geo = new THREE.ExtrudeGeometry(s, { depth: w, bevelEnabled: false, curveSegments: 6 }).translate(0, 0, -w / 2).scale(mm, mm, mm);
      const g = styledMesh(geo, { tone: 'metal', edges: 30 });
      const h = topMark(new THREE.CircleGeometry(4.5 * mm, 28), t * mm + 0.0001); h.position.x = 26 * mm; g.add(h);
      return g;
    },
  }),
];
