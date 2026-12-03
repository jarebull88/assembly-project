/**
 * Herrajes de la estructura inferior KALLAX (manual AA-2703663-1, páginas 12 y 13),
 * modelados a partir de los dibujos. Mismas convenciones que el resto: eje principal en
 * +Y y origen en el punto que queda enrasado con la superficie donde se monta.
 */
import * as THREE from 'three';
import { styledMesh, type Tone } from '../../src/engine/style';
import { define } from '../types';
import { box, lathe, screwThread, starMark, V2 } from '../shapes';

const ext = (s: THREE.Shape, y0: number, y1: number, curve = 32) =>
  new THREE.ExtrudeGeometry(s, { depth: y1 - y0, bevelEnabled: false, curveSegments: curve }).rotateX(-Math.PI / 2).translate(0, y0, 0);
const circleShape = (r: number) => new THREE.Shape().absarc(0, 0, r, 0, Math.PI * 2, false);
const circle = (r: number) => new THREE.Path().absarc(0, 0, r, 0, Math.PI * 2, true);

/* ---------- escuadra 10081882 (medidas compartidas con el producto) ---------- */
// Vista montada en el extremo de una KALLAX en horizontal. Origen en el centro del agujero del ala
// vertical, en la cara que apoya en el mueble (x = 0); el ala queda en x de 0 a +T (fuera) y baja
// hasta el canto inferior del mueble (y = −0,019); desde ahí la chapa entra bajo el mueble (−X),
// baja 6 mm en un escalón con el agujero roscado (centro en x = −0,024) y vuelve a subir.
export const ZB = { T: 0.002, bottom: -0.019, dip: 0.006, hole: -0.024, w: 0.026 };

function zBracket(tone: Tone) {
  const { T, bottom, dip, hole, w } = ZB;
  const g = new THREE.Group();
  const add = (geo: THREE.BufferGeometry) => g.add(styledMesh(geo, { tone, edges: 30 }));
  // ala vertical (perfil en YZ, extruido en X) con el agujero del tornillo de unión
  const fl = new THREE.Shape([V2(-w / 2, bottom - T), V2(w / 2, bottom - T), V2(w / 2, 0.006), V2(w / 4, 0.014), V2(-w / 4, 0.014), V2(-w / 2, 0.006)]);
  fl.holes.push(new THREE.Path().absarc(0, 0, 0.0034, 0, Math.PI * 2, true));
  add(new THREE.ExtrudeGeometry(fl, { depth: T, bevelEnabled: false, curveSegments: 20 }).rotateY(Math.PI / 2));
  // chapa bajo el mueble, escalón con agujero y pestaña final
  const y0 = bottom - T, x1 = hole + 0.012, x2 = hole - 0.012;
  add(box(T - x1, T, w, (T + x1) / 2, bottom - T / 2, 0));
  for (const x of [x1, x2]) add(box(T, dip, w, x + (x === x1 ? -T / 2 : T / 2), y0 - dip / 2 + T / 2, 0));
  const floor = new THREE.Shape([V2(x2, -w / 2), V2(x1, -w / 2), V2(x1, w / 2), V2(x2, w / 2)]);
  floor.holes.push(new THREE.Path().absarc(hole, 0, 0.0026, 0, Math.PI * 2, true));
  add(new THREE.ExtrudeGeometry(floor, { depth: T, bevelEnabled: false, curveSegments: 20 }).rotateX(Math.PI / 2).translate(0, y0 - dip + T, 0));
  add(box(0.01, T, w, x2 - 0.005, bottom - T / 2, 0));
  return g;
}

/* ---------- taco 10082310 ---------- */
const PUCK = { r: 0.02, h: 0.016, recess: 0.008 };
/** contorno del hueco de abajo: círculo con cuatro muescas (encaja en la cabeza del perno 157732) */
function recessShape(r: number) {
  const p = new THREE.Path(), n = 4, seg = 64;
  for (let i = 0; i <= seg; i++) {
    const a = (i / seg) * Math.PI * 2, k = ((a / (Math.PI * 2 / n)) % 1 + 1) % 1;
    const rr = k > 0.4 && k < 0.6 ? r * 1.22 : r;
    const x = Math.cos(a) * rr, y = Math.sin(a) * rr;
    if (i) p.lineTo(x, y); else p.moveTo(x, y);
  }
  return p;
}

