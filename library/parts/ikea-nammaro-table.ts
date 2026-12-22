/**
 * Piezas de la mesa de exterior NÄMMARÖ 75 × 63 (manual AA-2307895-1). Hechas desde los dibujos del manual.
 * Herrajes: eje principal en +Y.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { crossSlot, decalMark, lathe, screwThread } from '../shapes';
import { barrelNut } from './ikea-neiden';

const mm = 0.001;
const hole = (x: number, y: number, r: number) => new THREE.Path().absarc(x, y, r, 0, Math.PI * 2, true);
const poly = (n: number, r: (i: number) => number, a0 = 0) => {
  const p = new THREE.Path();
  for (let i = 0; i <= n; i++) { const a = a0 - (i / n) * Math.PI * 2, x = r(i % n) * Math.cos(a), y = r(i % n) * Math.sin(a); if (i) p.lineTo(x, y); else p.moveTo(x, y); }
  return p;
};
const extrudeY = (s: THREE.Shape, h: number, seg = 24) => new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false, curveSegments: seg }).rotateX(-Math.PI / 2);
/** superficie cerrada a partir de caras planas (vértices en orden, mirando desde fuera) */
function faces(list: number[][][]) {
  const pos: number[] = [];
  for (const f of list) for (let i = 1; i < f.length - 1; i++) pos.push(...f[0], ...f[i], ...f[i + 1]);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3)); g.computeVertexNormals();
  return g;
}

