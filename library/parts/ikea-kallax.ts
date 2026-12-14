/**
 * Herrajes de la estantería KALLAX (manual AA-2703431-1, páginas 10 y 11),
 * modelados a partir de los dibujos. Convención: eje principal en +Y; el origen es
 * el punto que queda enrasado con la superficie de la pieza donde se monta.
 * Plástico en blanco salvo que se sepa otro color.
 */
import * as THREE from 'three';
import { styledMesh, type Tone } from '../../src/engine/style';
import { define } from '../types';
import { box, crossSlot, cyl, decalMark, domeHead, hexHole, hexRod, lathe, screwThread, topMark, V2 } from '../shapes';
import { camLock, camLockHoles, dowel, dowelHoles } from './ikea-hardware';

/** placa extruida en Z a partir de un contorno 2D (x, y) */
const plate = (s: THREE.Shape, z0: number, z1: number, curve = 24) =>
  new THREE.ExtrudeGeometry(s, { depth: z1 - z0, bevelEnabled: false, curveSegments: curve }).translate(0, 0, z0);
const rect = (x0: number, y0: number, x1: number, y1: number) => new THREE.Shape([V2(x0, y0), V2(x1, y0), V2(x1, y1), V2(x0, y1)]);
const circle = (x: number, y: number, r: number) => new THREE.Path().absarc(x, y, r, 0, Math.PI * 2, true);

/** hexágono plano (fieltro) de radio r con un vértice en +X, centrado en (x, z) en el plano XZ */
function hexShape(r: number, cx = 0, cy = 0) {
  return new THREE.Shape(Array.from({ length: 6 }, (_, i) => V2(cx + Math.cos((i / 6) * Math.PI * 2) * r, cy + Math.sin((i / 6) * Math.PI * 2) * r)));
}

/* ---------- escuadra de pared 115753 (medidas compartidas con la tapa y la placa) ---------- */
// Pliegue en el origen. Ala de pared en el plano XY (z de 0 a T), hacia −X; ala de
// fijación en el plano YZ (x de 0 a T), hacia +Z. La cara x = T apoya en el mueble
// y la cara z = 0, en la pared.
const BR = { T: 0.002, wall: 0.042, fix: 0.032, h: 0.055, hole: [-0.021, 0] as [number, number], holeR: 0.006 };

/** Unión de cajas alineadas con los ejes como una sola superficie: se reparten en una rejilla común y solo se emiten las caras
 *  que dan al exterior, así las caras que siguen en el mismo plano comparten aristas y no salen líneas de unión */
