/**
 * Herrajes del escritorio BOLLPOJKE (manual AA-2571590-4, página 3).
 * Convención de la biblioteca: eje principal en +Y; el origen es el punto que queda enrasado con
 * la superficie donde se monta la pieza. `holes`: agujeros que deja en las tablas.
 * Las dos excéntricas (102509 y 123509) salen de fotos de Jorge: acero pavonado (oscuro); la 123509 es la
 * larga, con un cuello estrecho de 8 mm entre la tapa (cruz, «− ▲ +») y el tambor.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { domeHead, hexHole, hexRod, lathe, screwThread, starMark, topMark } from '../shapes';
import { camLock, camLockHoles, dowel, dowelHoles } from './ikea-hardware';

const mm = 0.001;

/** cabeza plana ancha con hueco hexagonal (pernos de BOLLPOJKE): origen bajo la cabeza */
function flatHead(r: number, h: number, hex: number, tone: 'metal' | 'black' = 'metal') {
  const g = styledMesh(lathe([[0, 0], [r, 0], [r, h * 0.55], [r * 0.9, h], [0, h]], 36), { tone, edges: 40 });
  g.add(topMark(hexHole(hex), h + 0.0002));
  return g;
}

export const bollpojke = [
  define({
    id: 'lib:ikea-102509', category: 'hardware', ikeaCode: '102509',
    description: 'Excéntrica Ø15 × 11,5 mm de acero pavonado, tapa con cruz y marcas «− ▲ +» (la del estante de BOLLPOJKE; se gira con destornillador plano). Origen en la cara de la tapa, cuerpo hacia −Y',
    build: () => camLock('cross', 0, 'dark'),
    holes: () => camLockHoles(),
  }),
  define({
    id: 'lib:ikea-123509', category: 'hardware', ikeaCode: '123509',
    description: 'Excéntrica larga Ø15 × 19,5 mm de acero pavonado (fotos de Jorge): tapa con cruz y «− ▲ +», cuello estrecho de 8 mm con cuatro nervios y debajo el mismo tambor que la 102509. Va en los travesaños de las patas, más gruesos. Origen en la cara de la tapa, cuerpo hacia −Y',
    build: () => camLock('cross', 8, 'dark'),
    holes: () => camLockHoles(8),
  }),
  define({
    id: 'lib:ikea-101350', category: 'hardware', ikeaCode: '101350',
    description: 'Espiga de madera estriada Ø8 × 26 mm. Origen en el centro, eje Y',
    build: () => dowel(0.004, 0.026),
    holes: () => dowelHoles(0.004, 0.026),
  }),
  define({
    id: 'lib:ikea-100212', category: 'hardware', ikeaCode: '100212',
    description: 'Tornillo de cabeza cilíndrica Ø9 con hueco hexagonal, cuello liso y rosca gruesa de madera, 42 mm (une el travesaño de la pata con la trasera del estante). Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [4.5 * mm, 0], [4.5 * mm, -2.5 * mm], [3.6 * mm, -4 * mm], [3.6 * mm, -15 * mm], [2.4 * mm, -16 * mm], [0, -16 * mm]], 32), { tone: 'metal', edges: 40 });
      g.add(screwThread(2.2 * mm, 3.8 * mm, -42 * mm, -15.5 * mm, 2.8 * mm, 'metal', 5 * mm));
      g.add(topMark(hexHole(2.4 * mm), 0.0002));
      return g;
    },
    holes: () => [{ at: [0, -0.042, 0], dir: [0, 1, 0], len: 0.042, r: 0.0036 }],
  }),
  define({
    id: 'lib:ikea-128574', category: 'hardware', ikeaCode: '128574',
    description: 'Perno de rosca métrica M6 × 38 mm, negro, con cabeza plana Ø14 y hueco hexagonal (une la riostra al cruce de las patas). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = flatHead(7 * mm, 2.2 * mm, 2.4 * mm, 'black');
      g.add(styledMesh(lathe([[0, 0], [3 * mm, 0], [3 * mm, -6 * mm], [0, -6 * mm]], 24), { tone: 'black', edges: 40 }));
      g.add(screwThread(2.6 * mm, 3 * mm, -38 * mm, -6 * mm, 1 * mm, 'black', 1 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.038, 0], dir: [0, 1, 0], len: 0.038, r: 0.003 }],
  }),
  define({
    id: 'lib:ikea-117056', category: 'hardware', ikeaCode: '117056',
    description: 'Tuerca de manguito negra: cabeza plana Ø12 con hueco hexagonal y cuerpo Ø8 × 17 mm con rosca interior (recibe el perno 128574). Origen bajo la cabeza, cuerpo hacia −Y',
    build: () => {
      const g = flatHead(6 * mm, 2 * mm, 2.4 * mm, 'black');
      g.add(styledMesh(lathe([[0, 0], [4 * mm, 0], [4 * mm, -16.4 * mm], [3.4 * mm, -17 * mm], [0, -17 * mm]], 28), { tone: 'black', edges: 40 }));
      return g;
    },
    holes: () => [{ at: [0, -0.017, 0], dir: [0, 1, 0], len: 0.017, r: 0.004 }],
  }),
  define({
    id: 'lib:ikea-105307', category: 'hardware', ikeaCode: '105307',
    description: 'Tornillo corto de cabeza alomada Ø8 con huella de estrella y rosca gruesa, 15 mm (pletina de la riostra bajo el estante). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(domeHead(4 * mm, 0, 2.6 * mm));
      g.add(starMark(1.5 * mm, 2.62 * mm));
      g.add(screwThread(1.6 * mm, 2.6 * mm, -15 * mm, 0, 1.8 * mm, 'metal', 3 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.015, 0], dir: [0, 1, 0], len: 0.0155, r: 0.0017 }],
  }),
  define({
    id: 'lib:ikea-105330', category: 'hardware', ikeaCode: '105330',
    description: 'Perno largo de 80 mm: cabeza plana Ø14 con hueco hexagonal, caña lisa Ø6 y rosca gruesa de madera en los últimos 25 mm con punta (atraviesa travesaños y estante hasta el tablero). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = flatHead(7 * mm, 2 * mm, 2.4 * mm);
      g.add(styledMesh(lathe([[0, 0], [3 * mm, 0], [3 * mm, -55 * mm], [2.2 * mm, -56 * mm], [0, -56 * mm]], 24), { tone: 'metal', edges: 40 }));
      g.add(screwThread(2.2 * mm, 3.4 * mm, -80 * mm, -55.5 * mm, 2.5 * mm, 'metal', 5 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.08, 0], dir: [0, 1, 0], len: 0.08, r: 0.0032 }],
  }),
  define({
    id: 'lib:ikea-107271', category: 'hardware', ikeaCode: '107271',
    description: 'Contera de plástico gris oscuro: disco Ø24 × 3 mm con canto redondeado y, encima, una espiga en cruz de cuatro aletas con dientes que se clava en la pata. Origen en la cara de arriba del disco, espiga hacia +Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [12 * mm, 0], [12 * mm, -1.4 * mm], [11 * mm, -2.6 * mm], [9 * mm, -3 * mm], [0, -3 * mm]], 40), { tone: 'dark', edges: 40 });
      for (const a of [0, Math.PI / 2]) {
        const fin = styledMesh(new THREE.BoxGeometry(6 * mm, 13 * mm, 1.2 * mm).translate(0, 6.5 * mm, 0), { tone: 'dark', edges: 40 });
        fin.rotation.y = a; g.add(fin);
        for (let k = 0; k < 4; k++) for (const s of [-1, 1]) {
          const tooth = styledMesh(lathe([[0, 0], [0.7 * mm, 0], [0, 1.2 * mm]], 4), { tone: 'dark', edges: 40 });
          tooth.position.set(Math.cos(a) * s * 3 * mm, (3 + k * 2.6) * mm, -Math.sin(a) * s * 3 * mm); g.add(tooth);
        }
      }
      return g;
    },
    holes: () => [{ at: [0, 0.013, 0], dir: [0, -1, 0], len: 0.013, r: 0.003 }],
  }),
  define({
    id: 'lib:ikea-100002', category: 'tool', ikeaCode: '100002',
    description: 'Llave Allen en Z grande (manivela) de varilla hexagonal: como la 100001 pero más gruesa y con brazos más largos. Punta de abajo en el origen hacia −X, tramo largo hacia +Y y brazo de arriba hacia +X',
    build: () => {
      const r = 0.003, b = 0.008;
      return hexRod([
        new THREE.Vector3(-0.03, 0, 0), new THREE.Vector3(-b, 0, 0), new THREE.Vector3(-b * 0.25, b * 0.25, 0), new THREE.Vector3(0, b, 0),
        new THREE.Vector3(0, 0.07 - b, 0), new THREE.Vector3(b * 0.25, 0.07 - b * 0.25, 0), new THREE.Vector3(b, 0.07, 0), new THREE.Vector3(0.032, 0.07, 0),
      ], r);
    },
  }),
  define({
    id: 'lib:ikea-10129189', category: 'hardware', ikeaCode: '10129189',
    description: 'Riostra de acero negro: ojo plano con agujero (contra la cara de dentro del cruce de las patas, plano YZ, en el origen), barra redonda y pletina horizontal con dos agujeros que se atornilla bajo el estante. dx, dy, dz: de la cara del ojo al centro de la cara de arriba de la pletina',
    defaults: { dx: 0.098, dy: 0.265, dz: 0.14 },
    build: p => {
      const g = new THREE.Group(), t = 3 * mm, tone = 'black' as const;
      const eye = new THREE.Shape().absarc(0, 0, 8 * mm, 0, Math.PI * 2, false);
      eye.holes.push(new THREE.Path().absarc(0, 0, 3.2 * mm, 0, Math.PI * 2, true));
      g.add(styledMesh(new THREE.ExtrudeGeometry(eye, { depth: t, bevelEnabled: false, curveSegments: 28 }).rotateY(Math.PI / 2), { tone, edges: 30 }));
      const end = new THREE.Vector3(p.dx, p.dy - t, p.dz);
      const hz = new THREE.Vector3(p.dx, 0, p.dz).normalize();            // eje de la pletina: la dirección de la barra vista desde arriba
      const a = new THREE.Vector3(t, 0, 0).add(new THREE.Vector3(0, 1, 0).multiplyScalar(5 * mm));
      const b = end.clone().addScaledVector(hz, -18 * mm).add(new THREE.Vector3(0, -2 * mm, 0));
      const len = a.distanceTo(b);
      const rod = styledMesh(new THREE.CylinderGeometry(3.5 * mm, 3.5 * mm, len, 16), { tone, edges: 40 });
      rod.position.copy(a).add(b).multiplyScalar(0.5);
      rod.quaternion.setFromUnitVectors(new THREE.Vector3(0, 1, 0), b.clone().sub(a).normalize());
      g.add(rod);
      const pl = new THREE.Shape([new THREE.Vector2(-20 * mm, -8 * mm), new THREE.Vector2(20 * mm, -8 * mm), new THREE.Vector2(20 * mm, 8 * mm), new THREE.Vector2(-20 * mm, 8 * mm)]);
      for (const s of [-1, 1]) pl.holes.push(new THREE.Path().absarc(s * 11 * mm, 0, 2.2 * mm, 0, Math.PI * 2, true));
      const plate = styledMesh(new THREE.ExtrudeGeometry(pl, { depth: t, bevelEnabled: false, curveSegments: 16 }).rotateX(-Math.PI / 2), { tone, edges: 30 });
      plate.position.copy(end); plate.rotation.y = -Math.atan2(hz.z, hz.x);
      g.add(plate);
      return g;
    },
  }),
];
