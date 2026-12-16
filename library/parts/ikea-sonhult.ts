/**
 * Piezas de la mesa nido SONHULT (manual AA-2544762-3, páginas 4 a 7). Hechas desde los dibujos del manual y las fotos del producto.
 * Convención: eje principal en +Y; el origen es el punto enrasado con la superficie donde se monta la pieza.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { decalMark, hexHole, lathe, screwThread, topMark } from '../shapes';
import { allenKey } from './ikea-hardware';

const mm = 0.001;
/** Clip 10080526 en su sitio (todo en el marco de la pata: eje Y, la punta en y = 0, la ranura hacia +X):
 *  la ranura de abajo está a 24 mm de la punta; el arco de la placa (radio 11,4 mm) abraza la pata, simétrica
 *  respecto al eje Z (la lengüeta y la pestaña quedan centradas en el plano que pasa por el eje de la pata y
 *  el punto medio del arco), y la pestaña sube por fuera, a 22,6 mm del eje; la pata se mete 18 mm en un rebaje
 *  del tablero y la pestaña entra en un agujerito del tablero junto a ella (página 7 del manual) */
export const SONHULT = { slotY: -24 * mm, arcR: 11.4 * mm, tabX: 22.6 * mm, sink: 18 * mm, legR: 11 * mm };

/** rectángulo redondeado en el plano (x, z) */
function roundedRect(w: number, d: number, r: number) {
  const s = new THREE.Shape(), x = w / 2, y = d / 2;
  s.moveTo(-x + r, -y); s.lineTo(x - r, -y); s.absarc(x - r, -y + r, r, -Math.PI / 2, 0, false);
  s.lineTo(x, y - r); s.absarc(x - r, y - r, r, 0, Math.PI / 2, false);
  s.lineTo(-x + r, y); s.absarc(-x + r, y - r, r, Math.PI / 2, Math.PI, false);
  s.lineTo(-x, -y + r); s.absarc(-x + r, -y + r, r, Math.PI, Math.PI * 1.5, false);
  return s;
}

