/**
 * Generadores con medidas: cubren la mayoría de piezas (tableros, tubos, conos…).
 * Todas las medidas en metros. Origen en la base de la pieza salvo que se indique.
 */
import * as THREE from 'three';
import { styledMesh } from '../src/engine/style';
import { define } from './types';

type Axis = 'x' | 'y' | 'z' | '-x' | '-y' | '-z';
/** orienta una geometría construida a lo largo de +Y hacia el eje pedido */
function orient(g: THREE.BufferGeometry, axis: Axis = 'y') {
  const r: Record<Axis, () => void> = {
    y: () => {}, '-y': () => g.rotateX(Math.PI),
    x: () => g.rotateZ(-Math.PI / 2), '-x': () => g.rotateZ(Math.PI / 2),
    z: () => g.rotateX(Math.PI / 2), '-z': () => g.rotateX(-Math.PI / 2),
  };
  r[axis]();
  return g;
}
const AXIS_DIR: Record<Axis, [number, number, number]> = { y: [0, 1, 0], '-y': [0, -1, 0], x: [1, 0, 0], '-x': [-1, 0, 0], z: [0, 0, 1], '-z': [0, 0, -1] };
const opts = (p: Record<string, any>, tone: any) => ({
  tone: p.tone ?? tone, outline: p.outline, edges: p.edges, shadow: p.shadow, decal: p.decal,
});

