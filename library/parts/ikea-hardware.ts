/**
 * Herrajes IKEA identificados por el código impreso en los manuales.
 * Verificados en el manual AA-2550268-2 (RAGGBERG), página 3.
 * Convención: eje principal en +Y; el origen es el punto que queda
 * enrasado con la superficie de la pieza donde se monta.
 * `holes`: agujeros que dejan en las tablas (el motor los dibuja solo).
 */
import * as THREE from 'three';
import { styledMesh, type Tone } from '../../src/engine/style';
import { cyl, facetedSleeve, flutedShape, hexHole, hexRod, lathe, screwThread, starMark, topMark } from '../shapes';
import { define } from '../types';

/** espiga estriada: cuerpo con estrías longitudinales y puntas achaflanadas, centrada en el origen */
export function dowel(r = 0.004, len = 0.03) {
  const body = len - 0.004;
  const g = styledMesh(new THREE.ExtrudeGeometry(flutedShape(r, 18, r * 0.11), { depth: body, bevelEnabled: false, curveSegments: 4 })
    .rotateX(-Math.PI / 2).translate(0, -body / 2, 0), { edges: 20 });
  const tip = (y0: number, y1: number) => styledMesh(lathe([[0, y1], [r * 0.78, y1], [r, y0], [0, y0]], 24), { edges: 50 });
  g.add(tip(body / 2, len / 2), tip(-body / 2, -len / 2));
  return g;
}
export const dowelHoles = (r = 0.004, len = 0.03) => [{ at: [0, -len / 2, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len, r }];

/** llave Allen en L de varilla hexagonal con el codo curvo: brazo largo en +Y desde el origen, corto hacia +X */
export function allenKey(long = 0.07, short = 0.022, r = 0.0023) {
  const b = r * 2.2;
  return hexRod([
    new THREE.Vector3(0, 0, 0), new THREE.Vector3(0, long - b * 1.6, 0), new THREE.Vector3(0, long - b * 0.6, 0),
    new THREE.Vector3(b * 0.45, long - b * 0.12, 0), new THREE.Vector3(b * 1.1, long, 0), new THREE.Vector3(short, long, 0),
  ], r);
}

/**
 * excéntrica Ø15 × 11,5 mm (106720 y 119250), proporciones tomadas de un modelo CAD de excéntrica de 15 mm
 * (el de cruz; aquí con la tapa plana y la huella de las fotos). Origen en la tapa, cuerpo hacia −Y;
 * la entrada del perno queda centrada en +X.
 * Tapa fina; debajo, un tambor con el cubo octogonal a la vista por una ventana; después dos platos en C
 * (arriba y abajo) cuyo borde interior es una espiral que atrapa la cabeza del perno, unidos por la pared
 * de atrás. Por la entrada se ve la cabeza dentro al girarla.
 */
/** `long` (mm): excéntrica larga (123509 de BOLLPOJKE): entre la tapa y el tambor, un cuello más estrecho con nervios de ese alto */
export function camLock(top: 'cross' | 'slot' = 'cross', long = 0, tone: Tone = 'metal') {
  const mm = 0.001, L = long * mm, R = 7.5 * mm, Ri = 6.7 * mm, deg = Math.PI / 180;
  const ext = (shape: THREE.Shape, y0: number, y1: number) =>
    new THREE.ExtrudeGeometry(shape, { depth: y1 - y0, bevelEnabled: false, curveSegments: 24 }).rotateX(Math.PI / 2).translate(0, y1, 0);
  /** sector macizo de a0 a a1 (grados, sentido de +X a +Z); el borde interior va de rIn0 a rIn1 (espiral) */
  const sector = (rOut: number, rIn0: number, rIn1: number, a0: number, a1: number) => {
    const n = Math.max(4, Math.ceil((a1 - a0) / 4)), pts: THREE.Vector2[] = [];
    for (let i = 0; i <= n; i++) { const a = (a0 + ((a1 - a0) * i) / n) * deg; pts.push(new THREE.Vector2(Math.cos(a) * rOut, Math.sin(a) * rOut)); }
    for (let i = n; i >= 0; i--) {
      const a = (a0 + ((a1 - a0) * i) / n) * deg, r = rIn0 + ((rIn1 - rIn0) * i) / n;
      pts.push(new THREE.Vector2(Math.cos(a) * r, Math.sin(a) * r));
    }
    return new THREE.Shape(pts);
  };
  const add = (geo: THREE.BufferGeometry, edges = 35) => g.add(styledMesh(geo, { tone, edges }));
  // hueco de la tapa: cruz para destornillador de estrella (como el CAD) o ranura para destornillador plano
  const V = (x: number, z: number) => new THREE.Vector2(x * mm, z * mm);
  const recess = () => top === 'cross'
    ? new THREE.Path([V(-3.8, -0.8), V(-0.8, -0.8), V(-0.8, -3.8), V(0.8, -3.8), V(0.8, -0.8), V(3.8, -0.8), V(3.8, 0.8), V(0.8, 0.8), V(0.8, 3.8), V(-0.8, 3.8), V(-0.8, 0.8), V(-3.8, 0.8)])
    : new THREE.Path([V(-3.9, -0.6), V(3.9, -0.6), V(3.9, 0.6), V(-3.9, 0.6)]);
  const depth = (top === 'cross' ? 3 : 2) * mm;
  const disc = new THREE.Shape().absarc(0, 0, R - 0.25 * mm, 0, Math.PI * 2, false); disc.holes.push(recess());
  const lid = new THREE.ExtrudeGeometry(disc, { depth: 0.35 * mm, bevelEnabled: true, bevelThickness: 0.125 * mm, bevelSize: 0.25 * mm, bevelSegments: 1, curveSegments: 40 })
    .rotateX(Math.PI / 2).translate(0, -0.125 * mm, 0);
  const g = styledMesh(lid, { tone, edges: 40 });                           // tapa con el hueco
  // tambor bajo la tapa: pared con la ventana (43°–117°) y la entrada (−37°–37°); entre ambas, un nervio
  if (L) {                                                                          // cuello de la excéntrica larga
    const col = (hole: boolean) => { const c = new THREE.Shape().absarc(0, 0, 5.4 * mm, 0, Math.PI * 2, false); if (hole) c.holes.push(recess()); return c; };
    add(ext(col(true), -depth, -0.6 * mm)); add(ext(col(false), -0.6 * mm - L, -depth));
    for (const a of [0, 90, 180, 270]) add(ext(sector(Ri, 5.3 * mm, 5.3 * mm, a + 45 - 7, a + 45 + 7), -0.6 * mm - L, -0.6 * mm), 30);
  }
  const Y = (v: number) => v - L;                                                   // el tambor baja lo que mide el cuello
  add(ext(sector(R, Ri, Ri, 117, 323), Y(-4 * mm), Y(-0.6 * mm)));
  add(ext(sector(R, Ri, Ri, 37, 43), Y(-4 * mm), Y(-0.6 * mm)));
  const oct = new THREE.Shape(Array.from({ length: 8 }, (_, i) => { const a = (i + 0.5) * Math.PI / 4; return new THREE.Vector2(Math.cos(a) * 4.4 * mm, Math.sin(a) * 4.4 * mm); }));
  const octHole = oct.clone(); octHole.holes.push(recess());
  if (L) add(ext(oct, Y(-4 * mm), Y(-0.6 * mm)));
  else { add(ext(octHole, -depth, -0.6 * mm)); add(ext(oct, -4 * mm, -depth)); }      // cubo octogonal (con el hueco arriba)
  for (const sx of [-1, 1]) add(ext(sector(Ri + 0.1 * mm, 4.2 * mm, 4.2 * mm, 90 + sx * 90 - 8, 90 + sx * 90 + 8), Y(-4 * mm), Y(-0.6 * mm))); // tabiques
  // platos en C con el borde interior en espiral (se cierra al girar) y pared de atrás que los une
  add(ext(sector(R, 6.1 * mm, 2.9 * mm, 37, 323), Y(-5.5 * mm), Y(-4 * mm)));
  add(ext(sector(R, 6.1 * mm, 2.9 * mm, 37, 323), Y(-11.5 * mm), Y(-10.3 * mm)));
  add(ext(sector(R, Ri, Ri, 117, 280), Y(-10.3 * mm), Y(-5.5 * mm)));
  // dientes bajo el plato de arriba, a lo largo del borde en espiral (agarran la cabeza)
  for (let a = 69; a <= 309; a += 16) {
    const r = 6.1 * mm + ((2.9 - 6.1) * mm * (a - 37)) / 286;
    add(ext(sector(r + 1.1 * mm, r, r, a - 2, a + 2), Y(-6.1 * mm), Y(-5.5 * mm)), 30);
  }
  // marcas en relieve de la tapa: flecha curva del sentido de apriete y triángulo que señala la entrada;
  // la de cruz lleva además «−» y «+» como el CAD
  const mark = (shape: THREE.Shape) => g.add(topMark(new THREE.ShapeGeometry(shape, 16), 0.0002));
  const arc = new THREE.Shape(); const a0 = 0.35 * Math.PI, a1 = 0.85 * Math.PI;
  arc.absarc(0, 0, 6.3 * mm, a0, a1, false); arc.absarc(0, 0, 5.3 * mm, a1, a0, true);
  mark(arc);
  const hx = Math.cos(a1), hz = Math.sin(a1), tx = -hz, tz = hx;                     // punta de la flecha en a1
  mark(new THREE.Shape([V(hx * 4.8, hz * 4.8), V(hx * 6.8, hz * 6.8), V((hx * 5.8 + tx * 1.6), (hz * 5.8 + tz * 1.6))]));
  mark(new THREE.Shape([V(6.6, 0), V(5.2, -0.8), V(5.2, 0.8)]));                      // triángulo hacia la entrada (+X)
  if (top === 'cross') {
    mark(new THREE.Shape([V(-6.2, -0.25), V(-4.8, -0.25), V(-4.8, 0.25), V(-6.2, 0.25)]));            // −
    mark(new THREE.Shape([V(-0.25, -6.2), V(0.25, -6.2), V(0.25, -4.8), V(-0.25, -4.8)]));            // + (barra)
    mark(new THREE.Shape([V(-0.7, -5.75), V(0.7, -5.75), V(0.7, -5.25), V(-0.7, -5.25)]));            // + (barra)
  }
  return g;
}
export const camLockHoles = (long = 0) => [{ at: [0, -0.0125 - long * 0.001, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len: 0.0128 + long * 0.001, r: 0.0075 }];

export const ikeaHardware = [
  define({
    id: 'lib:ikea-101345', category: 'hardware', ikeaCode: '101345',
    description: 'Espiga de madera estriada Ø8 × 30 mm. Origen en el centro, eje Y',
    build: () => dowel(),
    holes: () => dowelHoles(),
  }),
  define({
    id: 'lib:ikea-118331', category: 'hardware', ikeaCode: '118331',
    description: 'Perno para excéntrica: perfil de metal tomado de un modelo CAD de perno de 41 mm (rosca de madera de paso 1,75 cuya cresta se afina hacia la punta (−Y), valona cónica Ø7,5, cuello cónico, garganta Ø4 con radio y cabeza Ø6 redondeada con huella de estrella) y manguito de plástico gris de paneles planos de las fotos. Centro de la cabeza a 34 mm (+Y)',
    build: () => {
      const g = new THREE.Group(), mm = 0.001;
      const arc = (cy: number, cr: number, rad: number, a0: number, a1: number, n = 6): [number, number][] =>
        Array.from({ length: n + 1 }, (_, i) => { const a = a0 + ((a1 - a0) * i) / n; return [(cr + Math.cos(a) * rad) * mm, (cy + Math.sin(a) * rad) * mm]; });
      g.add(screwThread(2 * mm, 3 * mm, -10.8 * mm, -0.3 * mm, 1.75 * mm, 'metal', 9.5 * mm));          // rosca que se afina hacia la punta
      g.add(styledMesh(lathe([[0, -0.4 * mm], [2 * mm, -0.4 * mm], [2 * mm, 0], [3.75 * mm, 0], [3 * mm, 1.5 * mm], [3 * mm, 3.4 * mm], [0, 3.4 * mm]], 32), { tone: 'metal', edges: 40 })); // valona
      g.add(facetedSleeve(0.0053, 0.0034, 0.0277, 4, 'dark', 0.78));                                  // manguito de plástico
      g.add(styledMesh(lathe([
        [0, 27.6 * mm], [3 * mm, 27.6 * mm], [3 * mm, 28.2 * mm], [2.95 * mm, 28.25 * mm], [2 * mm, 29.6 * mm], [2 * mm, 32 * mm], // banda, cono y garganta
        ...arc(32, 2.75, 0.75, Math.PI, Math.PI / 2), [3 * mm, 32.75 * mm], [3 * mm, 34.25 * mm],                              // radio bajo la cabeza y cabeza Ø6
        ...arc(34.25, 2, 1, 0, Math.PI / 2), [0, 35.25 * mm],                                                                   // canto redondeado
      ], 32), { tone: 'metal', edges: 40 }));
      g.add(starMark(1.6 * mm, 35.26 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.012, 0], dir: [0, 1, 0], len: 0.0123, r: 0.003 }, { at: [0, 0.0006, 0], dir: [0, 1, 0], len: 0.034, r: 0.0054 }],
  }),
  define({
    id: 'lib:ikea-106720', category: 'hardware', ikeaCode: '106720',
    description: 'Excéntrica Ø15 × 11,5 mm (se gira con destornillador plano): tapa con ranura, flecha curva y triángulo hacia la entrada; debajo, tambor con ventana y cubo octogonal, y dos platos en C con el borde en espiral que atrapan la cabeza del perno (entrada en +X). Origen en la cara de la tapa (enrasada), cuerpo hacia −Y',
    build: () => camLock('slot'),
    holes: () => camLockHoles(),
  }),
  define({
    id: 'lib:ikea-100214', category: 'hardware', ikeaCode: '100214',
    description: 'Tornillo de cabeza avellanada con hueco hexagonal, cuello liso y rosca gruesa de madera que se afina en la punta, 50 mm. Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [0.0054, 0], [0.0054, -0.0008], [0.003, -0.0036], [0.003, -0.0158], [0.0021, -0.0164], [0, -0.0164]], 32), { tone: 'metal', edges: 40 });
      g.add(screwThread(0.0019, 0.0034, -0.0502, -0.016, 0.0027, 'metal', 0.005));
      g.add(topMark(hexHole(0.0024), 0.0002));
      return g;
    },
    holes: () => [{ at: [0, -0.0505, 0], dir: [0, 1, 0], len: 0.051, r: 0.0025 }, { at: [0, -0.004, 0], dir: [0, 1, 0], len: 0.0045, r: 0.0054 }],
  }),
  define({
    id: 'lib:ikea-100092', category: 'tool', ikeaCode: '100092',
    description: 'Llave Allen en L, varilla hexagonal con codo curvo. Origen en la punta del brazo largo (+Y, 70 mm); brazo corto hacia +X',
    build: () => allenKey(),
  }),
  define({
    id: 'lib:ikea-121030', category: 'tool', ikeaCode: '121030',
    description: 'Mango para la llave Allen (plástico negro): pieza hueca de 110 mm a lo largo de X, con ventanas pasantes arriba y abajo por las que se ve la llave; el brazo largo va dentro y el corto asoma por la ventana del extremo. Centrado',
    build: () => {
      const L = 0.11, W = 0.0156, H = 0.011, t = 0.0022, wall = 0.0034;
      const wins: [number, number][] = [[-0.049, 0.006], [0.049, 0.006], ...Array.from({ length: 6 }, (_, i) => [-0.0375 + i * 0.015, 0.0105] as [number, number])];
      // tapa con ventanas recortadas de verdad (huecas)
      const plate = () => {
        const s = new THREE.Shape([new THREE.Vector2(-L / 2, -W / 2), new THREE.Vector2(L / 2, -W / 2), new THREE.Vector2(L / 2, W / 2), new THREE.Vector2(-L / 2, W / 2)]);
        for (const [x, w] of wins) s.holes.push(new THREE.Path([new THREE.Vector2(x - w / 2, -0.0034), new THREE.Vector2(x - w / 2, 0.0034), new THREE.Vector2(x + w / 2, 0.0034), new THREE.Vector2(x + w / 2, -0.0034)]));
        return new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false }).rotateX(-Math.PI / 2);
      };
      const g = new THREE.Group();
      g.add(styledMesh(plate().translate(0, H / 2 - t, 0), { tone: 'black', edges: 30 }));
      g.add(styledMesh(plate().translate(0, -H / 2, 0), { tone: 'black', edges: 30 }));
      for (const z of [-1, 1]) g.add(styledMesh(new THREE.BoxGeometry(L, H - 2 * t, wall).translate(0, 0, z * (W / 2 - wall / 2)), { tone: 'black', edges: 30 }));
      for (const x of [-1, 1]) g.add(styledMesh(new THREE.BoxGeometry(0.003, H, W).translate(x * (L / 2 - 0.0015), 0, 0), { tone: 'black', edges: 30 }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-153548', category: 'hardware', ikeaCode: '153548',
    description: 'Regleta blanca con dos pivotes (tapa/deslizador del canto): 60 mm a lo largo de X; barra hacia −Y, pivotes hacia +Y',
    build: () => {
      const s = new THREE.Shape(), L = 0.027, r = 0.008;
      s.moveTo(-L, -r); s.lineTo(L, -r); s.absarc(L, 0, r, -Math.PI / 2, Math.PI / 2, false); s.lineTo(-L, r); s.absarc(-L, 0, r, Math.PI / 2, Math.PI * 1.5, false);
      // losa con los cantos redondeados, como en el dibujo
      const geo = new THREE.ExtrudeGeometry(s, { depth: 0.0048, bevelEnabled: true, bevelSize: 0.0007, bevelThickness: 0.0006, bevelSegments: 2 }).rotateX(Math.PI / 2).translate(0, -0.0006, 0);
      const g = styledMesh(geo, { tone: 'body', edges: 40 });
      for (const x of [-0.018, 0.018]) { const p = styledMesh(cyl(0.003, 0, 0.009, 12), { tone: 'body', outline: false }); p.position.x = x; g.add(p); }
      return g;
    },
    holes: () => [-0.018, 0.018].map(x => ({ at: [x, -0.001, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len: 0.011, r: 0.003 })),
  }),
  define({
    id: 'lib:screwdriver-flat', category: 'tool', ikeaCode: null,
    description: 'Destornillador plano (no incluido). Origen en la punta, mango hacia +Y',
    build: () => {
      const g = new THREE.Group();
      // herramienta externa (no viene en la caja): gris, para que contraste con las piezas blancas
      g.add(styledMesh(new THREE.BoxGeometry(0.0055, 0.006, 0.0012).translate(0, 0.003, 0), { tone: 'dark', outline: false }));
      g.add(styledMesh(cyl(0.0025, 0.005, 0.085, 12), { tone: 'dark' }));
      g.add(styledMesh(lathe([[0, 0.085], [0.009, 0.085], [0.012, 0.1], [0.012, 0.17], [0.009, 0.178], [0, 0.178]], 24), { tone: 'tool', edges: 40 }));
      return g;
    },
  }),
];
