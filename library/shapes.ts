/** Formas reutilizables para herrajes: roscas en hélice, cilindros estriados, varillas hexagonales. */
import * as THREE from 'three';
import { styledMesh, type Tone } from '../src/engine/style';

export const V2 = (x: number, y: number) => new THREE.Vector2(x, y);
/** pieza de revolución; el perfil se ordena de abajo arriba para que las caras miren hacia fuera */
export const lathe = (pts: number[][], seg = 24) => {
  const ordered = pts[0][1] > pts[pts.length - 1][1] ? [...pts].reverse() : pts;
  return new THREE.LatheGeometry(ordered.map(([x, y]) => V2(x, y)), seg);
};
export const cyl = (r: number, y0: number, y1: number, seg = 16) => new THREE.CylinderGeometry(r, r, y1 - y0, seg).translate(0, (y0 + y1) / 2, 0);
/** caja de w × h × d centrada en (x, y, z) */
export const box = (w: number, h: number, d: number, x = 0, y = 0, z = 0) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);

/** rosca en hélice alrededor de Y (filete como tubo fino) */
export function helix(r: number, y0: number, y1: number, pitch: number, wire: number, tone: Tone = 'metal') {
  const turns = (y1 - y0) / pitch, n = Math.max(8, Math.round(turns * 20));
  const pts: THREE.Vector3[] = [];
  for (let i = 0; i <= n; i++) {
    const a = (i / n) * turns * Math.PI * 2;
    pts.push(new THREE.Vector3(Math.cos(a) * r, y0 + (i / n) * (y1 - y0), Math.sin(a) * r));
  }
  return styledMesh(new THREE.TubeGeometry(new THREE.CatmullRomCurve3(pts), n, wire, 5, false), { tone, outline: false, edges: false });
}

/** perfil circular con `n` estrías hacia dentro (sección de una espiga) */
export function flutedShape(r: number, n: number, depth: number) {
  const s = new THREE.Shape(), seg = n * 8;
  for (let i = 0; i <= seg; i++) {
    const a = (i / seg) * Math.PI * 2;
    const k = (i % 8) / 8;                 // posición dentro de cada estría
    const rr = k > 0.25 && k < 0.75 ? r - depth : r;
    const x = Math.cos(a) * rr, y = Math.sin(a) * rr;
    if (i) s.lineTo(x, y); else s.moveTo(x, y);
  }
  return s;
}

/** varilla hexagonal que sigue un recorrido (llaves Allen): tubo de 6 caras */
export function hexRod(path: THREE.Vector3[], r: number, tone: Tone = 'metal') {
  const curve = new THREE.CatmullRomCurve3(path, false, 'catmullrom', 0.05);
  return styledMesh(new THREE.TubeGeometry(curve, 48, r, 6, false), { tone, edges: 30 });
}

/** marca plana oscura pegada a una cara (huecos, letras, ranuras); la geometría ya va colocada */
export const decalMark = (geo: THREE.BufferGeometry) => styledMesh(geo, { tone: 'dark', outline: false, edges: false, shadow: false, decal: true });

/** marca plana sobre la cara +Y (ranuras, huecos) */
export function topMark(geo: THREE.BufferGeometry, y: number) {
  const m = decalMark(geo.rotateX(-Math.PI / 2));
  m.position.y = y;
  return m;
}

/** hueco hexagonal (llave Allen) */
export const hexHole = (r: number) => new THREE.CircleGeometry(r, 6);
/** ranura en cruz (estrella / Pozidriv simplificado) */
export function crossSlot(len: number, w: number) {
  const g = new THREE.Group();
  g.add(topMark(new THREE.PlaneGeometry(len, w), 0.0002));
  g.add(topMark(new THREE.PlaneGeometry(w, len), 0.0002));
  return g;
}

/**
 * Rosca de verdad: filete en hélice con perfil en V entre el núcleo (rCore) y la
 * cresta (rOuter), más el núcleo cilíndrico. `taper`: metros finales (hacia y0)
 * donde la rosca se afina hasta la punta, como en tornillos de madera.
 * `core: false` omite el núcleo macizo (piezas huecas cuyo cuerpo ya lo forma).
 */
