/**
 * Herraje de la mesa auxiliar LACK (manual de una sola hoja). Hecho desde el dibujo del manual y fotos de Jorge.
 * Convención: eje principal en +Y; el origen es el punto enrasado con la superficie donde se monta la pieza.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { lathe, screwThread } from '../shapes';

const mm = 0.001;

export const lack = [
  define({
    id: 'lib:ikea-115980', category: 'hardware', ikeaCode: '115980',
    description: 'Tornillo doble de madera (sin cabeza): 60 mm de largo con rosca gruesa en las dos mitades, las dos puntas afinadas y un anillo (collar) de Ø 8,4 mm en el medio, que queda enrasado con la superficie. Una mitad entra en el tablero y la otra en la pata (se gira a mano). Origen en el collar, eje Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, -0.8 * mm], [4.2 * mm, -0.8 * mm], [4.2 * mm, 0.8 * mm], [0, 0.8 * mm]], 28), { tone: 'metal', edges: 40 }));
      const half = () => screwThread(2.5 * mm, 3.5 * mm, -30 * mm, -0.8 * mm, 2.6 * mm, 'metal', 7 * mm);
      g.add(half());
      const up = half(); up.rotation.x = Math.PI; g.add(up);     // la otra mitad: la misma rosca girada, con la punta hacia +Y
      return g;
    },
    holes: () => [{ at: [0, 0, 0], dir: [0, 1, 0], len: 0.03, r: 0.0028 }, { at: [0, -0.03, 0], dir: [0, 1, 0], len: 0.03, r: 0.0028 }],
  }),
];
