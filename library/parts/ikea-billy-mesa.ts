/**
 * Herrajes de la BILLY con mesa plegable (manual AA-2568861-4, páginas 7–9) que no estaban en la biblioteca.
 * Convención: eje principal en +Y; el origen es el punto enrasado con la superficie donde se monta la pieza.
 * Hechos desde los dibujos del manual (sin fotos): ruedas, bisagra, placas con rodillo y el brazo con rueda
 * giratoria son aproximados; la forma que importa para el montaje (por dónde se atornillan y hacia dónde
 * queda la rueda o el rodillo) sí es la del dibujo.
 */
import * as THREE from 'three';
import { styledMesh, type Tone } from '../../src/engine/style';
import { define } from '../types';
import { box, crossSlot, cyl, decalMark, hexHole, lathe, screwThread, topMark } from '../shapes';
import { camLock, camLockHoles } from './ikea-hardware';
import { spiralDowel } from './ikea-billy';

const mm = 0.001;

/** chapa de forma `s` (en XY) con grosor t hacia +Z */
const plate = (s: THREE.Shape, t: number) => new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false, curveSegments: 12 });
const rect = (x0: number, y0: number, x1: number, y1: number) =>
  new THREE.Shape([new THREE.Vector2(x0, y0), new THREE.Vector2(x1, y0), new THREE.Vector2(x1, y1), new THREE.Vector2(x0, y1)]);
const hole = (x: number, y: number, r: number) => new THREE.Path().absarc(x, y, r, 0, Math.PI * 2, true);

/** rueda con el eje en X, centrada en el origen: banda de rodadura redondeada y buje metálico */
function wheel(r: number, w: number, tone: Tone = 'black') {
  const g = styledMesh(lathe([[0, -w / 2], [r * 0.9, -w / 2], [r, -w / 4], [r, w / 4], [r * 0.9, w / 2], [0, w / 2]], 36).rotateZ(Math.PI / 2), { tone, edges: 30 });
  g.add(styledMesh(cyl(r * 0.35, -w / 2 - 0.0008, w / 2 + 0.0008, 20).rotateZ(Math.PI / 2), { tone: 'metal', edges: 40 }));
  return g;
}

/** cabeza plana ancha con hueco hexagonal, origen bajo la cabeza */
function flatHead(r: number, h: number, hex: number) {
  const g = styledMesh(lathe([[0, 0], [r, 0], [r, h * 0.55], [r * 0.9, h], [0, h]], 36), { tone: 'metal', edges: 40 });
  g.add(topMark(hexHole(hex), h + 0.0002));
  return g;
}