export function screwThread(rCore: number, rOuter: number, y0: number, y1: number, pitch: number, tone: Tone = 'metal', taper = 0, core = true) {
  const turns = (y1 - y0) / pitch, perTurn = 28, n = Math.max(8, Math.ceil(turns * perTurn));
  const half = pitch * 0.42;
  const pos: number[] = [], idx: number[] = [];
  for (let i = 0; i <= n; i++) {
    const a = (i / perTurn) * Math.PI * 2, y = y0 + (i / n) * (y1 - y0);
    const k = taper > 0 ? Math.min(1, (y - y0) / taper) : 1;      // afinado hacia la punta
    const ro = rCore + (rOuter - rCore) * k, rc = rCore * (0.55 + 0.45 * k);
    const c = Math.cos(a), s = Math.sin(a);
    pos.push(c * rc, y - half, s * rc, c * ro, y, s * ro, c * rc, y + half, s * rc);
    if (i < n) {
      const b = i * 3, d = b + 3;
      idx.push(b, d, b + 1, b + 1, d, d + 1, b + 1, d + 1, b + 2, b + 2, d + 1, d + 2);
    }
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  g.setIndex(idx);
  g.computeVertexNormals();
  const group = new THREE.Group();
  group.add(styledMesh(g, { tone, outline: false, edges: 70 }));
  if (!core) return group;
  const coreGeo = taper > 0
    ? lathe([[0, y0], [rCore * 0.55, y0], [rCore, y0 + taper], [rCore, y1], [0, y1]], 20)
    : cyl(rCore, y0, y1, 20);
  group.add(styledMesh(coreGeo, { tone, outline: false, edges: false }));
  return group;
}

/** cilindro con nervios longitudinales (cuerpo de pernos, regletas…): `ribs` caras en relieve */
export function ribbedCylinder(r: number, y0: number, y1: number, ribs: number, tone: Tone = 'metal') {
  const geo = new THREE.ExtrudeGeometry(flutedShape(r, ribs, r * 0.14), { depth: y1 - y0, bevelEnabled: false, curveSegments: 4 })
    .rotateX(-Math.PI / 2).translate(0, y0, 0);
  return styledMesh(geo, { tone, edges: 25 });
}

/** estrella de 6 puntas (huella Pozidriv/Torx simplificada) sobre la cara +Y */
export function starMark(r: number, y: number) {
  const s = new THREE.Shape();
  for (let i = 0; i <= 12; i++) {
    const a = (i / 12) * Math.PI * 2, rr = i % 2 ? r * 0.45 : r;
    if (i) s.lineTo(Math.cos(a) * rr, Math.sin(a) * rr); else s.moveTo(rr, 0);
  }
  return topMark(new THREE.ShapeGeometry(s), y);
}

/**
 * Manguito con caras planas a lo largo y un reborde en cada extremo (cuerpo de
 * plástico de los pernos de excéntrica): `facets` caras planas repartidas.
 */
export function facetedSleeve(r: number, y0: number, y1: number, facets = 4, tone: Tone = 'dark', panel = 0.42) {
  // `panel`: anchura de cada cara plana (0–1); cuanto mayor, más finos los nervios entre caras
  const s = new THREE.Shape(), seg = 96, half = Math.PI / facets * panel;
  for (let i = 0; i <= seg; i++) {
    const a = (i / seg) * Math.PI * 2;
    const d = ((a % (Math.PI * 2 / facets)) + Math.PI * 2) % (Math.PI * 2 / facets) - Math.PI / facets; // distancia angular al centro de cada cara
    const rr = Math.abs(d) < half ? (r * Math.cos(half)) / Math.cos(d) : r;
    const x = Math.cos(a + Math.PI / facets) * rr, y = Math.sin(a + Math.PI / facets) * rr;
    if (i) s.lineTo(x, y); else s.moveTo(x, y);
  }
  const rim = 0.0012;
  const body = new THREE.ExtrudeGeometry(s, { depth: y1 - y0 - rim * 2, bevelEnabled: false, curveSegments: 4 }).rotateX(-Math.PI / 2).translate(0, y0 + rim, 0);
  const g = styledMesh(body, { tone, edges: 25 });
  const ring = (ya: number, yb: number) => styledMesh(lathe([[0, ya], [r * 1.02, ya], [r * 1.04, (ya + yb) / 2], [r * 1.02, yb], [0, yb]], 32), { tone, edges: 50 });
  g.add(ring(y0, y0 + rim), ring(y1 - rim, y1));
  return g;
}

/** cabeza abombada (alomada) de radio r entre y0 y y1 */
export const domeHead = (r: number, y0: number, y1: number, tone: Tone = 'metal') => {
  const h = y1 - y0, pts: number[][] = [[0, y0], [r, y0], [r, y0 + h * 0.45]];
  for (let i = 1; i <= 6; i++) { const a = (i / 6) * (Math.PI / 2); pts.push([r * Math.cos(a) * 0.98 + r * 0.02, y0 + h * 0.45 + Math.sin(a) * h * 0.55]); }
  pts.push([0, y1]);
  return styledMesh(lathe(pts, 32), { tone, edges: 45 });
};

/** Unión de cajas alineadas con los ejes como una sola superficie: se reparten en una rejilla común y solo se emiten las caras
 *  que dan al exterior, así las caras que siguen en el mismo plano comparten aristas y no salen líneas de unión */
export function boxUnion(boxes: [number, number, number, number, number, number][]) {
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
