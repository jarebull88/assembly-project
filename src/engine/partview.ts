/**
 * Visor de piezas: miniaturas para las listas de piezas y vista 3D grande de una
 * pieza suelta. Usa un único renderer (un solo contexto WebGL extra).
 *
 * La pieza se construye sola: el nodo con sus hijos, sin herrajes ni
 * herramientas montados en ella y sin lo que está oculto por defecto.
 */
import * as THREE from 'three';
import { LIBRARY } from '../../library';
import type { ModelNode } from './schema';
import { addHoles, buildModel, type BuiltNode } from './build';
import { outlineMaterial } from './style';
import { restPose } from './timeline';
import { DEG } from './timeline';

export function findNode(model: ModelNode[], id: string): ModelNode | undefined {
  for (const n of model) {
    if (n.id === id) return n;
    const f = n.children && findNode(n.children, id);
    if (f) return f;
  }
  return undefined;
}

/** código IKEA de la pieza de biblioteca que usa el nodo, si lo tiene */
export function partCode(model: ModelNode[], id: string): string | undefined {
  const n = findNode(model, id);
  return (n && LIBRARY.get(n.use)?.ikeaCode) || undefined;
}

/**
 * Mueble montado con sus agujeros, construido una vez por producto: de aquí se
 * recortan las piezas del visor, así cada tabla muestra los orificios donde
 * encajan sus herrajes, igual que en la animación.
 */
const assembled = new WeakMap<ModelNode[], Map<string, BuiltNode>>();
function assembledModel(model: ModelNode[]) {
  let nodes = assembled.get(model);
  if (!nodes) {
    nodes = buildModel(model, new THREE.Group());
    addHoles(model, nodes, restPose(model));
    assembled.set(model, nodes);
  }
  return nodes;
}

export function buildPartPreview(model: ModelNode[], id: string): THREE.Object3D | null {
  const root = findNode(model, id);
  if (!root) return null;
  const nodes = assembledModel(model);
  // qué descendientes no forman parte de la pieza: herrajes, herramientas, ocultos, haces de luz
  const drop = new Set<string>();
  const mark = (n: ModelNode, isRoot: boolean) => {
    const entry = n.use === 'group' ? undefined : LIBRARY.get(n.use);
    if (!isRoot && (n.visible === false || n.use === 'gen:beam' || (entry && (entry.category === 'hardware' || entry.category === 'tool')))) { drop.add(n.id); return; }
    n.children?.forEach(c => mark(c, false));
  };
  mark(root, true);
  const obj = nodes.get(id)!.obj.clone(true);
  obj.position.set(0, 0, 0); obj.rotation.set(0, 0, 0); obj.scale.setScalar(1);
  const remove: THREE.Object3D[] = [];
  obj.traverse(o => { if (o !== obj && drop.has(o.name)) remove.push(o); });
  remove.forEach(o => o.parent?.remove(o));
  // centrar en el origen
  obj.updateMatrixWorld(true);
  const box = new THREE.Box3().setFromObject(obj);
  const center = box.getCenter(new THREE.Vector3());
  const pivot = new THREE.Group();
  obj.position.sub(center);
  pivot.add(obj);
  // si una de las dos caras grandes tiene más agujeros, se orienta hacia ella (ahí se ve
  // dónde encaja cada herraje); los agujeros de cantos no cuentan para no verla de canto
  const size = box.getSize(new THREE.Vector3());
  const thin = size.x <= size.y && size.x <= size.z ? 0 : size.y <= size.z ? 1 : 2;
  let plus = 0, minus = 0;
  obj.traverse(o => {
    if (!o.userData.hole) return;
    const n = new THREE.Vector3(0, 0, 1).transformDirection(o.matrixWorld).getComponent(thin);
    if (n > 0.9) plus++; else if (n < -0.9) minus++;
  });
  if (plus !== minus) pivot.userData.facing = new THREE.Vector3().setComponent(thin, plus > minus ? 1 : -1);
  return pivot;
}

export class PartViewer {
  private renderer?: THREE.WebGLRenderer;
  private scene = new THREE.Scene();
  private cam = new THREE.PerspectiveCamera(30, 1, 0.001, 50);
  private holder = new THREE.Group();
  private raf = 0;
  private host?: HTMLElement;
  private ro?: ResizeObserver;
  private drag = { yaw: 0.6, pitch: 0.35, auto: true };
  private radius = 1;

  constructor() {
    this.scene.add(new THREE.HemisphereLight(0xffffff, 0xd8d4cc, 2.4));
    const key = new THREE.DirectionalLight(0xffffff, 1.4);
    key.position.set(1.5, 3, 2);
    this.scene.add(key);
    const fill = new THREE.DirectionalLight(0xffffff, 0.8);
    fill.position.set(-2, 1, 1.5);
    this.scene.add(fill);
    this.scene.add(this.holder);
  }

  private gl(): THREE.WebGLRenderer {
    if (!this.renderer) {
      this.renderer = new THREE.WebGLRenderer({ antialias: true, alpha: true });
      this.renderer.setPixelRatio(Math.min(2, devicePixelRatio || 1));
      this.renderer.setClearColor(0x000000, 0);
    }
    return this.renderer;
  }

  private setObject(obj: THREE.Object3D) {
    this.holder.clear();
    this.holder.add(obj);
    const sphere = new THREE.Box3().setFromObject(obj).getBoundingSphere(new THREE.Sphere());
    this.radius = Math.max(sphere.radius, 0.001);
  }

