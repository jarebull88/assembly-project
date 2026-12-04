/**
 * Ilustraciones planas dentro de la escena 3D, en el mismo lenguaje que las flechas: dibujo de línea
 * (relleno blanco y contorno negro), como las viñetas del manual. Sirven para decir «ahora toca usar
 * esto» sin animar la herramienta: el martillo, el destornillador o las dos personas aparecen flotando
 * junto a la zona y la pieza hace el gesto sola.
 *
 * Herramientas: miran siempre a la cámara. Personas: de pie sobre el suelo, giran solo sobre el eje vertical.
 */
import * as THREE from 'three';
import { THEME } from './style';

import type { FlatIcon } from './flaticons';
export type { FlatIcon };

type P = [number, number];
interface Item { pts: P[]; closed?: boolean; fill?: 'paper' | 'ink' | 'none' }

/** tamaño por defecto (metros): alto de la ilustración; en el nivel, el largo */
export const FLAT_SIZE: Record<FlatIcon, number> = {
  hammer: 0.2, 'screwdriver-cross': 0.21, 'screwdriver-flat': 0.21, allen: 0.13, 'allen-z': 0.16, level: 0.42, pencil: 0.17, person: 1.7,
};

// personas: con profundidad (se ven delante o detrás del mueble); herramientas: siempre encima, como una viñeta
const mats = (depthTest: boolean) => ({
  fill: new THREE.MeshBasicMaterial({ color: 0xffffff, side: THREE.DoubleSide, depthTest, depthWrite: depthTest }),
  ink: new THREE.MeshBasicMaterial({ color: THEME.ink, side: THREE.DoubleSide, depthTest, depthWrite: depthTest }),
});
const DEPTH = mats(true), OVER = mats(false);

const circle = (cx: number, cy: number, r: number, n = 20): P[] =>
  Array.from({ length: n }, (_, i) => [cx + Math.cos((i / n) * Math.PI * 2) * r, cy + Math.sin((i / n) * Math.PI * 2) * r]);
const rect = (x0: number, y0: number, x1: number, y1: number): P[] => [[x0, y0], [x1, y0], [x1, y1], [x0, y1]];
/** barra gruesa de a a b (brazos, piernas) */
const limb = (a: P, b: P, w: number): P[] => {
  const dx = b[0] - a[0], dy = b[1] - a[1], l = Math.hypot(dx, dy) || 1, nx = (-dy / l) * w / 2, ny = (dx / l) * w / 2;
  return [[a[0] + nx, a[1] + ny], [b[0] + nx, b[1] + ny], [b[0] - nx, b[1] - ny], [a[0] - nx, a[1] - ny]];
};

