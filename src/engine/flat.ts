/**
 * Ilustraciones planas dentro de la escena 3D, en el mismo lenguaje que las flechas: dibujo de línea
 * (relleno blanco y contorno negro), como las viñetas del manual. Sirven para decir «ahora toca usar
 * esto» sin animar la herramienta: el martillo, el destornillador o las dos personas aparecen flotando
 * junto a la zona y la pieza hace el gesto sola.
 *
 * Las ilustraciones son imágenes (public/flat/, generadas con docs/ilustraciones-prompts.md y preparadas
 * con scripts/flat-images.py): contorno negro, blanco y un gris. El lápiz aún se dibuja en código.
 *
 * Herramientas: miran siempre a la cámara. Personas: de pie sobre el suelo, giran solo sobre el eje vertical.
 */
import * as THREE from 'three';
import { THEME } from './style';

import { FLAT_FILE, flatUrl, personFile, type FlatIcon, type PersonPose } from './flaticons';
export type { FlatIcon };

type P = [number, number];
interface Item { pts: P[]; closed?: boolean; fill?: 'paper' | 'ink' | 'none' }

/** tamaño por defecto (metros): lado mayor de la ilustración; en las personas, el alto */
export const FLAT_SIZE: Record<FlatIcon, number> = {
  hammer: 0.22, 'screwdriver-cross': 0.22, 'screwdriver-flat': 0.22, allen: 0.14, 'allen-z': 0.16, level: 0.42, pencil: 0.17, person: 1.7,
};
/** personas: distancia del centro (x = 0, donde se coloca) a la punta de las manos, en fracción del alto */
const HAND_REACH = 0.24;

// dibujos vectoriales: siempre encima, como una viñeta
const OVER = {
  fill: new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, depthTest: false, depthWrite: false }),
  ink: new THREE.MeshBasicMaterial({ color: THEME.ink, side: THREE.DoubleSide, depthTest: false, depthWrite: false }),
};

const circle = (cx: number, cy: number, r: number, n = 20): P[] =>
  Array.from({ length: n }, (_, i) => [cx + Math.cos((i / n) * Math.PI * 2) * r, cy + Math.sin((i / n) * Math.PI * 2) * r]);
const rect = (x0: number, y0: number, x1: number, y1: number): P[] => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
/** barra gruesa de a a b (brazos, piernas) */
const limb = (a: P, b: P, w: number): P[] => {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = (-dy / l) * w / 2, ny = (dx / l) * w / 2;
  return [[a[0] + nx, a[1] + ny], [b[0] + nx, b[1] + ny], [b[0] - nx, b[1] - ny], [a[0] - nx, a[1] - ny]];
};

/** dibujo en unidades (alto 1, centrado): solo las ilustraciones que aún no tienen imagen */
function drawing(icon: FlatIcon): Item[] {
  if (icon !== 'pencil') return [];
  return [
    { pts: rect(-0.065, -0.28, 0.065, 0.5) },
    { pts: [[-0.065, -0.28], [0.065, -0.28], [0, -0.5]] },
    { pts: [[-0.018, -0.44], [0.018, -0.44], [0, -0.5]], fill: 'ink' },                                 // mina
    { pts: [[-0.065, 0.38], [0.065, 0.38]], closed: false },                                            // goma
  ];
}

/** contorno de grosor w: un cuadrilátero por tramo y un disco en cada vértice (uniones redondas) */
function strokeGeometry(pts: P[], closed: boolean, w: number, z: number): THREE.BufferGeometry {
  const pos: number[] = [];
  const tri = (a: P, b: P, c: P) => pos.push(a[0], a[1], z, b[0], b[1], z, c[0], c[1], z);
  const n = closed ? pts.length : pts.length - 1;
  for (let i = 0; i < n; i++) {
    const q = limb(pts[i], pts[(i + 1) % pts.length], w);
    tri(q[0], q[1], q[2]); tri(q[0], q[2], q[3]);
  }
  for (const p of pts) {
    const c = circle(p[0], p[1], w / 2, 8);
    for (let i = 0; i < c.length; i++) tri(p, c[i], c[(i + 1) % c.length]);
  }
  const g = new THREE.BufferGeometry();
  g.setAttribute('position', new THREE.Float32BufferAttribute(pos, 3));
  return g;
}

