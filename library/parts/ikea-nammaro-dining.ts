/**
 * Piezas de la mesa de jardín NÄMMARÖ 140 × 75 (manual AA-2316117-4). Hechas desde los dibujos del manual.
 * Herrajes: eje principal en +Y; tornillos con el origen bajo la cabeza y el vástago hacia −Y.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { decalMark, hexHole, lathe, screwThread, topMark } from '../shapes';

const mm = 0.001;
type V3 = [number, number, number];
const extrudeY = (s: THREE.Shape, h: number, seg = 24) => new THREE.ExtrudeGeometry(s, { depth: h, bevelEnabled: false, curveSegments: seg }).rotateX(-Math.PI / 2);
const ring = (n: number, r: (i: number) => number) => {
  const p = new THREE.Path();
  for (let i = 0; i <= n; i++) { const a = -(i / n) * Math.PI * 2, x = r(i % n) * Math.cos(a), y = r(i % n) * Math.sin(a); if (i) p.lineTo(x, y); else p.moveTo(x, y); }
  return p;
};

/** caras de un tirante con sus agujeros huecos; todo en mm, con los triángulos orientados hacia fuera */
export function solid() {
  const pos: number[] = [], N = 32;
  const tri = (a: V3, b: V3, d: V3, n: V3) => {
    const x = new THREE.Vector3(...b).sub(new THREE.Vector3(...a)).cross(new THREE.Vector3(...d).sub(new THREE.Vector3(...a)));
    pos.push(...a, ...(x.dot(new THREE.Vector3(...n)) >= 0 ? [...b, ...d] : [...d, ...b]));
  };
  const cap = (outer: THREE.Vector2[], holes: THREE.Vector2[][], at: (p: THREE.Vector2) => V3, n: V3) => {
    const all = [...outer, ...holes.flat()];
    for (const [a, b, d] of THREE.ShapeUtils.triangulateShape(outer, holes)) tri(at(all[a]), at(all[b]), at(all[d]), n);
  };
  const circle = (u: number, v: number, r: number) => Array.from({ length: N }, (_, i) => new THREE.Vector2(u + r * Math.cos(i / N * 2 * Math.PI), v + r * Math.sin(i / N * 2 * Math.PI)));
  return { pos, tri, cap, circle };
}

/**
 * Tirante en diagonal, de la tabla de unión del tablero al travesaño bajo del lateral. Los agujeros son huecos de verdad:
 * el rebaje de abajo (por donde baja el perno 105089), el que atraviesa el tirante (perno 10089487) y el de la tuerca de barril.
 * Las medidas las comparte el generador del producto (scripts/products/ikea-20510307.py).
 */
function brace() {
  const L = 47.32 * Math.PI / 180, c = Math.cos(L), s = Math.sin(L), hw = 22.5, Z = 13.5;       // inclinación, media anchura y medio grosor (mm)
  const U = 596, VB = -650, SEAT = -22, R = 8;                                               // cara del travesaño, corte de abajo, asiento y radio del rebaje
  const low = (u: number) => (-hw - s * u) / c;                                              // cara de abajo (la que mira al suelo)
  const P: [number, number][] = [[-hw / s, 0], [hw / s, 0], [U, (hw - s * U) / c], [U, VB], [(-hw - c * VB) / s, VB]];
  const { pos, tri, cap, circle } = solid(), N = 32;
  const outline = P.map(p => new THREE.Vector2(...p));
  const t = 100, link = circle(t * c, -t * s, 3.5), nut = circle(U - 22, -621, 5.3), nutEnd = Z - 8;
  cap(outline, [link, nut], p => [p.x, p.y, -Z], [0, 0, -1]);
  cap(outline, [link], p => [p.x, p.y, Z], [0, 0, 1]);
  // paredes redondas: la normal apunta al eje a la misma z
  const round = (q: THREE.Vector2[], cu: number, cv: number, z0: number, z1: number) => q.forEach((p, i) => {
    const o = q[(i + 1) % q.length], n: V3 = [cu - p.x, cv - p.y, 0];
    tri([p.x, p.y, z0], [o.x, o.y, z0], [o.x, o.y, z1], n); tri([p.x, p.y, z0], [o.x, o.y, z1], [p.x, p.y, z1], n);
  });
  round(link, t * c, -t * s, -Z, Z); round(nut, U - 22, -621, -Z, nutEnd);
  cap(nut, [], p => [p.x, p.y, nutEnd], [0, 0, -1]);
  // canto alrededor; en la cara de abajo se abre el rebaje
  for (let i = 0; i < P.length - 1; i++) {
    const [a, b] = [P[i], P[i + 1]], n: V3 = i === 0 ? [0, 1, 0] : i === 1 ? [s, c, 0] : i === 2 ? [1, 0, 0] : [0, -1, 0];
    tri([a[0], a[1], -Z], [b[0], b[1], -Z], [b[0], b[1], Z], n); tri([a[0], a[1], -Z], [b[0], b[1], Z], [a[0], a[1], Z], n);
  }
  const rim = circle(0, 0, R).map(p => [p.x, low(p.x), p.y] as V3), seat = rim.map(p => [p[0], SEAT, p[2]] as V3);
  const u0 = P[0][0], u1 = P[4][0];
  cap([[u0, -Z], [u1, -Z], [u1, Z], [u0, Z]].map(p => new THREE.Vector2(...(p as [number, number]))), [rim.map(p => new THREE.Vector2(p[0], p[2]))], p => [p.x, low(p.x), p.y], [-s, -c, 0]);
  rim.forEach((p, i) => {
    const j = (i + 1) % N, n: V3 = [-p[0], 0, -p[2]];
    tri(p, rim[j], seat[j], n); tri(p, seat[j], seat[i], n);
  });
  cap(seat.map(p => new THREE.Vector2(p[0], p[2])), [], p => [p.x, SEAT, p.y], [0, -1, 0]);
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos.map(v => v * mm), 3)); g.computeVertexNormals();
  const out = styledMesh(g, { tone: 'body', edges: 28 });
  const h = decalMark(new THREE.CircleGeometry(3.3 * mm, 24).rotateX(Math.PI / 2)); h.position.y = SEAT * mm - 0.0002; out.add(h);
  return out;
}