/** dibujos en unidades: alto 1 (herramientas centradas en el origen; la persona con los pies en y = 0) */
function drawing(icon: FlatIcon, hand: number): Item[] {
  switch (icon) {
    case 'hammer':
      return [
        { pts: rect(-0.045, -0.5, 0.045, 0.26) },                                                       // mango
        { pts: [[-0.32, 0.24], [0.12, 0.24], [0.4, 0.17], [0.36, 0.27], [0.14, 0.46], [-0.32, 0.46]] }, // cabeza con uña
        { pts: rect(-0.4, 0.27, -0.32, 0.43) },                                                          // boca
      ];
    case 'screwdriver-cross':
    case 'screwdriver-flat': {
      const tip: P[] = icon === 'screwdriver-cross'
        ? [[-0.028, -0.4], [0.028, -0.4], [0.012, -0.48], [0, -0.5], [-0.012, -0.48]]
        : [[-0.028, -0.4], [0.028, -0.4], [0.045, -0.5], [-0.045, -0.5]];
      return [
        { pts: rect(-0.028, -0.4, 0.028, 0.0) },                                                           // vástago
        { pts: tip },
        { pts: rect(-0.07, -0.03, 0.07, 0.06) },                                                           // casquillo
        { pts: [[-0.12, 0.05], [0.12, 0.05], [0.135, 0.44], [0.09, 0.5], [-0.09, 0.5], [-0.135, 0.44]] },  // mango
        { pts: [[-0.045, 0.12], [-0.045, 0.43]], closed: false }, { pts: [[0.045, 0.12], [0.045, 0.43]], closed: false },
      ];
    }
    case 'allen':
      return [{ pts: [[-0.05, -0.5], [0.05, -0.5], [0.05, 0.3], [0.42, 0.3], [0.42, 0.42], [0.05, 0.42], [-0.05, 0.36]] },
        { pts: [[0.05, 0.3], [0.05, 0.42]], closed: false }];
    case 'allen-z':
      // llave en Z (manivela): brazo de abajo, tramo largo y brazo de arriba
      return [{ pts: [[-0.3, -0.5], [0.04, -0.5], [0.04, 0.38], [0.3, 0.38], [0.3, 0.48], [-0.04, 0.48], [-0.04, -0.4], [-0.3, -0.4]] }];
    case 'level':
      return [
        { pts: rect(-0.5, -0.07, 0.5, 0.07) },
        { pts: rect(-0.09, -0.04, 0.09, 0.04) },                                                           // ventana
        { pts: circle(0.0, 0, 0.022, 14), fill: 'ink' },                                                   // burbuja
        { pts: [[-0.05, -0.04], [-0.05, 0.04]], closed: false }, { pts: [[0.05, -0.04], [0.05, 0.04]], closed: false },
      ];
    case 'pencil':
      return [
        { pts: rect(-0.065, -0.28, 0.065, 0.5) },
        { pts: [[-0.065, -0.28], [0.065, -0.28], [0, -0.5]] },
        { pts: [[-0.018, -0.44], [0.018, -0.44], [0, -0.5]], fill: 'ink' },                                 // mina
        { pts: [[-0.065, 0.38], [0.065, 0.38]], closed: false },                                            // goma
      ];
    case 'person': {
      // de frente, sujetando con los dos brazos hacia +X a la altura `hand` (fracción del alto); figura esbelta
      const hy = hand, sh: P = [0.1, 0.79], shL: P = [-0.08, 0.79];
      const h1: P = [0.24, hy], h2: P = [0.21, hy - 0.035];
      const elbow = (s: P, h: P): P => [(s[0] + h[0]) / 2 + 0.03, (s[1] + h[1]) / 2 - 0.06];
      const e1 = elbow(shL, h2), e2 = elbow(sh, h1);
      return [
        { pts: limb(shL, e1, 0.05) }, { pts: limb(e1, h2, 0.045) }, { pts: circle(h2[0], h2[1], 0.026, 12) }, // brazo de atrás
        { pts: [[-0.085, 0.47], [-0.01, 0.47], [-0.025, 0.0], [-0.09, 0.0]] },                               // piernas
        { pts: [[0.01, 0.47], [0.085, 0.47], [0.09, 0.0], [0.025, 0.0]] },
        { pts: [[-0.09, 0.45], [0.09, 0.45], [0.11, 0.8], [0.04, 0.83], [-0.04, 0.83], [-0.11, 0.8]] },    // cuerpo
        { pts: circle(0, 0.9, 0.058, 24) },                                                                  // cabeza
        { pts: limb(sh, e2, 0.05) }, { pts: limb(e2, h1, 0.045) }, { pts: circle(h1[0], h1[1], 0.026, 12) },  // brazo de delante
      ];
    }
  }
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

export interface FlatOpts { size?: number; flip?: boolean; tilt?: number; hand?: number }

/**
 * Grupo exterior (posición en la escena) con uno interior que se orienta a la cámara cada fotograma
 * (`userData.billboard`: 'full' las herramientas, true —solo eje vertical— las personas).
 */
export function makeFlat(icon: FlatIcon, o: FlatOpts = {}): THREE.Group {
  const size = o.size ?? FLAT_SIZE[icon];
  const outer = new THREE.Group(), inner = new THREE.Group(), art = new THREE.Group();
  const items = drawing(icon, o.hand ?? 0.6);
  const w = icon === 'person' ? 0.016 : 0.035, e = 0.0025, m = icon === 'person' ? DEPTH : OVER;
  const add = (mesh: THREE.Mesh, order: number) => { mesh.renderOrder = icon === 'person' ? 0 : 50 + order; art.add(mesh); };
  items.forEach((it, k) => {
    const z = k * 2 * e, closed = it.closed !== false;
    if (closed && it.fill !== 'none') {
      const geo = new THREE.ShapeGeometry(new THREE.Shape(it.pts.map(([x, y]) => new THREE.Vector2(x, y)))).translate(0, 0, z);
      add(new THREE.Mesh(geo, it.fill === 'ink' ? m.ink : m.fill), k * 2);
    }
    add(new THREE.Mesh(strokeGeometry(it.pts, closed, w, z + e), m.ink), k * 2 + 1);
  });
  art.scale.set(o.flip ? -size : size, size, size);
  if (o.tilt) art.rotation.z = (o.tilt * Math.PI) / 180;
  inner.add(art);
  inner.userData.billboard = icon === 'person' ? true : 'full';
  inner.userData.bob = icon === 'person' ? 0 : size * 0.08;
  outer.add(inner);
  return outer;
}
