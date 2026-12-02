/**
 * Herrajes de la estructura PAX (manual AA-2174072-9, página 6).
 * Cuando el manual lista varios códigos para una pieza (variantes), se usa el
 * primero como clave y los demás se anotan en la descripción.
 * Plástico en blanco salvo que se sepa otro color (se corrige cuando Jorge lo indique).
 */
import * as THREE from 'three';
import { styledMesh, type Tone } from '../../src/engine/style';
import { define, type LibEntry } from '../types';
import { hardware } from './hardware';
import { ikeaHardware } from './ikea-hardware';

const lathe = (pts: number[][], seg = 24) => new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), seg);
const cyl = (r: number, y0: number, y1: number, seg = 16) => new THREE.CylinderGeometry(r, r, y1 - y0, seg).translate(0, (y0 + y1) / 2, 0);
const box = (w: number, h: number, d: number, x = 0, y = 0, z = 0) => new THREE.BoxGeometry(w, h, d).translate(x, y, z);
const mark = (geo: THREE.BufferGeometry) => styledMesh(geo, { tone: 'dark', outline: false, edges: false, shadow: false, decal: true });
const thread = (g: THREE.Group, r: number, y0: number, y1: number, pitch: number, tone: Tone = 'dark') => {
  const ring = styledMesh(new THREE.TorusGeometry(r, r * 0.2, 5, 16).rotateX(Math.PI / 2), { tone, outline: false, edges: false });
  for (let y = y0 + pitch / 2; y < y1; y += pitch) { const c = ring.clone(); c.position.y = y; g.add(c); }
};
const from = (list: LibEntry[], id: string) => list.find(e => e.id === id)!;