function boxUnion(boxes: [number, number, number, number, number, number][]) {
  const axes = [0, 1, 2].map(a => [...new Set(boxes.flatMap(b => [b[2 * a], b[2 * a + 1]]))].sort((p, q) => p - q));
  const n = axes.map(c => c.length - 1);
  const mid = (a: number, i: number) => (axes[a][i] + axes[a][i + 1]) / 2;
  const full = (i: number, j: number, k: number) => i >= 0 && j >= 0 && k >= 0 && i < n[0] && j < n[1] && k < n[2] &&
    boxes.some(b => mid(0, i) > b[0] && mid(0, i) < b[1] && mid(1, j) > b[2] && mid(1, j) < b[3] && mid(2, k) > b[4] && mid(2, k) < b[5]);
  const pos: number[] = [];
  const quad = (a: number, at: number, u0: number, u1: number, v0: number, v1: number, sgn: number) => {
    const u = (a + 1) % 3, v = (a + 2) % 3, pt = (pu: number, pv: number) => { const q = [0, 0, 0]; q[a] = at; q[u] = pu; q[v] = pv; return q; };
    let c = [pt(u0, v0), pt(u1, v0), pt(u1, v1), pt(u0, v1)];
    if (sgn < 0) c = [c[0], c[3], c[2], c[1]];
    pos.push(...c[0], ...c[1], ...c[2], ...c[0], ...c[2], ...c[3]);
  };
  for (let i = 0; i < n[0]; i++) for (let j = 0; j < n[1]; j++) for (let k = 0; k < n[2]; k++) {
    if (!full(i, j, k)) continue;
    const id = [i, j, k];
    for (let a = 0; a < 3; a++) for (const sgn of [1, -1]) {
      const nb = [...id]; nb[a] += sgn;
      if (full(nb[0], nb[1], nb[2])) continue;
      const u = (a + 1) % 3, v = (a + 2) % 3;
      quad(a, axes[a][id[a] + (sgn > 0 ? 1 : 0)], axes[u][id[u]], axes[u][id[u] + 1], axes[v][id[v]], axes[v][id[v] + 1], sgn);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.computeVertexNormals();
  return g;
}

/** La tapa entera, de una pieza: las dos alas en L con su borde en cada extremo y una cara a cada lado que la cierra;
 *  hueca por detrás (pared) y por arriba (mueble), que es por donde encaja sobre la escuadra */
function coverMesh(tone: Tone, t: number, wall: number, h: number, d: number) {
  const x0 = -wall - 0.003, xi = -0.0045, xo = xi - t, zi = 0.011, zo = zi + t, z0 = 0.0025, x1 = 0.0015, y1 = h / 2 + 0.002, Y = y1 + t;
  return styledMesh(boxUnion([
    [x0, xi, -Y, Y, zi, zo],          // ala delante del ala de pared
    [x0, x0 + t, -Y, Y, z0, zi],      // borde de esa ala hasta la pared
    [xo, xi, -Y, Y, zo, d],           // ala bajo el ala de fijación
    [xi, x1, -Y, Y, d - t, d],        // borde de esa ala hasta el mueble
    [x0, x1, y1, Y, z0, zo], [xo, x1, y1, Y, zo, d],        // los dos lados
    [x0, x1, -Y, -y1, z0, zo], [xo, x1, -Y, -y1, zo, d],
  ]), { tone, edges: 30 });
}

function wallBracket(tone: Tone) {
  const { T, wall, fix, h, hole, holeR } = BR;
  const g = new THREE.Group();
  // ala de pared con el agujero grande y las estrías arriba y abajo
  const w = rect(-wall, -h / 2, 0, h / 2); w.holes.push(circle(hole[0], hole[1], holeR));
  g.add(styledMesh(plate(w, 0, T), { tone, edges: 30 }));
  for (let i = 0; i < 7; i++) for (const sy of [-1, 1]) {
    const y = sy * (0.012 + i * 0.0021);
    g.add(decalMark(new THREE.PlaneGeometry(wall - 0.008, 0.0005).translate(-wall / 2 - 0.001, y, T + 0.0002)));
  }
  // ala de fijación con cuatro agujeros avellanados (dos filas de dos)
  const f = rect(0, -h / 2, fix, h / 2);
  const holes: [number, number][] = [[0.011, 0.018], [0.023, 0.018], [0.011, -0.018], [0.023, -0.018]];
  holes.forEach(([z, y]) => f.holes.push(circle(z, y, 0.0022)));
  g.add(styledMesh(plate(f, 0, T).rotateY(-Math.PI / 2).translate(T, 0, 0), { tone, edges: 30 }));
  for (const [z, y] of holes) {
    const cs = styledMesh(lathe([[0.0022, 0], [0.0042, 0], [0.0042, 0.0004], [0.0022, 0.0014]], 20), { tone, outline: false, edges: 40 });
    cs.rotation.z = -Math.PI / 2; cs.position.set(0, y, z); g.add(cs);
  }
  // guías arriba y abajo, junto al pliegue, por donde se desliza la placa 103693
  for (const sy of [-1, 1]) {
    const y = sy * (h / 2 - 0.003);
    g.add(styledMesh(box(0.006, 0.004, 0.004, -0.004, y, T + 0.002), { tone, edges: 30 }));
    g.add(styledMesh(box(0.004, 0.0015, 0.004, -0.0085, y - sy * 0.00125, T + 0.0035), { tone, outline: false, edges: 30 }));
  }
  return g;
}

export const kallax = [
  define({
    id: 'lib:ikea-104321', category: 'hardware', ikeaCode: '104321',
    description: 'Tornillo de unión de cabeza avellanada con hueco hexagonal, cuello liso y rosca gruesa de madera, 63 mm (variante 104322). Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [0.005, 0], [0.005, -0.0006], [0.0029, -0.0034], [0.0029, -0.0135], [0.0022, -0.0145], [0, -0.0145]], 32), { tone: 'metal', edges: 40 });
      g.add(screwThread(0.0019, 0.0031, -0.063, -0.0138, 0.0024, 'metal', 0.004));
      g.add(topMark(hexHole(0.0022), 0.0002));
      return g;
    },
    holes: () => [{ at: [0, -0.0635, 0], dir: [0, 1, 0], len: 0.064, r: 0.0025 }, { at: [0, -0.004, 0], dir: [0, 1, 0], len: 0.0045, r: 0.005 }],
  }),
  define({
    id: 'lib:ikea-101339', category: 'hardware', ikeaCode: '101339',
    description: 'Espiga de madera estriada Ø6 × 50 mm. Origen en el centro, eje Y',
    build: () => dowel(0.003, 0.05),
    holes: () => dowelHoles(0.003, 0.05),
  }),
  define({
    id: 'lib:ikea-101372', category: 'hardware', ikeaCode: '101372',
    description: 'Espiga de madera estriada de la KALLAX 1x3 (misma forma y proporciones que la 101339 en el dibujo del manual). Origen en el centro, eje Y',
    build: () => dowel(0.003, 0.05),
    holes: () => dowelHoles(0.003, 0.05),
  }),
  define({
    id: 'lib:ikea-100001', category: 'tool', ikeaCode: '100001',
    description: 'Llave Allen en Z (manivela) de varilla hexagonal: punta de abajo en el origen hacia −X, tramo largo hacia +Y y brazo de arriba hacia +X',
    build: () => {
      const r = 0.0024, b = 0.006;
      return hexRod([
        new THREE.Vector3(-0.024, 0, 0), new THREE.Vector3(-b, 0, 0), new THREE.Vector3(-b * 0.25, b * 0.25, 0), new THREE.Vector3(0, b, 0),
        new THREE.Vector3(0, 0.06 - b, 0), new THREE.Vector3(b * 0.25, 0.06 - b * 0.25, 0), new THREE.Vector3(b, 0.06, 0), new THREE.Vector3(0.026, 0.06, 0),
      ], r);
    },
  }),
  define({
    id: 'lib:ikea-100372', category: 'hardware', ikeaCode: '100372',
    description: 'Tornillo corto de cabeza alomada con huella de estrella y rosca gruesa, 16 mm (escuadra de pared). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(domeHead(0.0042, 0, 0.0028));
      const slot = crossSlot(0.0048, 0.0009); slot.position.y = 0.0028; g.add(slot);
      g.add(screwThread(0.0017, 0.0028, -0.016, 0, 0.0016, 'metal', 0.003));
      return g;
    },
    holes: () => [{ at: [0, -0.016, 0], dir: [0, 1, 0], len: 0.0165, r: 0.0018 }],
  }),
  define({
    id: 'lib:ikea-103693', category: 'hardware', ikeaCode: '103693',
    description: 'Placa metálica con bocallave (va en la escuadra de pared sobre la cabeza del tornillo de pared): 30 × 40 mm con los bordes largos doblados y dos acanaladuras. Origen en el centro de la boca grande, en la cara que apoya; grosor hacia +Z',
    build: () => {
      const W = 0.015, H = 0.02, t = 0.001;
      const s = rect(-W, -H + 0.006, W, H + 0.006);
      // bocallave: boca grande abajo (en el origen) y ranura hacia arriba
      const k = new THREE.Path();
      const R = 0.0045, w = 0.0016, a = Math.asin(w / R);
      k.moveTo(-w, Math.cos(a) * R);
      k.lineTo(-w, 0.011); k.absarc(0, 0.011, w, Math.PI, 0, true); k.lineTo(w, Math.cos(a) * R);
      k.absarc(0, 0, R, Math.PI / 2 - a, Math.PI / 2 + a - Math.PI * 2, true);
      s.holes.push(k);
      const g = styledMesh(plate(s, 0, t), { tone: 'metal', edges: 30 });
      // bordes largos doblados hacia fuera y acanaladuras a lo largo
      for (const sx of [-1, 1]) {
        g.add(styledMesh(box(0.0012, 2 * H, 0.003, sx * (W - 0.0006), 0.006, 0.0015), { tone: 'metal', edges: 30 }));
        g.add(decalMark(new THREE.PlaneGeometry(0.0012, 2 * H - 0.008).translate(sx * (W - 0.0035), 0.006, t + 0.0002)));
      }
      return g;
    },
  }),
  define({
    id: 'lib:ikea-115753', category: 'hardware', ikeaCode: '115753',
    description: 'Escuadra de pared en L (plástico): ala de pared hacia −X con agujero grande y estrías, ala de fijación hacia +Z con cuatro agujeros avellanados y guías para la placa 103693. Pliegue en el origen; la cara x = 2 mm apoya en el mueble y la z = 0 en la pared',
    build: (_p, c) => wallBracket(c.tone ?? 'body'),
  }),
  define({
    id: 'lib:ikea-102591', category: 'hardware', ikeaCode: '102591',
    description: 'Escuadra de pared de la BILLY con mesa: la misma forma que la 115753 en el dibujo del manual (ala de pared con agujero grande y estrías, ala de fijación con cuatro agujeros y guías para la placa 103693). Mismo origen y orientación que la 115753',
    build: (_p, c) => wallBracket(c.tone ?? 'body'),
  }),
  define({
    id: 'lib:ikea-10091413', category: 'hardware', ikeaCode: '10091413',
    description: 'Escuadra de pared en L de acero (alternativa de la KALLAX 4x4 para fijarla por arriba): placa de 40 × 70 mm que apoya sobre el tablero superior, con una ranura abierta por delante para el tornillo de unión y dos ranuras largas, y una aleta corta que baja por la pared con un agujero redondo. Origen en la cara de pared, en el pliegue (la placa en el plano XZ hacia +Z, grosor hacia +Y; la aleta hacia −Y)',
    build: (_p, c) => {
      const T = 0.002, w = 0.04, len = 0.07, fl = 0.022;
      const g = new THREE.Group();
      // placa horizontal: ranura central abierta por delante (para colgarla del tornillo) y dos ranuras largas
      const s = new THREE.Shape([V2(-w / 2, 0), V2(w / 2, 0), V2(w / 2, len), V2(0.0032, len), V2(0.0032, 0.036)]);
      s.absarc(0, 0.036, 0.0032, 0, Math.PI, true);
      s.lineTo(-0.0032, len); s.lineTo(-w / 2, len); s.lineTo(-w / 2, 0);
      for (const sx of [-1, 1]) {
        const x = sx * 0.0135, w2 = 0.0036, a = 0.012, b = 0.058;
        const h = new THREE.Path();
        h.moveTo(x - w2 / 2, a + w2 / 2); h.lineTo(x - w2 / 2, b - w2 / 2); h.absarc(x, b - w2 / 2, w2 / 2, Math.PI, 0, true);
        h.lineTo(x + w2 / 2, a + w2 / 2); h.absarc(x, a + w2 / 2, w2 / 2, 0, Math.PI, true);
        s.holes.push(h);
      }
      g.add(styledMesh(plate(s, 0, T).rotateX(Math.PI / 2).translate(0, T, 0), { tone: c.tone ?? 'metal', edges: 30 }));
      // aleta contra la pared con el agujero redondo
      const f = rect(-w / 2, -fl, w / 2, T); f.holes.push(circle(0, -fl / 2, 0.0035));
      g.add(styledMesh(plate(f, 0, T), { tone: c.tone ?? 'metal', edges: 30 }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-115754', category: 'hardware', ikeaCode: '115754',
    description: 'Tapa de la escuadra de pared (encaja con un clic y la cubre del lado del mueble): L de dos alas de 3 mm paralela a la escuadra y montada encima de ella (esquina junto al pliegue): un ala tapa el ala de pared con la placa y la otra el ala de fijación con sus tornillos; cerrada por los dos lados y por los extremos, hueca por detrás y por arriba, que es por donde encaja sobre la escuadra. Mismo origen y orientación que la escuadra 115753. Variantes 118673, 118225, 119509, 118814, 121184, 123773',
    build: (_p, c) => {
      const tone = c.tone ?? 'body', t = 0.003, rr = 0.002, { wall, h } = BR, d = BR.fix + 0.004;
      void rr;
      return coverMesh(tone, t, wall, h, d);
    },
  }),
  define({
    id: 'lib:ikea-102220', category: 'hardware', ikeaCode: '102220',
    description: 'Tapa de la escuadra de pared 102591 de la BILLY con mesa (misma forma que la 115754): perfil en L de dos alas de 3 mm, abierto arriba y abajo. Mismo origen y orientación que la escuadra 102591',
    build: (_p, c) => {
      const tone = c.tone ?? 'body', t = 0.003, rr = 0.002, { wall, h } = BR, d = BR.fix + 0.004;
      void rr;
      return coverMesh(tone, t, wall, h, d);
    },
  }),
  define({
    id: 'lib:ikea-10002300', category: 'hardware', ikeaCode: '10002300',
    description: 'Fieltros adhesivos hexagonales (variante 10050334). count: 4 = la hoja como viene en la caja (dos filas encajadas), 1 = un fieltro suelto. En el plano XZ; origen en la cara adhesiva, grosor hacia −Y',
    defaults: { count: 1 },
    build: (p, c) => {
      const r = 0.0115, t = 0.0035, dx = r * 1.5, dz = r * Math.sqrt(3) / 2;
      const at: [number, number][] = p.count >= 4 ? [[0, 0], [dx * 2, 0], [dx, dz], [dx * 3, dz]] : [[0, 0]];
      const g = new THREE.Group();
      for (const [x, z] of at) {
        const pad = styledMesh(new THREE.ExtrudeGeometry(hexShape(r, x, z), { depth: t, bevelEnabled: false }).rotateX(Math.PI / 2), { tone: c.tone ?? 'body', edges: 30 });
        g.add(pad);
      }
      if (p.count >= 4) g.position.set(-dx * 1.5, 0, -dz / 2);
      const outer = new THREE.Group(); outer.add(g);
      return outer;
    },
  }),
  define({
    id: 'lib:ikea-119250', category: 'hardware', ikeaCode: '119250',
    description: 'Excéntrica Ø15 × 12 mm de la KALLAX 1x4 (variantes 131381, 119252, 10234744): mismo cuerpo que la 106720, con la ranura de la tapa para destornillador plano (como dibuja el manual de la KALLAX 1x4). La versión con hueco en cruz sale de camLock("cross") y está disponible para cuando un manual la pida. Origen en la cara de la tapa (enrasada), cuerpo hacia −Y',
    build: () => camLock('slot'),
    holes: () => camLockHoles(),
  }),
  define({
    id: 'lib:screwdriver-cross', category: 'tool', ikeaCode: null,
    description: 'Destornillador de estrella (no incluido). Origen en la punta, mango hacia +Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, 0], [0.0012, 0.0005], [0.0026, 0.006], [0.0026, 0.007], [0, 0.007]], 4), { tone: 'metal', edges: 30 }));
      g.add(styledMesh(cyl(0.0026, 0.006, 0.09, 12), { tone: 'metal' }));
      g.add(styledMesh(lathe([[0, 0.09], [0.009, 0.09], [0.012, 0.105], [0.012, 0.175], [0.009, 0.183], [0, 0.183]], 24), { edges: 40 }));
      return g;
    },
  }),
  define({
    id: 'lib:hammer', category: 'tool', ikeaCode: null,
    description: 'Martillo (no incluido): cabeza de acero con cara redonda y uña, mango hacia +X. Origen en el centro de la cara de golpe, que mira hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, 0], [0.0125, 0], [0.0135, 0.004], [0.0105, 0.012], [0.0105, 0.05], [0, 0.05]], 28), { tone: 'metal', edges: 35 }));   // cara y cuello
      g.add(styledMesh(box(0.024, 0.045, 0.02, 0, 0.07, 0), { tone: 'metal', edges: 30 }));                                                       // cuerpo
      const claw = new THREE.Shape([V2(-0.01, 0), V2(0.01, 0), V2(0.006, 0.05), V2(0.002, 0.052), V2(-0.002, 0.052), V2(-0.006, 0.05)]);
      g.add(styledMesh(new THREE.ExtrudeGeometry(claw, { depth: 0.008, bevelEnabled: false }).translate(0, 0.0925, -0.004), { tone: 'metal', edges: 30 }));
      g.add(styledMesh(box(0.27, 0.028, 0.02, 0.145, 0.07, 0), { tone: 'tool', edges: 30 }));                                                    // mango
      return g;
    },
  }),
  define({
    id: 'lib:level', category: 'tool', ikeaCode: null,
    description: 'Nivel de burbuja (no incluido), 40 cm: perfil rectangular con dos ventanas de burbuja. Largo en X; origen en el centro de la cara de apoyo, alto hacia +Y',
    build: () => {
      const g = styledMesh(box(0.4, 0.045, 0.022, 0, 0.0225, 0), { tone: 'tool', edges: 30 });
      for (const x of [-0.12, 0]) {
        const w = decalMark(new THREE.PlaneGeometry(0.034, 0.014).translate(x, 0.024, 0.0112)); g.add(w);
        g.add(styledMesh(cyl(0.004, 0.0112, 0.0122, 12).rotateX(Math.PI / 2).translate(x, 0.024, 0), { tone: 'body', outline: false, edges: false }));
      }
      return g;
    },
  }),
  define({
    id: 'lib:pencil', category: 'tool', ikeaCode: null,
    description: 'Lápiz (no incluido): cuerpo hexagonal con punta afilada. Origen en la punta, cuerpo hacia +Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [0.0008, 0.002], [0.0036, 0.016], [0, 0.016]], 6), { tone: 'body', edges: 30 });
      g.add(styledMesh(new THREE.CylinderGeometry(0.0038, 0.0038, 0.15, 6).translate(0, 0.091, 0), { tone: 'tool', edges: 30 }));
      return g;
    },
  }),
  define({
    id: 'lib:wall-screw', category: 'hardware', ikeaCode: null,
    description: 'Tornillo de pared genérico de cabeza alomada ranurada (no incluido: depende de la pared), 40 mm. Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(domeHead(0.004, 0, 0.0028));
      const slot = topMark(new THREE.PlaneGeometry(0.0075, 0.0009), 0.0029); g.add(slot);
      g.add(screwThread(0.0016, 0.0026, -0.04, 0, 0.0022, 'metal', 0.006));
      return g;
    },
  }),
  define({
    id: 'lib:wall-screw-countersunk', category: 'hardware', ikeaCode: null,
    description: 'Tornillo de pared de cabeza avellanada (plana), el que el manual dice que NO se use con la escuadra: la cabeza queda enrasada y la placa no engancha. Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [0.0042, 0], [0.0042, -0.0004], [0.0017, -0.0032], [0, -0.0032]], 32), { tone: 'metal', edges: 40 });
      g.add(topMark(new THREE.PlaneGeometry(0.0075, 0.0009), 0.0002));
      g.add(screwThread(0.0016, 0.0026, -0.04, -0.003, 0.0022, 'metal', 0.006));
      return g;
    },
  }),
];
