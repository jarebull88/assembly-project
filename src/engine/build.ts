/** Construye el árbol Three.js a partir del modelo del producto y la biblioteca. */
import * as THREE from 'three';
import { LIBRARY } from '../../library';
import type { ModelNode } from './schema';
import { mergeGeometries } from 'three/examples/jsm/utils/BufferGeometryUtils.js';
import { isTone, toneMaterial } from './style';

export interface BuiltNode {
  id: string;
  obj: THREE.Group;
  /** mallas propias y de los descendientes (para resaltar/brillo) */
  meshes: THREE.Mesh[];
}

export function buildModel(model: ModelNode[], root: THREE.Object3D): Map<string, BuiltNode> {
  const out = new Map<string, BuiltNode>();
  const walk = (n: ModelNode, parent: THREE.Object3D) => {
    if (out.has(n.id)) throw new Error(`id de pieza repetido: ${n.id}`);
    const obj = new THREE.Group();
    obj.name = n.id;
    if (n.use !== 'group') {
      const entry = LIBRARY.get(n.use);
      if (!entry) throw new Error(`"${n.use}" no existe en la biblioteca (pieza ${n.id})`);
      if (n.material && !isTone(n.material)) throw new Error(`material "${n.material}" no válido en ${n.id}`);
      const params = { ...entry.defaults, ...n.params };
      obj.add(entry.build(params, { tone: n.material && isTone(n.material) ? n.material : undefined }));
    }
    if (n.use !== 'group' && LIBRARY.get(n.use)?.category === 'tool') obj.userData.tool = true;
    parent.add(obj);
    out.set(n.id, { id: n.id, obj, meshes: [] });
    n.children?.forEach(c => walk(c, obj));
  };
  model.forEach(n => walk(n, root));
  // las mallas de un nodo incluyen sus descendientes, salvo herramientas colgadas de él
  // (un destornillador hijo de una excéntrica no se tiñe al resaltar la excéntrica)
  const collect = (b: BuiltNode, o: THREE.Object3D) => {
    if (o !== b.obj && o.userData.tool) return;
    if ((o as THREE.Mesh).isMesh && o.userData.styled) b.meshes.push(o as THREE.Mesh);
    o.children.forEach(c => collect(b, c));
  };
  out.forEach(b => collect(b, b.obj));
  return out;
}

/* ---------- agujeros automáticos ---------- */

/**
 * Dibuja en las tablas los agujeros donde entran los herrajes, calculados con el
 * mueble montado (pose de reposo): cada pieza de la biblioteca con `holes` define
 * tramos (dirección y radio); donde un tramo atraviesa la cara de una tabla
 * (`gen:box` o `gen:panel`) aparece un círculo oscuro con su contorno, como en los
 * manuales. Así se ve desde el principio dónde encaja cada pieza.
 * Los nodos ocultos por defecto (herramientas, piezas de muestra) no cuentan.
 */