export const nammaroTable = [
  define({
    id: 'lib:nammaro-table-leg', category: 'special',
    description: 'Pata de la mesa NÄMMARÖ: listón de 45 × 45 × 718 mm sobre un taco de 8 mm; arriba, el canto de dentro (+X +Z) lleva un chaflán con el agujero de la varilla, y en la testa está el de la tuerca de barril. Origen en el suelo, en el centro',
    build: () => {
      const a = 22.5 * mm, y0 = 8 * mm, y1 = 726 * mm, c = 15 * mm, yc = y1 - 62 * mm, yt = yc - 28 * mm, e = a - c;
      const g = styledMesh(faces([
        [[-a, y0, -a], [a, y0, -a], [a, y0, a], [-a, y0, a]],                                            // testa de abajo
        [[-a, y0, -a], [-a, y1, -a], [a, y1, -a], [a, y0, -a]],                                          // cara −Z
        [[-a, y0, -a], [-a, y0, a], [-a, y1, a], [-a, y1, -a]],                                          // cara −X
        [[-a, y0, a], [a, y0, a], [a, yt, a], [e, yc, a], [e, y1, a], [-a, y1, a]],                      // cara +Z
        [[a, y1, -a], [a, y1, e], [a, yc, e], [a, yt, a], [a, y0, a], [a, y0, -a]],                      // cara +X
        [[a, yt, a], [a, yc, e], [e, yc, a]], [[e, yc, a], [a, yc, e], [a, y1, e], [e, y1, a]],          // chaflán
        [[-a, y1, -a], [-a, y1, a], [e, y1, a], [a, y1, e], [a, y1, -a]],                                // testa de arriba
      ]), { tone: 'body', edges: 20 });
      g.add(styledMesh(new THREE.BoxGeometry(36 * mm, 8 * mm, 36 * mm).translate(0, 4 * mm, 0), { tone: 'dark' }));
      const top = decalMark(new THREE.CircleGeometry(6.3 * mm, 28).rotateX(-Math.PI / 2)); top.position.y = y1 + 0.0002; g.add(top);
      const side = decalMark(new THREE.CircleGeometry(4.6 * mm, 28)); side.rotation.y = Math.PI / 4;
      const d = (a - c / 2) + 0.0002; side.position.set(d, 699 * mm, d); g.add(side);
      return g;
    },
  }),
  define({
    id: 'lib:nammaro-corner-plate', category: 'special',
    description: 'Escuadra de esquina de la mesa NÄMMARÖ, ya atornillada al tablero: chapa de acero doblada que cruza la esquina entre dos travesaños, con nervios y un agujero en medio para la varilla. Origen en la esquina de los travesaños, a media altura; +Z hacia el centro de la mesa',
    build: () => {
      const q = Math.SQRT1_2, a = 55, f = 82, t = 2, h = 46;
      // perfil en planta (u = X, v = Z), en mm: alas pegadas a los travesaños y tramo recto en medio
      const s = new THREE.Shape(), k = t / q;
      const P = (l: number, sx: number, n = 0) => new THREE.Vector2(sx * (l * q - n * q), l * q + n * q);
      const out = [P(f, 1), P(a, 1), P(a, -1), P(f, -1)], inn = [P(f, -1, t), new THREE.Vector2(-(a * q) + k * 0.29, a * q + t), new THREE.Vector2(a * q - k * 0.29, a * q + t), P(f, 1, t)];
      s.setFromPoints([...out, ...inn].map(p => new THREE.Vector2(p.x * mm, -p.y * mm)));
      const g = styledMesh(extrudeY(s, h * mm).translate(0, -h / 2 * mm, 0), { tone: 'metal', edges: 12 });
      const z = a * q + t;
      for (const y of [-13, 13]) g.add(styledMesh(new THREE.BoxGeometry(62 * mm, 6 * mm, 3 * mm).translate(0, y * mm, (z + 1.5) * mm), { tone: 'metal' }));
      const o = decalMark(new THREE.CircleGeometry(5 * mm, 28)); o.position.set(0, 0, z * mm + 0.0002); g.add(o);
      for (const sx of [-1, 1]) for (const y of [-14, 14]) {
        const scr = styledMesh(lathe([[0, 0], [4 * mm, 0], [3.4 * mm, 1.8 * mm], [0, 2.2 * mm]], 20), { tone: 'metal', edges: 50 });
        const m = crossSlot(4 * mm, 0.8 * mm); m.position.y = 0.0023; scr.add(m);
        const w = new THREE.Group(); w.add(scr); scr.rotation.x = Math.PI / 2; w.rotation.y = -sx * Math.PI / 4;
        const p = P(71, sx, t); w.position.set(p.x * mm, y * mm, p.y * mm); g.add(w);
      }
      return g;
    },
  }),
  define({
    id: 'lib:ikea-124419', category: 'hardware', ikeaCode: '124419',
    description: 'Varilla roscada M8 × 70 mm (se enrosca en la tuerca de barril 116562 de la pata y atraviesa la escuadra de la esquina). Origen en el centro, eje Y',
    build: () => screwThread(3.3 * mm, 4 * mm, -35 * mm, 35 * mm, 1.25 * mm, 'metal', 0),
  }),
  define({
    id: 'lib:ikea-116562', category: 'hardware', ikeaCode: '116562',
    description: 'Tuerca de barril Ø12 × 30 mm con rosca M8 de lado a lado y ranura para destornillador plano; una muesca en el costado (+X) marca el lado por el que entra la varilla. Origen en la cara de arriba, cuerpo hacia −Y; la rosca va en X',
    build: () => {
      const g = barrelNut({ R: 6, H: 30, HY: -17, RC: 4.7, RT: 4, RI: 3.4, XT: 3.5 });
      const n = decalMark(new THREE.CylinderGeometry(6.03 * mm, 6.03 * mm, 1.2 * mm, 20, 1, true, Math.PI / 2 - 0.75, 1.5));
      n.position.y = -8 * mm; g.add(n);
      return g;
    },
  }),
  define({
    id: 'lib:ikea-106675', category: 'hardware', ikeaCode: '106675',
    description: 'Arandela de muelle (partida) para M8: Ø14,8 × 2 mm con un corte en diagonal. Origen en la cara de abajo, eje Y',
    build: () => {
      const s = new THREE.Shape(), a = 0.07, R = 7.4 * mm, r = 4.2 * mm;
      s.absarc(0, 0, R, a, Math.PI * 2 - a, false); s.absarc(0, 0, r, Math.PI * 2 - a - 0.12, a - 0.12, true); s.closePath();
      return styledMesh(extrudeY(s, 2 * mm, 32), { tone: 'metal', edges: 40 });
    },
  }),
  define({
    id: 'lib:ikea-114577', category: 'hardware', ikeaCode: '114577',
    description: 'Tuerca hexagonal M8 (13 mm entre caras, 6,5 mm de alto). Origen en la cara de abajo, eje Y',
    build: () => {
      const s = new THREE.Shape(); s.setFromPoints(poly(6, () => 7.5 * mm).getPoints()); s.holes.push(hole(0, 0, 3.5 * mm));
      const g = styledMesh(extrudeY(s, 6.5 * mm), { tone: 'metal', edges: 40 });
      return g;
    },
  }),
  define({
    id: 'lib:ikea-128632', category: 'tool', ikeaCode: '128632',
    description: 'Llave fija combinada de 13 mm que viene en la caja: boca abierta en un extremo y estrella de 12 puntas en el otro (en el origen). Plana sobre XZ, mango hacia +X',
    build: () => {
      const t = 4 * mm, s = new THREE.Shape(), L = 128 * mm;
      s.moveTo(9 * mm, -5 * mm); s.lineTo(L - 12 * mm, -4.5 * mm); s.absarc(L, 0, 13 * mm, Math.PI + 0.4, Math.PI * 2 - 0.55, false);
      s.lineTo(L - 1 * mm, -6.6 * mm); s.lineTo(L - 4 * mm, 0); s.lineTo(L - 1 * mm, 6.6 * mm); s.absarc(L, 0, 13 * mm, 0.55, Math.PI - 0.4, false);
      s.lineTo(9 * mm, 5 * mm); s.closePath();
      const g = styledMesh(extrudeY(s, t), { tone: 'metal', edges: 40 });
      const e = new THREE.Shape(); e.absarc(0, 0, 11 * mm, 0, Math.PI * 2, false); e.holes.push(poly(24, i => (i % 2 ? 6.6 : 7.7) * mm));
      g.add(styledMesh(extrudeY(e, 7 * mm, 32), { tone: 'metal', edges: 40 }));
      return g;
    },
  }),
];
