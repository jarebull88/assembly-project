/**
 * Herrajes IKEA identificados por el código impreso en los manuales.
 * Verificados en el manual AA-2550268-2 (RAGGBERG), página 3.
 * Convención: eje principal en +Y; el origen es el punto que queda
 * enrasado con la superficie de la pieza donde se monta.
 * `holes`: agujeros que dejan en las tablas (el motor los dibuja solo).
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { crossSlot, cyl, flutedShape, helix, hexHole, hexRod, lathe, topMark } from '../shapes';
import { define } from '../types';

/** espiga estriada: cuerpo con estrías longitudinales y puntas achaflanadas, centrada en el origen */
export function dowel(r = 0.004, len = 0.03) {
  const body = len - 0.004;
  const g = styledMesh(new THREE.ExtrudeGeometry(flutedShape(r, 12, r * 0.16), { depth: body, bevelEnabled: false, curveSegments: 4 })
    .rotateX(-Math.PI / 2).translate(0, -body / 2, 0), { edges: 20 });
  const tip = (y0: number, y1: number) => styledMesh(lathe([[0, y1], [r * 0.78, y1], [r, y0], [0, y0]], 24), { edges: 50 });
  g.add(tip(body / 2, len / 2), tip(-body / 2, -len / 2));
  return g;
}
export const dowelHoles = (r = 0.004, len = 0.03) => [{ at: [0, -len / 2, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len, r }];

/** llave Allen en L de varilla hexagonal con el codo curvo: brazo largo en +Y desde el origen, corto hacia +X */
export function allenKey(long = 0.07, short = 0.022, r = 0.0023) {
  const b = r * 2.2;
  return hexRod([
    new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, long - b * 1.6, 0), new THREE.Vector3(0, long - b * 0.6, 0),
    new THREE.Vector3(b * 0.45, long - b * 0.12, 0), new THREE.Vector3(b * 1.1, long, 0), new THREE.Vector3(short, long, 0),
  ], r);
}

export const ikeaHardware = [
  define({
    id: 'lib:ikea-101345', category: 'hardware', ikeaCode: '101345',
    description: 'Espiga de madera estriada Ø8 × 30 mm. Origen en el centro, eje Y',
    build: () => dowel(),
    holes: () => dowelHoles(),
  }),
  define({
    id: 'lib:ikea-118331', category: 'hardware', ikeaCode: '118331',
    description: 'Perno para excéntrica: rosca de madera en hélice (−Y, se enrosca a mano), valona y cabeza a 34 mm (+Y)',
    build: () => {
      const g = styledMesh(lathe([[0, -0.0125], [0.0022, -0.0102], [0.0022, 0], [0.0046, 0], [0.0046, 0.0016], [0.0029, 0.0022],
        [0.0029, 0.0272], [0.002, 0.0286], [0.002, 0.0302], [0.0036, 0.0312], [0.0036, 0.0336], [0.0026, 0.0346], [0, 0.0346]], 24), { tone: 'metal', edges: 40 });
      g.add(helix(0.0025, -0.0102, -0.0006, 0.0019, 0.00055));
      const slot = crossSlot(0.004, 0.0009); slot.position.y = 0.0346; g.add(slot);
      return g;
    },
    holes: () => [{ at: [0, -0.0125, 0], dir: [0, 1, 0], len: 0.0128, r: 0.003 }, { at: [0, 0.0006, 0], dir: [0, 1, 0], len: 0.034, r: 0.0042 }],
  }),
  define({
    id: 'lib:ikea-106720', category: 'hardware', ikeaCode: '106720',
    description: 'Excéntrica Ø15 × 12 mm con abertura lateral para la cabeza del perno. Origen en la cara de la ranura (enrasada), cuerpo hacia −Y',
    build: () => {
      // sección en C: el círculo con la entrada lateral por donde pasa la cabeza del perno
      const R = 0.0075, a0 = 0.42, s = new THREE.Shape();
      s.moveTo(Math.cos(a0) * R, Math.sin(a0) * R);
      s.absarc(0, 0, R, a0, Math.PI * 2 - a0, false);
      s.lineTo(Math.cos(a0) * 0.0032, -Math.sin(a0) * 0.0032);
      s.absarc(0, 0, 0.0032, -a0, a0, false);
      s.lineTo(Math.cos(a0) * R, Math.sin(a0) * R);
      const body = new THREE.ExtrudeGeometry(s, { depth: 0.0098, bevelEnabled: false, curveSegments: 20 }).rotateX(Math.PI / 2).translate(0, -0.0022, 0);
      const g = styledMesh(body, { tone: 'metal', edges: 35 });
      g.add(styledMesh(cyl(R, -0.0022, 0, 32), { tone: 'metal' })); // tapa con la ranura
      const slot = crossSlot(0.0105, 0.0017); slot.position.y = 0; g.add(slot);
      const arrow = new THREE.Shape([new THREE.Vector2(0.0058, 0), new THREE.Vector2(0.0045, 0.0012), new THREE.Vector2(0.0045, -0.0012)]);
      g.add(topMark(new THREE.ShapeGeometry(arrow), 0.0002));
      return g;
    },
    holes: () => [{ at: [0, -0.0125, 0], dir: [0, 1, 0], len: 0.0128, r: 0.0075 }],
  }),
  define({
    id: 'lib:ikea-100214', category: 'hardware', ikeaCode: '100214',
    description: 'Tornillo de cabeza Allen para madera, 50 mm, rosca en hélice. Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [0.005, 0], [0.005, -0.0016], [0.003, -0.0038], [0.003, -0.016], [0.0022, -0.0168],
        [0.0022, -0.0472], [0.0007, -0.0502], [0, -0.0502]], 24), { tone: 'metal', edges: 40 });
      g.add(helix(0.0026, -0.0472, -0.0172, 0.0026, 0.0006));
      g.add(topMark(hexHole(0.0024), 0.0002));
      return g;
    },
    holes: () => [{ at: [0, -0.0505, 0], dir: [0, 1, 0], len: 0.051, r: 0.0025 }, { at: [0, -0.004, 0], dir: [0, 1, 0], len: 0.0045, r: 0.005 }],
  }),
  define({
    id: 'lib:ikea-100092', category: 'tool', ikeaCode: '100092',
    description: 'Llave Allen en L, varilla hexagonal con codo curvo. Origen en la punta del brazo largo (+Y, 70 mm); brazo corto hacia +X',
    build: () => allenKey(),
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
    holes: () => [-0.018, 0.018].map(x => ({ at: [x, -0.001, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len: 0.011, r: 0.003 })),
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