export const sonhult = [
  define({
    id: 'lib:sonhult-top', category: 'special', ikeaCode: null,
    description: 'Tablero de una mesa SONHULT: rectángulo de esquinas redondeadas (r = 40 mm) de w × d y 25 mm de grueso, con el canto suavizado y cuatro agujeros de Ø 8 mm a ix y iz del borde (los tornillos 10080955 con su arandela 10084775 entran por arriba); por debajo, en cada uno, el rebaje de la pata y el agujerito de la pestaña de su clip (ver SONHULT). Origen en el centro del tablero',
    defaults: { w: 0.55, d: 0.55, t: 0.025, r: 0.04, ix: 0.055, iz: 0.055 },
    build: (p, c) => {
      const t = p.t, b = 2 * mm;
      const g = new THREE.ExtrudeGeometry(roundedRect(p.w - 2 * b, p.d - 2 * b, p.r - b), { depth: t - 2 * b, bevelEnabled: true, bevelThickness: b, bevelSize: b, bevelSegments: 2, curveSegments: 14 });
      g.rotateX(-Math.PI / 2);                     // el grosor sube por +Y
      g.translate(0, -t / 2 + b, 0);
      const grp = styledMesh(g, { tone: c.tone ?? 'body', edges: 28 });
      for (const sx of [-1, 1]) for (const sz of [-1, 1]) for (const up of [1, -1]) {
        const m = decalMark(new THREE.CircleGeometry(4 * mm, 20).rotateX(up * -Math.PI / 2));
        m.position.set(sx * (p.w / 2 - p.ix), up * (t / 2 + 0.0003), sz * (p.d / 2 - p.iz));
        grp.add(m);
      }
      // por debajo: el rebaje redondo donde entra la punta de la pata y el agujerito de la pestaña del clip, junto a ella
      // (las patas giran para que su ranura, y con ella la pestaña, miren al centro del tablero)
      for (const sx of [-1, 1]) for (const sz of [-1, 1]) {
        const cx = sx * (p.w / 2 - p.ix), cz = sz * (p.d / 2 - p.iz), f = Math.atan2(sz, -sx);
        const rec = decalMark(new THREE.RingGeometry(SONHULT.legR - 0.4 * mm, SONHULT.legR + 0.5 * mm, 32).rotateX(Math.PI / 2));
        rec.position.set(cx, -t / 2 - 0.0003, cz); grp.add(rec);
        const hole = decalMark(new THREE.PlaneGeometry(2 * mm, 7.5 * mm).rotateX(Math.PI / 2));
        hole.rotation.y = f;
        hole.position.set(cx + SONHULT.tabX * Math.cos(f), -t / 2 - 0.0003, cz - SONHULT.tabX * Math.sin(f));
        grp.add(hole);
      }
      return grp;
    },
  }),
  define({
    id: 'lib:sonhult-leg', category: 'special', ikeaCode: null,
    description: 'Pata redonda de la SONHULT (dibujo del manual, página 4): tubo de Ø 22 mm y largo `length` con un deslizador oscuro de 6 mm en el pie. La punta de arriba es un casquillo de 33 mm (con su junta) con el agujero roscado en el centro y dos huecos a los lados; en el lateral (+X), un agujerito a 6 mm, una ventana a 9 mm y la ranura del clip 10080526 a 24 mm de la punta. Origen en la punta de arriba, la pata hacia −Y',
    defaults: { length: 0.4 },
    build: (p, c) => {
      const L = p.length, r = SONHULT.legR, g = new THREE.Group(), tone = c.tone ?? 'body';
      g.add(styledMesh(lathe([[0, 0], [r - 1 * mm, 0], [r, -1 * mm], [r, -(L - 6 * mm)], [0, -(L - 6 * mm)]], 36), { tone, edges: 40 }));
      g.add(styledMesh(lathe([[0, -(L - 6 * mm)], [r - 0.4 * mm, -(L - 6 * mm)], [r - 0.4 * mm, -L + 0.8 * mm], [r - 1.6 * mm, -L], [0, -L]], 36), { tone: 'dark', edges: 40 }));
      // cara de la punta: agujero del tornillo y dos huecos
      g.add(topMark(new THREE.CircleGeometry(3.4 * mm, 24), 0.0002));
      for (const sx of [-1, 1]) { const m = topMark(new THREE.CircleGeometry(2 * mm, 16), 0.0002); m.position.x = sx * 6.5 * mm; g.add(m); }
      // en el lateral, hacia +X: agujerito, ventana y ranura del clip (parches curvos sobre el tubo), y la junta del casquillo
      const band = (h: number, deg: number, y: number) => {
        const a = deg * Math.PI / 180, m = decalMark(new THREE.CylinderGeometry(r + 0.0003, r + 0.0003, h, 16, 1, true, Math.PI / 2 - a / 2, a));
        m.position.y = y; g.add(m);
      };
      band(2.2 * mm, 12, -6 * mm); band(2.4 * mm, 34, -9.5 * mm); band(2 * mm, 40, SONHULT.slotY);
      const seam = decalMark(new THREE.CylinderGeometry(r + 0.0002, r + 0.0002, 0.35 * mm, 36, 1, true)); seam.position.y = -33 * mm; g.add(seam);
      return g;
    },
  }),
  define({
    id: 'lib:ikea-10080955', category: 'hardware', ikeaCode: '10080955',
    description: 'Tornillo de cabeza avellanada plana con hueco hexagonal, M6 × 40 mm con rosca en los últimos 30 mm (une el tablero a la pata, con su arandela 10084775; se aprieta con la llave Allen 108490). Origen en la cara de arriba de la cabeza, vástago hacia −Y',
    build: () => {
      const g = styledMesh(lathe([[0, 0], [5.6 * mm, 0], [3 * mm, -3.2 * mm], [0, -3.2 * mm]], 32), { tone: 'metal', edges: 40 });
      g.add(topMark(hexHole(2.4 * mm), 0.0002));
      g.add(screwThread(2.4 * mm, 3 * mm, -40 * mm, -3.2 * mm, 1.5 * mm, 'metal', 3 * mm));
      return g;
    },
    holes: () => [{ at: [0, -0.04, 0], dir: [0, 1, 0], len: 0.04, r: 0.0032 }],
  }),
  define({
    id: 'lib:ikea-10084775', category: 'hardware', ikeaCode: '10084775',
    description: 'Arandela de chapa con el centro hundido en cono (donde se asienta la cabeza del tornillo 10080955): disco de Ø 28 mm y 1,2 mm de grueso. Origen en la cara de abajo, apoyada en el tablero (queda a la vista en la cara de arriba de la mesa)',
    build: () => styledMesh(lathe([[3.4 * mm, 0], [14 * mm, 0], [14 * mm, 0.9 * mm], [13 * mm, 1.2 * mm], [8.2 * mm, 1.2 * mm], [3.4 * mm, 0.4 * mm]], 40), { tone: 'dark', edges: 40 }),
  }),
  define({
    id: 'lib:ikea-10080526', category: 'hardware', ikeaCode: '10080526',
    description: 'Clip de chapa de 1,2 mm, simétrico, que fija la pata al tablero sin que gire (manual, páginas 4 y 7). Una placa plana de 26 mm de ancho con un rebaje en arco (radio 11,4 mm: abraza la pata) entre dos cuernos iguales; centradas en el fondo del arco, una lengüeta doblada a 90° hacia un lado, con una ranura, que entra por la ranura lateral de la pata, y, en el borde de fuera (enfrente), una pestaña doblada a 90° hacia el otro lado: las dos a la misma distancia del eje de simetría. Se mete con la placa pegada a la pata (la lengüeta dentro de la ranura) y se gira 90° sobre la lengüeta: la placa queda perpendicular a la pata abrazándola, la lengüeta queda dentro apuntando hacia el pie y la pestaña sube por fuera, paralela a la pata, hasta el agujerito del tablero. Origen en el doblez de la lengüeta; en su sitio (rot 0, en el marco de la pata) la placa está en el plano XZ con la pestaña hacia +Y; para meterla, rot [0, 0, −90] (placa vertical, pegada a la pata)',
    build: (_p, c) => {
      const tone = c.tone ?? 'metal', t = 1.2 * mm, R = SONHULT.arcR, g = new THREE.Group(), V = (u: number, v: number) => new THREE.Vector2(u * mm, v * mm);
      // placa, dibujada en (u, v) con el centro del arco en (0, 0), simétrica en u: u a lo ancho, v hacia el borde de fuera (negativo)
      const sh = new THREE.Shape();                                         // contorno único, simétrico en u (mitad derecha = mitad izquierda)
      sh.moveTo(-13 * mm, 0.4 * mm); sh.lineTo(-R, 0.4 * mm); sh.lineTo(-R, 0);
      sh.absarc(0, 0, R, Math.PI, Math.PI * 2, false);                        // el arco, por abajo (hueco cóncavo que abraza la pata), de cuerno a cuerno
      sh.lineTo(R, 0.4 * mm); sh.lineTo(13 * mm, 0.4 * mm);
      sh.lineTo(13 * mm, -20.6 * mm); sh.quadraticCurveTo(13 * mm, -22.4 * mm, 10 * mm, -22.6 * mm);   // placa de 23 mm de largo (0,4 a −22,6): llega hasta la pestaña
      sh.lineTo(-10 * mm, -22.6 * mm); sh.quadraticCurveTo(-13 * mm, -22.4 * mm, -13 * mm, -20.6 * mm);
      sh.lineTo(-13 * mm, 0.4 * mm);
      // (u, v) -> en su sitio: x = −(v + R) (hacia fuera), z = −u, el grosor hacia +Y
      const plate = new THREE.ExtrudeGeometry(sh, { depth: t, bevelEnabled: false, curveSegments: 20 });
      plate.applyMatrix4(new THREE.Matrix4().set(0, -1, 0, -R, 0, 0, 1, 0, -1, 0, 0, 0, 0, 0, 0, 1));
      g.add(styledMesh(plate, { tone, edges: 30 }));
      // lengüeta con su ranura, centrada en u, doblada hacia el pie (−Y), en el fondo del arco (dentro de la pata)
      const lg = new THREE.Shape([V(-3.2, 0), V(3.2, 0), V(3.2, -5.8), V(2, -7), V(-2, -7), V(-3.2, -5.8)]);
      lg.holes.push(new THREE.Path([V(-1.6, -0.6), V(1.6, -0.6), V(1.6, -5), V(-1.6, -5)].reverse()));
      const lug = new THREE.ExtrudeGeometry(lg, { depth: t, bevelEnabled: false });
      lug.applyMatrix4(new THREE.Matrix4().set(0, 0, 1, -t, 0, 1, 0, 0, -1, 0, 0, 0, 0, 0, 0, 1));
      g.add(styledMesh(lug, { tone, edges: 30 }));
      // pestaña en el borde de fuera, centrada en u, doblada hacia la punta de la pata (+Y)
      const tb = new THREE.Shape([V(-3.5, 0), V(3.5, 0), V(3.5, 7.6), V(2, 9), V(-2, 9), V(-3.5, 7.6)]);
      const tab = new THREE.ExtrudeGeometry(tb, { depth: t, bevelEnabled: false });
      tab.applyMatrix4(new THREE.Matrix4().set(0, 0, 1, SONHULT.tabX - R - t, 0, 1, 0, t, -1, 0, 0, 0, 0, 0, 0, 1));
      g.add(styledMesh(tab, { tone, edges: 30 }));
      return g;
    },
  }),
  define({
    id: 'lib:ikea-108490', category: 'tool', ikeaCode: '108490',
    description: 'Llave Allen en L, varilla hexagonal con codo curvo (la de la SONHULT). Origen en la punta del brazo largo (+Y, 70 mm); brazo corto hacia +X',
    build: () => allenKey(),
  }),
];
