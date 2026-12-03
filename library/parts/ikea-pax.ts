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
    description: 'Soporte en U para el fondo (se encaja en el agujero de la trasera, −Z)',
    holes: () => [{ at: [0, 0, 0], dir: [0, 0, -1], len: 0.022, r: 0.004 }],
    build: () => {
      const s = new THREE.Shape();
      s.moveTo(-0.014, 0); s.lineTo(-0.014, 0.03); s.lineTo(0.014, 0.03); s.lineTo(0.014, 0); s.lineTo(0.011, 0); s.lineTo(0.011, 0.026); s.lineTo(-0.011, 0.026); s.lineTo(-0.011, 0); s.lineTo(-0.014, 0);
      return styledMesh(new THREE.ExtrudeGeometry(s, { depth: 0.02, bevelEnabled: false }).translate(0, -0.015, -0.01), { edges: 40 });
    },
  }),
  define({
    id: 'lib:ikea-10042612', category: 'hardware', ikeaCode: '10042612',
    description: 'Herraje de esquina superior L (izquierda), pivotes hacia el lateral (−X). Variantes 10046271, 10046292',
    build: () => cornerFitting('L'),
    holes: () => cornerHoles(-1),
  }),
  define({
    id: 'lib:ikea-10042625', category: 'hardware', ikeaCode: '10042625',
    description: 'Herraje de esquina superior R (derecha), pivotes hacia el lateral (+X). Variantes 10046294, 10046295',
    build: () => cornerFitting('R'),
    holes: () => cornerHoles(1),
  }),
  define({
    id: 'lib:ikea-10042610', category: 'hardware', ikeaCode: '10042610',
    description: 'Tapa del herraje de esquina (encaja con un clic). Variantes 10046296, 10046297',
    build: () => {
      const s = new THREE.Shape();
      s.moveTo(-0.028, -0.035); s.lineTo(0.028, -0.035); s.lineTo(0.028, 0.025); s.quadraticCurveTo(0.028, 0.035, 0.018, 0.035); s.lineTo(-0.018, 0.035); s.quadraticCurveTo(-0.028, 0.035, -0.028, 0.025); s.lineTo(-0.028, -0.035);
      return styledMesh(new THREE.ExtrudeGeometry(s, { depth: 0.012, bevelEnabled: true, bevelSize: 0.003, bevelThickness: 0.003, bevelSegments: 2 }), { edges: 40 });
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
    description: 'Separador de pared roscado (máx. 22 mm). Origen en la valona, cuerpo hacia +Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0.004, 0], [0.012, 0], [0.012, 0.003], [0.0074, 0.004], [0.0074, 0.024], [0.006, 0.026], [0.004, 0.026], [0.004, 0]], 24), { edges: 40 }));
      g.add(screwThread(0.0074, 0.0088, 0.0045, 0.022, 0.0028, 'body', 0, false));   // el cuerpo hueco hace de núcleo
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

/** herraje de esquina: bloque con hueco roscado para el separador de pared y la letra L/R */
function cornerFitting(side: 'L' | 'R') {
  const g = styledMesh(box(0.05, 0.07, 0.04));
  const ring = decalMark(new THREE.RingGeometry(0.006, 0.0095, 24));
  ring.position.set(side === 'L' ? 0.006 : -0.006, -0.012, 0.0202);
  g.add(ring);
  // letra con dos trazos (L) o un bloque (R): marca de lado legible a distancia
  const bar = (w: number, h: number, x: number, y: number) => { const m = decalMark(new THREE.PlaneGeometry(w, h)); m.position.set(x, y, 0.0202); g.add(m); };
  const x0 = side === 'L' ? -0.008 : 0.006;
  bar(0.002, 0.016, x0, 0.016);
  if (side === 'L') bar(0.008, 0.002, x0 + 0.003, 0.009);
  else { bar(0.007, 0.002, x0 + 0.003, 0.023); bar(0.002, 0.007, x0 + 0.006, 0.02); bar(0.007, 0.002, x0 + 0.003, 0.016); bar(0.002, 0.008, x0 + 0.005, 0.011); }
  g.add(styledMesh(cyl(0.004, 0.035, 0.045, 12), { outline: false }));
  const sx = side === 'L' ? -1 : 1;
  for (const y of [-0.016, 0.016]) g.add(styledMesh(cyl(0.0038, 0, 0.012, 12).rotateZ(-sx * Math.PI / 2).translate(sx * 0.025, y, 0), { outline: false }));
  return g;
}

/** agujeros de los pivotes del herraje de esquina en el lateral (sx = −1 izquierda, +1 derecha) */
const cornerHoles = (sx: number) => [-0.016, 0.016].map(y => ({ at: [sx * 0.02, y, 0] as [number, number, number], dir: [sx, 0, 0] as [number, number, number], len: 0.02, r: 0.0042 }));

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
