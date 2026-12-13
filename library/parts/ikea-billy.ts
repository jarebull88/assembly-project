/**
 * Herrajes de la librería BILLY (manual AA-2287622-4, página 7).
 * Convención de la biblioteca: eje principal en +Y; el origen es el punto que queda enrasado con
 * la superficie donde se monta la pieza. `holes`: agujeros que deja en las tablas.
 * El soporte de balda 131372 sale de fotos de Jorge (metal cincado, disco de Ø 9,2 mm y pivote de Ø 3,5).
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { crossSlot, decalMark, domeHead, flutedShape, lathe, screwThread, V2 } from '../shapes';
import { camLock, camLockHoles } from './ikea-hardware';

const mm = 0.001;

/** espiga con estrías en hélice (las de BILLY): como la estriada recta, pero el perfil gira a lo largo del eje */
export function spiralDowel(r = 4 * mm, len = 30 * mm, turns = 0.35) {
  const body = len - 4 * mm;
  const geo = new THREE.ExtrudeGeometry(flutedShape(r, 12, r * 0.14), { depth: body, bevelEnabled: false, curveSegments: 4, steps: 16 })
    .rotateX(-Math.PI / 2).translate(0, -body / 2, 0);
  const p = geo.attributes.position, v = new THREE.Vector3();
  for (let i = 0; i < p.count; i++) {
    v.fromBufferAttribute(p, i);
    const a = (v.y / body) * turns * Math.PI * 2, c = Math.cos(a), s = Math.sin(a);
    p.setXYZ(i, v.x * c - v.z * s, v.y, v.x * s + v.z * c);
  }
  geo.computeVertexNormals();
  const g = styledMesh(geo, { edges: 20 });
  const tip = (y0: number, y1: number) => styledMesh(lathe([[0, y1], [r * 0.78, y1], [r, y0], [0, y0]], 24), { edges: 50 });
  g.add(tip(body / 2, len / 2), tip(-body / 2, -len / 2));
  return g;
}

/** chapa plana (forma en XY, grosor hacia +Z) */
const plate = (s: THREE.Shape, t: number) => new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false, curveSegments: 16 });
/** ojal alargado (ranura de extremos redondos) centrado en (cx, cy), vertical si `vertical` */
function slot(cx: number, cy: number, w: number, len: number, vertical: boolean) {
  const h = new THREE.Path(), r = w / 2, l = (len - w) / 2;
  if (vertical) {
    h.moveTo(cx - r, cy - l); h.lineTo(cx - r, cy + l); h.absarc(cx, cy + l, r, Math.PI, 0, true);
    h.lineTo(cx + r, cy - l); h.absarc(cx, cy - l, r, 0, Math.PI, true);
  } else {
    h.moveTo(cx - l, cy + r); h.lineTo(cx + l, cy + r); h.absarc(cx + l, cy, r, Math.PI / 2, -Math.PI / 2, true);
    h.lineTo(cx - l, cy - r); h.absarc(cx - l, cy, r, -Math.PI / 2, Math.PI / 2, true);
  }
  return h;
}
const rect = (x0: number, y0: number, x1: number, y1: number) => new THREE.Shape([V2(x0, y0), V2(x1, y0), V2(x1, y1), V2(x0, y1)]);

