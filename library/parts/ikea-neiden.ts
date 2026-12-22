/**
 * Herrajes de la cama NEIDEN (manual AA-2044863-5, página 3). Hechos desde los dibujos del manual.
 * Convención: eje principal en +Y; el origen es la cara que apoya (bajo la cabeza), vástago hacia −Y.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { crossSlot, domeHead, hexHole, lathe, screwThread, topMark } from '../shapes';
import { dowel, dowelHoles } from './ikea-hardware';

const mm = 0.001;
const hole = (x: number, y: number, r: number) => new THREE.Path().absarc(x, y, r, 0, Math.PI * 2, true);
/** contorno de un rectángulo con las puntas redondeadas (radio r) */
function slab(x0: number, y0: number, x1: number, y1: number, r: number) {
  const s = new THREE.Shape();
  s.moveTo(x0 + r, y0); s.lineTo(x1 - r, y0); s.absarc(x1 - r, y0 + r, r, -Math.PI / 2, 0, false); s.lineTo(x1, y1 - r);
  s.absarc(x1 - r, y1 - r, r, 0, Math.PI / 2, false); s.lineTo(x0 + r, y1); s.absarc(x0 + r, y1 - r, r, Math.PI / 2, Math.PI, false);
  s.lineTo(x0, y0 + r); s.absarc(x0 + r, y0 + r, r, Math.PI, Math.PI * 1.5, false);
  return s;
}

/** cabeza plana ancha (Ø 2r) con hueco hexagonal, de alto h por encima del origen */
function wideHead(r: number, h: number, hex: number) {
  const g = styledMesh(lathe([[0, 0], [r, 0], [r, h * 0.5], [r * 0.85, h], [0, h]], 36), { tone: 'metal', edges: 40 });
  g.add(topMark(hexHole(hex), h + 0.0001));
  return g;
}
/** perno largo de rosca métrica para tuerca de barril: cabeza plana Ø18, caña lisa Ø6 y rosca en los últimos 25 mm con punta */
function longBolt(len: number) {
  const g = wideHead(9 * mm, 2.5 * mm, 2.4 * mm);
  g.add(styledMesh(lathe([[0, 0], [3 * mm, 0], [3 * mm, -(len - 25 * mm)], [0, -(len - 25 * mm)]], 20), { tone: 'metal', edges: 40 }));
  g.add(screwThread(2.4 * mm, 3 * mm, -len, -(len - 25.5 * mm), 1 * mm, 'metal', 3 * mm));
  return g;
}
const boltHoles = (len: number) => [{ at: [0, -len, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len, r: 0.0035 }];


/**
 * Tuerca de barril como las de las fotos: cilindro Ø10 × 15 con la cara de arriba plana y una ranura para destornillador,
 * y un agujero que lo atraviesa por el medio (hueco de verdad, con la rosca de tornillo por dentro).
 */
export function barrelNut() {
  const R = 5 * mm, H = 15 * mm, HY = -8 * mm, HR = 3 * mm, N = 192, M = 90;
  const pos: number[] = [], idx: number[] = [];
  const vert = (x: number, y: number, z: number) => { pos.push(x, y, z); return pos.length / 3 - 1; };
  const inHole = (th: number, y: number) => { const z = R * Math.sin(th); return Math.abs(Math.cos(th)) > 0.3 && (y - HY) ** 2 + z * z < HR * HR; };
  const grid: number[][] = [];
  for (let j = 0; j <= M; j++) { grid.push([]); for (let i = 0; i < N; i++) { const th = (i / N) * Math.PI * 2; grid[j].push(vert(R * Math.cos(th), -(j / M) * H, R * Math.sin(th))); } }
  for (let j = 0; j < M; j++) for (let i = 0; i < N; i++) {
    const i2 = (i + 1) % N, thc = ((i + 0.5) / N) * Math.PI * 2, yc = -((j + 0.5) / M) * H;
    if (inHole(thc, yc)) continue;
    idx.push(grid[j][i], grid[j][i2], grid[j + 1][i], grid[j][i2], grid[j + 1][i2], grid[j + 1][i]);
  }
  for (const [y, up] of [[0, true], [-H, false]] as [number, boolean][]) {
    const c = vert(0, y, 0), row = y === 0 ? grid[0] : grid[M];
    for (let i = 0; i < N; i++) { const a = row[i], b = row[(i + 1) % N]; idx.push(...(up ? [c, b, a] : [c, a, b])); }
  }
  const geo = new THREE.BufferGeometry();
  geo.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); geo.setIndex(idx); geo.computeVertexNormals();
  const g = styledMesh(geo, { tone: 'metal', edges: 40 });
  g.add(topMark(new THREE.PlaneGeometry(7 * mm, 1.2 * mm), 0.0001));
  // rosca por dentro del agujero (eje X): un tubo con filetes que se asoma a los dos lados
  const wall = new THREE.CylinderGeometry(HR, HR, 10 * mm, 32, 1, true);
  const wi = wall.index!.array as unknown as number[];
  for (let k = 0; k < wi.length; k += 3) { const t = wi[k + 1]; wi[k + 1] = wi[k + 2]; wi[k + 2] = t; }       // cara hacia dentro
  wall.computeVertexNormals();
  const tube = styledMesh(wall, { tone: 'dark', edges: false, outline: false });
  tube.rotation.z = Math.PI / 2; tube.position.set(0, HY, 0); g.add(tube);
  const th = screwThread(2.4 * mm, HR - 0.1 * mm, -4.4 * mm, 4.4 * mm, 0.8 * mm, 'metal', 0, false);
  th.rotation.z = Math.PI / 2; th.position.set(0, HY, 0); g.add(th);
  return g;
}

