/**
 * Piezas de la mesa/bandeja GLADOM (manual AA-2544923-1): dos tornillos de cabeza plana con hueco hexagonal (123451,
 * más largo, para la cruz de arriba; 122202, más corto, para la cruz de abajo y para fijar el aro) y el aro que sujeta
 * la bandeja. La llave Allen es la misma 100006 de la KNARREVIK (`library/parts/ikea-knarrevik.ts`).
 * Convención: eje principal en +Y; el origen es la cara de arriba de la cabeza del tornillo, vástago hacia −Y.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { decalMark, hexHole, lathe, screwThread, topMark } from '../shapes';

const mm = 0.001;

function flatScrew(len: number) {
  const g = styledMesh(lathe([[0, 0], [5.6 * mm, 0], [3 * mm, -3.2 * mm], [0, -3.2 * mm]], 32), { tone: 'metal', edges: 40 });
  g.add(topMark(hexHole(2.4 * mm), 0.0002));
  g.add(screwThread(2 * mm, 2.8 * mm, -len, -3.2 * mm, 1.3 * mm, 'metal', 2.5 * mm));
  return g;
}

export const gladom = [
  define({
    id: 'lib:ikea-123451', category: 'hardware', ikeaCode: '123451',
    description: 'Tornillo de cabeza plana con hueco hexagonal, M6 × 30 mm (fija el centro de la cruz de arriba, bajo el aro; se aprieta con la llave Allen 100006). Más largo que el 122202, con la misma cabeza: cuidado de no confundirlos. Origen en la cara de arriba de la cabeza, vástago hacia −Y',
    build: () => flatScrew(30 * mm),
    holes: () => [{ at: [0, -0.03, 0], dir: [0, 1, 0], len: 0.03, r: 0.003 }],
  }),
  define({
    id: 'lib:ikea-122202', category: 'hardware', ikeaCode: '122202',
    description: 'Tornillo de cabeza plana con hueco hexagonal, M6 × 16 mm (fija el centro de la cruz de abajo y, dos más, el aro a dos patas; se aprieta con la llave Allen 100006). Más corto que el 123451, con la misma cabeza: cuidado de no confundirlos. Origen en la cara de arriba de la cabeza, vástago hacia −Y',
    build: () => flatScrew(16 * mm),
    holes: () => [{ at: [0, -0.016, 0], dir: [0, 1, 0], len: 0.016, r: 0.003 }],
  }),
  define({
    id: 'lib:gladom-ring', category: 'special', ikeaCode: null,
    description: 'Aro de tubo que se apoya en las muescas de los extremos de las barras de arriba, por dentro de las patas, y sujeta la bandeja. Tiene dos orejetas aplastadas con un agujero, en ±X, por donde se atornilla a la barra (tornillos 122202). r = radio del aro (al eje del tubo), tube = radio del tubo. En el plano XZ, centrado',
    defaults: { r: 0.2, tube: 0.005 },
    build: (p, c) => {
      const tone = c.tone ?? 'body', g = styledMesh(new THREE.TorusGeometry(p.r, p.tube, 12, 72).rotateX(Math.PI / 2), { tone, edges: 30 });
      for (const sx of [-1, 1]) {
        const tab = styledMesh(new THREE.BoxGeometry(0.018, 0.003, 0.014).translate(sx * p.r, 0.0005, 0), { tone, edges: 30 });
        g.add(tab);
        const h = decalMark(new THREE.CircleGeometry(0.0035, 20).rotateX(-Math.PI / 2)); h.position.set(sx * p.r, 0.0022, 0); g.add(h);
      }
      return g;
    },
  }),
];
