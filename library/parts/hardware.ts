/**
 * Herrajes y herramientas. Cuando se verifiquen los códigos impresos en los
 * manuales IKEA, se rellenan en `ikeaCode` (o se añade una entrada fija por
 * código que reutilice estos constructores con sus medidas).
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';

const holeIn = (s: THREE.Shape, r: number) => { const h = new THREE.Path(); h.absarc(0, 0, r, 0, Math.PI * 2, true); s.holes.push(h); return s; };

export const hardware = [
  define({
    id: 'lib:washer', category: 'hardware', ikeaCode: null,
    description: 'Arandela plana: ri, ro, t',
    defaults: { ri: 0.0056, ro: 0.017, t: 0.0016 },
    build: (p, c) => {
      const pts = [[p.ri, 0], [p.ro, 0], [p.ro, p.t], [p.ri, p.t], [p.ri, 0]].map(([x, y]) => new THREE.Vector2(x, y));
      return styledMesh(new THREE.LatheGeometry(pts, 48), { tone: c.tone ?? 'metal' });
    },
  }),
  define({
    id: 'lib:lock-washer', category: 'hardware', ikeaCode: null,
    description: 'Arandela dentada: ri, ro, teeth, t',
    defaults: { ri: 0.0056, ro: 0.0135, teeth: 10, t: 0.0018 },
    build: (p, c) => {
      const s = new THREE.Shape(), n = p.teeth * 4, rIn = p.ro * 0.85;
      for (let i = 0; i <= n; i++) {
        const a = (i / n) * Math.PI * 2, r = i % 4 < 2 ? p.ro : rIn;
        if (i) s.lineTo(Math.cos(a) * r, Math.sin(a) * r); else s.moveTo(r, 0);
      }
      const g = new THREE.ExtrudeGeometry(holeIn(s, p.ri), { depth: p.t, bevelEnabled: false });
      g.rotateX(-Math.PI / 2);
      return styledMesh(g, { tone: c.tone ?? 'metal', edges: 40 });
    },
  }),
  define({
    id: 'lib:hex-nut', category: 'hardware', ikeaCode: null,
    description: 'Tuerca hexagonal: s (radio a vértice), hole, h',
    defaults: { s: 0.0115, hole: 0.005, h: 0.008 },
    build: (p, c) => {
      const s = new THREE.Shape();
      for (let i = 0; i <= 6; i++) { const a = (i * Math.PI) / 3; if (i) s.lineTo(Math.cos(a) * p.s, Math.sin(a) * p.s); else s.moveTo(p.s, 0); }
      const g = new THREE.ExtrudeGeometry(holeIn(s, p.hole), { depth: p.h, bevelEnabled: false });
      g.rotateX(-Math.PI / 2);
      return styledMesh(g, { tone: c.tone ?? 'metal' });
    },
  }),
  define({
    id: 'lib:open-wrench', category: 'tool', ikeaCode: null,
    description: 'Llave fija de boca abierta (la que viene en la caja): jaw (entre caras), length, t',
    defaults: { jaw: 0.0202, length: 0.16, t: 0.004 },
    build: (p, c) => {
      const Rj = 0.025, hh = 0.0115, hw = p.jaw / 2, WL = p.length;
      const ah = Math.asin(hh / Rj), aw = Math.asin(hw / Rj);
      const s = new THREE.Shape();
      s.moveTo(Math.cos(ah) * Rj, hh); s.lineTo(WL, hh); s.absarc(WL, 0, hh, Math.PI / 2, -Math.PI / 2, true);
      s.lineTo(Math.cos(ah) * Rj, -hh); s.absarc(0, 0, Rj, -ah, -(Math.PI - aw), true);
      s.lineTo(hw * 0.58, -hw); s.lineTo(0.0117, 0); s.lineTo(hw * 0.58, hw); s.lineTo(-Math.cos(aw) * Rj, hw);
      s.absarc(0, 0, Rj, Math.PI - aw, ah, true);
      const g = new THREE.ExtrudeGeometry(s, { depth: p.t, bevelEnabled: false, curveSegments: 24 });
      g.rotateX(-Math.PI / 2);
      return styledMesh(g, { tone: c.tone ?? 'metal', edges: 40 });
    },
  }),
];
