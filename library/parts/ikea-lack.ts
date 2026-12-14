/**
 * Herraje de la mesa auxiliar LACK (manual de una sola hoja). Hecho desde el dibujo del manual y fotos de Jorge.
 * Convención: eje principal en +Y; el origen es el punto enrasado con la superficie donde se monta la pieza.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { box, crossSlot, domeHead, lathe, screwThread } from '../shapes';

const mm = 0.001;

export const lack = [
  define({
    id: 'lib:ikea-115980', category: 'hardware', ikeaCode: '115980',
    description: 'Tornillo doble de madera (sin cabeza): 60 mm de largo con rosca gruesa en las dos mitades, las dos puntas afinadas y un anillo (collar) de Ø 8,4 mm en el medio, que queda enrasado con la superficie. Una mitad entra en el tablero y la otra en la pata (se gira a mano). Origen en el collar, eje Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, -0.8 * mm], [4.2 * mm, -0.8 * mm], [4.2 * mm, 0.8 * mm], [0, 0.8 * mm]], 28), { tone: 'metal', edges: 40 }));
      const half = () => screwThread(2.5 * mm, 3.5 * mm, -30 * mm, -0.8 * mm, 2.6 * mm, 'metal', 7 * mm);
      g.add(half());
      const up = half(); up.rotation.x = Math.PI; g.add(up);     // la otra mitad: la misma rosca girada, con la punta hacia +Y
      return g;
    },
    holes: () => [{ at: [0, 0, 0], dir: [0, 1, 0], len: 0.03, r: 0.0028 }, { at: [0, -0.03, 0], dir: [0, 1, 0], len: 0.03, r: 0.0028 }],
  }),
  define({
    id: 'lib:ikea-108530', category: 'hardware', ikeaCode: '108530',
    description: 'Tornillo de madera de cabeza alomada con huella de estrella, rosca fina de 3,5 × 25 mm (sujeta la escuadra de plástico 120298 a la pata; el manual avisa de no usar el corto 109041). Origen bajo la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(domeHead(0.0033, 0, 0.0024));
      const sl = crossSlot(0.0042, 0.0008); sl.position.y = 0.0024; g.add(sl);
      g.add(screwThread(0.0015, 0.0024, -0.025, 0, 0.0021, 'metal', 0.004));
      return g;
    },
    holes: () => [{ at: [0, -0.025, 0], dir: [0, 1, 0], len: 0.0255, r: 0.0017 }],
  }),
  define({
    id: 'lib:ikea-120298', category: 'hardware', ikeaCode: '120298',
    description: 'Escuadra de plástico en L que sujeta la balda: una orejeta vertical (20 × 16 mm) con un agujero redondo, que va pegada a la cara de dentro de la pata (por él entra el tornillo largo 108530), y un soporte horizontal de 20 × 20 mm con una ranura y el extremo redondeado, que sale hacia dentro desde el borde de abajo de la orejeta: la balda descansa sobre él y el tornillo corto 109041 sube desde abajo por la ranura. Lleva dos refuerzos triangulares. Origen en el centro de la cara de la orejeta que apoya en la pata; la orejeta y el soporte salen hacia +Z; el soporte, abajo',
    build: () => {
      const g = new THREE.Group(), t = 3 * mm, w = 20 * mm, h = 16 * mm, fl = 20 * mm;
      // orejeta con el agujero redondo
      const e = new THREE.Shape([new THREE.Vector2(-w / 2, -h / 2), new THREE.Vector2(w / 2, -h / 2), new THREE.Vector2(w / 2, h / 2), new THREE.Vector2(-w / 2, h / 2)]);
      e.holes.push(new THREE.Path().absarc(0, 0.5 * mm, 2.2 * mm, 0, Math.PI * 2, true));
      g.add(styledMesh(new THREE.ExtrudeGeometry(e, { depth: t, bevelEnabled: false, curveSegments: 16 }), { tone: 'body', edges: 30 }));
      // soporte horizontal: la punta de fuera es redonda y tiene una ranura a lo largo
      const f = new THREE.Shape();
      f.moveTo(-w / 2, 0); f.lineTo(w / 2, 0); f.lineTo(w / 2, fl - w / 2); f.absarc(0, fl - w / 2, w / 2, 0, Math.PI, false); f.lineTo(-w / 2, 0);
      const sl = new THREE.Path(), r = 2 * mm, a = 9 * mm, b = 15 * mm;
      sl.moveTo(-r, a); sl.lineTo(-r, b); sl.absarc(0, b, r, Math.PI, 0, true); sl.lineTo(r, a); sl.absarc(0, a, r, 0, Math.PI, true);
      f.holes.push(sl);
      g.add(styledMesh(new THREE.ExtrudeGeometry(f, { depth: t, bevelEnabled: false, curveSegments: 16 }).rotateX(Math.PI / 2).translate(0, -h / 2 + t, 0), { tone: 'body', edges: 30 }));
      // refuerzos laterales
      for (const sx of [-1, 1]) {
        const tri = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(12 * mm, 0), new THREE.Vector2(0, 9 * mm)]);
        g.add(styledMesh(new THREE.ExtrudeGeometry(tri, { depth: 2 * mm, bevelEnabled: false }).rotateY(-Math.PI / 2).translate(sx * (w / 2 - 1 * mm) + 1 * mm, -h / 2 + t, t), { tone: 'body', edges: 30 }));
      }
      return g;
    },
    holes: () => [{ at: [0, 0.0005, 0.003], dir: [0, 0, -1], len: 0.003, r: 0.0022 }],
  }),
  define({
    id: 'lib:ikea-120938', category: 'tool', ikeaCode: '120938',
    description: 'Plantilla de chapa para marcar el sitio de las escuadras (no se queda en el mueble): tira de 250 × 24 mm con ventanas y flechas, con una pestaña doblada en un extremo que se engancha en el canto del pie de la pata. Origen en el borde de la pestaña, la tira hacia +Y y apoyada en el plano z = 0 (la pestaña hacia −Z)',
    build: () => {
      const g = new THREE.Group(), t = 1 * mm, w = 24 * mm, len = 250 * mm;
      const s = new THREE.Shape([new THREE.Vector2(-w / 2, 0), new THREE.Vector2(w / 2, 0), new THREE.Vector2(w / 2, len), new THREE.Vector2(-w / 2, len)]);
      for (const y of [60, 130, 200]) {
        const h = new THREE.Path();
        h.moveTo(-6 * mm, (y - 18) * mm); h.lineTo(6 * mm, (y - 18) * mm); h.lineTo(6 * mm, (y + 18) * mm); h.lineTo(-6 * mm, (y + 18) * mm);
        s.holes.push(h);
      }
      g.add(styledMesh(new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false }), { tone: 'metal', edges: 30 }));
      g.add(styledMesh(box(w, t, 14 * mm, 0, t / 2, -7 * mm), { tone: 'metal', edges: 30 }));
      return g;
    },
  }),
];
