/** Construye el árbol Three.js a partir del modelo del producto y la biblioteca. */
import * as THREE from 'three';
import { LIBRARY } from '../../library';
import type { ModelNode } from './schema';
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

  const boards: { obj: THREE.Object3D; min: THREE.Vector3; max: THREE.Vector3; inv: THREE.Matrix4; holes: Map<string, { p: THREE.Vector3; n: number; r: number; slot?: { dir: THREE.Vector3; len: number; entryR: number } }> }[] = [];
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
          if (!prev || prev.r < sg.r) bd.holes.set(key, { p: q, n: ax * 2 + (side > 0 ? 1 : 0), r: sg.r, slot });
        }
      }
    }
    for (const h of bd.holes.values()) bd.obj.add(h.slot ? slotMark(h.p, h.n, h.r, h.slot) : holeMark(h.p, h.n, h.r));
  }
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