export function addHoles(model: ModelNode[], nodes: Map<string, BuiltNode>, rest: Map<string, { pos: number[]; rot: number[]; scale: number }>) {
  nodes.forEach((b, id) => {
    const s = rest.get(id)!;
    b.obj.position.fromArray(s.pos);
    b.obj.rotation.set(s.rot[0], s.rot[1], s.rot[2]);
    b.obj.scale.setScalar(s.scale);
  });
  const root = nodes.values().next().value?.obj.parent;
  root?.updateMatrixWorld(true);

  const boards: { obj: THREE.Object3D; min: THREE.Vector3; max: THREE.Vector3; inv: THREE.Matrix4; holes: Map<string, Hole>; notch?: [number, number]; grooves?: Groove[] }[] = [];
  const segments: { a: THREE.Vector3; b: THREE.Vector3; r: number; owner: string; slot?: { dir: THREE.Vector3; len: number; entryR: number } }[] = [];
  const walk = (n: ModelNode) => {
    const entry = n.use === 'group' ? undefined : LIBRARY.get(n.use);
    const p: Record<string, any> = entry ? { ...entry.defaults, ...n.params } : {};
    const obj = nodes.get(n.id)!.obj;
    // tablas visibles en el mueble montado (la manta o la pared, ocultas por defecto, no se perforan)
    if (n.visible === false) { /* sin agujeros */ } else if (n.use === 'gen:box') {
      const h = new THREE.Vector3(p.w / 2, p.h / 2, p.d / 2);
      boards.push({ obj, min: h.clone().negate(), max: h, inv: obj.matrixWorld.clone().invert(), holes: new Map(), notch: p.notch, grooves: p.grooves });
    } else if (n.use === 'gen:panel') {
      boards.push({ obj, min: new THREE.Vector3(), max: new THREE.Vector3(p.w, p.h, p.t), inv: obj.matrixWorld.clone().invert(), holes: new Map() });
    }
    if (entry?.holes && n.visible !== false) {
      for (const hs of entry.holes(p)) {
        const a = new THREE.Vector3(...hs.at), dir = new THREE.Vector3(...hs.dir).normalize();
        const slot = hs.slot && { dir: new THREE.Vector3(...hs.slot.dir).transformDirection(obj.matrixWorld), len: hs.slot.len, entryR: hs.slot.entryR };
        segments.push({ a: a.clone().applyMatrix4(obj.matrixWorld), b: a.addScaledVector(dir, hs.len).applyMatrix4(obj.matrixWorld), r: hs.r * obj.getWorldScale(new THREE.Vector3()).x, owner: n.id, slot });
      }
    }
    if (n.visible !== false) n.children?.forEach(walk);
  };
  model.forEach(walk);

  for (const bd of boards) {
    for (const sg of segments) {
      const a = sg.a.clone().applyMatrix4(bd.inv), b = sg.b.clone().applyMatrix4(bd.inv);
      for (let ax = 0; ax < 3; ax++) {
        for (const side of [-1, 1]) {
          const c = side < 0 ? bd.min.getComponent(ax) : bd.max.getComponent(ax);
          const da = a.getComponent(ax) - c, db = b.getComponent(ax) - c;
          if (da * db > 0 || Math.abs(da - db) < 1e-9) continue;
          const t = da / (da - db);
          const q = a.clone().lerp(b, t);
          // dentro de un rebaje de la cara ±X: el agujero está en el fondo del rebaje, no en la cara
          const gr = ax === 0 ? bd.grooves?.find(g => g[3] === side && q.y > g[0] && q.y < g[1]) : undefined;
          if (gr) { const qa = a.getComponent(0), qb = b.getComponent(0), cf = c - side * gr[2]; if ((qa - cf) * (qb - cf) > 0) continue; q.copy(a.clone().lerp(b, (qa - cf) / (qa - qb))); }
          const inside = [0, 1, 2].every(k => k === ax || (q.getComponent(k) > bd.min.getComponent(k) + sg.r * 0.4 && q.getComponent(k) < bd.max.getComponent(k) - sg.r * 0.4));
          if (!inside) continue;
          const key = `${ax}${side}:${q.toArray().map(v => Math.round(v * 1000)).join(',')}`;
          const prev = bd.holes.get(key);
          // dirección de la ranura en el marco de la tabla (si es en bocallave)
          const slot = sg.slot && { dir: sg.slot.dir.clone().transformDirection(bd.inv), len: sg.slot.len, entryR: sg.slot.entryR };
          // profundidad: hasta donde llega el tramo dentro de la tabla (como mucho, su grosor en ese eje)
          const size = bd.max.getComponent(ax) - bd.min.getComponent(ax);
          const inner = (a.getComponent(ax) - c) * side < 0 ? a : b;
          const depth = Math.min(size, Math.abs(inner.getComponent(ax) - (gr ? c - side * gr[2] : c)));
          if (!prev || prev.r < sg.r) bd.holes.set(key, { p: q, n: ax * 2 + (side > 0 ? 1 : 0), r: sg.r, slot, depth: Math.max(depth, prev?.depth ?? 0), through: depth > size - 1e-4 });
        }
      }
    }
    const decals = bd.holes.size || bd.notch || bd.grooves?.length ? drillBoard(bd.obj, bd.min, bd.max, [...bd.holes.values()], bd.notch, bd.grooves) : [];
    for (const h of decals) bd.obj.add(h.slot ? slotMark(h.p, h.n, h.r, h.slot) : holeMark(h.p, h.n, h.r));
  }
}

type Slot = { dir: THREE.Vector3; len: number; entryR: number };
/** rebaje transversal en la cara ±X: [y0, y1, hondo, lado ±1], en todo el fondo (z) */
type Groove = [number, number, number, number];
type Hole = { p: THREE.Vector3; n: number; r: number; slot?: Slot; depth: number; through: boolean };

