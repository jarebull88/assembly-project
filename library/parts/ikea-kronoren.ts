/**
 * Herrajes de la mesita KRONÖREN (manual AA-2590317-2, página 3). Hechos desde los dibujos del manual.
 * Convención: eje principal en +Y; el origen es la cara de la cabeza (o la cara que apoya), vástago hacia −Y.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { hexHole, lathe, screwThread, topMark } from '../shapes';

const mm = 0.001;

/** tornillo de madera con cabeza avellanada y hueco hexagonal, cuello liso y rosca gruesa que se afina en la punta */
function woodScrew(len: number, neck: number) {
  const g = styledMesh(lathe([[0, 0], [5.2 * mm, 0], [5.2 * mm, -0.8 * mm], [3 * mm, -3.4 * mm], [3 * mm, -neck], [2.2 * mm, -neck - 0.6 * mm], [0, -neck - 0.6 * mm]], 32), { tone: 'metal', edges: 40 });
  g.add(screwThread(2 * mm, 3.4 * mm, -len, -neck, 2.8 * mm, 'metal', 5 * mm));
  g.add(topMark(hexHole(2.4 * mm), 0.0002));
  return g;
}
const screwHoles = (len: number) => [{ at: [0, -len, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len, r: 0.0025 },
  { at: [0, -0.004, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len: 0.0045, r: 0.0052 }];

export const kronoren = [
  define({
    id: 'lib:ikea-100295', category: 'hardware', ikeaCode: '100295',
    description: 'Tornillo de madera de cabeza avellanada con hueco hexagonal, 40 mm: cuello liso de 13 mm y rosca gruesa que se afina en la punta (el manual avisa de no confundirlo con el 100229, más largo). Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => woodScrew(40 * mm, 13 * mm),
    holes: () => screwHoles(0.04),
  }),
  define({
    id: 'lib:ikea-100229', category: 'hardware', ikeaCode: '100229',
    description: 'Tornillo de madera de cabeza avellanada con hueco hexagonal, 70 mm: cuello liso de 15 mm y rosca gruesa que se afina en la punta (el largo; atraviesa la pata y entra en la testa del travesaño). Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => woodScrew(70 * mm, 15 * mm),
    holes: () => screwHoles(0.07),
  }),
  define({
    id: 'lib:ikea-112357', category: 'hardware', ikeaCode: '112357',
    description: 'Deslizador de plástico para el pie de la pata: disco de Ø 20 mm y 4 mm de grueso con un vástago de Ø 8 × 12 mm con aletas que se clava en el agujero de la pata. Origen en la cara del disco que apoya en la pata, vástago hacia +Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [9.2 * mm, 0], [10 * mm, -1 * mm], [10 * mm, -3.2 * mm], [9.2 * mm, -4 * mm], [0, -4 * mm]], 32), { tone: 'dark', edges: 40 });
      g.add(styledMesh(new THREE.CylinderGeometry(2.6 * mm, 2.6 * mm, 12 * mm, 16).translate(0, 6 * mm, 0), { tone: 'dark', edges: 40 }));
      for (let i = 0; i < 3; i++) g.add(styledMesh(lathe([[0, 3 * mm + i * 3.2 * mm], [4 * mm, 3 * mm + i * 3.2 * mm], [2.6 * mm, 5.6 * mm + i * 3.2 * mm], [0, 5.6 * mm + i * 3.2 * mm]], 16), { tone: 'dark', edges: 40 }));
      return g;
    },
    holes: () => [{ at: [0, 0, 0], dir: [0, 1, 0], len: 0.012, r: 0.004 }],
  }),
];
