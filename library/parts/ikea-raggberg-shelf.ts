/**
 * Herrajes del perchero con estante RAGGBERG (manual AA-2550269-3, página 10). Hechos desde los dibujos del manual.
 * Convención: eje principal en +Y; el origen es la cara que apoya, vástago hacia −Y.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { domeHead, lathe, screwThread, starMark } from '../shapes';

const mm = 0.001;

/** tornillo de madera de cabeza alomada con huella de estrella y rosca fina que se afina en la punta */
function panScrew(len: number) {
  const g = new THREE.Group();
  g.add(domeHead(3.6 * mm, 0, 2.6 * mm));
  g.add(starMark(1.8 * mm, 2.6 * mm + 0.0001));
  g.add(screwThread(1.4 * mm, 2.1 * mm, -len, 0, 1.6 * mm, 'metal', 4 * mm));
  return g;
}

export const raggbergShelf = [
  define({
    id: 'lib:ikea-109564', category: 'hardware', ikeaCode: '109564',
    description: 'Tornillo de madera de cabeza alomada con huella de estrella, 4 × 30 mm (sujeta el pomo 10132117 por dentro del frente; el manual avisa de no confundirlo con el 109562, más corto). Origen bajo la cabeza, vástago hacia −Y',
    build: () => panScrew(30 * mm),
    holes: () => [{ at: [0, -0.03, 0], dir: [0, 1, 0], len: 0.0305, r: 0.0019 }],
  }),
  define({
    id: 'lib:ikea-109562', category: 'hardware', ikeaCode: '109562',
    description: 'Tornillo de madera de cabeza alomada con huella de estrella, 4 × 20 mm (sujeta la barra por detrás de la trasera; el manual avisa de no confundirlo con el 109564, más largo). Origen bajo la cabeza, vástago hacia −Y',
    build: () => panScrew(20 * mm),
    holes: () => [{ at: [0, -0.02, 0], dir: [0, 1, 0], len: 0.0205, r: 0.0019 }],
  }),
  define({
    id: 'lib:ikea-10132117', category: 'hardware', ikeaCode: '10132117',
    description: 'Pomo de madera para colgar: cuello de Ø 22 mm y cabeza de Ø 30 mm con la cara de delante abombada, 25 mm de largo. Origen en la base (apoya en el frente), hacia +Y',
    build: () => styledMesh(lathe([[0, 0], [11 * mm, 0], [11 * mm, 7 * mm], [13.5 * mm, 9 * mm], [15 * mm, 12 * mm], [15 * mm, 21 * mm], [14 * mm, 23.5 * mm], [11 * mm, 25 * mm], [0, 25.6 * mm]], 40), { tone: 'body', edges: 35 }),
  }),
];
