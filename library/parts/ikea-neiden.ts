/**
 * Herrajes de la cama NEIDEN (manual AA-2044863-5, página 3). Hechos desde los dibujos del manual.
 * Convención: eje principal en +Y; el origen es la cara que apoya (bajo la cabeza), vástago hacia −Y.
 */
import * as THREE from 'three';
import { edgeMaterial, styledMesh } from '../../src/engine/style';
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
 * Tuerca de barril como las de las fotos de Jorge: cilindro Ø10 × 15 con los cantos achaflanados, una ranura tallada de lado
 * a lado en la cara de arriba (paralela al agujero: indica hacia dónde mira la rosca) y un agujero avellanado que lo
 * atraviesa, hueco de verdad, con la rosca de tornillo por dentro. Las superficies se calculan una a una (sin restar mallas),
 * con sus normales exactas, y las aristas se dibujan a propósito para que el borde del agujero salga limpio.
 */
export function barrelNut(o: { R?: number; H?: number; HY?: number; RC?: number; RT?: number; RI?: number; XT?: number } = {}) {
  type V = [number, number, number];
  const { R = 5, H = 15, HY = -8 } = o;             // en mm; se escala al final
  const { RC = 3.7, RT = 3, RI = 2.5, XT = 3 } = o; // avellanado en la superficie, fondo y cresta de la rosca, media longitud roscada
  const W = 0.75, D = 1.8, CH = 0.5;        // media ranura, profundidad y chaflán de los cantos
  const TAU = Math.PI * 2;
  /** malla de parches: cada triángulo se orienta según sus normales */
  const patches = () => {
    const pos: number[] = [], nor: number[] = [];
    const tri = (p: [V, V, V], n: [V, V, V]) => {
      const [a, b, c] = p, u = [0, 1, 2].map(k => b[k] - a[k]), v = [0, 1, 2].map(k => c[k] - a[k]);
      const f = [u[1] * v[2] - u[2] * v[1], u[2] * v[0] - u[0] * v[2], u[0] * v[1] - u[1] * v[0]];
      const m = [0, 1, 2].reduce((t, k) => t + f[k] * (n[0][k] + n[1][k] + n[2][k]), 0);
      for (const k of m >= 0 ? [0, 1, 2] : [0, 2, 1]) { pos.push(...p[k]); nor.push(...n[k]); }
    };
    /** superficie reglada en u, v ∈ [0, 1] con su normal */
    const surf = (nu: number, nv: number, f: (u: number, v: number) => [V, V]) => {
      for (let i = 0; i < nu; i++) for (let j = 0; j < nv; j++) {
        const [a, b, c, d] = [f(i / nu, j / nv), f((i + 1) / nu, j / nv), f((i + 1) / nu, (j + 1) / nv), f(i / nu, (j + 1) / nv)];
        tri([a[0], b[0], c[0]], [a[1], b[1], c[1]]); tri([a[0], c[0], d[0]], [a[1], c[1], d[1]]);
      }
    };
    const geometry = () => {
      const g = new THREE.BufferGeometry();
      g.setAttribute('position', new THREE.Float32BufferAttribute(pos.map(v => v * mm), 3));
      g.setAttribute('normal', new THREE.Float32BufferAttribute(nor, 3));
      return g;
    };
    return { surf, geometry };
  };
  const lines: number[] = [];
  const line = (n: number, f: (t: number) => V) => { for (let i = 0; i < n; i++) lines.push(...f(i / n), ...f((i + 1) / n)); };
  const lerp = (a: number, b: number, t: number) => a + (b - a) * t;
  const unit = (v: V): V => { const l = Math.hypot(...v); return [v[0] / l, v[1] / l, v[2] / l]; };
  const cyl = (th: number, y: number, rad = R): V => [rad * Math.cos(th), y, rad * Math.sin(th)];
  /** borde del agujero sobre el cilindro */
  const rim = (s: number, phi: number): V => { const z = RC * Math.cos(phi); return [s * Math.sqrt(R * R - z * z), HY + RC * Math.sin(phi), z]; };

  const out = patches();
  const y0 = -H + CH, y1 = -D;
  for (const s of [-1, 1]) {
    // media pared con el agujero: anillos que van del borde del agujero al rectángulo (ángulo × altura) de esa mitad
    const half = Math.PI / 2, corners = [Math.atan2(y1 - HY, R * half), Math.PI - Math.atan2(y1 - HY, R * half), Math.PI + Math.atan2(HY - y0, R * half), TAU - Math.atan2(HY - y0, R * half)];
    const seg = [corners[3] - TAU, ...corners];
    for (let q = 0; q < 4; q++) out.surf(24, 14, (u, v) => {
      const phi = lerp(seg[q], seg[q + 1], u), c = Math.cos(phi), k = Math.sin(phi);
      const t = Math.min(Math.abs(c) > 1e-9 ? R * half / Math.abs(c) : Infinity, Math.abs(k) > 1e-9 ? (k > 0 ? y1 - HY : HY - y0) / Math.abs(k) : Infinity);
      const a = lerp(Math.asin(RC * c / R), t * c / R, v), y = lerp(HY + RC * k, HY + t * k, v);
      const x = s * Math.cos(a), z = Math.sin(a);
      return [[x * R, y, z * R], [x, 0, z]];
    });
    // corona: a cada lado de la ranura, pared, chaflán, cara de arriba y pared de la ranura
    const ang = (rad: number, u: number) => { const e = Math.asin(W / rad); return s * lerp(e, Math.PI - e, u); };
    out.surf(40, 1, (u, v) => { const a = ang(R, u); return [cyl(a, lerp(-D - 0.1, -CH, v)), [Math.cos(a), 0, Math.sin(a)]]; });
    out.surf(40, 1, (u, v) => { const rad = R - CH * v, a = ang(rad, u); return [cyl(a, -CH + CH * v, rad), unit([Math.cos(a), 1, Math.sin(a)])]; });
    out.surf(40, 1, (u, v) => { const p = cyl(ang(R - CH, u), 0, R - CH); return [[p[0], 0, lerp(p[2], s * W, v)], [0, 1, 0]]; });
    const xo = Math.sqrt(R * R - W * W), xi = Math.sqrt((R - CH) ** 2 - W * W);
    out.surf(1, 1, (u, v) => [[lerp(-xo, xo, u), lerp(-D, -CH, v), s * W], [0, 0, -s]]);
    out.surf(1, 1, (u, v) => [[lerp(-1, 1, u) * lerp(xo, xi, v), lerp(-CH, 0, v), s * W], [0, 0, -s]]);
    line(40, t => cyl(ang(R - CH, t), 0, R - CH)); line(40, t => cyl(ang(R, t), -CH));
    line(1, t => [lerp(-xi, xi, t), 0, s * W]); line(1, t => [lerp(-xo, xo, t), -D, s * W]);
    for (const e of [-1, 1]) { line(1, t => [e * lerp(xi, xo, t), -CH * t, s * W]); line(1, t => [e * xo, lerp(-CH, -D, t), s * W]); line(8, t => { const z = lerp(-W, W, t); return [e * Math.sqrt(R * R - z * z), -D, z]; }); }
    line(96, t => rim(s, t * TAU)); line(64, t => [s * XT, HY + RT * Math.sin(t * TAU), RT * Math.cos(t * TAU)]);
  }
  out.surf(1, 12, (u, v) => { const z = lerp(-W, W, v); return [[lerp(-1, 1, u) * Math.sqrt(R * R - z * z), -D, z], [0, 1, 0]]; });   // fondo de la ranura
  out.surf(80, 1, (u, v) => { const a = u * TAU; return [cyl(a, y0 - CH * v, R - CH * v), unit([Math.cos(a), -1, Math.sin(a)])]; });
  out.surf(80, 1, (u, v) => [cyl(u * TAU, -H, (R - CH) * (1 - v)), [0, -1, 0]]);
  line(80, t => cyl(t * TAU, y0)); line(80, t => cyl(t * TAU, -H, R - CH));

  // por dentro: el avellanado de cada boca y la rosca (filete en V que avanza en hélice)
  const ins = patches(), P = 1;
  for (const s of [-1, 1]) ins.surf(96, 1, (u, v) => {
    const a = u * TAU, o = rim(s, a), i: V = [s * XT, HY + RT * Math.sin(a), RT * Math.cos(a)];
    return [[lerp(o[0], i[0], v), lerp(o[1], i[1], v), lerp(o[2], i[2], v)], unit([s * 0.6, -Math.sin(a), -Math.cos(a)])];
  });
  const turns = 2 * XT / P;
  for (let k = -1; k < turns; k++) for (const up of [0, 1]) ins.surf(48, 1, (u, v) => {
    const a = u * TAU, x = Math.max(-XT, Math.min(XT, -XT + (k + u + (up + v) / 2) * P));
    const w = up ? 1 - v : v, rad = lerp(RT, RI, w);
    return [[x, HY + rad * Math.sin(a), rad * Math.cos(a)], unit([up ? 1 : -1, -Math.sin(a), -Math.cos(a)])];
  });
  line(48 * (turns - 1), t => { const n = t * (turns - 1), a = n * TAU; return [-XT + (n + 0.5) * P, HY + RI * Math.sin(a), RI * Math.cos(a)]; });

  const g = styledMesh(out.geometry(), { tone: 'metal', edges: false });
  g.add(styledMesh(ins.geometry(), { tone: 'metal', edges: false, outline: false }));
  g.add(new THREE.LineSegments(new THREE.BufferGeometry().setAttribute('position', new THREE.Float32BufferAttribute(lines.map(v => v * mm), 3)), edgeMaterial));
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
