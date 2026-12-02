/**
 * Herrajes IKEA identificados por el código impreso en los manuales.
 * Verificados en el manual AA-2550268-2 (RAGGBERG), página 3.
 * Convención: eje principal en +Y; el origen es el punto que queda
 * enrasado con la superficie de la pieza donde se monta.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';

const lathe = (pts: number[][], seg = 24) => new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), seg);
const cyl = (r: number, y0: number, y1: number, seg = 16) => new THREE.CylinderGeometry(r, r, y1 - y0, seg).translate(0, (y0 + y1) / 2, 0);
const thread = (g: THREE.Group, r: number, y0: number, y1: number, pitch: number) => {
  const ring = styledMesh(new THREE.TorusGeometry(r, r * 0.22, 5, 16).rotateX(Math.PI / 2), { tone: 'dark', outline: false, edges: false });
  for (let y = y0 + pitch / 2; y < y1; y += pitch) { const c = ring.clone(); c.position.y = y; g.add(c); }
};
/** marca plana (ranura, hueco hexagonal) sobre una cara horizontal */
const mark = (geo: THREE.BufferGeometry, y: number) => {
  const m = styledMesh(geo.rotateX(-Math.PI / 2), { tone: 'dark', outline: false, edges: false, shadow: false, decal: true });
  m.position.y = y;
  return m;
};

export const ikeaHardware = [
  define({
    id: 'lib:ikea-101345', category: 'hardware', ikeaCode: '101345',
    description: 'Espiga de madera estriada Ø8 × 30 mm. Origen en el centro, eje Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, -0.015], [0.0032, -0.015], [0.004, -0.0138], [0.004, 0.0138], [0.0032, 0.015], [0, 0.015]], 16), { edges: 50 }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-118331', category: 'hardware', ikeaCode: '118331',
    description: 'Perno para excéntrica: rosca de madera (−Y, se enrosca a mano) y cabeza a 34 mm (+Y)',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, -0.011], [0.0028, -0.011], [0.0028, 0], [0.0045, 0], [0.0045, 0.002], [0.003, 0.002], [0.003, 0.028], [0.002, 0.029], [0.002, 0.0305], [0.0035, 0.031], [0.0035, 0.034], [0, 0.034]], 20), { tone: 'metal', edges: 40 }));
      thread(g, 0.0029, -0.011, 0, 0.0018);
      return g;
    },
  }),
  define({
    id: 'lib:ikea-106720', category: 'hardware', ikeaCode: '106720',
    description: 'Excéntrica Ø15 × 12 mm. Origen en la cara con la ranura (enrasada), cuerpo hacia −Y',
    build: () => {
      const g = styledMesh(cyl(0.0075, -0.012, 0, 24), { tone: 'metal' });
      g.add(mark(new THREE.PlaneGeometry(0.011, 0.0018), 0.0002));
      g.add(mark(new THREE.PlaneGeometry(0.0018, 0.008), 0.0002));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-100214', category: 'hardware', ikeaCode: '100214',
    description: 'Tornillo de cabeza Allen para madera, 50 mm. Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, 0], [0.005, 0], [0.005, -0.0025], [0.003, -0.004], [0.003, -0.016], [0.0024, -0.016], [0.0024, -0.048], [0.001, -0.05], [0, -0.05]], 20), { tone: 'metal', edges: 40 }));
      thread(g, 0.0026, -0.048, -0.017, 0.0025);
      g.add(mark(new THREE.CircleGeometry(0.0023, 6), 0.0002));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-100092', category: 'tool', ikeaCode: '100092',
    description: 'Llave Allen en L. Origen en la punta del brazo largo (+Y, 70 mm); brazo corto hacia +X',
    build: () => {
      const g = new THREE.Group();
      const hex = (len: number) => new THREE.CylinderGeometry(0.0023, 0.0023, len, 6).translate(0, len / 2, 0);
      g.add(styledMesh(hex(0.07), { tone: 'metal', edges: 30 }));
      const short = styledMesh(hex(0.022), { tone: 'metal', edges: 30 });
      short.rotation.z = -Math.PI / 2; short.position.y = 0.07;
      g.add(short);
      return g;
    },
  }),
  define({
    id: 'lib:ikea-121030', category: 'tool', ikeaCode: '121030',
    description: 'Mango para la llave Allen (plástico gris oscuro): barra de 110 mm a lo largo de X, centrada',
    build: () => {
      const s = new THREE.Shape();
      const L = 0.055, r = 0.008;
      s.moveTo(-L, -r); s.lineTo(L, -r); s.absarc(L, 0, r, -Math.PI / 2, Math.PI / 2, false); s.lineTo(-L, r); s.absarc(-L, 0, r, Math.PI / 2, Math.PI * 1.5, false);
      const geo = new THREE.ExtrudeGeometry(s, { depth: 0.012, bevelEnabled: false }).translate(0, 0, -0.006);
      const g = styledMesh(geo, { tone: 'black', edges: 40 });
      for (let i = 0; i < 5; i++) {
        const m = styledMesh(new THREE.PlaneGeometry(0.012, 0.009), { tone: 'metal', outline: false, edges: false, shadow: false, decal: true });
        m.position.set(-0.036 + i * 0.018, 0, 0.0062);
        g.add(m);
      }
      return g;
    },
  }),
  define({
    id: 'lib:ikea-153548', category: 'hardware', ikeaCode: '153548',
    description: 'Regleta blanca con dos pivotes (tapa/deslizador del canto): 60 mm a lo largo de X; barra hacia −Y, pivotes hacia +Y',
    build: () => {
      const s = new THREE.Shape(), L = 0.027, r = 0.008;
      s.moveTo(-L, -r); s.lineTo(L, -r); s.absarc(L, 0, r, -Math.PI / 2, Math.PI / 2, false); s.lineTo(-L, r); s.absarc(-L, 0, r, Math.PI / 2, Math.PI * 1.5, false);
      const geo = new THREE.ExtrudeGeometry(s, { depth: 0.006, bevelEnabled: false }).rotateX(Math.PI / 2);
      const g = styledMesh(geo, { tone: 'body', edges: 40 });
      for (const x of [-0.018, 0.018]) { const p = styledMesh(cyl(0.003, 0, 0.009, 12), { tone: 'body', outline: false }); p.position.x = x; g.add(p); }
      return g;
    },
  }),
  define({
    id: 'lib:screwdriver-flat', category: 'tool', ikeaCode: null,
    description: 'Destornillador plano (no incluido). Origen en la punta, mango hacia +Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(new THREE.BoxGeometry(0.0055, 0.006, 0.0012).translate(0, 0.003, 0), { tone: 'metal', outline: false }));
      g.add(styledMesh(cyl(0.0025, 0.005, 0.085, 12), { tone: 'metal' }));
      g.add(styledMesh(lathe([[0, 0.085], [0.009, 0.085], [0.012, 0.1], [0.012, 0.17], [0.009, 0.178], [0, 0.178]], 24), { edges: 40 }));
      return g;
    },
  }),
];