export const generators = [
  define({
    id: 'gen:cylinder', category: 'generator',
    description: 'Cilindro o tubo macizo: r, h, axis (y por defecto; x, -x, z…), seg; hole: true si atraviesa otras tablas (varillas)',
    defaults: { r: 0.01, h: 0.1, axis: 'y', seg: 32 },
    holes: p => (p.hole ? [{ at: [0, 0, 0], dir: AXIS_DIR[p.axis as Axis ?? 'y'], len: p.h, r: p.r }] : []),
    build: (p, c) => {
      const g = new THREE.CylinderGeometry(p.r, p.r, p.h, p.seg ?? 32, 1);
      g.translate(0, p.h / 2, 0);
      return styledMesh(orient(g, p.axis), opts(p, c.tone));
    },
  }),
  define({
    id: 'gen:cone', category: 'generator',
    description: 'Tronco de cono: r1 (abajo), r2 (arriba), h, axis',
    defaults: { r1: 0.1, r2: 0.02, h: 0.1, axis: 'y' },
    build: (p, c) => {
      const g = new THREE.CylinderGeometry(p.r2, p.r1, p.h, p.seg ?? 48, 1);
      g.translate(0, p.h / 2, 0);
      return styledMesh(orient(g, p.axis), opts(p, c.tone));
    },
  }),
  define({
    id: 'gen:box', category: 'generator',
    description: 'Caja centrada: w (x), h (y), d (z). Opcional notch: [alto, fondo], rebaje de la arista −Y/−Z en todo el ancho (laterales de librería con hueco para el rodapié). Opcional grooves: [[y0, y1, hondo, lado ±1], …], muescas transversales en la cara ±X en todo el fondo (patas de KRONÖREN donde encajan los travesaños). Para tableros usar gen:panel',
    defaults: { w: 0.1, h: 0.1, d: 0.1 },
    build: (p, c) => styledMesh(new THREE.BoxGeometry(p.w, p.h, p.d), opts(p, c.tone)),
  }),
  define({
    id: 'gen:panel', category: 'generator',
    description: 'Tablero: w × h × t (grosor en z), origen en una esquina; holes: [{x, y, r, face}] (marcados)',
    defaults: { w: 0.6, h: 0.4, t: 0.018 },
    build: (p, c) => {
      const grp = styledMesh(new THREE.BoxGeometry(p.w, p.h, p.t).translate(p.w / 2, p.h / 2, p.t / 2), opts(p, c.tone));
      for (const hole of (p.holes ?? []) as { x: number; y: number; r: number; face?: 'front' | 'back' }[]) {
        const d = styledMesh(new THREE.CircleGeometry(hole.r, 20), { tone: 'dark', outline: false, edges: false, shadow: false, decal: true });
        const back = hole.face === 'back';
        d.position.set(hole.x, hole.y, back ? -0.0002 : p.t + 0.0002);
        if (back) d.rotation.y = Math.PI;
        grp.add(d);
      }
      return grp;
    },
  }),
  define({
    id: 'gen:prism', category: 'generator',
    description: 'Prisma recto: perfil pts y grosor w (centrado). Con axis "x" (por defecto) el perfil es [[z, y], …] en el plano YZ y el grosor va en x (listones con los extremos cortados en ángulo: patas en X que apoyan planas en el suelo); con axis "z", el perfil es [[x, y], …] en el plano XY y el grosor va en z (tablas con una muesca en un canto); con axis "y", el perfil es [[x, z], …] en el plano XZ y el grosor va en y (tacos y pies con forma en planta)',
    defaults: { w: 0.03 },
    build: (p, c) => {
      const pts = (p.pts ?? [[0, 0], [0.1, 0], [0, 0.1]]) as number[][];
      const alongZ = p.axis === 'z', alongY = p.axis === 'y';
      const shape = new THREE.Shape(pts.map(([u, y]) => new THREE.Vector2(alongZ ? u : alongY ? u : -u, alongY ? -y : y)));
      const geo = new THREE.ExtrudeGeometry(shape, { depth: p.w, bevelEnabled: false }).translate(0, 0, -p.w / 2);
      if (alongY) geo.rotateX(-Math.PI / 2);
      else if (!alongZ) geo.rotateY(Math.PI / 2);
      return styledMesh(geo, opts(p, c.tone));
    },
  }),
  define({
    id: 'gen:sphere', category: 'generator',
    description: 'Esfera: r',
    defaults: { r: 0.005 },
    build: (p, c) => styledMesh(new THREE.SphereGeometry(p.r, 14, 10), { ...opts(p, c.tone), edges: false }),
  }),
  define({
    id: 'gen:disc', category: 'generator',
    description: 'Disco plano (agujero, marca): r, facing (z por defecto). Sin contorno',
    defaults: { r: 0.005 },
    build: (p, c) => styledMesh(new THREE.CircleGeometry(p.r, p.seg ?? 20), {
      tone: p.tone ?? c.tone ?? 'dark', outline: false, edges: false, shadow: false, decal: true,
    }),
  }),
  define({
    id: 'gen:ring', category: 'generator',
    description: 'Anillo plano horizontal (marcas en superficies): ri, ro, from, len (grados)',
    defaults: { ri: 0.05, ro: 0.055 },
    build: (p, c) => {
      const g = new THREE.RingGeometry(p.ri, p.ro, p.seg ?? 48, 1, (p.from ?? 0) * Math.PI / 180, (p.len ?? 360) * Math.PI / 180);
      g.rotateX(Math.PI / 2);
      return styledMesh(g, { tone: p.tone ?? c.tone ?? 'dark', outline: false, shadow: false, decal: true });
    },
  }),
  define({
    id: 'gen:lathe', category: 'generator',
    description: 'Pieza de revolución: pts [[r, y], …] alrededor de Y',
    build: (p, c) => styledMesh(
      new THREE.LatheGeometry((p.pts as [number, number][]).map(([x, y]) => new THREE.Vector2(x, y)), p.seg ?? 64),
      opts(p, c.tone),
    ),
  }),
  define({
    id: 'gen:threaded-rod', category: 'generator',
    description: 'Varilla roscada / espárrago: r, h, pitch (paso de rosca). Origen en la base',
    defaults: { r: 0.005, h: 0.05, pitch: 0.004 },
    build: (p, c) => {
      const g = styledMesh(new THREE.CylinderGeometry(p.r, p.r, p.h, 16).translate(0, p.h / 2, 0), { ...opts(p, c.tone), tone: p.tone ?? c.tone ?? 'metal' });
      const thread = new THREE.TorusGeometry(p.r * 1.02, p.r * 0.17, 5, 16).rotateX(Math.PI / 2);
      const tm = styledMesh(thread, { tone: 'dark', outline: false, edges: false });
      const n = Math.floor((p.h - p.pitch) / p.pitch);
      for (let k = 0; k <= n; k++) { const r = tm.clone(); r.position.y = p.pitch * (0.75 + k); g.add(r); }
      return g;
    },
  }),
  define({
    id: 'gen:pin', category: 'generator',
    description: 'Pivote o tetón que sobresale de una pieza y entra en otra: r, len; a lo largo de +Y desde el origen (deja agujero donde entra)',
    defaults: { r: 0.004, len: 0.012 },
    build: (p, c) => styledMesh(new THREE.CylinderGeometry(p.r, p.r, p.len, 14).translate(0, p.len / 2, 0), { tone: p.tone ?? c.tone ?? 'metal', outline: false }),
    holes: p => [{ at: [0, 0, 0], dir: [0, 1, 0], len: p.len, r: p.r }],
  }),
  define({
    id: 'gen:hole-row', category: 'generator',
    description: 'Fila de agujeros para baldas (estanterías, armarios): count, pitch (separación), r, depth; vertical desde y=0, en la cara que mira a +Z (se perforan en la tabla, ciegos de `depth`)',
    defaults: { count: 20, pitch: 0.032, r: 0.0025, depth: 0.01 },
    build: () => new THREE.Group(),             // no dibuja nada: el motor perfora la tabla con `holes`
    holes: p => Array.from({ length: p.count }, (_, i) => ({ at: [0, i * p.pitch, 0.001] as [number, number, number], dir: [0, 0, -1] as [number, number, number], len: p.depth + 0.001, r: p.r })),
  }),
  define({
    id: 'gen:beam', category: 'generator',
    description: 'Haz de luz (cono translúcido, se activa con glow): r1 (arriba), r2 (abajo), h; cuelga hacia -Y desde y',
    defaults: { r1: 0.1, r2: 0.4, h: 0.9, y: 0 },
    build: p => styledMesh(
      new THREE.CylinderGeometry(p.r1, p.r2, p.h, 48, 1, true).translate(0, (p.y ?? 0) - p.h / 2, 0),
      { tone: 'beam' },
    ),
  }),
];