export interface FlatOpts { size?: number; flip?: boolean; tilt?: number; hand?: number; pose?: PersonPose }

/** postura por defecto según la altura de las manos (productos sin `pose`) */
const poseFor = (hand = 0.6): PersonPose => (hand > 1 ? 'wall' : hand > 0.7 ? 'tilt' : hand > 0.45 ? 'carry' : 'lift');

const loader = new THREE.TextureLoader();
const textures = new Map<string, THREE.Texture>();
function texture(file: string): THREE.Texture {
  let t = textures.get(file);
  if (!t) {
    t = loader.load(flatUrl(file));
    t.colorSpace = THREE.SRGBColorSpace;
    t.anisotropy = 4;
    textures.set(file, t);
  }
  return t;
}
const PLANE = new THREE.PlaneGeometry(1, 1);

/** imagen en un plano: las herramientas centradas; las personas con los pies en y = 0 y las manos en x = HAND_REACH */
function imagePlane(file: string, size: number, person: boolean): THREE.Mesh {
  const map = texture(file);
  const mat = new THREE.MeshBasicMaterial({
    map, side: THREE.DoubleSide, toneMapped: false,
    ...(person ? { alphaTest: 0.5 } : { transparent: true, depthTest: false, depthWrite: false }),
  });
  const mesh = new THREE.Mesh(PLANE, mat);
  mesh.renderOrder = person ? 0 : 60;
  mesh.visible = false;
  const fit = () => {
    const img = map.image as { width: number; height: number } | undefined;
    if (!img?.width) return;
    const k = img.width / img.height;
    if (person) { mesh.scale.set(size * k, size, 1); mesh.position.set(size * (HAND_REACH - k / 2), size / 2, 0); }
    else { const w = k >= 1 ? size : size * k, h = k >= 1 ? size / k : size; mesh.scale.set(w, h, 1); }
    mesh.visible = true;
  };
  // la textura se carga en segundo plano: el plano se ajusta y se muestra cuando llega
  const wait = () => ((map.image as { width?: number } | undefined)?.width ? fit() : requestAnimationFrame(wait));
  wait();
  return mesh;
}

/**
 * Grupo exterior (posición en la escena) con uno interior que se orienta a la cámara cada fotograma
 * (`userData.billboard`: 'full' las herramientas, true —solo eje vertical— las personas).
 */
export function makeFlat(icon: FlatIcon, o: FlatOpts = {}): THREE.Group {
  const size = o.size ?? FLAT_SIZE[icon];
  const person = icon === 'person';
  const outer = new THREE.Group(), inner = new THREE.Group(), art = new THREE.Group();
  const file = person ? personFile(o.pose ?? poseFor(o.hand)) : FLAT_FILE[icon];
  if (file) {
    art.add(imagePlane(file, size, person));
    if (o.flip) art.scale.x = -1;
  } else {
    drawItems(art, drawing(icon));
    art.scale.set(o.flip ? -size : size, size, size);
  }
  if (o.tilt) art.rotation.z = (o.tilt * Math.PI) / 180;
  inner.add(art);
  inner.userData.billboard = person ? true : 'full';
  inner.userData.bob = person ? 0 : size * 0.08;
  outer.add(inner);
  return outer;
}

/** dibujo vectorial (lápiz): relleno blanco y contorno negro, siempre encima */
function drawItems(art: THREE.Group, items: Item[]) {
  const w = 0.035, e = 0.0025, m = OVER;
  items.forEach((it, k) => {
    const z = k * 2 * e, closed = it.closed !== false;
    if (closed && it.fill !== 'none') {
      const geo = new THREE.ShapeGeometry(new THREE.Shape(it.pts.map(([x, y]) => new THREE.Vector2(x, y)))).translate(0, 0, z);
      const mesh = new THREE.Mesh(geo, it.fill === 'ink' ? m.ink : m.fill); mesh.renderOrder = 50 + k * 2; art.add(mesh);
    }
    const st = new THREE.Mesh(strokeGeometry(it.pts, closed, w, z + e), m.ink); st.renderOrder = 51 + k * 2; art.add(st);
  });
}