/** interior de los agujeros: gris en el borde que se oscurece hacia dentro (sombra) */
const HOLE_RIM = new THREE.Color('#9a9da2'), HOLE_DEEP = new THREE.Color('#3c3e42');
const NORMALS = [[-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1]] as const;
/** ejes de cada cara (u × v = normal), para que la cara mire hacia fuera */
const FACE_UV: [number, number][] = [[2, 1], [1, 2], [0, 2], [2, 0], [1, 0], [0, 1]];
const axis = (k: number) => new THREE.Vector3().setComponent(k, 1);

/**
 * Contorno del agujero en su propio marco (x, y en la cara, +z = normal hacia fuera):
 * círculo de radio r centrado en `p`, o bocallave (boca ancha y canal hasta `p`).
 */
function holeFrame(h: Hole): { shape: THREE.Shape; basis: THREE.Matrix4 } {
  const normal = new THREE.Vector3(...NORMALS[h.n]);
  const x0 = h.slot ? h.slot.dir.clone().addScaledVector(normal, -h.slot.dir.dot(normal)) : new THREE.Vector3();
  if (h.slot && x0.lengthSq() > 1e-9) {
    const x = x0.normalize(), y = new THREE.Vector3().crossVectors(normal, x);
    const R = Math.max(h.slot.entryR, h.r * 1.05), L = h.slot.len, a = Math.asin(Math.min(0.999, h.r / R));
    const s = new THREE.Shape();
    s.moveTo(Math.cos(a) * R, Math.sin(a) * R);
    s.absarc(0, 0, R, a, Math.PI * 2 - a, false);
    s.lineTo(L, -h.r);
    s.absarc(L, 0, h.r, -Math.PI / 2, Math.PI / 2, false);
    s.lineTo(Math.cos(a) * R, Math.sin(a) * R);
    return { shape: s, basis: new THREE.Matrix4().makeBasis(x, y, normal).setPosition(h.p.clone().addScaledVector(x, -L)) };
  }
  // círculo: cualquier par de ejes en la cara
  const x = axis(FACE_UV[h.n][0]), y = new THREE.Vector3().crossVectors(normal, x);
  return { shape: new THREE.Shape().absarc(0, 0, h.r, 0, Math.PI * 2, false), basis: new THREE.Matrix4().makeBasis(x, y, normal).setPosition(h.p) };
}

/**
 * Agujeros de verdad en una tabla `gen:box`: rehace sus caras con los agujeros
 * recortados y añade dentro de cada uno paredes y fondo (o pasante, si la cruza).
 * Devuelve los agujeros que no se pueden recortar limpio (se salen de la cara o se
 * solapan con otro) para dibujarlos como antes, con un círculo.
 */
/**
 * Caras de la tabla como polígonos en su plano (centro `fc` y contorno en ejes u, v de FACE_UV).
 * Sin escotadura, las seis caras de la caja. Con `notch` = [alto, fondo], la caja pierde el prisma
 * de la arista −Y/−Z en todo su ancho (rebaje para el rodapié en los laterales de una librería):
 * las caras ±X quedan en L, −Y y −Z se acortan y aparecen dos caras nuevas dentro del rebaje.
 */