export const pax = [
  define({
    id: 'lib:ikea-10108698', category: 'hardware', ikeaCode: '10108698',
    description: 'Pata regulable de PAX (se engancha en el lateral; tornillo de nivel abajo). Origen en el centro',
    build: () => {
      const g = styledMesh(box(0.03, 0.068, 0.036, 0, 0.004, 0));
      g.add(mark(new THREE.CircleGeometry(0.006, 16).rotateX(-Math.PI / 2).translate(0, 0.0382, 0)));
      g.add(styledMesh(cyl(0.011, -0.038, -0.03, 20), { tone: 'dark' }));
      for (const y of [-0.015, 0.02]) g.add(styledMesh(cyl(0.004, 0, 0.006, 10).rotateZ(Math.PI / 2).translate(-0.018, y, 0), { outline: false }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10042526', category: 'hardware', ikeaCode: '10042526',
    description: 'Clip para el zócalo trasero (se encaja en la pata)',
    build: () => {
      const g = styledMesh(box(0.004, 0.06, 0.03));
      g.add(styledMesh(box(0.02, 0.004, 0.03, 0.008, 0.028, 0), { outline: false }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10120505', category: 'hardware', ikeaCode: '10120505',
    description: 'Clip del zócalo delantero',
    build: () => {
      const g = styledMesh(box(0.004, 0.035, 0.03));
      g.add(styledMesh(box(0.016, 0.006, 0.03, 0.008, 0, 0), { outline: false }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10046278', category: 'hardware', ikeaCode: '10046278',
    description: 'Soporte en U para el fondo (se encaja en el agujero de la trasera)',
    build: () => {
      const s = new THREE.Shape();
      s.moveTo(-0.014, 0); s.lineTo(-0.014, 0.03); s.lineTo(0.014, 0.03); s.lineTo(0.014, 0); s.lineTo(0.011, 0); s.lineTo(0.011, 0.026); s.lineTo(-0.011, 0.026); s.lineTo(-0.011, 0); s.lineTo(-0.014, 0);
      return styledMesh(new THREE.ExtrudeGeometry(s, { depth: 0.02, bevelEnabled: false }).translate(0, -0.015, -0.01), { edges: 40 });
    },
  }),
  define({
    id: 'lib:ikea-10042612', category: 'hardware', ikeaCode: '10042612',
    description: 'Herraje de esquina superior L (izquierda). Variantes 10046271, 10046292',
    build: () => cornerFitting('L'),
  }),
  define({
    id: 'lib:ikea-10042625', category: 'hardware', ikeaCode: '10042625',
    description: 'Herraje de esquina superior R (derecha). Variantes 10046294, 10046295',
    build: () => cornerFitting('R'),
  }),
  define({
    id: 'lib:ikea-10042610', category: 'hardware', ikeaCode: '10042610',
    description: 'Tapa del herraje de esquina (encaja con un clic). Variantes 10046296, 10046297',
    build: () => {
      const s = new THREE.Shape();
      s.moveTo(-0.028, -0.035); s.lineTo(0.028, -0.035); s.lineTo(0.028, 0.025); s.quadraticCurveTo(0.028, 0.035, 0.018, 0.035); s.lineTo(-0.018, 0.035); s.quadraticCurveTo(-0.028, 0.035, -0.028, 0.025); s.lineTo(-0.028, -0.035);
      return styledMesh(new THREE.ExtrudeGeometry(s, { depth: 0.012, bevelEnabled: true, bevelSize: 0.003, bevelThickness: 0.003, bevelSegments: 2 }), { edges: 40 });
    },
  }),
  define({
    id: 'lib:ikea-10042543', category: 'hardware', ikeaCode: '10042543',
    description: 'Fijación delantera del tablero superior (pivote que gira y encaja). Variantes 10046300, 10046304',
    build: () => {
      const g = styledMesh(box(0.012, 0.03, 0.022, 0, -0.015, 0));
      g.add(styledMesh(box(0.024, 0.004, 0.022, 0.01, 0, 0), { outline: false }));
      g.add(styledMesh(cyl(0.004, 0.002, 0.012, 12), { outline: false }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10046275', category: 'hardware', ikeaCode: '10046275',
    description: 'Separador de pared roscado (máx. 22 mm). Origen en la valona, cuerpo hacia +Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0.004, 0], [0.012, 0], [0.012, 0.003], [0.008, 0.004], [0.008, 0.024], [0.006, 0.026], [0.004, 0.026], [0.004, 0]], 24), { edges: 40 }));
      thread(g, 0.0082, 0.004, 0.022, 0.0028, 'body');
      return g;
    },
  }),
  define({
    id: 'lib:ikea-100823', category: 'hardware', ikeaCode: '100823',
    description: 'Arandela para fijar a la pared',
    build: (p, c) => from(hardware, 'lib:washer').build({ ri: 0.0028, ro: 0.0095, t: 0.0012, ...p }, c),
  }),
  define({
    id: 'lib:ikea-101349', category: 'hardware', ikeaCode: '101349',
    description: 'Espiga para la parte superior de la pata',
    build: (p, c) => from(ikeaHardware, 'lib:ikea-101345').build(p, c),
  }),
  define({
    id: 'lib:ikea-100402', category: 'hardware', ikeaCode: '100402',
    description: 'Tornillo para unir dos estructuras (cabeza de estrella). Origen en la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, 0], [0.0045, 0], [0.0045, -0.002], [0.002, -0.0025], [0.002, -0.022], [0, -0.022]], 20), { tone: 'metal', edges: 40 }));
      thread(g, 0.0021, -0.022, -0.003, 0.0012);
      g.add(mark(new THREE.PlaneGeometry(0.005, 0.001).rotateX(-Math.PI / 2).translate(0, 0.0002, 0)));
      g.add(mark(new THREE.PlaneGeometry(0.001, 0.005).rotateX(-Math.PI / 2).translate(0, 0.0002, 0)));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-100644', category: 'hardware', ikeaCode: '100644',
    description: 'Casquillo roscado para unir dos estructuras. Origen en la cabeza, cuerpo hacia −Y',
    build: () => styledMesh(lathe([[0, 0], [0.006, 0], [0.006, -0.0015], [0.003, -0.002], [0.003, -0.032], [0, -0.032]], 20), { tone: 'metal', edges: 40 }),
  }),
  define({
    id: 'lib:ikea-10094315', category: 'tool', ikeaCode: '10094315',
    description: 'Llave Allen en L para nivelar las patas',
    build: (p, c) => from(ikeaHardware, 'lib:ikea-100092').build(p, c),
  }),
];

/** herraje de esquina: bloque con hueco roscado para el separador de pared y la letra L/R */
function cornerFitting(side: 'L' | 'R') {
  const g = styledMesh(box(0.05, 0.07, 0.04));
  const ring = styledMesh(new THREE.RingGeometry(0.006, 0.0095, 24), { tone: 'dark', outline: false, edges: false, shadow: false, decal: true });
  ring.position.set(side === 'L' ? 0.006 : -0.006, -0.012, 0.0202);
  g.add(ring);
  // letra con dos trazos (L) o un bloque (R): marca de lado legible a distancia
  const bar = (w: number, h: number, x: number, y: number) => { const m = mark(new THREE.PlaneGeometry(w, h)); m.position.set(x, y, 0.0202); g.add(m); };
  const x0 = side === 'L' ? -0.008 : 0.006;
  bar(0.002, 0.016, x0, 0.016);
  if (side === 'L') bar(0.008, 0.002, x0 + 0.003, 0.009);
  else { bar(0.007, 0.002, x0 + 0.003, 0.023); bar(0.002, 0.007, x0 + 0.006, 0.02); bar(0.007, 0.002, x0 + 0.003, 0.016); bar(0.002, 0.008, x0 + 0.005, 0.011); }
  g.add(styledMesh(cyl(0.004, 0.035, 0.045, 12), { outline: false }));
  return g;
}
