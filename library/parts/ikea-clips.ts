/**
 * Conector de dos piezas que encajan una dentro de la otra a través de un taladro (10093081 y 10093082). Hechas desde los
 * dibujos del manual y fotos de Jorge. Convención: eje de inserción +Y; el origen es el plano de la superficie sobre la que
 * apoya la tapa (la tapa queda por encima, el cuerpo por debajo). La tapa es un semicírculo cuyo borde recto cae en z = 0 y
 * se curva hacia +z.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { boxUnion } from '../shapes';

const mm = 0.001;
const RC = 11 * mm;            // radio de la tapa
const TC = 2.5 * mm;           // grosor de la tapa
const LEN = 20 * mm;           // largo del cuerpo / de la espiga

/** extruye una forma plana (x, z) entre y0 e y1 */
function slab(shape: THREE.Shape, y0: number, y1: number) {
  return new THREE.ExtrudeGeometry(shape, { depth: y1 - y0, bevelEnabled: false, curveSegments: 28 }).rotateX(Math.PI / 2).translate(0, y1, 0);
}
/** semicírculo con el borde recto en z = 0; `notch` = radio de una muesca redonda en el borde recto */
function dShape(r: number, notch = 0) {
  const s = new THREE.Shape();
  s.moveTo(-r, 0);
  if (notch) { s.lineTo(-notch, 0); s.absarc(0, 0, notch, Math.PI, 0, true); }
  s.lineTo(r, 0); s.absarc(0, 0, r, 0, Math.PI, false);
  return s;
}
/** media corona (abierta por el lado recto) entre dos radios */
function halfRing(ro: number, ri: number) {
  const s = new THREE.Shape();
  s.moveTo(ro, 0); s.absarc(0, 0, ro, 0, Math.PI, false); s.lineTo(-ri, 0); s.absarc(0, 0, ri, Math.PI, 0, true); s.lineTo(ro, 0);
  return s;
}
const fullRing = (ro: number, ri: number) => { const s = dShape(ro); s.holes.push(new THREE.Path(dShape(ri).getPoints(28).reverse())); return s; };

/** peine de dientes: `n` listones de `w` de ancho y `gap` de hueco entre ellos, a lo largo de un eje */
const teeth = (n: number, w: number, gap: number, from: number) => Array.from({ length: n }, (_, i) => [from + i * (w + gap), from + i * (w + gap) + w] as [number, number]);

export const clips = [
  define({
    id: 'lib:ikea-10093081', category: 'hardware', ikeaCode: '10093081',
    description: 'Pieza hembra del conector de dos piezas (la que lleva la cremallera): tapa en semicírculo de Ø 22 mm y 2,5 mm de grueso con, pegado a su borde recto, un listón de dientes (por encima y detrás) y una tira de dientes que baja; el cuerpo es un vaso en media corona de 20 mm, abierto por abajo (por ahí entra la espiga de la 10093082) y por el lado recto (ventana). Origen en la superficie bajo la tapa, cuerpo hacia −Y, borde recto en z = 0',
    build: (_p, c) => {
      const tone = c.tone ?? 'body', g = new THREE.Group();
      const ro = RC - 0.6 * mm, wall = 1.3 * mm, ri = ro - wall;
      g.add(styledMesh(slab(dShape(RC), 0, TC), { tone, edges: 30 }));                           // tapa
      g.add(styledMesh(slab(fullRing(ro, ri), -6 * mm, 0), { tone, edges: 30 }));                // aro cerrado bajo la tapa
      g.add(styledMesh(slab(halfRing(ro, ri), -LEN, -6 * mm), { tone, edges: 30 }));             // vaso abierto por el lado recto
      // jambas de la ventana, en el lado recto
      const jam: [number, number, number, number, number, number][] = [];
      for (const sx of [-1, 1]) jam.push([sx > 0 ? ri : -ro, sx > 0 ? ro : -ri, -LEN, -6 * mm, -wall, 0]);
      g.add(styledMesh(boxUnion([...jam, [-ri, ri, -6 * mm, 0, -wall, 0]]), { tone, edges: 30 }));
      // listón de dientes por detrás del borde recto, a la altura de la tapa
      const bar: [number, number, number, number, number, number][] = [[-11 * mm, 11 * mm, 0, 3 * mm, -7 * mm, -wall]];
      for (const [a, b] of teeth(13, 0.9 * mm, 0.8 * mm, -10.7 * mm)) bar.push([a, b, 3 * mm, 3.7 * mm, -7 * mm, -wall]);
      // tira de dientes que baja por el extremo izquierdo
      bar.push([-11 * mm, -9 * mm, -17 * mm, 0, -4 * mm, -wall]);
      for (const [a, b] of teeth(9, 0.9 * mm, 0.8 * mm, -17 * mm)) bar.push([-11.7 * mm, -11 * mm, a, b, -4 * mm, -wall]);
      g.add(styledMesh(boxUnion(bar), { tone, edges: 30 }));
      return g;
    },
    holes: () => [{ at: [0, 0, 0.0045], dir: [0, -1, 0], len: LEN, r: 0.0095 }],
  }),
  define({
    id: 'lib:ikea-10093082', category: 'hardware', ikeaCode: '10093082',
    description: 'Pieza macho del conector de dos piezas: tapa en semicírculo de Ø 22 mm y 2,5 mm de grueso con una muesca redonda en el borde recto y, debajo, una espiga de 20 mm de sección rectangular con dos ranuras longitudinales (tres nervios) que entra en el vaso de la 10093081. Origen en la superficie bajo la tapa, espiga hacia −Y, borde recto en z = 0',
    build: (_p, c) => {
      const tone = c.tone ?? 'body', g = new THREE.Group();
      g.add(styledMesh(slab(dShape(RC, 1.3 * mm), 0, TC), { tone, edges: 30 }));
      const z0 = 1 * mm, z1 = 6.5 * mm, x = 5.5 * mm;
      g.add(styledMesh(boxUnion([
        [-x, -x + 2.3 * mm, -LEN, 0, z0, z1], [x - 2.3 * mm, x, -LEN, 0, z0, z1],        // nervios de los lados
        [-1.1 * mm, 1.1 * mm, -LEN, 0, z0, z1],                                            // nervio del medio
        [-x, x, -LEN, 0, z0, z0 + 2 * mm],                                                 // alma que los une, por el lado recto
      ]), { tone, edges: 30 }));
      return g;
    },
    holes: () => [{ at: [0, 0, 0.0038], dir: [0, -1, 0], len: LEN, r: 0.0075 }],
  }),
];
