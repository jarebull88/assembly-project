/**
 * Piezas de la mesa nido SONHULT (manual AA-2544762-3, páginas 4 a 7). Hechas desde los dibujos del manual y las fotos del producto.
 * Convención: eje principal en +Y; el origen es el punto enrasado con la superficie donde se monta la pieza.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { boxUnion, decalMark, hexHole, lathe, screwThread, topMark } from '../shapes';
import { allenKey } from './ikea-hardware';

const mm = 0.001;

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
    description: 'Tablero de una mesa SONHULT: rectángulo de esquinas redondeadas (r = 40 mm) de w × d y 25 mm de grueso, con el canto suavizado y cuatro agujeros ciegos redondos de Ø 8 mm a ix y iz del borde (los tornillos 10080955 con su arandela 10084775 entran por arriba). Origen en el centro del tablero',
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
      return grp;
    },
  }),
  define({
    id: 'lib:sonhult-leg', category: 'special', ikeaCode: null,
    description: 'Pata redonda de la SONHULT: tubo de Ø 22 mm y largo `length` con un deslizador oscuro de 6 mm en el pie. En la punta de arriba lleva un agujero en el centro (por donde entra el tornillo) y una ranura lateral a 12 mm del borde (por donde entra el clip 10080526, hacia +X). Origen en la punta de arriba, la pata hacia −Y',
    defaults: { length: 0.4 },
    build: (p, c) => {
      const L = p.length, r = 11 * mm, g = new THREE.Group();
      g.add(styledMesh(lathe([[0, 0], [r, 0], [r, -(L - 6 * mm)], [0, -(L - 6 * mm)]], 36), { tone: c.tone ?? 'body', edges: 40 }));
      g.add(styledMesh(lathe([[0, -(L - 6 * mm)], [r - 0.4 * mm, -(L - 6 * mm)], [r - 0.4 * mm, -L + 0.8 * mm], [r - 1.6 * mm, -L], [0, -L]], 36), { tone: 'dark', edges: 40 }));
      g.add(topMark(new THREE.CircleGeometry(3.6 * mm, 24), 0.0002));
      const slot = decalMark(new THREE.PlaneGeometry(7 * mm, 3.2 * mm).rotateY(Math.PI / 2));
      slot.position.set(r + 0.0003, -12 * mm, 0); g.add(slot);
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
    description: 'Clip de chapa de 1,5 mm con forma de gancho (dibujo del manual, página 4): una base plana de 16 × 8 mm, una lengüeta que sube 12 mm por un extremo y un pico doblado hacia dentro arriba. Se mete por la ranura lateral de la pata y se gira hacia arriba para que el pico agarre el tornillo. Origen en el centro de la base, la lengüeta hacia +Y y el pico hacia −X',
    build: () => styledMesh(boxUnion([
      [-8 * mm, 8 * mm, 0, 1.5 * mm, -4 * mm, 4 * mm],
      [6.5 * mm, 8 * mm, 1.5 * mm, 12 * mm, -4 * mm, 4 * mm],
      [2.5 * mm, 8 * mm, 10.5 * mm, 12 * mm, -4 * mm, 4 * mm],
      [-8 * mm, -5 * mm, -2.5 * mm, 0, -2 * mm, 2 * mm],
    ]), { tone: 'metal', edges: 30 }),
  }),
  define({
    id: 'lib:ikea-108490', category: 'tool', ikeaCode: '108490',
    description: 'Llave Allen en L, varilla hexagonal con codo curvo (la de la SONHULT). Origen en la punta del brazo largo (+Y, 70 mm); brazo corto hacia +X',
    build: () => allenKey(),
  }),
];