/**
 * Tirante del banco de jardín de 120 cm (manual AA-2317312-4): del listón cruzado del centro al travesaño bajo del lateral. La punta
 * que apoya en el listón lleva un escalón, donde queda la cabeza (o la tuerca) del perno 10089487. Origen en el eje de ese perno, en la
 * cara que toca el listón; baja hacia +X. Las medidas las comparte scripts/products/ikea-60510310.py.
 */
function benchBrace() {
  const Z = 13.5, { pos, tri, cap, circle } = solid();
  const P: [number, number][] = [[0, 24], [16, 24], [43, 8], [43, -11.5], [76.3, -11.5], [563, -333.6], [563, -368], [533.4, -368], [0, -15]];
  const outline = P.map(p => new THREE.Vector2(...p)), cu = 537, cv = -343, nut = circle(cu, cv, 5.3), end = Z - 8;
  cap(outline, [nut], p => [p.x, p.y, -Z], [0, 0, -1]);
  cap(outline, [], p => [p.x, p.y, Z], [0, 0, 1]);
  cap(nut, [], p => [p.x, p.y, end], [0, 0, -1]);
  nut.forEach((p, i) => {
    const o = nut[(i + 1) % nut.length], n: V3 = [cu - p.x, cv - p.y, 0];
    tri([p.x, p.y, -Z], [o.x, o.y, -Z], [o.x, o.y, end], n); tri([p.x, p.y, -Z], [o.x, o.y, end], [p.x, p.y, end], n);
  });
  // canto: el contorno va en el sentido de las agujas del reloj, así que la normal de fuera queda a la izquierda
  P.forEach((a, i) => {
    const b = P[(i + 1) % P.length], n: V3 = [-(b[1] - a[1]), b[0] - a[0], 0];
    tri([a[0], a[1], -Z], [b[0], b[1], -Z], [b[0], b[1], Z], n); tri([a[0], a[1], -Z], [b[0], b[1], Z], [a[0], a[1], Z], n);
  });
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos.map(v => v * mm), 3)); g.computeVertexNormals();
  const out = styledMesh(g, { tone: 'body', edges: 28 });
  // agujeros del perno (a los dos lados de la punta) y del tornillo del travesaño
  for (const [x, y, s] of [[-0.2, 0, -1], [43.2, 0, 1], [563.2, cv, 1]]) {
    const h = decalMark(new THREE.CircleGeometry(3.4 * mm, 24).rotateY(s * Math.PI / 2)); h.position.set(x * mm, y * mm, 0); out.add(h);
  }
  return out;
}