export const neiden = [
  define({
    id: 'lib:ikea-101348', category: 'hardware', ikeaCode: '101348',
    description: 'Espiga de madera estriada Ø8 × 30 mm (la corta de la NEIDEN). Origen en el centro, eje Y',
    build: () => dowel(0.004, 0.03),
    holes: () => dowelHoles(0.004, 0.03),
  }),
  define({
    id: 'lib:ikea-101357', category: 'hardware', ikeaCode: '101357',
    description: 'Espiga de madera estriada Ø10 × 40 mm (la larga de la NEIDEN). Origen en el centro, eje Y',
    build: () => dowel(0.005, 0.04),
    holes: () => dowelHoles(0.005, 0.04),
  }),
  define({
    id: 'lib:ikea-128780', category: 'hardware', ikeaCode: '128780',
    description: 'Pasador liso de madera Ø10 × 40 mm con las puntas redondeadas (centra el larguero del medio en los travesaños). Origen en el centro, eje Y',
    build: () => styledMesh(lathe([[0, -20 * mm], [3.5 * mm, -20 * mm], [5 * mm, -18 * mm], [5 * mm, 18 * mm], [3.5 * mm, 20 * mm], [0, 20 * mm]], 28), { edges: 40 }),
    holes: () => dowelHoles(0.005, 0.04),
  }),
  define({
    id: 'lib:ikea-100217', category: 'hardware', ikeaCode: '100217',
    description: 'Tornillo de cabeza avellanada con hueco hexagonal, cuello liso grueso y rosca gruesa de madera que se afina en la punta, 35 mm (se aprieta con la llave en Z 100001). Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [5.4 * mm, 0], [5.4 * mm, -0.8 * mm], [3.2 * mm, -3.6 * mm], [3.2 * mm, -12 * mm], [2.2 * mm, -12.6 * mm], [0, -12.6 * mm]], 32), { tone: 'metal', edges: 40 });
      g.add(screwThread(2 * mm, 3.6 * mm, -35 * mm, -12.4 * mm, 3 * mm, 'metal', 5 * mm));
      g.add(topMark(hexHole(2.4 * mm), 0.0002));
      return g;
    },
    holes: () => [{ at: [0, -0.035, 0], dir: [0, 1, 0], len: 0.035, r: 0.0026 }, { at: [0, -0.004, 0], dir: [0, 1, 0], len: 0.0045, r: 0.0054 }],
  }),
  define({
    id: 'lib:ikea-128745', category: 'hardware', ikeaCode: '128745',
    description: 'Tornillo largo de madera con cabeza plana ancha Ø18 y hueco hexagonal, cuello liso y rosca gruesa, 70 mm (atraviesa la pata y entra en la punta del travesaño; llave Allen 100092 en su mango). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = wideHead(9 * mm, 2.5 * mm, 2.4 * mm);
      g.add(styledMesh(lathe([[0, 0], [3.2 * mm, 0], [3.2 * mm, -24 * mm], [2.4 * mm, -25 * mm], [0, -25 * mm]], 24), { tone: 'metal', edges: 40 }));
      g.add(screwThread(2.4 * mm, 3.8 * mm, -70 * mm, -24.5 * mm, 3 * mm, 'metal', 6 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.07, 0], dir: [0, 1, 0], len: 0.07, r: 0.0034 }],
  }),
  define({
    id: 'lib:ikea-120209', category: 'hardware', ikeaCode: '120209',
    description: 'Perno largo de 120 mm: cabeza plana Ø18 con hueco hexagonal, caña lisa Ø6 y rosca métrica en los últimos 25 mm con punta (une cada larguero con la cabecera y los pies, con la tuerca 100514; el manual avisa de no confundirlo con el 120208, más corto). Origen bajo la cabeza, vástago hacia −Y',
    build: () => longBolt(120 * mm),
    holes: () => boltHoles(0.12),
  }),
  define({
    id: 'lib:ikea-120208', category: 'hardware', ikeaCode: '120208',
    description: 'Perno de 90 mm como el 120209 pero más corto (une el larguero del medio con los travesaños, con la tuerca 100514). Origen bajo la cabeza, vástago hacia −Y',
    build: () => longBolt(90 * mm),
    holes: () => boltHoles(0.09),
  }),
  define({
    id: 'lib:ikea-100514', category: 'hardware', ikeaCode: '100514',
    description: 'Tuerca de barril Ø10 × 15 mm: cilindro de acero con una ranura para destornillador plano en la cara de arriba y un agujero roscado que lo atraviesa por el medio (ahí entra el perno). Origen en la cara de arriba, cuerpo hacia −Y; el agujero roscado va en X',
    build: () => barrelNut(),
    holes: () => [{ at: [0, -0.015, 0], dir: [0, 1, 0], len: 0.0155, r: 0.005 }],
  }),
  define({
    id: 'lib:ikea-109594', category: 'hardware', ikeaCode: '109594',
    description: 'Tornillo de madera de cabeza avellanada con huella de cruz, 4 × 20 mm (fija las escuadras 10036350 al larguero). Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [3.8 * mm, 0], [3.8 * mm, -0.5 * mm], [1.5 * mm, -3 * mm], [0, -3 * mm]], 28), { tone: 'metal', edges: 40 });
      const s = crossSlot(5 * mm, 0.9 * mm); s.position.y = 0.0002; g.add(s);
      g.add(screwThread(1.4 * mm, 2 * mm, -20 * mm, -2.6 * mm, 1.6 * mm, 'metal', 3 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.02, 0], dir: [0, 1, 0], len: 0.02, r: 0.0019 }],
  }),
  define({
    id: 'lib:ikea-146899', category: 'hardware', ikeaCode: '146899',
    description: 'Tornillo de madera de cabeza alomada con huella de cruz, 4 × 16 mm (fija la escuadra 10036350 a la punta del travesaño). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(domeHead(3.8 * mm, 0, 2.6 * mm));
      const s = crossSlot(4.8 * mm, 0.9 * mm); s.position.y = 2.6 * mm; g.add(s);
      g.add(screwThread(1.4 * mm, 2.1 * mm, -16 * mm, 0, 1.6 * mm, 'metal', 3 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.016, 0], dir: [0, 1, 0], len: 0.0165, r: 0.0019 }],
  }),
  define({
    id: 'lib:ikea-10036350', category: 'hardware', ikeaCode: '10036350',
    description: 'Escuadra de acero (variante 114199): pletina vertical de 64 × 24 × 2 mm con las puntas redondeadas, dos agujeros grandes en los extremos y dos pequeños en el medio para los tornillos 109594, y una pestaña redonda de 24 mm que sale abajo en ángulo recto con un agujero para el tornillo 146899. Origen en la esquina de dentro del pliegue: la pletina en el plano z = 0 hacia +Y, la pestaña hacia +Z con su cara de arriba en y = 0',
    build: () => {
      const t = 2 * mm, g = new THREE.Group();
      const up = slab(-32 * mm, -t, 32 * mm, 24 * mm, 6 * mm);
      up.holes.push(hole(-24 * mm, 13 * mm, 3.4 * mm), hole(24 * mm, 13 * mm, 3.4 * mm), hole(-8 * mm, 13 * mm, 2 * mm), hole(8 * mm, 13 * mm, 2 * mm));
      g.add(styledMesh(new THREE.ExtrudeGeometry(up, { depth: t, bevelEnabled: false, curveSegments: 12 }).translate(0, 0, -t), { tone: 'metal', edges: 30 }));
      const tab = new THREE.Shape(); tab.moveTo(-12 * mm, 0); tab.lineTo(12 * mm, 0); tab.lineTo(12 * mm, 12 * mm); tab.absarc(0, 12 * mm, 12 * mm, 0, Math.PI, false); tab.lineTo(-12 * mm, 0);
      tab.holes.push(hole(0, 12 * mm, 2.2 * mm));
      g.add(styledMesh(new THREE.ExtrudeGeometry(tab, { depth: t, bevelEnabled: false, curveSegments: 16 }).rotateX(Math.PI / 2).translate(0, 0, 0), { tone: 'metal', edges: 30 }));
      return g;
    },
  }),
];