export const kallaxFrame = [
  define({
    id: 'lib:ikea-157732', category: 'hardware', ikeaCode: '157732',
    description: 'Perno nivelador de cabeza hexagonal (variante 131399): se enrosca en la parte de arriba de cada pata y la KALLAX apoya en las cabezas. Origen en la cara de la pata; la cabeza queda de 4 a 12 mm por encima y la rosca baja 26 mm (−Y)',
    build: () => {
      const g = new THREE.Group();
      const hex = new THREE.CylinderGeometry(0.0074, 0.0074, 0.008, 6).translate(0, 0.008, 0);
      g.add(styledMesh(hex, { tone: 'metal', edges: 30 }));
      g.add(styledMesh(lathe([[0, 0.012], [0.0062, 0.012], [0.0068, 0.0116], [0, 0.0116]], 24), { tone: 'metal', outline: false, edges: false }));
      g.add(screwThread(0.0033, 0.004, -0.026, 0.004, 0.00125, 'metal', 0.001));
      return g;
    },
    holes: () => [{ at: [0, -0.026, 0], dir: [0, 1, 0], len: 0.027, r: 0.004 }],
  }),
  define({
    id: 'lib:ikea-10082290', category: 'hardware', ikeaCode: '10082290',
    description: 'Tornillo corto de cabeza avellanada con huella de estrella y rosca métrica, 10 mm (une el taco 10082310 a la escuadra 10081882). Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [0.0045, 0], [0.0045, -0.0004], [0.002, -0.003], [0, -0.003]], 32), { tone: 'metal', edges: 40 });
      g.add(screwThread(0.0017, 0.0021, -0.0105, -0.0028, 0.0008, 'metal', 0.0006));
      g.add(starMark(0.0022, 0.0002));
      return g;
    },
    holes: () => [{ at: [0, -0.0105, 0], dir: [0, 1, 0], len: 0.011, r: 0.0021 }],
  }),
  define({
    id: 'lib:ikea-116654', category: 'hardware', ikeaCode: '116654',
    description: 'Tornillo de cabeza alomada ancha con huella de estrella y rosca métrica, 12 mm: une la escuadra de cada esquina con la pata. Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, 0], [0.0052, 0], [0.0052, 0.0012], [0.0046, 0.0028], [0.003, 0.0036], [0, 0.0037]], 32), { tone: 'metal', edges: 40 }));
      g.add(starMark(0.0024, 0.0038));
      g.add(screwThread(0.0024, 0.003, -0.012, 0, 0.001, 'metal', 0.0008));
      return g;
    },
    holes: () => [{ at: [0, -0.012, 0], dir: [0, 1, 0], len: 0.0125, r: 0.003 }],
  }),
  define({
    id: 'lib:ikea-10081882', category: 'hardware', ikeaCode: '10081882',
    description: 'Escuadra metálica en Z (variantes 10081773, 10172380) para apoyar una KALLAX en horizontal: ala vertical que se atornilla al extremo del mueble con el tornillo de unión y chapa que entra bajo el mueble con un escalón donde se atornilla el taco 10082310. Origen en el agujero del ala, en la cara que apoya; ala hacia +X, chapa hacia −X',
    build: (_p, c) => zBracket(c.tone ?? 'metal'),
  }),
  define({
    id: 'lib:ikea-10082310', category: 'hardware', ikeaCode: '10082310',
    description: 'Taco redondo de plástico Ø40 × 16 mm con una ranura alrededor: en la cara de abajo, un hueco con cuatro muescas que asienta en la cabeza del perno nivelador; en el centro, el agujero del tornillo. Origen en la cara de arriba, cuerpo hacia −Y',
    build: (_p, c) => {
      const tone = c.tone ?? 'body', { r, h, recess } = PUCK;
      const g = new THREE.Group();
      // parte de arriba maciza con el agujero, ranura y parte de abajo con el hueco
      const top = circleShape(r); top.holes.push(circle(0.0028));
      g.add(styledMesh(ext(top, -h + recess, 0), { tone, edges: 40 }));
      const ringS = circleShape(r); ringS.holes.push(recessShape(0.0105));
      g.add(styledMesh(ext(ringS, -h, -h + recess - 0.0035, 64), { tone, edges: 40 }));
      g.add(styledMesh(ext((() => { const s = circleShape(r * 0.93); s.holes.push(recessShape(0.0105)); return s; })(), -h + recess - 0.0035, -h + recess, 64), { tone, edges: 40 }));
      g.add(styledMesh(lathe([[0.0028, -h + recess], [0.0052, -h + recess], [0.0028, -h + recess + 0.0025]], 24).rotateX(Math.PI).translate(0, 2 * (-h + recess) + 0.0025, 0), { tone, outline: false, edges: false }));
      // canto redondeado de arriba
      g.add(styledMesh(lathe([[r - 0.0015, 0], [r, -0.0015], [r, -0.0016], [r - 0.0015, -0.0001]], 48), { tone, outline: false, edges: false }));
      return g;
    },
  }),
  define({
    id: 'lib:frame-corner-brace', category: 'hardware', ikeaCode: null,
    description: 'Escuadra triangular metálica de una esquina de bastidor (viene puesta): dos alas horizontales y la placa vertical en diagonal con un agujero, por donde un tornillo entra en la esquina de la pata. Origen en la esquina interior que forman los dos travesaños; brazos de 50 mm hacia −X y −Z, alto 30 mm centrado',
    build: (_p, c) => {
      const tone: Tone = c.tone ?? 'metal', L = 0.05, h = 0.03, T = 0.0015;
      const g = new THREE.Group();
      const tri = new THREE.Shape([V2(0, 0), V2(0, -L), V2(-L, 0)]);      // en (x, z)
      for (const y of [h / 2 - T, -h / 2]) {
        const geo = new THREE.ExtrudeGeometry(tri, { depth: T, bevelEnabled: false }).rotateX(Math.PI / 2).translate(0, y + T, 0);
        g.add(styledMesh(geo, { tone, edges: 30 }));
      }
      const len = L * Math.SQRT2;
      const pl = new THREE.Shape([V2(-len / 2, -h / 2), V2(len / 2, -h / 2), V2(len / 2, h / 2), V2(-len / 2, h / 2)]);
      pl.holes.push(new THREE.Path().absarc(0, 0, 0.0032, 0, Math.PI * 2, true));
      const plate = new THREE.ExtrudeGeometry(pl, { depth: T, bevelEnabled: false, curveSegments: 20 })
        .rotateY(Math.PI / 4).translate(-L / 2, 0, -L / 2);
      g.add(styledMesh(plate, { tone, edges: 30 }));
      return g;
    },
  }),
];