function boardFaces(min: THREE.Vector3, max: THREE.Vector3, notch?: [number, number], grooves?: Groove[]) {
  const faces: { n: number; fc: THREE.Vector3; poly: THREE.Vector2[] }[] = [];
  const add = (n: number, pts: THREE.Vector3[]) => {
    const [ku, kv] = FACE_UV[n], u = axis(ku), v = axis(kv);
    const fc = pts.reduce((a, q) => a.add(q), new THREE.Vector3()).multiplyScalar(1 / pts.length);
    let poly = pts.map(q => new THREE.Vector2(q.clone().sub(fc).dot(u), q.clone().sub(fc).dot(v)));
    if (THREE.ShapeUtils.isClockWise(poly)) poly = poly.reverse();
    faces.push({ n, fc, poly });
  };
  const P = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);
  const [x0, y0, z0, x1, y1, z1] = [min.x, min.y, min.z, max.x, max.y, max.z];
  if (grooves?.length && !notch) {
    // rebajes transversales en una cara ±X (patas con muescas donde encajan los travesaños)
    const gs = [...grooves].sort((a, b) => a[0] - b[0]);
    for (const side of [-1, 1]) {
      const xs = side < 0 ? x0 : x1, n = side < 0 ? 0 : 1, mine = gs.filter(g => g[3] === side);
      let y = y0;
      for (const g of mine) {
        const xf = xs - side * g[2];
        if (g[0] > y) add(n, [P(xs, y, z0), P(xs, g[0], z0), P(xs, g[0], z1), P(xs, y, z1)]);
        add(n, [P(xf, g[0], z0), P(xf, g[1], z0), P(xf, g[1], z1), P(xf, g[0], z1)]);          // fondo del rebaje
        add(3, [P(xs, g[0], z0), P(xf, g[0], z0), P(xf, g[0], z1), P(xs, g[0], z1)]);          // pared de abajo
        add(2, [P(xs, g[1], z0), P(xf, g[1], z0), P(xf, g[1], z1), P(xs, g[1], z1)]);          // pared de arriba
        y = g[1];
      }
      if (y < y1) add(n, [P(xs, y, z0), P(xs, y1, z0), P(xs, y1, z1), P(xs, y, z1)]);
    }
    add(2, [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)]); add(3, [P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)]);
    // caras ±Z: el contorno con las muescas
    const outline: [number, number][] = [[x0, y0], [x1, y0]];
    for (const g of gs.filter(g => g[3] > 0)) outline.push([x1, g[0]], [x1 - g[2], g[0]], [x1 - g[2], g[1]], [x1, g[1]]);
    outline.push([x1, y1], [x0, y1]);
    for (const g of gs.filter(g => g[3] < 0).reverse()) outline.push([x0, g[1]], [x0 + g[2], g[1]], [x0 + g[2], g[0]], [x0, g[0]]);
    for (const [n, z] of [[4, z0], [5, z1]] as const) add(n, outline.map(([x, yy]) => P(x, yy, z)));
    return faces;
  }
  if (!notch) {
    add(0, [P(x0, y0, z0), P(x0, y1, z0), P(x0, y1, z1), P(x0, y0, z1)]); add(1, [P(x1, y0, z0), P(x1, y1, z0), P(x1, y1, z1), P(x1, y0, z1)]);
    add(2, [P(x0, y0, z0), P(x1, y0, z0), P(x1, y0, z1), P(x0, y0, z1)]); add(3, [P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)]);
    add(4, [P(x0, y0, z0), P(x1, y0, z0), P(x1, y1, z0), P(x0, y1, z0)]); add(5, [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)]);
    return faces;
  }
  const yn = y0 + notch[0], zn = z0 + notch[1];
  for (const [n, x] of [[0, x0], [1, x1]] as const) add(n, [P(x, y0, zn), P(x, y0, z1), P(x, y1, z1), P(x, y1, z0), P(x, yn, z0), P(x, yn, zn)]);
  add(2, [P(x0, y0, zn), P(x1, y0, zn), P(x1, y0, z1), P(x0, y0, z1)]);          // suelo, sin el rebaje
  add(3, [P(x0, y1, z0), P(x1, y1, z0), P(x1, y1, z1), P(x0, y1, z1)]);
  add(4, [P(x0, yn, z0), P(x1, yn, z0), P(x1, y1, z0), P(x0, y1, z0)]);          // trasera, por encima del rebaje
  add(5, [P(x0, y0, z1), P(x1, y0, z1), P(x1, y1, z1), P(x0, y1, z1)]);
  add(2, [P(x0, yn, z0), P(x1, yn, z0), P(x1, yn, zn), P(x0, yn, zn)]);          // techo del rebaje
  add(4, [P(x0, y0, zn), P(x1, y0, zn), P(x1, yn, zn), P(x0, yn, zn)]);          // fondo del rebaje
  return faces;
}

/** el punto está dentro del polígono y a más de `m` de sus lados */
function insidePoly(q: THREE.Vector2, poly: THREE.Vector2[], m: number) {
  let inside = false;
  for (let i = 0, j = poly.length - 1; i < poly.length; j = i++) {
    const a = poly[i], b = poly[j];
    if ((a.y > q.y) !== (b.y > q.y) && q.x < ((b.x - a.x) * (q.y - a.y)) / (b.y - a.y) + a.x) inside = !inside;
    const ab = b.clone().sub(a), t = Math.max(0, Math.min(1, q.clone().sub(a).dot(ab) / Math.max(ab.lengthSq(), 1e-12)));
    if (a.clone().addScaledVector(ab, t).distanceTo(q) < m) return false;
  }
  return inside;
}

