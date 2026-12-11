/**
 * Herrajes de la estructura PAX (manual AA-2174072-9, página 6).
 * Cuando el manual lista varios códigos para una pieza (variantes), se usa el
 * primero como clave y los demás se anotan en la descripción.
 * Plástico en blanco salvo que se sepa otro color (se corrige cuando Jorge lo indique).
 */
import * as THREE from 'three';
import { styledMesh, type Tone } from '../../src/engine/style';
import { define, type LibEntry } from '../types';
import { hardware } from './hardware';
import { allenKey, dowel, dowelHoles } from './ikea-hardware';
import { box, crossSlot, cyl, decalMark, flutedShape, lathe, screwThread, V2 } from '../shapes';

const from = (list: LibEntry[], id: string) => list.find(e => e.id === id)!;

export const pax = [
  define({
    id: 'lib:ikea-10108698', category: 'hardware', ikeaCode: '10108698',
    description: 'Pata regulable de PAX (plástico negro, según fotos): caras grandes (±Z) con nervios en estrella alrededor de un anillo y dos ventanas abajo; tubo vertical del tornillo dentro; agujero arriba para la espiga 101349; rueda moleteada con ranura abajo. Dos pivotes de abeto en −X (entran en las bocallaves del lateral) y lengüeta de tres ondas en +X (entra en la ranura del zócalo). 30 × 68 × 26 mm. Origen en el centro',
    build: (_p, c) => paxFoot(c.tone ?? 'black'),
    // ranuras en bocallave del lateral: los pivotes entran por la boca y la pata se desliza en Z
    // (`slotZ`: +1 o −1 según hacia dónde quede el borde del panel en el marco de la pata)
    holes: p => [-0.015, 0.02].map(y => ({
      at: [-0.012, y, 0] as [number, number, number], dir: [-1, 0, 0] as [number, number, number], len: 0.018, r: 0.0045,
      slot: { dir: [0, 0, p.slotZ ?? 1] as [number, number, number], len: 0.02, entryR: 0.0068 },
    })),
  }),
  define({
    id: 'lib:ikea-10042526', category: 'hardware', ikeaCode: '10042526',
    description: 'Clip de la pata trasera: placa que se engancha al costado de la pata (pivotes hacia −Z) con una pestaña que monta sobre su tapa. Origen en la cara que apoya en la pata',
    build: () => {
      const g = styledMesh(box(0.026, 0.06, 0.003, 0, 0, 0.0015), { edges: 30 });
      g.add(styledMesh(box(0.026, 0.003, 0.012, 0, 0.0285, -0.0045), { outline: false }));   // pestaña sobre la tapa de la pata
      g.add(styledMesh(box(0.003, 0.05, 0.006, 0.0115, 0, 0.004), { outline: false }));      // nervio del borde
      for (const y of [-0.015, 0.018]) g.add(styledMesh(cyl(0.0035, 0, 0.007, 12).rotateX(-Math.PI / 2).translate(0, y, 0), { outline: false }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10120505', category: 'hardware', ikeaCode: '10120505',
    description: 'Clip del zócalo delantero',
    build: () => {
      const g = styledMesh(box(0.004, 0.035, 0.03));
      g.add(styledMesh(box(0.016, 0.006, 0.03, 0.008, 0, 0), { outline: false }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10046278', category: 'hardware', ikeaCode: '10046278',
    description: 'Soporte del fondo (según el dibujo de la pág. 6 y el detalle del paso 10): grapa en ⊓ que se baja sobre el canto del zócalo trasero. Dos patas de 2,5 mm con 16,5 mm entre ellas (el espesor del zócalo); la de atrás lleva tres nervios de ajuste y un pivote redondo que entra en el agujero del zócalo; la placa de arriba se prolonga hacia delante (+Z) en una lengüeta en D sobre la que apoya el fondo. 24 mm de ancho, 16 de alto. Origen: centro de la separación entre patas, bajo la placa de arriba (las patas cuelgan hacia −Y)',
    // el pivote sale de la pata de atrás hacia +Z y entra en el agujero del zócalo
    holes: () => [{ at: [0, -0.008, -0.00825], dir: [0, 0, 1], len: 0.004, r: 0.0035 }],
    build: () => {
      const GAP = 0.0165, T = 0.0025, W = 0.024, H = 0.016;
      const g = styledMesh(box(W, 0.002, GAP + 2 * T, 0, 0.001, 0), { edges: 30 });                  // placa de arriba
      g.add(styledMesh(box(0.016, 0.002, 0.012, 0, 0.001, GAP / 2 + T + 0.006), { edges: 30 }));      // lengüeta en D (tramo recto)
      g.add(styledMesh(cyl(0.008, 0, 0.002, 24).translate(0, 0, GAP / 2 + T + 0.012), { edges: 30 })); // y su extremo redondo
      const zb = -(GAP / 2 + T / 2);
      // pata de atrás: rejilla (marco de 2 mm y nervios verticales), con el pivote redondo en el hueco del centro
      for (const x of [-(W / 2 - 0.001), W / 2 - 0.001]) g.add(styledMesh(box(0.002, H, T, x, -H / 2, zb), { edges: 30 }));
      g.add(styledMesh(box(W, 0.002, T, 0, -H + 0.001, zb), { edges: 30 }));
      for (const x of [-0.008, -0.0045, 0.0045, 0.008]) g.add(styledMesh(box(0.0016, H - 0.004, T, x, -H / 2 - 0.0005, zb), { edges: 30 }));
      g.add(styledMesh(cyl(0.0035, 0, 0.0022, 20).rotateX(Math.PI / 2).translate(0, -0.008, -GAP / 2 + 0.0011), { outline: false }));
      g.add(styledMesh(box(W, H, T, 0, -H / 2, GAP / 2 + T / 2), { edges: 30 }));                     // pata de delante (lisa)
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10042612', category: 'hardware', ikeaCode: '10042612',
    description: 'Herraje de esquina superior L (izquierda), según fotos: bloque 50 × 55 × 36 mm abierto por delante (+Z), carril con dos pivotes de abeto hacia el lateral (−X), canal en S, agujero roscado Ø13 para el separador de pared 10046275 (en x +12, y −4 mm), letra L, pestaña arriba con pivote al tablero superior (+Y). Origen: centro del ancho, 35 mm bajo la cara de arriba, 20 mm delante de la de atrás. Variantes 10046271, 10046292',
    build: (_p, c) => cornerFitting(-1, c.tone ?? 'body'),
    holes: () => cornerHoles(-1),
  }),
  define({
    id: 'lib:ikea-10042625', category: 'hardware', ikeaCode: '10042625',
    description: 'Herraje de esquina superior R (derecha): simétrico del L (10042612), pivotes hacia el lateral (+X), agujero roscado en x −12, y −4 mm, letra R. Variantes 10046294, 10046295',
    build: (_p, c) => cornerFitting(1, c.tone ?? 'body'),
    holes: () => cornerHoles(1),
  }),
  define({
    id: 'lib:ikea-10042610', category: 'hardware', ikeaCode: '10042610',
    description: 'Tapa del herraje de esquina (encaja con un clic sobre la cara abierta): 50 × 55 mm, a la altura del herraje (y de −20 a +35 mm). Origen en la cara de atrás, grosor hacia +Z. Variantes 10046296, 10046297',
    build: (_p, c) => {
      const s = new THREE.Shape(), x = 0.0235, y0 = -0.0185, y1 = 0.0335, r = 0.004;
      s.moveTo(-x + r, y0); s.lineTo(x - r, y0); s.quadraticCurveTo(x, y0, x, y0 + r); s.lineTo(x, y1 - r); s.quadraticCurveTo(x, y1, x - r, y1);
      s.lineTo(-x + r, y1); s.quadraticCurveTo(-x, y1, -x, y1 - r); s.lineTo(-x, y0 + r); s.quadraticCurveTo(-x, y0, -x + r, y0);
      return styledMesh(new THREE.ExtrudeGeometry(s, { depth: 0.004, bevelEnabled: true, bevelSize: 0.0015, bevelThickness: 0.0015, bevelSegments: 2 }).translate(0, 0, 0.0015), { tone: c.tone ?? 'body', edges: 40 });
    },
  }),
  define({
    id: 'lib:ikea-10042543', category: 'hardware', ikeaCode: '10042543',
    description: 'Fijación delantera del tablero superior (pivote que gira y encaja, +Y). Variantes 10046300, 10046304',
    holes: () => [{ at: [0, 0, 0], dir: [0, 1, 0], len: 0.016, r: 0.004 }],
    build: () => {
      const g = styledMesh(box(0.012, 0.03, 0.022, 0, -0.015, 0));
      g.add(styledMesh(box(0.024, 0.004, 0.022, 0.01, 0, 0), { outline: false }));
      g.add(styledMesh(cyl(0.004, 0.002, 0.012, 12), { outline: false }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10046275', category: 'hardware', ikeaCode: '10046275',
    description: 'Separador de pared roscado (máx. 22 mm): casquillo hueco Ø13 que se enrosca en el agujero del herraje de esquina. Origen en la valona, cuerpo hacia +Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0.003, 0], [0.0095, 0], [0.0095, 0.0025], [0.0054, 0.0035], [0.0054, 0.024], [0.0045, 0.026], [0.003, 0.026], [0.003, 0]], 24), { edges: 40 }));
      g.add(screwThread(0.0054, 0.0064, 0.004, 0.0225, 0.002, 'body', 0, false));   // el cuerpo hueco hace de núcleo
      return g;
    },
  }),
  define({
    id: 'lib:ikea-100823', category: 'hardware', ikeaCode: '100823',
    description: 'Arandela para fijar a la pared',
    build: (p, c) => from(hardware, 'lib:washer').build({ ri: 0.0028, ro: 0.0095, t: 0.0012, ...p }, c),
  }),
  define({
    id: 'lib:ikea-101349', category: 'hardware', ikeaCode: '101349',
    description: 'Espiga para la parte superior de la pata',
    build: () => dowel(0.004, 0.032),
    holes: () => dowelHoles(0.004, 0.032),
  }),
  define({
    id: 'lib:ikea-100402', category: 'hardware', ikeaCode: '100402',
    description: 'Tornillo para unir dos estructuras (cabeza de estrella). Origen en la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, 0], [0.0045, 0], [0.0045, -0.002], [0.0019, -0.0025], [0, -0.0025]], 24), { tone: 'metal', edges: 40 }));  // cabeza
      g.add(screwThread(0.0017, 0.0023, -0.022, -0.0025, 0.0012, 'metal', 0.0008));                                                           // rosca métrica
      g.add(crossSlot(0.005, 0.001));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-100644', category: 'hardware', ikeaCode: '100644',
    description: 'Casquillo roscado para unir dos estructuras. Origen en la cabeza, cuerpo hacia −Y',
    build: () => styledMesh(lathe([[0, 0], [0.006, 0], [0.006, -0.0015], [0.003, -0.002], [0.003, -0.032], [0, -0.032]], 20), { tone: 'metal', edges: 40 }),
  }),
  define({
    id: 'lib:ikea-10094315', category: 'tool', ikeaCode: '10094315',
    description: 'Llave Allen en L para nivelar las patas',
    build: () => allenKey(0.075, 0.024, 0.0022),
  }),
];

/* ---------- herrajes de esquina 10042612 (L) y 10042625 (R) ---------- */
// Medidas del L (pivotes hacia −X). El R es el mismo cuerpo en espejo, con la letra sin invertir.
// x de −25 a +25 mm · y de −20 a +35 mm (cara de arriba, bajo el tablero) · z de −20 (atrás) a +16 mm (cara abierta)
const CF = { x0: -0.025, x1: 0.025, y0: -0.02, y1: 0.035, z0: -0.02, z1: 0.016, hole: [0.012, -0.004] as P2, holeR: 0.0065, pin: [-0.001, 0.006] as P2 };

/** pivote de abeto a lo largo de +Y desde el origen: tallo y tres dientes que se afinan hacia la punta */
function firPin(len: number, r: number, tone: Tone) {
  const s = len - 0.009;                                           // largo del tallo; los dientes ocupan los 9 mm finales
  return styledMesh(lathe([[0, 0], [r * 0.5, 0], [r * 0.5, s], [r, s + 0.0002], [r * 0.55, s + 0.003], [r * 0.95, s + 0.0032],
    [r * 0.5, s + 0.006], [r * 0.85, s + 0.0062], [r * 0.35, len], [0, len]], 20), { tone, edges: 40 });
}

function cornerFitting(sx: -1 | 1, tone: Tone) {
  const { x0, x1, y0, y1, z0, z1 } = CF;
  const g = new THREE.Group(), b = new THREE.Group();
  b.scale.x = -sx;                                                 // el cuerpo se modela como L y se refleja para el R
  g.add(b);
  const ext = (sh: THREE.Shape, za: number, zb: number) => new THREE.ExtrudeGeometry(sh, { depth: zb - za, bevelEnabled: false, curveSegments: 24 }).translate(0, 0, za);
  const add = (geo: THREE.BufferGeometry, o: Partial<{ edges: number | false; outline: boolean }> = {}) => b.add(styledMesh(geo, { tone, edges: 30, ...o }));
  const circle = (c: P2, r: number) => new THREE.Path().absarc(c[0], c[1], r, 0, Math.PI * 2, true);

  // contorno exterior (chaflán grande arriba en el lado del carril, pequeño abajo) y hueco interior
  const outline = [V2(x0, y0 + 0.005), V2(x0 + 0.005, y0), V2(x1, y0), V2(x1, y1), V2(x0 + 0.009, y1), V2(x0, y1 - 0.009)];
  const xi0 = -0.019, xi1 = 0.023, yi0 = -0.018, yi1 = 0.033;      // interior entre carril, costado, fondo y techo
  const inner = [V2(xi0, yi0), V2(xi1, yi0), V2(xi1, yi1), V2(xi0 + 0.004, yi1), V2(xi0, yi1 - 0.004)];
  const ring = new THREE.Shape(outline); ring.holes.push(new THREE.Path([...inner].reverse()));
  add(ext(ring, z0, z1));
  // escalón junto al carril con las dos ventanitas cuadradas
  add(box(0.006, yi1 - yi0 - 0.004, z1 - 0.006 - z0, -0.016, (yi0 + yi1 - 0.004) / 2, (z0 + z1 - 0.006) / 2));
  for (const y of [0.026, -0.012]) b.add(decalMark(new THREE.PlaneGeometry(0.003, 0.003).translate(-0.016, y, z1 - 0.006 + 0.0002)));

  // suelo de la cavidad: losa con el canal en S y el agujero roscado; placa de fondo debajo
  const xf0 = -0.013;
  const floor = new THREE.Shape([V2(xf0, yi0), V2(xi1, yi0), V2(xi1, yi1), V2(xf0, yi1)]);
  const trough: P2[] = [[-0.0077, 0.0242], [-0.0110, 0.0201], [-0.0122, 0.0150], [-0.0118, 0.0103], [-0.0080, 0.0060], [-0.0082, 0.0], [-0.0082, -0.0133],
    [0.002, -0.0133], [0.002, 0.0093], [0.0016, 0.0144], [-0.0005, 0.0196], [-0.0035, 0.0242]];
  floor.holes.push(new THREE.Path(trough.map(p => V2(...p))), circle(CF.hole, CF.holeR));
  add(ext(floor, -0.009, -0.001));
  const base = new THREE.Shape(inner); base.holes.push(circle(CF.hole, CF.holeR));
  add(ext(base, -0.012, -0.009));
  // reborde del agujero y rosca interior
  const lip = new THREE.Shape().absarc(CF.hole[0], CF.hole[1], 0.008, 0, Math.PI * 2, false); lip.holes.push(circle(CF.hole, CF.holeR));
  add(ext(lip, -0.001, 0.0015), { edges: 40 });
  for (let z = -0.019; z < 0.001; z += 0.002) {
    const t = styledMesh(new THREE.TorusGeometry(CF.holeR, 0.0005, 5, 24), { tone, outline: false, edges: false });
    t.position.set(CF.hole[0], CF.hole[1], z); b.add(t);
  }
  // detrás: nervios y tubo del agujero
  for (const y of [0.022, 0.008, -0.008]) add(box(xi1 - xi0, 0.0015, 0.008, (xi0 + xi1) / 2, y, -0.016), { outline: false });
  const tube = new THREE.Shape().absarc(CF.hole[0], CF.hole[1], 0.0095, 0, Math.PI * 2, false); tube.holes.push(circle(CF.hole, CF.holeR));
  add(ext(tube, z0, -0.012), { edges: 40 });
  // ranura junto al agujero
  b.add(decalMark(new THREE.PlaneGeometry(0.0012, 0.012).translate(0.0215, 0.004, -0.0008)));

  // arriba: pestaña con el pivote que entra en el tablero superior y saliente inclinado del otro lado
  add(box(0.009, 0.0015, 0.013, -0.001, 0.02675, 0.0055));
  const pin = firPin(y1 + 0.01 - 0.0275, 0.0034, tone); pin.position.set(CF.pin[0], 0.0275, CF.pin[1]); b.add(pin);
  const hood = new THREE.Shape([V2(-0.001, yi1), V2(-0.001, 0.031), V2(z1, 0.0295), V2(z1, yi1)]);   // perfil en (z, y), extruido en x
  add(new THREE.ExtrudeGeometry(hood, { depth: 0.014, bevelEnabled: false }).rotateY(-Math.PI / 2).translate(0.023, 0, 0));

  // pivotes de abeto en el carril, hacia el lateral (separados 32 mm, como la fila de agujeros)
  for (const y of [-0.008, 0.024]) { const p = firPin(0.012, 0.0036, tone); p.rotation.z = Math.PI / 2; p.position.set(x0, y, 0); b.add(p); }

  // letra en relieve (fuera del reflejo, para que se lea bien en los dos)
  const lx = sx * 0.0115, st = 0.0013, mark = (geo: THREE.BufferGeometry) => g.add(decalMark(geo.translate(0, 0, -0.0008)));
  if (sx < 0) {
    mark(new THREE.PlaneGeometry(st, 0.0127).translate(-lx - 0.0015, 0.0136, 0));
    mark(new THREE.PlaneGeometry(0.0055, st).translate(-lx + 0.0006, 0.00795, 0));
  } else {
    const x = -lx - 0.003;
    mark(new THREE.PlaneGeometry(st, 0.0127).translate(x, 0.0136, 0));
    mark(new THREE.RingGeometry(0.0021, 0.0021 + st, 16, 1, -Math.PI / 2, Math.PI).translate(x + st / 2, 0.0165, 0));
    const leg = new THREE.PlaneGeometry(st, 0.0072).rotateZ(0.6).translate(x + 0.0033, 0.0103, 0);
    mark(leg);
  }
  return g;
}

/** pivotes del carril en el lateral y pivote de arriba en el tablero superior (sx = −1 L, +1 R) */
const cornerHoles = (sx: number) => [
  ...[-0.008, 0.024].map(y => ({ at: [sx * 0.022, y, 0] as [number, number, number], dir: [sx, 0, 0] as [number, number, number], len: 0.016, r: 0.0036 })),
  { at: [-sx * CF.pin[0], CF.y1 - 0.002, CF.pin[1]] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len: 0.013, r: 0.0034 },
];

/* ---------- pata 10108698 ---------- */

type P2 = [number, number];
/** encoge un polígono convexo (antihorario) una distancia d hacia dentro */
function inset(poly: P2[], d: number): P2[] {
  const n = poly.length;
  const lines = poly.map((a, i) => {
    const b = poly[(i + 1) % n], dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy);
    const nx = -dy / l, ny = dx / l;
    return { p: [a[0] + nx * d, a[1] + ny * d] as P2, v: [dx, dy] as P2 };
  });
  return lines.map((L, i) => {
    const M = lines[(i + n - 1) % n];                       // vértice i = corte de la arista anterior con la actual
    const den = M.v[0] * L.v[1] - M.v[1] * L.v[0];
    const t = ((L.p[0] - M.p[0]) * L.v[1] - (L.p[1] - M.p[1]) * L.v[0]) / den;
    return [M.p[0] + M.v[0] * t, M.p[1] + M.v[1] * t] as P2;
  });
}

/** hueco triangular entre dos nervios de la estrella, recortado en redondo junto al anillo central */
function pocket(c: P2, p1: P2, p2: P2, rib: number, ring: number): THREE.Path {
  const [v0, v1, v2] = inset([c, p1, p2], rib / 2);
  const onRing = (a: P2, b: P2): P2 => {                   // punto del segmento a→b a distancia `ring` de c
    const dx = b[0] - a[0], dy = b[1] - a[1], fx = a[0] - c[0], fy = a[1] - c[1];
    const A = dx * dx + dy * dy, B = 2 * (fx * dx + fy * dy), C = fx * fx + fy * fy - ring * ring;
    const t = (-B + Math.sqrt(Math.max(0, B * B - 4 * A * C))) / (2 * A);
    return [a[0] + dx * t, a[1] + dy * t];
  };
  const a1 = onRing(v0, v1), a2 = onRing(v0, v2);
  const path = new THREE.Path([V2(...a1), V2(...v1), V2(...v2), V2(...a2)]);
  let t2 = Math.atan2(a2[1] - c[1], a2[0] - c[0]), t1 = Math.atan2(a1[1] - c[1], a1[0] - c[0]);
  if (t2 - t1 > Math.PI) t2 -= Math.PI * 2; else if (t1 - t2 > Math.PI) t1 -= Math.PI * 2;
  for (let i = 1; i <= 6; i++) { const t = t2 + (t1 - t2) * (i / 6); path.lineTo(c[0] + Math.cos(t) * ring, c[1] + Math.sin(t) * ring); }
  return path;
}

const rectPath = (x0: number, y0: number, x1: number, y1: number) => new THREE.Path([V2(x0, y0), V2(x1, y0), V2(x1, y1), V2(x0, y1)]);

function paxFoot(tone: Tone) {
  const W = 0.015, Y0 = -0.03, Y1 = 0.038, D = 0.026, web = 0.0016, t = D / 2 - web / 2, rib = 0.002;
  const g = new THREE.Group();
  const P = 0.003, xi = W - 0.002;                                  // grosor de tapa y fondo; cara interior de los costados
  // marco: tapa (con el agujero de la espiga) y fondo a todo el ancho, costados entre ellos
  const lid = new THREE.Shape([V2(-W, -D / 2), V2(W, -D / 2), V2(W, D / 2), V2(-W, D / 2)]);
  lid.holes.push(new THREE.Path().absarc(0, 0, 0.0043, 0, Math.PI * 2, true));
  g.add(styledMesh(new THREE.ExtrudeGeometry(lid, { depth: P, bevelEnabled: false, curveSegments: 24 }).rotateX(Math.PI / 2).translate(0, Y1, 0), { tone, edges: 30 }));
  g.add(styledMesh(box(2 * W, P, D, 0, Y0 + P / 2, 0), { tone, edges: 30 }));
  for (const sx of [-1, 1]) g.add(styledMesh(box(W - xi, Y1 - Y0 - 2 * P, D, sx * (W + xi) / 2, (Y0 + Y1) / 2, 0), { tone, edges: 30 }));
  // nervios (iguales delante y detrás): estrella de 8 alrededor de un anillo y dos ventanas abajo, sobre un alma central
  const face = new THREE.Shape([V2(-xi, Y0 + P), V2(xi, Y0 + P), V2(xi, Y1 - P), V2(-xi, Y1 - P)]);
  const yB = -0.008, yT = Y1 - P, c: P2 = [0, (yB + yT) / 2];
  const rim: P2[] = [[xi, c[1]], [xi, yT], [0, yT], [-xi, yT], [-xi, c[1]], [-xi, yB], [0, yB], [xi, yB]];
  rim.forEach((p, i) => face.holes.push(pocket(c, p, rim[(i + 1) % rim.length], rib, 0.0058)));
  face.holes.push(new THREE.Path().absarc(c[0], c[1], 0.0031, 0, Math.PI * 2, true));
  face.holes.push(rectPath(-0.0115, -0.024, -0.0055, -0.0115), rectPath(0.0055, -0.024, 0.0115, -0.0115));
  const faceGeo = () => new THREE.ExtrudeGeometry(face, { depth: t, bevelEnabled: false, curveSegments: 20 });
  g.add(styledMesh(faceGeo().translate(0, 0, web / 2), { tone, edges: 30 }));
  g.add(styledMesh(faceGeo().translate(0, 0, -D / 2), { tone, edges: 30 }));
  g.add(styledMesh(box(2 * xi, Y1 - Y0 - 2 * P, web, 0, (Y0 + Y1) / 2, 0), { tone, edges: false, outline: false }));   // alma: fondo de los huecos
  // tubo del tornillo (asoma por los huecos a ambos lados del alma) y su boca oscura bajo el agujero de la tapa
  g.add(styledMesh(cyl(0.0056, Y0 + 0.003, Y1 - 0.003, 24), { tone, edges: 40 }));
  g.add(decalMark(new THREE.CircleGeometry(0.0042, 24).rotateX(-Math.PI / 2).translate(0, Y1 - 0.0029, 0)));
  // lengüeta de tres ondas en +X (entra en la ranura del extremo del zócalo)
  const fin = new THREE.Shape();
  fin.moveTo(0, -0.026);
  for (let i = 0; i < 3; i++) {
    const y = -0.026 + i * 0.02;
    fin.lineTo(0.003, y); fin.lineTo(0.0065, y + 0.004); fin.lineTo(0.0065, y + 0.012); fin.lineTo(0.003, y + 0.016); fin.lineTo(0.003, y + 0.02);
  }
  fin.lineTo(0, 0.034); fin.lineTo(0, -0.026);
  g.add(styledMesh(new THREE.ExtrudeGeometry(fin, { depth: 0.004, bevelEnabled: false }).translate(W, 0, -0.002), { tone, edges: 30 }));
  // pivotes en −X: pala plana (en el plano de la cara) con tallo corto y cantos dentados arriba y abajo
  const prof: P2[] = [[0, 0.003], [0.002, 0.003], [0.002, 0.0056], [0.0037, 0.0042], [0.0054, 0.006], [0.0071, 0.0044], [0.0088, 0.0058], [0.0105, 0.0042], [0.012, 0.0046]];
  const blade = new THREE.Shape([...prof.map(([a, h]) => V2(-a, h)), ...[...prof].reverse().map(([a, h]) => V2(-a, -h))]);
  const bladeGeo = new THREE.ExtrudeGeometry(blade, { depth: 0.005, bevelEnabled: false }).translate(-W, 0, -0.0025);
  for (const y of [-0.015, 0.02]) g.add(styledMesh(bladeGeo.clone().translate(0, y, 0), { tone, edges: 30 }));
  // rueda de regulación: moleteado fino y ranura para destornillador abajo; espárrago metálico corto
  g.add(styledMesh(cyl(0.0035, Y0 - 0.0012, Y0, 16), { tone: 'metal', outline: false }));
  const knurl = new THREE.ExtrudeGeometry(flutedShape(0.0115, 44, 0.0005), { depth: 0.0078, bevelEnabled: false }).rotateX(Math.PI / 2).translate(0, Y0 - 0.0012, 0);
  g.add(styledMesh(knurl, { tone, edges: 20 }));
  g.add(decalMark(new THREE.PlaneGeometry(0.013, 0.0016).rotateX(Math.PI / 2).translate(0, Y0 - 0.0091, 0)));
  return g;
}
