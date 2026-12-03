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

/** marca plana sobre la cara +Y (ranuras, huecos) */
export function topMark(geo: THREE.BufferGeometry, y: number) {
  const m = styledMesh(geo.rotateX(-Math.PI / 2), { tone: 'dark', outline: false, edges: false, shadow: false, decal: true });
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