function drillBoard(obj: THREE.Object3D, min: THREE.Vector3, max: THREE.Vector3, holes: Hole[], notch?: [number, number], grooves?: Groove[]): Hole[] {
  const styled = obj.children.find(c => !c.name && c.children.some(m => (m as THREE.Mesh).isMesh && m.userData.styled));
  const mesh = styled?.children.find(m => (m as THREE.Mesh).isMesh && m.userData.styled) as THREE.Mesh | undefined;
  if (!styled || !mesh || (mesh.geometry as THREE.BufferGeometry).type !== 'BoxGeometry') return holes;
  const outline = styled.children.find(m => (m as THREE.Mesh).isMesh && m !== mesh) as THREE.Mesh | undefined;
  const lines = styled.children.find(m => (m as THREE.LineSegments).isLineSegments) as THREE.LineSegments | undefined;

  const fallback: Hole[] = [];
  const cut: { h: Hole; frame: ReturnType<typeof holeFrame> }[] = [];
  const faces: THREE.BufferGeometry[] = [];
  const all = boardFaces(min, max, notch, grooves);
  const used = new Set<Hole>();
  for (const f of all) {
    const N = new THREE.Vector3(...NORMALS[f.n]), [ku, kv] = FACE_UV[f.n], u = axis(ku), v = axis(kv);
    const rect = new THREE.Shape(f.poly);
    const placed: { c: THREE.Vector2; r: number }[] = [];
    const onFace = (q: THREE.Vector3) => new THREE.Vector2(q.clone().sub(f.fc).dot(u), q.clone().sub(f.fc).dot(v));
    for (const h of holes.filter(h => h.n === f.n && !used.has(h) && Math.abs(h.p.clone().sub(f.fc).dot(N)) < 1e-6)) {
      const frame = holeFrame(h);
      const pts = frame.shape.getPoints(12).map(q => onFace(new THREE.Vector3(q.x, q.y, 0).applyMatrix4(frame.basis)));
      const c = pts.reduce((a, q) => a.add(q), new THREE.Vector2()).multiplyScalar(1 / pts.length);
      if (!insidePoly(c, f.poly, 0)) continue;                     // es de otra cara con la misma normal
      used.add(h);
      const r = Math.max(...pts.map(q => q.distanceTo(c)));
      const fits = pts.every(q => insidePoly(q, f.poly, 0.0004));
      if (!fits || placed.some(o => o.c.distanceTo(c) < o.r + r + 0.0004)) { fallback.push(h); continue; }
      placed.push({ c, r });
      rect.holes.push(new THREE.Path(pts));
      cut.push({ h, frame });
    }
    const geo = new THREE.ShapeGeometry(rect);
    geo.applyMatrix4(new THREE.Matrix4().makeBasis(u, v, N).setPosition(f.fc));
    geo.deleteAttribute('uv');
    faces.push(geo);
  }
  fallback.push(...holes.filter(h => !used.has(h)));
  if (!cut.length && !notch && !grooves?.length) return fallback;
  const geo = mergeGeometries(faces);
  mesh.geometry = geo;
  if (outline) outline.geometry = geo;
  if (lines) {
    const angle = (lines.geometry as THREE.EdgesGeometry).parameters?.thresholdAngle ?? 28;
    lines.geometry = new THREE.EdgesGeometry(geo, angle);
  }
  // interior: paredes y fondo vistos desde fuera (caras traseras de una extrusión hacia dentro).
  // Sin iluminar y con un degradado de gris a oscuro hacia dentro: así se lee hundido, como un
  // agujero real (en uno estrecho y hondo, visto en diagonal, solo se ve la pared del fondo).
  for (const { h, frame } of cut) {
    const inside = new THREE.ExtrudeGeometry(frame.shape, { depth: h.depth, bevelEnabled: false, curveSegments: 12 }).translate(0, 0, -h.depth);
    const pos = inside.attributes.position, col = new Float32Array(pos.count * 3), c = new THREE.Color();
    const fade = Math.max(0.003, h.r * 2.5);                               // a esa profundidad ya está en sombra
    for (let k = 0; k < pos.count; k++) {
      c.copy(HOLE_RIM).lerp(HOLE_DEEP, Math.min(1, -pos.getZ(k) / fade)).toArray(col, k * 3);
    }
    inside.setAttribute('color', new THREE.BufferAttribute(col, 3));
    // mismo desplazamiento de profundidad que el relleno de las tablas (style.ts): si no, al ver una
    // cara en diagonal asomaría a través de ella el interior de los agujeros de la cara opuesta
    const shade = new THREE.MeshBasicMaterial({ vertexColors: true, side: THREE.BackSide, polygonOffset: true, polygonOffsetFactor: 1, polygonOffsetUnits: 1 });
    const bottom = h.through ? new THREE.MeshBasicMaterial({ visible: false }) : shade;  // pasante: sin fondo
    const m = new THREE.Mesh(inside, [bottom, shade]);                    // grupo 0: tapas (solo se ve el fondo); 1: paredes
    m.matrixAutoUpdate = false; m.matrix.copy(frame.basis);
    m.userData.hole = true;                     // el visor de piezas cuenta los agujeros por cara
    styled.add(m);
  }
  return fallback;
}