export const billyMesa = [
  define({
    id: 'lib:ikea-100358', category: 'hardware', ikeaCode: '100358',
    description: 'Tornillo de madera de cabeza avellanada Ø8 con huella de estrella y rosca gruesa, 15 mm (ruedas, bisagras, placas y escuadras de la BILLY con mesa). Origen en la cara de la cabeza (enrasada), vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [4 * mm, 0], [4 * mm, -0.5 * mm], [1.9 * mm, -2.6 * mm], [0, -2.6 * mm]], 28), { tone: 'metal', edges: 40 });
      g.add(crossSlot(0.0045, 0.0009));
      g.add(screwThread(1.4 * mm, 2.1 * mm, -15 * mm, -2.6 * mm, 1.8 * mm, 'metal', 3 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.015, 0], dir: [0, 1, 0], len: 0.015, r: 0.0018 }],
  }),
  define({
    id: 'lib:ikea-119253', category: 'hardware', ikeaCode: '119253',
    description: 'Excéntrica Ø15 de la BILLY con mesa (mismo cuerpo que la 119081: tapa con ranura para destornillador plano y ventana lateral para la cabeza del perno 118331). Origen en la cara de la tapa, cuerpo hacia −Y',
    build: () => camLock('slot'),
    holes: () => camLockHoles(),
  }),
  define({
    id: 'lib:ikea-101343', category: 'hardware', ikeaCode: '101343',
    description: 'Espiga de madera corta Ø6 × 20 mm con estrías en hélice (la del travesaño de las ruedas; el manual avisa de no confundirla con la 101351). Origen en el centro, eje Y',
    build: () => spiralDowel(3 * mm, 20 * mm),
    holes: () => [{ at: [0, -0.01, 0], dir: [0, 1, 0], len: 0.02, r: 0.003 }],
  }),
  define({
    id: 'lib:ikea-120925', category: 'hardware', ikeaCode: '120925',
    description: 'Tornillo de rosca métrica M6 × 12 mm con cabeza plana ancha Ø14 y hueco hexagonal (se aprieta con la llave Allen 100092; sujeta las ruedas con freno). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = flatHead(7 * mm, 2.4 * mm, 2.2 * mm);
      g.add(screwThread(2.6 * mm, 3 * mm, -12 * mm, 0, 1 * mm, 'metal', 1 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.012, 0], dir: [0, 1, 0], len: 0.012, r: 0.003 }],
  }),
  define({
    id: 'lib:ikea-10081198', category: 'hardware', ikeaCode: '10081198',
    description: 'Bisagra plana de acero de dos alas de 50 × 38 mm con cuatro agujeros avellanados cada una y nudillo de Ø8 (une los dos tableros de la mesa por debajo). Origen en el eje del nudillo (a lo largo de X); las alas, abiertas en plano, hacia +Z (delantera) y −Z (trasera) con la cara de apoyo en y = +4 mm. leaf: 0 las dos alas, 1 solo la delantera con el nudillo, 2 solo la trasera (para que cada ala viaje con su tablero al plegar)',
    defaults: { leaf: 0 },
    build: p => {
      const g = new THREE.Group(), t = 1.5 * mm, L = 25 * mm, d0 = 4 * mm, d1 = 42 * mm;
      const holes: [number, number][] = [[-16 * mm, 14 * mm], [16 * mm, 14 * mm], [-9 * mm, 32 * mm], [9 * mm, 32 * mm]];
      for (const sz of [1, -1]) {
        if ((p.leaf === 1 && sz < 0) || (p.leaf === 2 && sz > 0)) continue;
        // ala en XY (y = distancia al eje) que después se tumba sobre el plano XZ
        // (y de la forma = −z después de tumbarla: la delantera se dibuja en y negativa)
        const s = sz < 0 ? rect(-L, d0, L, d1) : rect(-L, -d1, L, -d0);
        for (const [x, y] of holes) s.holes.push(hole(x, -sz * y, 2.2 * mm));
        const leaf = plate(s, t).rotateX(-Math.PI / 2).translate(0, 4 * mm - t, 0);
        g.add(styledMesh(leaf, { tone: 'metal', edges: 30 }));
      }
      if (p.leaf !== 2) {
        // nudillo: cinco cilindros seguidos, con una raya entre cada uno
        for (let i = 0; i < 5; i++) {
          const x0 = -L + (i * 2 * L) / 5, x1 = x0 + (2 * L) / 5 - 0.4 * mm;
          g.add(styledMesh(cyl(4 * mm, x0, x1, 20).rotateZ(-Math.PI / 2), { tone: 'metal', edges: 40 }));
        }
      }
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10118206', category: 'hardware', ikeaCode: '10118206',
    description: 'Rueda fija trasera del módulo: soporte de chapa vertical con ventana triangular, una pestaña doblada arriba con agujero (tornillo hacia arriba, a la balda de abajo) y un agujero en la chapa (tornillo al lateral), y rueda de Ø40 con radios. Origen arriba, en la cara de la chapa que apoya en el lateral (plano YZ): la chapa y la rueda quedan hacia +X y la rueda abajo',
    build: () => {
      const g = new THREE.Group(), t = 2 * mm;
      // chapa vertical (en el plano YZ) con la ventana triangular
      const s = new THREE.Shape([new THREE.Vector2(-18 * mm, 0), new THREE.Vector2(18 * mm, 0), new THREE.Vector2(18 * mm, -26 * mm),
        new THREE.Vector2(7 * mm, -66 * mm), new THREE.Vector2(-7 * mm, -66 * mm), new THREE.Vector2(-18 * mm, -26 * mm)]);
      s.holes.push(new THREE.Path([new THREE.Vector2(-9 * mm, -16 * mm), new THREE.Vector2(9 * mm, -16 * mm), new THREE.Vector2(0, -40 * mm)]));
      s.holes.push(hole(10 * mm, -8 * mm, 2.2 * mm));
      g.add(styledMesh(plate(s, t).rotateY(Math.PI / 2), { tone: 'metal', edges: 30 }));
      // pestaña de arriba, horizontal hacia +X, con su agujero
      const tab = rect(-12 * mm, 0, 12 * mm, 22 * mm); tab.holes.push(hole(0, 13 * mm, 2.2 * mm));
      g.add(styledMesh(plate(tab, t).rotateX(-Math.PI / 2).rotateY(-Math.PI / 2).translate(0, -t, 0), { tone: 'metal', edges: 30 }));
      const w = wheel(20 * mm, 14 * mm, 'black'); w.position.set(t + 8 * mm, -61 * mm, 0); g.add(w);
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10117892', category: 'hardware', ikeaCode: '10117892',
    description: 'Rueda delantera con freno: placa vertical con dos agujeros (dos tornillos 120925 al travesaño), horquilla con tirantes en diagonal, rueda de Ø44 y pedal de freno delante. Origen en el centro de la cara de la placa que apoya en el travesaño (plano XY); la rueda queda delante (+Z) y abajo',
    build: () => {
      const g = new THREE.Group(), t = 2 * mm, cy = -33.5 * mm, cz = 24 * mm, R = 22 * mm, W = 18 * mm;
      const s = rect(-13 * mm, -22 * mm, 13 * mm, 20 * mm);
      s.holes.push(hole(0, 9 * mm, 3.2 * mm), hole(0, -9 * mm, 3.2 * mm));
      g.add(styledMesh(plate(s, t), { tone: 'metal', edges: 30 }));
      // horquilla: dos chapas laterales de la placa al eje
      for (const sx of [-1, 1]) {
        const f = new THREE.Shape([new THREE.Vector2(0, -6 * mm), new THREE.Vector2(0, -22 * mm), new THREE.Vector2(cz + 6 * mm, cy - 4 * mm), new THREE.Vector2(cz + 6 * mm, cy + 6 * mm)]);
        f.holes.push(hole(cz, cy, 2.5 * mm));
        const geo = plate(f, t).rotateY(-Math.PI / 2).translate(sx * (W / 2 + 2 * mm) + (sx > 0 ? t : 0), 0, 0);
        g.add(styledMesh(geo, { tone: 'metal', edges: 30 }));
      }
      const w = wheel(R, W, 'black'); w.position.set(0, cy, cz); g.add(w);
      // pedal de freno delante de la rueda
      g.add(styledMesh(box(30 * mm, 5 * mm, 12 * mm, 0, cy - 8 * mm, cz + R + 6 * mm), { tone: 'black', edges: 30 }));
      g.add(styledMesh(box(4 * mm, 4 * mm, 14 * mm, 0, cy - 4 * mm, cz + R - 2 * mm), { tone: 'black', edges: 30 }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10121019', category: 'hardware', ikeaCode: '10121019',
    description: 'Placa de la mesa con rodillo: chapa de 50 × 40 mm con cuatro agujeros avellanados que se atornilla bajo el tablero trasero de la mesa, con una aleta que baja por el canto y un rodillo de Ø22 hacia fuera que corre por la guía curva del lateral de la librería. Origen en el centro de la cara de arriba (contra el tablero); la aleta y el rodillo hacia +X',
    build: () => {
      const g = new THREE.Group(), t = 2 * mm;
      const s = rect(-25 * mm, -20 * mm, 25 * mm, 20 * mm);
      for (const x of [-15, 12]) for (const y of [-12, 12]) s.holes.push(hole(x * mm, y * mm, 2.2 * mm));
      g.add(styledMesh(plate(s, t).rotateX(-Math.PI / 2).translate(0, -t, 0), { tone: 'metal', edges: 30 }));
      // aleta vertical en el canto (+X) con el extremo de abajo redondeado
      const a = new THREE.Shape();
      a.moveTo(-14 * mm, 0); a.lineTo(14 * mm, 0); a.lineTo(14 * mm, -18 * mm); a.absarc(0, -18 * mm, 14 * mm, 0, -Math.PI, true); a.lineTo(-14 * mm, 0);
      a.holes.push(hole(0, -18 * mm, 3 * mm));
      g.add(styledMesh(plate(a, t).rotateY(Math.PI / 2).translate(25 * mm, 0, 0), { tone: 'metal', edges: 30 }));
      const w = wheel(11 * mm, 12 * mm, 'black'); w.position.set(25 * mm + t + 7 * mm, -18 * mm, 0); g.add(w);
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10121345', category: 'hardware', ikeaCode: '10121345',
    description: 'Brazo con rueda giratoria: soporte en U con placa de cuatro agujeros (se atornilla a la cara de atrás del travesaño de las ruedas), articulación con tornillo hexagonal, brazo plano hacia atrás y, al final, una rueda giratoria de Ø36 que apoya en el suelo bajo la parte de atrás del módulo. Origen en el centro de la placa (plano XY), el brazo hacia −Z. len: largo del brazo; drop: altura del origen sobre el suelo',
    defaults: { len: 0.2, drop: 0.0555 },
    build: p => {
      const g = new THREE.Group(), t = 2 * mm, len = p.len as number, drop = p.drop as number;
      const s = rect(-20 * mm, -18 * mm, 20 * mm, 18 * mm);
      for (const x of [-13, 13]) for (const y of [-11, 11]) s.holes.push(hole(x * mm, y * mm, 2.2 * mm));
      g.add(styledMesh(plate(s, t).translate(0, 0, -t), { tone: 'metal', edges: 30 }));
      // laterales de la U
      for (const sx of [-1, 1]) g.add(styledMesh(box(t, 30 * mm, 22 * mm, sx * 13 * mm, 0, -t - 11 * mm), { tone: 'metal', edges: 30 }));
      // articulación con el tornillo hexagonal
      const piv = styledMesh(cyl(6 * mm, -12 * mm, 12 * mm, 24).rotateZ(-Math.PI / 2), { tone: 'metal', edges: 40 });
      piv.position.set(0, -4 * mm, -14 * mm); g.add(piv);
      const hx = decalMark(hexHole(2.5 * mm).rotateY(Math.PI / 2)); hx.position.set(12.3 * mm, -4 * mm, -14 * mm); g.add(hx);
      // brazo plano hacia atrás con la ranura dibujada
      g.add(styledMesh(box(14 * mm, 6 * mm, len, 0, -4 * mm, -14 * mm - len / 2), { tone: 'metal', edges: 30 }));
      g.add(decalMark(new THREE.PlaneGeometry(4 * mm, len - 40 * mm).rotateX(-Math.PI / 2).translate(0, -0.9 * mm, -14 * mm - len / 2)));
      // rueda giratoria: plato, eje vertical, horquilla y rueda
      const ze = -14 * mm - len, R = 18 * mm;
      g.add(styledMesh(cyl(9 * mm, -11 * mm, -7 * mm, 24).translate(0, 0, ze), { tone: 'metal', edges: 40 }));
      const fy0 = -drop + R, fz = ze - 8 * mm;
      g.add(styledMesh(box(22 * mm, 3 * mm, 22 * mm, 0, -12.5 * mm, ze - 4 * mm), { tone: 'black', edges: 30 }));
      for (const sx of [-1, 1]) g.add(styledMesh(box(2.5 * mm, -12 * mm - fy0, 12 * mm, sx * 9.5 * mm, (-14 * mm + fy0) / 2, fz), { tone: 'black', edges: 30 }));
      const w = wheel(R, 14 * mm, 'black'); w.position.set(0, fy0, fz); g.add(w);
      return g;
    },
  }),
];
