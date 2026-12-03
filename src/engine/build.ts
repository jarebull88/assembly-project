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

  const boards: { obj: THREE.Object3D; min: THREE.Vector3; max: THREE.Vector3; inv: THREE.Matrix4; holes: Map<string, Hole> }[] = [];
  const segments: { a: THREE.Vector3; b: THREE.Vector3; r: number; owner: string; slot?: { dir: THREE.Vector3; len: number; entryR: number } }[] = [];
  const walk = (n: ModelNode) => {
    const entry = n.use === 'group' ? undefined : LIBRARY.get(n.use);
    const p: Record<string, any> = entry ? { ...entry.defaults, ...n.params } : {};
    const obj = nodes.get(n.id)!.obj;
    // tablas visibles en el mueble montado (la manta o la pared, ocultas por defecto, no se perforan)
    if (n.visible === false) { /* sin agujeros */ } else if (n.use === 'gen:box') {
      const h = new THREE.Vector3(p.w / 2, p.h / 2, p.d / 2);
      boards.push({ obj, min: h.clone().negate(), max: h, inv: obj.matrixWorld.clone().invert(), holes: new Map() });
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
          const inside = [0, 1, 2].every(k => k === ax || (q.getComponent(k) > bd.min.getComponent(k) + sg.r * 0.4 && q.getComponent(k) < bd.max.getComponent(k) - sg.r * 0.4));
          if (!inside) continue;
          const key = `${ax}${side}:${q.toArray().map(v => Math.round(v * 1000)).join(',')}`;
          const prev = bd.holes.get(key);
          // dirección de la ranura en el marco de la tabla (si es en bocallave)
          const slot = sg.slot && { dir: sg.slot.dir.clone().transformDirection(bd.inv), len: sg.slot.len, entryR: sg.slot.entryR };
          // profundidad: hasta donde llega el tramo dentro de la tabla (como mucho, su grosor en ese eje)
          const size = bd.max.getComponent(ax) - bd.min.getComponent(ax);
          const inner = (a.getComponent(ax) - c) * side < 0 ? a : b;
          const depth = Math.min(size, Math.abs(inner.getComponent(ax) - c));
          if (!prev || prev.r < sg.r) bd.holes.set(key, { p: q, n: ax * 2 + (side > 0 ? 1 : 0), r: sg.r, slot, depth: Math.max(depth, prev?.depth ?? 0), through: depth > size - 1e-4 });
        }
      }
    }
    const decals = bd.holes.size ? drillBoard(bd.obj, bd.min, bd.max, [...bd.holes.values()]) : [];
    for (const h of decals) bd.obj.add(h.slot ? slotMark(h.p, h.n, h.r, h.slot) : holeMark(h.p, h.n, h.r));
  }
}

type Slot = { dir: THREE.Vector3; len: number; entryR: number };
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
function drillBoard(obj: THREE.Object3D, min: THREE.Vector3, max: THREE.Vector3, holes: Hole[]): Hole[] {
  const styled = obj.children.find(c => !c.name && c.children.some(m => (m as THREE.Mesh).isMesh && m.userData.styled));
  const mesh = styled?.children.find(m => (m as THREE.Mesh).isMesh && m.userData.styled) as THREE.Mesh | undefined;
  if (!styled || !mesh || (mesh.geometry as THREE.BufferGeometry).type !== 'BoxGeometry') return holes;
  const outline = styled.children.find(m => (m as THREE.Mesh).isMesh && m !== mesh) as THREE.Mesh | undefined;
  const lines = styled.children.find(m => (m as THREE.LineSegments).isLineSegments) as THREE.LineSegments | undefined;

  const center = min.clone().add(max).multiplyScalar(0.5), half = max.clone().sub(min).multiplyScalar(0.5);
  const fallback: Hole[] = [];
  const cut: { h: Hole; frame: ReturnType<typeof holeFrame> }[] = [];
  const faces: THREE.BufferGeometry[] = [];
  for (let n = 0; n < 6; n++) {
    const N = new THREE.Vector3(...NORMALS[n]), [ku, kv] = FACE_UV[n];
    const u = axis(ku), v = axis(kv), hu = half.getComponent(ku), hv = half.getComponent(kv);
    const fc = center.clone().addScaledVector(N, half.getComponent(n >> 1));
    const rect = new THREE.Shape([new THREE.Vector2(-hu, -hv), new THREE.Vector2(hu, -hv), new THREE.Vector2(hu, hv), new THREE.Vector2(-hu, hv)]);
    const placed: { c: THREE.Vector2; r: number }[] = [];
    for (const h of holes.filter(h => h.n === n)) {
      const frame = holeFrame(h);
      const pts = frame.shape.getPoints(12).map(q => new THREE.Vector3(q.x, q.y, 0).applyMatrix4(frame.basis).sub(fc)).map(q => new THREE.Vector2(q.dot(u), q.dot(v)));
      const c = pts.reduce((a, q) => a.add(q), new THREE.Vector2()).multiplyScalar(1 / pts.length);
      const r = Math.max(...pts.map(q => q.distanceTo(c)));
      const fits = pts.every(q => Math.abs(q.x) < hu - 0.0004 && Math.abs(q.y) < hv - 0.0004);
      if (!fits || placed.some(o => o.c.distanceTo(c) < o.r + r + 0.0004)) { fallback.push(h); continue; }
      placed.push({ c, r });
      rect.holes.push(new THREE.Path(pts));
      cut.push({ h, frame });
    }
    const geo = new THREE.ShapeGeometry(rect);
    geo.applyMatrix4(new THREE.Matrix4().makeBasis(u, v, N).setPosition(fc));
    geo.deleteAttribute('uv');
    faces.push(geo);
  }
  if (!cut.length) return fallback;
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
