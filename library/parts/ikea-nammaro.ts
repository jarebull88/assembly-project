/**
 * Herrajes del módulo de sofá exterior NÄMMARÖ (manual AA-2317128-6, página 3). Hechos desde los dibujos del manual.
 * Convención: eje principal en +Y; el origen es la cara que apoya (bajo la cabeza), vástago hacia −Y.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { hexHole, lathe, screwThread, topMark, crossSlot } from '../shapes';
import { dowel, dowelHoles } from './ikea-hardware';
import { barrelNut, neiden } from './ikea-neiden';

const mm = 0.001;
const hole = (x: number, y: number, r: number) => new THREE.Path().absarc(x, y, r, 0, Math.PI * 2, true);

/** cabeza plana ancha con hueco hexagonal, de alto h por encima del origen */
function flatHead(r: number, h: number, hex: number) {
  const g = styledMesh(lathe([[0, 0], [r, 0], [r, h * 0.5], [r * 0.85, h], [0, h]], 36), { tone: 'metal', edges: 40 });
  g.add(topMark(hexHole(hex), h + 0.0001));
  return g;
}
const holesOf = (len: number, r: number) => [{ at: [0, -len, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len, r }];

/** taladro del vástago más el rebaje de la cabeza Ø15: si la cabeza queda hundida, la cara muestra el rebaje */
export const boltHoles = (len: number, r: number) => [...holesOf(len, r), { at: [0, 0, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len: 0.003, r: 0.0075 }];

const nut = neiden.find(e => e.id === 'lib:ikea-100514')!;

export const nammaro = [
  define({
    id: 'lib:ikea-128995', category: 'hardware', ikeaCode: '128995',
    description: 'Espiga de madera estriada Ø6 × 24 mm (la corta de la NÄMMARÖ; el manual avisa de no confundirla con la 128832). Origen en el centro, eje Y',
    build: () => dowel(0.003, 0.024),
    holes: () => dowelHoles(0.003, 0.024),
  }),
  define({
    id: 'lib:ikea-128832', category: 'hardware', ikeaCode: '128832',
    description: 'Espiga de madera estriada Ø8 × 36 mm (la larga de la NÄMMARÖ, para los extremos de los travesaños). Origen en el centro, eje Y',
    build: () => dowel(0.004, 0.036),
    holes: () => dowelHoles(0.004, 0.036),
  }),
  define({
    id: 'lib:ikea-117794', category: 'hardware', ikeaCode: '117794',
    description: 'Tornillo de rosca métrica M6 × 85 mm, con la rosca en todo el vástago y la punta roma, y cabeza plana Ø14 con hueco hexagonal (se aprieta con la llave en Z 100001; sujeta los travesaños al tablero). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = flatHead(7 * mm, 2.5 * mm, 2.4 * mm);
      g.add(screwThread(2.4 * mm, 3 * mm, -85 * mm, 0, 1 * mm, 'metal', 2 * mm));
      return g;
    },
    holes: () => boltHoles(0.085, 0.0032),
  }),
  define({
    id: 'lib:ikea-113134', category: 'hardware', ikeaCode: '113134',
    description: 'Perno de 95 mm con cabeza plana Ø14 y hueco hexagonal, caña lisa Ø6 y rosca métrica en los últimos 30 mm con punta afilada (atraviesa la pata y entra en la tuerca de barril 113153; el manual avisa de no confundirlo con el 117794). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = flatHead(7 * mm, 2.5 * mm, 2.4 * mm);
      g.add(styledMesh(lathe([[0, 0], [3 * mm, 0], [3 * mm, -62 * mm], [0, -62 * mm]], 20), { tone: 'metal', edges: 40 }));
      g.add(screwThread(2.4 * mm, 3 * mm, -95 * mm, -62.5 * mm, 1 * mm, 'metal', 4 * mm));
      return g;
    },
    holes: () => holesOf(0.095, 0.0034),
  }),
  define({ ...nut, id: 'lib:ikea-113153', ikeaCode: '113153', build: () => barrelNut({ H: 18 }), description: 'Tuerca de barril Ø10 × 18 mm (más larga que la 113107; el manual de la mesa de jardín avisa de no confundirlas): ranura para destornillador plano en la cara de arriba y un agujero roscado que la atraviesa por el medio, donde entra el perno 113134. Origen en la cara de arriba, cuerpo hacia −Y; el agujero roscado va en X' }),
  define({
    id: 'lib:ikea-113004', category: 'hardware', ikeaCode: '113004',
    description: 'Pasador liso de Ø6 × 55 mm (alinea las dos mitades del tablero de la mesa de 81 × 81). Origen en el centro, eje Y',
    build: () => styledMesh(lathe([[0, -27.5 * mm], [2.7 * mm, -27.5 * mm], [3 * mm, -27 * mm], [3 * mm, 27 * mm], [2.7 * mm, 27.5 * mm], [0, 27.5 * mm]], 24), { tone: 'metal', edges: 50 }),
    holes: () => dowelHoles(0.003, 0.055),
  }),
  define({
    id: 'lib:ikea-10065753', category: 'hardware', ikeaCode: '10065753',
    description: 'Arandela separadora de plástico Ø18 × 4 mm con agujero de Ø6,4 (va en el pasador 113004 y deja el hueco entre las dos mitades del tablero). Origen en la cara de abajo, eje Y',
    build: () => styledMesh(lathe([[3.2 * mm, 0], [9 * mm, 0], [9 * mm, 4 * mm], [3.2 * mm, 4 * mm], [3.2 * mm, 0]], 32), { tone: 'body', edges: 40 }),
  }),
  define({
    id: 'lib:ikea-10089543', category: 'hardware', ikeaCode: '10089543',
    description: 'Escuadra en U de acero (para unir este módulo con otros de la serie, no se usa aquí): pletina de 2 mm doblada en U, con dos orejas redondeadas de 45 × 40 mm con un agujero de Ø 9 mm cada una. Origen en el centro de la base',
    build: () => {
      const t = 2 * mm, g = new THREE.Group();
      g.add(styledMesh(new THREE.BoxGeometry(40 * mm, t, 45 * mm).translate(0, 0, 0), { tone: 'metal', edges: 30 }));
      for (const s of [-1, 1]) {
        const sh = new THREE.Shape(); sh.moveTo(-22.5 * mm, 0); sh.lineTo(22.5 * mm, 0); sh.lineTo(22.5 * mm, 28 * mm); sh.absarc(0, 28 * mm, 22.5 * mm, 0, Math.PI, false); sh.lineTo(-22.5 * mm, 0);
        sh.holes.push(hole(0, 30 * mm, 4.5 * mm));
        const geo = new THREE.ExtrudeGeometry(sh, { depth: t, bevelEnabled: false, curveSegments: 16 }).rotateY(Math.PI / 2).translate(s * 20 * mm - (s > 0 ? t : 0), 0, 0);
        g.add(styledMesh(geo, { tone: 'metal', edges: 30 }));
      }
      return g;
    },
  }),
  define({
    id: 'lib:ikea-114574', category: 'hardware', ikeaCode: '114574',
    description: 'Tornillo de madera de cabeza avellanada con huella de cruz, 4 × 25 mm (para unir este módulo con otros de la serie, no se usa aquí). Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [4 * mm, 0], [4 * mm, -0.5 * mm], [1.6 * mm, -3.2 * mm], [0, -3.2 * mm]], 28), { tone: 'metal', edges: 40 });
      const s = crossSlot(5 * mm, 0.9 * mm); s.position.y = 0.0002; g.add(s);
      g.add(screwThread(1.5 * mm, 2.2 * mm, -25 * mm, -2.8 * mm, 1.7 * mm, 'metal', 3 * mm));
      return g;
    },
    holes: () => holesOf(0.025, 0.002),
  }),
];
