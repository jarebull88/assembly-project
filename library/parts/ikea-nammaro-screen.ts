/**
 * Piezas de la pantalla para privacidad NÄMMARÖ 140 × 80 × 50 (manual AA-2342046-2). Hechas desde los dibujos del manual.
 * Herrajes: eje principal en +Y; tornillos con el origen bajo la cabeza y el vástago hacia −Y.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { box, decalMark, hexHole, lathe, screwThread, topMark } from '../shapes';
import { boltHoles } from './ikea-nammaro';
import { solid } from './ikea-nammaro-dining';

const mm = 0.001;
type V3 = [number, number, number];

/**
 * Tabla con el canto cortado y agujeros huecos de verdad. `profile` es el contorno [t, v] (t: grosor, con las caras grandes en ±T/2;
 * v: largo) y `W` el ancho en u. Cada agujero entra por la cara `side` con uno o varios tramos [radio, profundidad]; el último, si es
 * pasante (`through`), sale por la otra cara. `at` pasa de [u, v, t] a la pieza. Todo en mm.
 */
interface Bore { u: number; v: number; side: 1 | -1; steps: [number, number][]; through?: boolean }
function board(profile: [number, number][], T: number, W: number, bores: Bore[], at: (u: number, v: number, t: number) => V3) {
  const { pos, tri, cap, circle } = solid(), o = at(0, 0, 0);
  const dir = (u: number, v: number, t: number): V3 => { const p = at(u, v, t); return [p[0] - o[0], p[1] - o[1], p[2] - o[2]]; };
  const area = profile.reduce((s, a, i) => { const b = profile[(i + 1) % profile.length]; return s + a[0] * b[1] - b[0] * a[1]; }, 0), w = area > 0 ? 1 : -1;
  const pts = profile.map(p => new THREE.Vector2(...p));
  for (const s of [-1, 1]) cap(pts, [], p => at(s * W / 2, p.y, p.x), dir(s, 0, 0));
  profile.forEach((a, i) => {
    const b = profile[(i + 1) % profile.length], n = dir(0, -w * (b[0] - a[0]), w * (b[1] - a[1]));
    const face = Math.abs(a[0] - b[0]) < 1e-6 && Math.abs(Math.abs(a[0]) - T / 2) < 1e-6 ? Math.sign(a[0]) : 0;
    const holes = face ? bores.flatMap(h => h.side === face ? [circle(h.u, h.v, h.steps[0][0])] : h.through ? [circle(h.u, h.v, h.steps[h.steps.length - 1][0])] : []) : [];
    if (face) cap([[-W / 2, a[1]], [W / 2, a[1]], [W / 2, b[1]], [-W / 2, b[1]]].map(p => new THREE.Vector2(p[0], p[1])), holes, p => at(p.x, p.y, a[0]), n);
    else {
      const q = [at(-W / 2, a[1], a[0]), at(W / 2, a[1], a[0]), at(W / 2, b[1], b[0]), at(-W / 2, b[1], b[0])];
      tri(q[0], q[1], q[2], n); tri(q[0], q[2], q[3], n);
    }
  });
  for (const h of bores) {
    let t0 = h.side * T / 2;
    h.steps.forEach(([r, depth], k) => {
      const last = k === h.steps.length - 1, t1 = last && h.through ? -h.side * T / 2 : t0 - h.side * depth, ring = circle(h.u, h.v, r);
      ring.forEach((p, i) => {
        const q = ring[(i + 1) % ring.length], n = dir(h.u - p.x, h.v - p.y, 0);
        tri(at(p.x, p.y, t0), at(q.x, q.y, t0), at(q.x, q.y, t1), n); tri(at(p.x, p.y, t0), at(q.x, q.y, t1), at(p.x, p.y, t1), n);
      });
      if (!last) cap(ring, [circle(h.u, h.v, h.steps[k + 1][0])], p => at(p.x, p.y, t1), dir(0, 0, h.side));
      else if (!h.through) cap(ring, [], p => at(p.x, p.y, t1), dir(0, 0, h.side));
      t0 = t1;
    });
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos.map(v => v * mm), 3)); g.computeVertexNormals();
  return styledMesh(g, { tone: 'body', edges: 28 });
}

