/** Construye el árbol Three.js a partir del modelo del producto y la biblioteca. */
import * as THREE from 'three';
import { LIBRARY } from '../../library';
import type { ModelNode } from './schema';
import { isTone } from './style';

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