export const billy = [
  define({
    id: 'lib:ikea-101351', category: 'hardware', ikeaCode: '101351',
    description: 'Espiga de madera Ø8 × 30 mm con estrías en hélice (BILLY). Origen en el centro, eje Y',
    build: () => spiralDowel(),
    holes: () => [{ at: [0, -0.015, 0], dir: [0, 1, 0], len: 0.03, r: 0.004 }],
  }),
  define({
    id: 'lib:ikea-119081', category: 'hardware', ikeaCode: '119081',
    description: 'Excéntrica Ø15 de la BILLY (mismo cuerpo que la 106720: tapa con ranura para destornillador plano y ventana lateral para la cabeza del perno 118331). Origen en la cara de la tapa, cuerpo hacia −Y',
    build: () => camLock('slot'),
    holes: () => camLockHoles(),
  }),
  define({
    id: 'lib:ikea-131372', category: 'hardware', ikeaCode: '131372',
    description: 'Soporte de balda metálico (según fotos de Jorge): disco de Ø 9,2 × 3,5 mm; encima, un cono que sube a un tallo hexagonal con el canto biselado (entra en el agujero de debajo de la balda); debajo, un pivote corto redondeado; y de lado un vástago de Ø 3,5 mm con una garganta cerca de la punta que entra en el agujero del lateral (hacia +X). Origen en el centro del disco',
    build: () => {
      const g = new THREE.Group();
      const R = 4.6 * mm, h = 1.75 * mm;
      // disco con los cantos achaflanados y el cono hasta el tallo
      g.add(styledMesh(lathe([[0, -h], [R - 0.3 * mm, -h], [R, -h + 0.3 * mm], [R, h], [2.7 * mm, 4.2 * mm], [0, 4.2 * mm]], 40), { tone: 'metal', edges: 30 }));
      // tallo hexagonal con el canto de arriba biselado
      g.add(styledMesh(lathe([[0, 4.2 * mm], [2.6 * mm, 4.2 * mm], [2.6 * mm, 10.4 * mm], [1.8 * mm, 11.4 * mm], [0, 11.4 * mm]], 6), { tone: 'metal', edges: 25 }));
      // pivote corto de abajo
      g.add(styledMesh(lathe([[0, -6.2 * mm], [1.2 * mm, -6 * mm], [1.75 * mm, -5.2 * mm], [1.75 * mm, -h], [0, -h]], 20), { tone: 'metal', edges: 40 }));
      // vástago lateral con garganta: se tornea en Y y se tumba hacia +X
      g.add(styledMesh(lathe([[0, 3.8 * mm], [1.75 * mm, 3.8 * mm], [1.75 * mm, 10.5 * mm], [1.45 * mm, 10.7 * mm], [1.45 * mm, 11.2 * mm], [1.75 * mm, 11.4 * mm],
        [1.75 * mm, 14 * mm], [1.3 * mm, 14.5 * mm], [0, 14.5 * mm]], 20).rotateZ(-Math.PI / 2), { tone: 'metal', edges: 40 }));
      return g;
    },
    // el tallo entra en el agujero de debajo de la balda (el del lateral ya está en la fila de agujeros)
    holes: () => [{ at: [0, 0.0042, 0], dir: [0, 1, 0], len: 0.0075, r: 0.0028 }],
  }),
  define({
    id: 'lib:ikea-151705', category: 'hardware', ikeaCode: '151705',
    description: 'Pasador de plástico de cabeza plana en disco (Ø 14 mm) y vástago hendido: se clava dentro del taco 151706 y lo abre. Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [7 * mm, 0], [7 * mm, 0.5 * mm], [6 * mm, 1.3 * mm], [0, 1.5 * mm]], 40), { edges: 40 });
      for (const sx of [-1, 1]) g.add(styledMesh(new THREE.BoxGeometry(1.5 * mm, 15 * mm, 3.6 * mm).translate(sx * 1.05 * mm, -7.5 * mm, 0), { edges: 30 }));
      g.add(styledMesh(lathe([[0, -17.5 * mm], [1.8 * mm, -15 * mm], [0, -15 * mm]], 16), { edges: 40 }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-151706', category: 'hardware', ikeaCode: '151706',
    description: 'Taco de plástico de cabeza redonda con huella de estrella y cuerpo con aletas (atraviesa el fondo y entra en el canto de la tabla de abajo; el pasador 151705 lo abre). Origen bajo la cabeza, cuerpo hacia −Y',
    build: () => {
      const pts: number[][] = [[0, -19 * mm], [1.5 * mm, -19 * mm]];
      for (let y = -17 * mm; y < -2 * mm; y += 3 * mm) pts.push([2.1 * mm, y], [3 * mm, y + 2.4 * mm], [2.1 * mm, y + 2.6 * mm]);
      pts.push([2.4 * mm, 0], [5 * mm, 0], [5 * mm, 0.8 * mm], [4.2 * mm, 1.6 * mm], [0, 1.6 * mm]);
      const g = styledMesh(lathe(pts, 24), { edges: 40 });
      const s = crossSlot(5 * mm, 1 * mm); s.position.y = 1.6 * mm; g.add(s);
      g.add(decalMark(new THREE.PlaneGeometry(0.6 * mm, 16 * mm).translate(0, -10 * mm, 3.05 * mm)));   // hendidura del cuerpo
      return g;
    },
    holes: () => [{ at: [0, -0.019, 0], dir: [0, 1, 0], len: 0.019, r: 0.003 }],
  }),
  define({
    id: 'lib:ikea-109041', category: 'hardware', ikeaCode: '109041',
    description: 'Tornillo de cabeza alomada con huella de estrella, 4 × 15 mm (fija la escuadra 106989 al tablero de arriba). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(domeHead(0.0042, 0, 0.0028));
      const s = crossSlot(0.0048, 0.0009); s.position.y = 0.0028; g.add(s);
      g.add(screwThread(0.0017, 0.0026, -0.015, 0, 0.0018, 'metal', 0.003));
      return g;
    },
    holes: () => [{ at: [0, -0.015, 0], dir: [0, 1, 0], len: 0.0155, r: 0.0018 }],
  }),
  define({
    id: 'lib:ikea-106989', category: 'hardware', ikeaCode: '106989',
    description: 'Escuadra de pared en L de pletina de acero de 15 × 2 mm: aleta de 40 mm que se atornilla a la pared (ojal vertical) y brazo de 75 mm que entra bajo el tablero de arriba (ojal largo para el tornillo 109041). Origen en la esquina de fuera del pliegue: la aleta en el plano de la pared (z = 0, hacia +Y) y el brazo hacia +Z con su cara de arriba en y = 0',
    build: (_p, c) => {
      const t = 2 * mm, w = 15 * mm, g = new THREE.Group(), tone = c.tone ?? 'metal';
      const up = rect(-w / 2, -t, w / 2, 40 * mm); up.holes.push(slot(0, 24 * mm, 5 * mm, 14 * mm, true));
      g.add(styledMesh(plate(up, t), { tone, edges: 30 }));
      const arm = rect(-w / 2, 0, w / 2, 75 * mm); arm.holes.push(slot(0, 45 * mm, 5 * mm, 40 * mm, true));
      g.add(styledMesh(plate(arm, t).rotateX(Math.PI / 2), { tone, edges: 30 }));
      return g;
    },
  }),
];