function flatHead(r: number, h: number, hex: number) {
  const g = styledMesh(lathe([[0, 0], [r, 0], [r, h * 0.5], [r * 0.85, h], [0, h]], 36), { tone: 'metal', edges: 40 });
  g.add(topMark(hexHole(hex), h + 0.0001));
  return g;
}

export const nammaroScreen = [
  define({
    id: 'lib:nammaro-screen-clamp', category: 'special',
    description: 'Soporte del pie de la pantalla NÄMMARÖ (55 × 194 × 22 mm): la cara de fuera (+Z) lleva el canto de arriba achaflanado y dos agujeros avellanados que lo atraviesan; en la de dentro está el agujero de la tuerca de barril 113107; en la base, los de las espigas y el del tornillo. Origen en el centro de la base',
    build: () => {
      const H = 194, T = 22;
      const g = board([[-T / 2, 0], [T / 2, 0], [T / 2, H - 13], [T / 2 - 11, H], [-T / 2, H]], T, 55, [
        ...[48, 157].map(v => ({ u: 0, v, side: 1 as const, steps: [[7.6, 3], [4.3, 0]] as [number, number][], through: true })),
        { u: 0, v: 30, side: -1, steps: [[5.4, 16]] },
      ], (u, v, t) => [u, v, t]);
      for (const [x, r] of [[-17, 4.1], [0, 3.4], [17, 4.1]]) { const d = decalMark(new THREE.CircleGeometry(r * mm, 24).rotateX(Math.PI / 2)); d.position.set(x * mm, -0.0002, 0); g.add(d); }
      return g;
    },
  }),
  define({
    id: 'lib:nammaro-screen-foot', category: 'special',
    description: 'Base del pie de la pantalla NÄMMARÖ: listón de 500 × 55 × 24 mm con las puntas achaflanadas por arriba, dos tacos de goma debajo, dos agujeros avellanados en la suela (z = ±25 mm) y los de las cuatro espigas arriba. Origen en el suelo, en el centro; largo en Z',
    build: () => {
      const L = 250, T = 24;
      const g = board([[-T / 2, -L], [-T / 2, L], [T / 2 - 12, L], [T / 2, L - 14], [T / 2, -L + 14], [T / 2 - 12, -L]], T, 55, [
        ...[-25, 25].map(v => ({ u: 0, v, side: -1 as const, steps: [[7.6, 3], [3.4, 0]] as [number, number][], through: true })),
        ...[-25, 25].flatMap(v => [-17, 17].map(u => ({ u, v, side: 1 as const, steps: [[4.1, 19]] as [number, number][] }))),
      ], (u, v, t) => [u, t + 4 + T / 2, v]);
      for (const s of [-1, 1]) {
        g.add(styledMesh(box(38 * mm, 4 * mm, 34 * mm, 0, 2 * mm, s * 224 * mm), { tone: 'dark' }));
        for (const k of [-1, 1]) { const d = decalMark(new THREE.PlaneGeometry(16 * mm, 5 * mm).rotateX(Math.PI / 2)); d.position.set(0, -0.0002, (s * 224 + k * 9) * mm); g.add(d); }
      }
      return g;
    },
  }),
  define({
    id: 'lib:nammaro-screen-rod', category: 'special',
    description: 'Varilla de la pantalla NÄMMARÖ: Ø8 × 788 mm, lisa, con rosca por dentro en los dos extremos para los tornillos 10094481. Origen en el centro, eje Y',
    build: () => {
      const l = 394 * mm, r = 4 * mm, b = 2.7 * mm, d = 20 * mm;
      return styledMesh(lathe([[0, -l + d], [b, -l + d], [b, -l], [r, -l], [r, l], [b, l], [b, l - d], [0, l - d]], 28), { tone: 'metal', edges: 40 });
    },
    holes: () => [{ at: [0, -0.4, 0], dir: [0, 1, 0], len: 0.8, r: 0.0042 }],
  }),
  define({
    id: 'lib:ikea-10092975', category: 'hardware', ikeaCode: '10092975',
    description: 'Separador de plástico Ø15 × 18 mm, hueco, con seis nervios por dentro que abrazan la varilla y un aro marcado a media altura (va entre cada dos listones). Origen en el centro, eje Y',
    build: () => {
      const s = new THREE.Shape(); s.absarc(0, 0, 7.5 * mm, 0, Math.PI * 2, false);
      const p = new THREE.Path(), n = 6, P = (a: number, r: number) => [r * Math.cos(a) * mm, r * Math.sin(a) * mm] as const;
      for (let k = 0; k <= n; k++) {
        const a = -k / n * Math.PI * 2, e = 0.12;
        if (k === 0) p.moveTo(...P(-e, 6.3)); else { p.lineTo(...P(a + e, 6.3)); p.lineTo(...P(a + e * 1.4, 4.3)); p.lineTo(...P(a - e * 1.4, 4.3)); p.lineTo(...P(a - e, 6.3)); }
      }
      s.holes.push(p);
      const half = (y: number) => styledMesh(new THREE.ExtrudeGeometry(s, { depth: 9 * mm, bevelEnabled: false, curveSegments: 22 }).rotateX(-Math.PI / 2).translate(0, y, 0), { tone: 'dark', edges: 40 });
      const g = half(-9 * mm); g.add(half(0));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10094481', category: 'hardware', ikeaCode: '10094481',
    description: 'Tornillo corto M6 × 16 mm con cabeza plana Ø14 y hueco hexagonal (se enrosca en el extremo de las varillas de la pantalla). Origen bajo la cabeza, vástago hacia −Y',
    build: () => { const g = flatHead(7 * mm, 2.5 * mm, 2.4 * mm); g.add(screwThread(2.4 * mm, 3 * mm, -16 * mm, 0, 1 * mm, 'metal', 1.5 * mm)); return g; },
    holes: () => boltHoles(0.016, 0.0042),
  }),
  define({
    id: 'lib:ikea-105092', category: 'hardware', ikeaCode: '105092',
    description: 'Tornillo M6 × 62 mm con rosca en casi todo el vástago, punta roma y cabeza plana Ø14 con hueco hexagonal (entra en una tuerca de barril 113107 o en una 124404). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = flatHead(7 * mm, 2.5 * mm, 2.4 * mm);
      g.add(styledMesh(lathe([[0, 0], [3 * mm, 0], [3 * mm, -7 * mm], [0, -7 * mm]], 20), { tone: 'metal', edges: 40 }));
      g.add(screwThread(2.4 * mm, 3 * mm, -62 * mm, -7.5 * mm, 1 * mm, 'metal', 2 * mm));
      return g;
    },
    holes: () => boltHoles(0.062, 0.0034),
  }),
  define({
    id: 'lib:ikea-124404', category: 'hardware', ikeaCode: '124404',
    description: 'Tuerca de casquillo: cabeza plana Ø13,6 con hueco hexagonal y un tubo de Ø8 × 14 mm con rosca M6 por dentro, donde entra la punta del tornillo 105092. Origen bajo la cabeza, tubo hacia −Y',
    build: () => {
      const g = flatHead(6.8 * mm, 2.5 * mm, 2.4 * mm);
      g.add(styledMesh(lathe([[2.7 * mm, -0.5 * mm], [2.7 * mm, -14 * mm], [4 * mm, -14 * mm], [4 * mm, 0]], 28), { tone: 'metal', edges: 40 }));
      return g;
    },
    holes: () => boltHoles(0.014, 0.0042),
  }),
];