export const nammaroDining = [
  define({
    id: 'lib:nammaro-bench-brace', category: 'special',
    description: 'Tirante en diagonal del banco de jardín NÄMMARÖ de 120 cm: listón de 45 × 27 mm inclinado 33,5°, con un escalón en la punta del centro para la cabeza del perno 10089487 y el agujero de la tuerca de barril 113107 en la cara −Z de la otra. Origen en el eje del perno, en la cara que apoya; baja hacia +X',
    build: benchBrace,
  }),
  define({
    id: 'lib:nammaro-table-brace', category: 'special',
    description: 'Tirante en diagonal de la mesa de jardín NÄMMARÖ: listón de 45 × 27 mm inclinado 47°, con un rebaje abajo para el perno 105089, un agujero que lo atraviesa para el 10089487 y el de la tuerca de barril 113107 en la cara −Z. Origen en el centro del apoyo contra la tabla de unión; baja hacia +X',
    build: brace,
  }),
  define({
    id: 'lib:ikea-10089487', category: 'hardware', ikeaCode: '10089487',
    description: 'Perno M6 × 117 mm, el más largo de la mesa NÄMMARÖ: caña lisa, rosca solo en los últimos 40 mm, punta roma y cabeza plana Ø14 con hueco hexagonal (atraviesa las dos tablas, los separadores y el tirante). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [7 * mm, 0], [7 * mm, 1.25 * mm], [6 * mm, 2.5 * mm], [0, 2.5 * mm]], 36), { tone: 'metal', edges: 40 });
      g.add(topMark(hexHole(2.4 * mm), 2.6 * mm));
      g.add(styledMesh(lathe([[0, 0], [3 * mm, 0], [3 * mm, -77 * mm], [0, -77 * mm]], 20), { tone: 'metal', edges: 40 }));
      g.add(screwThread(2.4 * mm, 3 * mm, -117 * mm, -77.5 * mm, 1 * mm, 'metal', 2 * mm));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10089502', category: 'hardware', ikeaCode: '10089502',
    description: 'Separador redondo de plástico Ø24 × 17 mm con un aro marcado a media altura y ranuras curvas en la cara (va entre el tirante y cada tabla). Origen en el centro, eje Y',
    build: () => {
      const s = new THREE.Shape(); s.absarc(0, 0, 12 * mm, 0, Math.PI * 2, false); s.holes.push(new THREE.Path().absarc(0, 0, 3.4 * mm, 0, Math.PI * 2, true));
      const slots = Array.from({ length: 4 }, (_, k) => {
        const a = k * Math.PI / 2 + 0.2, b = (k + 1) * Math.PI / 2 - 0.2, p = new THREE.Path();
        p.absarc(0, 0, 9.4 * mm, a, b, false); p.absarc(0, 0, 6.2 * mm, b, a, true); p.closePath(); return p;
      });
      const half = s.clone(); half.holes.push(...slots);
      const g = styledMesh(extrudeY(half, 8.5 * mm, 32), { tone: 'body', edges: 40 });
      g.add(styledMesh(extrudeY(s, 8.5 * mm, 32).translate(0, -8.5 * mm, 0), { tone: 'body', edges: 40 }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-113135', category: 'hardware', ikeaCode: '113135',
    description: 'Arandela plana de acero Ø18 × 1,6 mm con agujero de Ø6,4. Origen en la cara de abajo, eje Y',
    build: () => styledMesh(lathe([[3.2 * mm, 0], [9 * mm, 0], [9 * mm, 1.6 * mm], [3.2 * mm, 1.6 * mm], [3.2 * mm, 0]], 32), { tone: 'metal', edges: 40 }),
  }),
  define({
    id: 'lib:ikea-113149', category: 'hardware', ikeaCode: '113149',
    description: 'Tuerca hexagonal M6 con collar (10 mm entre caras, 7,5 mm de alto; se aprieta con la llave 108184). Origen en la cara que apoya, eje Y',
    build: () => {
      const s = new THREE.Shape(); s.setFromPoints(ring(6, () => 5.8 * mm).getPoints()); s.holes.push(new THREE.Path().absarc(0, 0, 2.9 * mm, 0, Math.PI * 2, true));
      const g = styledMesh(extrudeY(s, 5 * mm), { tone: 'metal', edges: 40 });
      g.add(styledMesh(lathe([[2.9 * mm, 5 * mm], [4.7 * mm, 5 * mm], [4.7 * mm, 7 * mm], [4.2 * mm, 7.5 * mm], [2.9 * mm, 7.5 * mm], [2.9 * mm, 5 * mm]], 28), { tone: 'metal', edges: 40 }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-108184', category: 'tool', ikeaCode: '108184',
    description: 'Llave de estrella de 10 mm que viene en la caja: aro de 12 puntas y mango plano con la punta redonda. Aro en el origen, plana sobre XZ, mango hacia +X',
    build: () => {
      const L = 88 * mm, s = new THREE.Shape(), e = new THREE.Shape();
      s.moveTo(8 * mm, -4 * mm); s.lineTo(L, -5 * mm); s.absarc(L, 0, 5 * mm, -Math.PI / 2, Math.PI / 2, false); s.lineTo(8 * mm, 4 * mm); s.closePath();
      e.absarc(0, 0, 9.5 * mm, 0, Math.PI * 2, false); e.holes.push(ring(24, i => (i % 2 ? 5.2 : 6) * mm));
      const g = styledMesh(extrudeY(s, 3 * mm), { tone: 'metal', edges: 40 });
      g.add(styledMesh(extrudeY(e, 5 * mm, 32), { tone: 'metal', edges: 40 }));
      return g;
    },
  }),
];