  /** coloca la cámara para que la pieza llene el encuadre */
  private frame(w: number, h: number) {
    this.cam.aspect = w / h;
    const fit = this.radius / Math.sin((this.cam.fov * DEG) / 2) / Math.min(1, this.cam.aspect);
    const d = fit * 1.35; // margen alrededor de la pieza
    const { yaw, pitch } = this.drag;
    this.cam.position.set(Math.sin(yaw) * Math.cos(pitch) * d, Math.sin(pitch) * d, Math.cos(yaw) * Math.cos(pitch) * d);
    this.cam.near = d / 100; this.cam.far = d * 10;
    this.cam.lookAt(0, 0, 0);
    this.cam.updateProjectionMatrix();
  }

  private draw(w: number, h: number) {
    const r = this.gl();
    // el contorno se calcula en píxeles: usar el tamaño de este lienzo y restaurar
    const prev = outlineMaterial.uniforms.res.value.clone();
    outlineMaterial.uniforms.res.value.set(w, h);
    this.frame(w, h);
    r.render(this.scene, this.cam);
    outlineMaterial.uniforms.res.value.copy(prev);
  }

  /** miniatura PNG (data URL) de una pieza */
  thumbnail(obj: THREE.Object3D, size = 112): string {
    const r = this.gl();
    const wasLive = !!this.host;
    const keep = wasLive ? this.holder.children[0] : undefined;
    const saved = { ...this.drag };
    this.drag = { yaw: 0.6, pitch: 0.35, auto: false };
    this.setObject(obj);
    this.faceHoles(obj);
    r.setSize(size, size, false);
    this.draw(size, size);
    const url = r.domElement.toDataURL('image/png');
    this.drag = saved;
    if (wasLive && keep) { this.setObject(keep); this.resize(); }
    return url;
  }

  /** vista 3D interactiva dentro de `host` */
  open(host: HTMLElement, obj: THREE.Object3D) {
    this.close();
    const r = this.gl();
    this.host = host;
    host.appendChild(r.domElement);
    r.domElement.style.width = '100%';
    r.domElement.style.height = '100%';
    r.domElement.style.touchAction = 'none';
    this.drag = { yaw: 0.6, pitch: 0.35, auto: !matchMedia('(prefers-reduced-motion: reduce)').matches };
    this.setObject(obj);
    this.faceHoles(obj);
    this.ro = new ResizeObserver(() => this.resize());
    this.ro.observe(host);
    this.resize();
    this.bindDrag(r.domElement);
    let last = performance.now();
    const start = last; // se queda quieta un momento mostrando la cara con agujeros
    const loop = (now: number) => {
      this.raf = requestAnimationFrame(loop);
      const dt = Math.min(0.05, (now - last) / 1000); last = now;
      if (this.drag.auto && now - start > 1500) this.drag.yaw += dt * 0.35;
      this.draw(host.clientWidth, host.clientHeight);
    };
    this.raf = requestAnimationFrame(loop);
  }

  show(obj: THREE.Object3D) { if (this.host) { this.drag.yaw = 0.6; this.drag.pitch = 0.35; this.setObject(obj); this.faceHoles(obj); } }

  /** orienta la vista hacia la cara con más agujeros (en tres cuartos, para que se lea el volumen) */
  private faceHoles(obj: THREE.Object3D) {
    const f = obj.userData.facing as THREE.Vector3 | undefined;
    if (!f) return;
    this.drag.yaw = Math.atan2(f.x, f.z) + 0.45;
    this.drag.pitch = Math.max(-1.1, Math.min(1.1, Math.asin(Math.max(-1, Math.min(1, f.y))) * 0.8 + 0.3));
  }

  close() {
    cancelAnimationFrame(this.raf); this.raf = 0;
    this.ro?.disconnect(); this.ro = undefined;
    this.unbind?.();
    if (this.host && this.renderer?.domElement.parentElement === this.host) this.host.removeChild(this.renderer.domElement);
    this.host = undefined;
  }

  dispose() { this.close(); this.renderer?.dispose(); this.renderer = undefined; }

  private resize() {
    if (!this.host || !this.renderer) return;
    this.renderer.setSize(this.host.clientWidth, this.host.clientHeight, false);
  }

  private unbind?: () => void;
  private bindDrag(el: HTMLCanvasElement) {
    let p: { x: number; y: number } | null = null;
    const down = (e: PointerEvent) => { p = { x: e.clientX, y: e.clientY }; this.drag.auto = false; el.setPointerCapture(e.pointerId); };
    const move = (e: PointerEvent) => {
      if (!p) return;
      this.drag.yaw -= (e.clientX - p.x) * 0.01;
      this.drag.pitch = Math.max(-1.3, Math.min(1.3, this.drag.pitch + (e.clientY - p.y) * 0.01));
      p = { x: e.clientX, y: e.clientY };
    };
    const up = () => { p = null; };
    el.addEventListener('pointerdown', down);
    el.addEventListener('pointermove', move);
    el.addEventListener('pointerup', up);
    el.addEventListener('pointercancel', up);
    this.unbind = () => {
      el.removeEventListener('pointerdown', down); el.removeEventListener('pointermove', move);
      el.removeEventListener('pointerup', up); el.removeEventListener('pointercancel', up);
    };
  }
}

