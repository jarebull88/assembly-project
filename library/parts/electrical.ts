import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';

export const electrical = [
  define({
    id: 'lib:gu10-bulb', category: 'electrical',
    description: 'Bombilla GU10 (se vende aparte). Origen en la lente, patillas hacia +Y',
    build: () => {
      const g = new THREE.Group();
      const prof = [[0.001, 0], [0.025, 0], [0.025, 0.004], [0.017, 0.038], [0.013, 0.05], [0.001, 0.05]].map(([x, y]) => new THREE.Vector2(x, y));
      g.add(styledMesh(new THREE.LatheGeometry(prof, 40)));
      const lens = styledMesh(new THREE.CircleGeometry(0.0235, 40).rotateX(Math.PI / 2), { tone: 'lens', outline: false, edges: false, shadow: false });
      lens.position.y = -0.0006; g.add(lens);
      for (const x of [-0.008, 0.008]) {
        const pin = styledMesh(new THREE.CylinderGeometry(0.0018, 0.0018, 0.012, 10).translate(0, 0.006, 0), { tone: 'metal', outline: false });
        pin.position.set(x, 0.05, 0); g.add(pin);
        const k = styledMesh(new THREE.SphereGeometry(0.003, 10, 8), { tone: 'metal', outline: false, edges: false });
        k.position.set(x, 0.063, 0); g.add(k);
      }
      return g;
    },
  }),
];
