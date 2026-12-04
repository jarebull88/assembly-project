/**
 * Herrajes IKEA identificados por el código impreso en los manuales.
 * Verificados en el manual AA-2550268-2 (RAGGBERG), página 3.
 * Convención: eje principal en +Y; el origen es el punto que queda
 * enrasado con la superficie de la pieza donde se monta.
 * `holes`: agujeros que dejan en las tablas (el motor los dibuja solo).
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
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

/** excéntrica Ø15 × 12 mm (106720 y 119250): tapa con huella, pared con abertura lateral y labio en C; origen en la tapa, cuerpo hacia −Y */
export function camLock() {
  const R = 0.0075;
  const cArc = (rOut: number, rIn: number, open: number) => {      // anillo en C con la abertura centrada en +X
    const s = new THREE.Shape();
    s.moveTo(Math.cos(open) * rOut, Math.sin(open) * rOut);
    s.absarc(0, 0, rOut, open, Math.PI * 2 - open, false);
    s.lineTo(Math.cos(open) * rIn, -Math.sin(open) * rIn);
    s.absarc(0, 0, rIn, -open, open, true);
    s.lineTo(Math.cos(open) * rOut, Math.sin(open) * rOut);
    return s;
  };
  const ext = (shape: THREE.Shape, y0: number, y1: number) => new THREE.ExtrudeGeometry(shape, { depth: y1 - y0, bevelEnabled: false, curveSegments: 28 }).rotateX(Math.PI / 2).translate(0, y1, 0);
  const g = styledMesh(lathe([[0, -0.0046], [R, -0.0046], [R, -0.0004], [R - 0.0004, 0], [0, 0]], 40), { tone: 'metal', edges: 40 });   // tapa maciza
  g.add(styledMesh(ext(cArc(R, R - 0.0011, 0.95), -0.0102, -0.0046), { tone: 'metal', edges: 35 }));                                    // pared con la abertura
  g.add(styledMesh(ext(cArc(R, 0.0033, 0.62), -0.012, -0.0102), { tone: 'metal', edges: 35 }));                                         // labio inferior en C
  g.add(styledMesh(cyl(0.0024, -0.0102, -0.0046, 20), { tone: 'dark', outline: false }));                                                 // rampa interior (se ve por la abertura)
  // huella: cruz + brazo curvo hasta el borde, y flecha en el borde
  const bar = (w: number, h: number, x: number, z: number) => { const m = topMark(new THREE.PlaneGeometry(w, h), 0.0002); m.position.x = x; m.position.z = z; g.add(m); };
  bar(0.0072, 0.0018, -0.0006, 0); bar(0.0018, 0.0072, -0.0006, 0);
  const hook = new THREE.Shape(); hook.absarc(0.0016, 0.0016, 0.0042, -Math.PI / 2, 0.25, false); hook.absarc(0.0016, 0.0016, 0.0026, 0.25, -Math.PI / 2, true);
  g.add(topMark(new THREE.ShapeGeometry(hook, 16), 0.0002));
  const arrow = new THREE.Shape([new THREE.Vector2(-0.0066, 0.0016), new THREE.Vector2(-0.0058, 0.0025), new THREE.Vector2(-0.0058, 0.0007)]);
  g.add(topMark(new THREE.ShapeGeometry(arrow), 0.0002));
  // ventanita con remache en la tapa, del lado opuesto a la abertura
  const win = styledMesh(new THREE.PlaneGeometry(0.0024, 0.0026), { tone: 'dark', outline: false, edges: false, shadow: false, decal: true });
  win.position.set(-R - 0.0001, -0.0024, 0); win.rotation.y = -Math.PI / 2; g.add(win);
  return g;
}
export const camLockHoles = () => [{ at: [0, -0.0125, 0] as [number, number, number], dir: [0, 1, 0] as [number, number, number], len: 0.0128, r: 0.0075 }];

export const ikeaHardware = [
  define({
    id: 'lib:ikea-101345', category: 'hardware', ikeaCode: '101345',
    description: 'Espiga de madera estriada Ø8 × 30 mm. Origen en el centro, eje Y',
    build: () => dowel(),
    holes: () => dowelHoles(),
  }),
  define({
    id: 'lib:ikea-118331', category: 'hardware', ikeaCode: '118331',
    description: 'Perno para excéntrica (proporciones medidas en foto): rosca gruesa de madera con punta lisa (−Y), valona metálica fina, cuello, manguito de plástico gris de paneles planos con nervios finos, cuello largo y cabeza cilíndrica plana con huella de estrella. Centro de la cabeza a 34 mm (+Y)',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, -0.0119], [0.0017, -0.0119], [0.0019, -0.0115], [0.0019, -0.0094], [0, -0.0094]], 24), { tone: 'metal', edges: 40 })); // punta lisa
      g.add(screwThread(0.0024, 0.0042, -0.0095, -0.0008, 0.0018, 'metal', 0.0012));                  // rosca gruesa
      g.add(styledMesh(lathe([[0, -0.0008], [0.0024, -0.0008], [0.0026, 0], [0.0045, 0], [0.0045, 0.001], [0.0018, 0.0012],
        [0.0018, 0.0034], [0, 0.0034]], 32), { tone: 'metal', edges: 40 }));                          // valona y cuello corto
      g.add(facetedSleeve(0.0053, 0.0034, 0.0277, 4, 'dark', 0.78));                                  // manguito de plástico
      g.add(styledMesh(cyl(0.00155, 0.0277, 0.0333, 20), { tone: 'metal' }));                         // cuello largo
      g.add(styledMesh(lathe([[0, 0.0331], [0.0037, 0.0331], [0.0037, 0.0352], [0.0032, 0.0357], [0, 0.0357]], 32), { tone: 'metal', edges: 40 })); // cabeza plana
      g.add(starMark(0.0024, 0.03575));
      return g;
    },
    holes: () => [{ at: [0, -0.012, 0], dir: [0, 1, 0], len: 0.0123, r: 0.003 }, { at: [0, 0.0006, 0], dir: [0, 1, 0], len: 0.034, r: 0.0054 }],
  }),
  define({
    id: 'lib:ikea-106720', category: 'hardware', ikeaCode: '106720',
    description: 'Excéntrica Ø15 × 12 mm: tapa maciza con cruz, brazo curvo hasta el borde y flecha; debajo, pared fina con gran abertura lateral por donde entra la cabeza del perno y labio inferior en C. Origen en la cara de la tapa (enrasada), cuerpo hacia −Y',
    build: () => camLock(),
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
