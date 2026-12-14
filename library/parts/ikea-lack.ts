/**
 * Herraje de la mesa auxiliar LACK (manual de una sola hoja). Hecho desde el dibujo del manual y fotos de Jorge.
 * Convención: eje principal en +Y; el origen es el punto enrasado con la superficie donde se monta la pieza.
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';
import { box, boxUnion, crossSlot, domeHead, lathe, screwThread, topMark } from '../shapes';
import { ikeaHardware, camLock, camLockHoles } from './ikea-hardware';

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
    description: 'Escuadra de plástico en L que sujeta la balda (dibujo de las viñetas 5 y 9): una orejeta vertical de 20 × 16 mm con un agujero redondo, pegada a la cara de dentro de la pata (por él entra el tornillo largo 108530), y en su borde de ARRIBA un soporte horizontal de 20 × 20 mm con una ranura y la punta redondeada, que sale hacia dentro: la balda descansa encima del soporte y el tornillo corto 109041 sube desde abajo por la ranura. Dos refuerzos triangulares bajo el soporte. Origen en el centro de la cara de la orejeta que apoya en la pata; el soporte sale hacia +Z y su cara de arriba queda en y = +8 mm',
    build: () => {
      const g = new THREE.Group(), t = 3 * mm, w = 20 * mm, h = 16 * mm, fl = 20 * mm;
      // orejeta con el agujero redondo (algo por debajo del centro)
      const e = new THREE.Shape([new THREE.Vector2(-w / 2, -h / 2), new THREE.Vector2(w / 2, -h / 2), new THREE.Vector2(w / 2, h / 2), new THREE.Vector2(-w / 2, h / 2)]);
      e.holes.push(new THREE.Path().absarc(0, -2 * mm, 2.2 * mm, 0, Math.PI * 2, true));
      g.add(styledMesh(new THREE.ExtrudeGeometry(e, { depth: t, bevelEnabled: false, curveSegments: 16 }), { tone: 'body', edges: 30 }));
      // soporte horizontal arriba: punta de fuera redonda y una ranura a lo largo
      const f = new THREE.Shape();
      f.moveTo(-w / 2, 0); f.lineTo(w / 2, 0); f.lineTo(w / 2, fl - w / 2); f.absarc(0, fl - w / 2, w / 2, 0, Math.PI, false); f.lineTo(-w / 2, 0);
      const sl = new THREE.Path(), r = 2 * mm, a = 9 * mm, b = 15 * mm;
      sl.moveTo(-r, a); sl.lineTo(-r, b); sl.absarc(0, b, r, Math.PI, 0, true); sl.lineTo(r, a); sl.absarc(0, a, r, 0, Math.PI, true);
      f.holes.push(sl);
      g.add(styledMesh(new THREE.ExtrudeGeometry(f, { depth: t, bevelEnabled: false, curveSegments: 16 }).rotateX(Math.PI / 2).translate(0, h / 2, 0), { tone: 'body', edges: 30 }));
      // refuerzos bajo el soporte, a los lados
      for (const sx of [-1, 1]) {
        const tri = new THREE.Shape([new THREE.Vector2(0, 0), new THREE.Vector2(0, -9 * mm), new THREE.Vector2(12 * mm, 0)]);
        g.add(styledMesh(new THREE.ExtrudeGeometry(tri, { depth: 2 * mm, bevelEnabled: false }).rotateY(-Math.PI / 2).translate(sx * (w / 2 - 1 * mm) + 1 * mm, h / 2 - t, t), { tone: 'body', edges: 30 }));
      }
      return g;
    },
  }),
  define({
    id: 'lib:ikea-120938', category: 'tool', ikeaCode: '120938',
    description: 'Plantilla de chapa para marcar dónde va cada escuadra (no se queda en el mueble), según los dibujos del manual: tira de 205 × 34 mm con una pestaña doblada en un extremo, que se engancha en el canto del pie de la pata. Caladas, desde la pestaña: una flecha a lo largo de la tira que apunta al otro extremo, una ventana con el lado en uve, una flecha que apunta de través, dos ventanas grandes cuyos extremos enfrentados se curvan (un puente estrecho en medio), otra flecha de través y una última ventana; en el extremo, un agujerito por el que se marca el punto con un destornillador (a 191 mm de la pestaña). Origen en la pestaña, la tira hacia +Y apoyada en el plano z = 0 y la pestaña hacia −Z',
    build: () => {
      const g = new THREE.Group(), t = 1 * mm, w = 34 * mm, len = 205 * mm, rr = 5 * mm, V = (u: number, v: number) => new THREE.Vector2(v * mm, u * mm);
      const s = new THREE.Shape();
      s.moveTo(-w / 2, 0); s.lineTo(w / 2, 0); s.lineTo(w / 2, len - rr); s.quadraticCurveTo(w / 2, len, w / 2 - rr, len);
      s.lineTo(-w / 2 + rr, len); s.quadraticCurveTo(-w / 2, len, -w / 2, len - rr); s.lineTo(-w / 2, 0);
      const poly = (pts: [number, number][]) => new THREE.Path(pts.map(([u, v]) => V(u, v)));
      const H = 11;                                                                       // media altura de las ventanas
      // flecha a lo largo de la tira, apuntando al otro extremo
      s.holes.push(poly([[5, -3], [18, -3], [18, -7], [27, 0], [18, 7], [18, 3], [5, 3]]));
      // ventana con el lado de la pestaña en uve (abraza la punta de la flecha)
      s.holes.push(poly([[29, -H], [46, -H], [46, H], [29, H], [37, 0]]));
      // flechas de través (apuntan a un canto)
      const cross = (u0: number) => poly([[u0 + 4, -H], [u0 + 10, -H], [u0 + 10, 2], [u0 + 14, 2], [u0 + 7, H], [u0, 2], [u0 + 4, 2]]);
      s.holes.push(cross(49), cross(153));
      // dos ventanas grandes con los extremos enfrentados curvos (puente estrecho entre ellas)
      const w2 = new THREE.Path(); w2.moveTo(0 * mm - H * mm, 66 * mm);
      w2.lineTo(H * mm, 66 * mm); w2.lineTo(H * mm, 104 * mm); w2.quadraticCurveTo(0, 116 * mm, -H * mm, 104 * mm); w2.lineTo(-H * mm, 66 * mm);
      const w3 = new THREE.Path(); w3.moveTo(-H * mm, 128 * mm);
      w3.quadraticCurveTo(0, 116 * mm, H * mm, 128 * mm); w3.lineTo(H * mm, 150 * mm); w3.lineTo(-H * mm, 150 * mm); w3.lineTo(-H * mm, 128 * mm);
      s.holes.push(w2, w3);
      s.holes.push(poly([[169, -H], [185, -H], [185, H], [169, H]]));
      s.holes.push(new THREE.Path().absarc(0, 191 * mm, 1.2 * mm, 0, Math.PI * 2, true));     // el agujerito para marcar
      g.add(styledMesh(new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false, curveSegments: 12 }), { tone: 'metal', edges: 30 }));
      // pestaña doblada que se engancha en el canto del pie
      g.add(styledMesh(box(w, t, 14 * mm, 0, -t / 2, -7 * mm + t), { tone: 'metal', edges: 30 }));
      return g;
    },
  }),
  define({
    id: 'lib:lack-wall-shelf', category: 'special', ikeaCode: null,
    description: 'Estante de pared LACK 30 × 26 × 5 cm: bloque con dos huecos en la cara de atrás (22 × 36 mm, 10 mm de fondo, a 225 mm uno de otro) cerrados por una placa metálica con una ranura de ojo de cerradura (agujero grande abajo, ranura hacia arriba: el estante entra por el agujero y se baja hasta que el tornillo queda en el extremo de arriba de la ranura) por donde cuelga de los tornillos de pared. Centrado; la cara de atrás está en z = −130 mm',
    build: () => {
      const g = new THREE.Group(), W = 0.30, H = 0.05, D = 0.26, px = 0.1125, pw = 0.022, ph = 0.036, pd = 0.010;
      const xs = [-W / 2, -px - pw / 2, -px + pw / 2, px - pw / 2, px + pw / 2, W / 2], bz = -D / 2, y0 = -H / 2, y1 = H / 2;
      const boxes: [number, number, number, number, number, number][] = [[-W / 2, W / 2, y0, y1, bz + pd, D / 2]];
      for (let i = 0; i < 5; i++) {
        if (i === 1 || i === 3) boxes.push([xs[i], xs[i + 1], y0, -ph / 2, bz, bz + pd], [xs[i], xs[i + 1], ph / 2, y1, bz, bz + pd]);
        else boxes.push([xs[i], xs[i + 1], y0, y1, bz, bz + pd]);
      }
      g.add(styledMesh(boxUnion(boxes), { tone: 'body', edges: 30 }));
      // placa con la ranura de ojo de cerradura, a ras de la cara de atrás
      for (const sx of [-1, 1]) {
        const s = new THREE.Shape([new THREE.Vector2(-pw / 2, -ph / 2), new THREE.Vector2(pw / 2, -ph / 2), new THREE.Vector2(pw / 2, ph / 2), new THREE.Vector2(-pw / 2, ph / 2)]);
        const k = new THREE.Path(), R = 4.4 * mm, r = 2.2 * mm, yc = -8 * mm, ye = 10 * mm;
        k.absarc(0, yc, R, 0, Math.PI * 2, false);
        const slot = new THREE.Path();
        slot.moveTo(-r, yc); slot.lineTo(-r, ye); slot.absarc(0, ye, r, Math.PI, 0, true); slot.lineTo(r, yc); slot.lineTo(-r, yc);
        s.holes.push(k, slot);
        const plate = styledMesh(new THREE.ExtrudeGeometry(s, { depth: 1.2 * mm, bevelEnabled: false, curveSegments: 20 }).translate(sx * px, 0, bz), { tone: 'metal', edges: 30 });
        g.add(plate);
      }
      return g;
    },
  }),
  define({
    id: 'lib:ikea-104323', category: 'hardware', ikeaCode: '104323',
    description: 'Tornillo largo de cabeza avellanada con hueco hexagonal (se aprieta con la llave en Z 100001): 70 mm, rosca gruesa en casi todo el vástago (la 104325 es igual). Une cada estante al fondo de la estantería de pared LACK. Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, 0], [4.8 * mm, 0], [4.8 * mm, -0.6 * mm], [2.6 * mm, -3.6 * mm], [0, -3.6 * mm]], 28), { tone: 'metal', edges: 40 }));
      g.add(topMark(new THREE.CircleGeometry(2.4 * mm, 6), 0.2 * mm));
      g.add(screwThread(2.4 * mm, 3.9 * mm, -70 * mm, -3.6 * mm, 3.4 * mm, 'metal', 8 * mm));
      return g;
    },
    holes: () => [{ at: [0, -70 * mm, 0], dir: [0, 1, 0], len: 70.5 * mm, r: 2.6 * mm }],
  }),
  define({
    id: 'lib:ikea-109053', category: 'hardware', ikeaCode: '109053',
    description: 'Tornillo corto de cabeza avellanada con huella de estrella, 4 × 25 mm (sujeta las placas de la estantería de pared LACK en horizontal). Origen en la cara de la cabeza, vástago hacia −Y',
    build: () => {
      const g = new THREE.Group();
      g.add(styledMesh(lathe([[0, 0], [4 * mm, 0], [4 * mm, -0.4 * mm], [2 * mm, -2.4 * mm], [0, -2.4 * mm]], 24), { tone: 'metal', edges: 40 }));
      g.add(crossSlot(4.2 * mm, 0.8 * mm));
      g.add(screwThread(1.5 * mm, 2.4 * mm, -25 * mm, -2.4 * mm, 2.1 * mm, 'metal', 4 * mm));
      return g;
    },
    holes: () => [{ at: [0, -25 * mm, 0], dir: [0, 1, 0], len: 25.5 * mm, r: 1.7 * mm }],
  }),
  define({
    id: 'lib:ikea-120942', category: 'hardware', ikeaCode: '120942',
    description: 'Placa de chapa para colgar la estantería de pared LACK (las 120943, 120944 y 10212440 son iguales): 264 × 40 × 2 mm, con una ranura alargada en cada extremo (por ellas pasan los tornillos largos), cinco agujeros redondos repartidos en zigzag y simétricos respecto al centro (los de la pared y los tornillos cortos) y una cruz en el centro, del lado opuesto al agujero central. Plana, centrada, el grosor hacia +Y',
    build: () => {
      const g = new THREE.Group(), L = 264 * mm, Wd = 40 * mm, t = 2 * mm;
      const s = new THREE.Shape([new THREE.Vector2(-L / 2, -Wd / 2), new THREE.Vector2(L / 2, -Wd / 2), new THREE.Vector2(L / 2, Wd / 2), new THREE.Vector2(-L / 2, Wd / 2)]);
      const slot = (cx: number) => { const p = new THREE.Path(), r = 5 * mm, l = 6 * mm; p.moveTo(cx - l, -r); p.lineTo(cx + l, -r); p.absarc(cx + l, 0, r, -Math.PI / 2, Math.PI / 2, false); p.lineTo(cx - l, r); p.absarc(cx - l, 0, r, Math.PI / 2, 3 * Math.PI / 2, false); return p; };
      s.holes.push(slot(-105 * mm), slot(105 * mm));
      // cinco agujeros redondos, simétricos respecto al centro con la cruz: dos junto a cada ranura (uno por lado) y uno en el centro, en el lado contrario a la cruz
      for (const [x, y] of [[-82, 13], [-98, -13], [0, -13], [98, 13], [82, -13]]) s.holes.push(new THREE.Path().absarc(x * mm, y * mm, 3 * mm, 0, Math.PI * 2, true));
      g.add(styledMesh(new THREE.ExtrudeGeometry(s, { depth: t, bevelEnabled: false, curveSegments: 14 }).rotateX(-Math.PI / 2).translate(0, 0, 0), { tone: 'metal', edges: 30 }));
      const x = crossSlot(10 * mm, 0.8 * mm); x.position.set(0, t, -13 * mm); x.rotation.y = Math.PI / 4; g.add(x);   // la cruz, en el centro y al otro lado del agujero central
      return g;
    },
  }),
  // perno con manguito de la excéntrica: misma forma que el 118331 (cabeza con estrella, garganta, manguito y rosca de madera)
  ...(() => { const b = ikeaHardware.find(e => e.id === 'lib:ikea-118331'); return b ? [define({ ...b, id: 'lib:ikea-115312', ikeaCode: '115312', description: 'Perno con manguito de plástico para la excéntrica 130620 (mueble TV LACK 120 cm): misma forma que el 118331, cabeza con huella de estrella, rosca de madera en la punta. Origen en la valona, cuerpo hacia +Y' })] : []; })(),
  // excéntrica de la misma forma que la 106720 (tapa con ranura plana)
  define({
    id: 'lib:ikea-130620', category: 'hardware', ikeaCode: '130620',
    description: 'Excéntrica Ø15 mm con tapa de ranura plana (se gira con destornillador plano), igual que la 106720; la 130619 es la misma. Origen en la cara de la tapa (enrasada), cuerpo hacia −Y',
    build: () => camLock('slot'),
    holes: () => camLockHoles(),
  }),
];