const ringMat = new THREE.LineBasicMaterial({ color: '#1a1a1a' });
/** círculo oscuro con contorno, apoyado en la cara (n: 0 −X, 1 +X, 2 −Y, 3 +Y, 4 −Z, 5 +Z) */
function holeMark(p: THREE.Vector3, n: number, r: number) {
  const g = new THREE.Group();
  g.userData.hole = true;
  const disc = new THREE.Mesh(new THREE.CircleGeometry(r, 20), toneMaterial('dark'));
  const mat = disc.material as THREE.MeshLambertMaterial;
  mat.polygonOffset = true; mat.polygonOffsetFactor = -3; mat.polygonOffsetUnits = -3;
  disc.userData.styled = true;
  const pts = Array.from({ length: 21 }, (_, i) => new THREE.Vector3(Math.cos((i / 20) * Math.PI * 2) * r, Math.sin((i / 20) * Math.PI * 2) * r, 0));
  g.add(disc, new THREE.Line(new THREE.BufferGeometry().setFromPoints(pts), ringMat));
  const normal = [[-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1]][n] as [number, number, number];
  g.lookAt(new THREE.Vector3(...normal));
  g.position.copy(p).addScaledVector(new THREE.Vector3(...normal), 0.0004);
  return g;
}

/**
 * Ranura en bocallave sobre una cara: boca redonda ancha donde entra el pivote y
 * canal hasta la posición final (en `p`), en la dirección de deslizamiento.
 */
function slotMark(p: THREE.Vector3, n: number, r: number, slot: { dir: THREE.Vector3; len: number; entryR: number }) {
  const normal = new THREE.Vector3(...([[-1, 0, 0], [1, 0, 0], [0, -1, 0], [0, 1, 0], [0, 0, -1], [0, 0, 1]][n] as [number, number, number]));
  const x = slot.dir.clone().addScaledVector(normal, -slot.dir.dot(normal));
  if (x.lengthSq() < 1e-9) return holeMark(p, n, r);
  x.normalize();
  const y = new THREE.Vector3().crossVectors(normal, x);
  // contorno en 2D: boca en el origen (radio R), posición final en (L, 0) con radio r
  const R = Math.max(slot.entryR, r * 1.05), L = slot.len, a = Math.asin(Math.min(0.999, r / R));
  const s = new THREE.Shape();
  s.moveTo(Math.cos(a) * R, Math.sin(a) * R);
  s.absarc(0, 0, R, a, Math.PI * 2 - a, false);
  s.lineTo(L, -r);
  s.absarc(L, 0, r, -Math.PI / 2, Math.PI / 2, false);
  s.lineTo(Math.cos(a) * R, Math.sin(a) * R);
  const g = new THREE.Group();
  g.userData.hole = true;
  const fill = new THREE.Mesh(new THREE.ShapeGeometry(s, 16), toneMaterial('dark'));
  const mat = fill.material as THREE.MeshLambertMaterial;
  mat.polygonOffset = true; mat.polygonOffsetFactor = -3; mat.polygonOffsetUnits = -3;
  fill.userData.styled = true;
  const pts = s.getPoints(16).map(v => new THREE.Vector3(v.x, v.y, 0));
  g.add(fill, new THREE.Line(new THREE.BufferGeometry().setFromPoints([...pts, pts[0]]), ringMat));
  g.matrixAutoUpdate = false;
  const entry = p.clone().addScaledVector(x, -L).addScaledVector(normal, 0.0004);
  g.matrix.makeBasis(x, y, normal).setPosition(entry);
  return g;
}
