/**
 * Piezas especiales de IKEA PS 2026. Quedan en la biblioteca por si otro
 * producto de la misma familia las reutiliza.
 * Modelado aproximado heredado del prototipo (la base real es un cono recto).
 */
import * as THREE from 'three';
import { styledMesh } from '../../src/engine/style';
import { define } from '../types';

const bez = (p0: number[], p1: number[], p2: number[], p3: number[], u: number) => {
  const v = 1 - u;
  return [0, 1].map(k => v * v * v * p0[k] + 3 * v * v * u * p1[k] + 3 * v * u * u * p2[k] + u * u * u * p3[k]);
};

export const ps2026 = [
  define({
    id: 'lib:ps2026-base', category: 'special',
    description: 'Pie curvo con marcas en la cara inferior: r, h',
    defaults: { r: 0.2, h: 0.09 },
    build: p => {
      const R = p.r, H = p.h;
      const pts: number[][] = [[0.001, 0], [R, 0], [R, 0.006]];
      for (let i = 1; i <= 28; i++) pts.push(bez([R, 0.006], [R * 0.42, 0.012], [0.034, H * 0.42], [0.021, H], i / 28));
      pts.push([0.001, H]);
      const g = new THREE.Group();
      g.add(styledMesh(new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), 72)));
      const under = new THREE.Group(); under.position.y = -0.0008; g.add(under);
      const ring = (ri: number, ro: number, a0 = 0, len = Math.PI * 2, seg = 48) => {
        const r = new THREE.RingGeometry(ri, ro, seg, 1, a0, len); r.rotateX(Math.PI / 2);
        under.add(styledMesh(r, { tone: 'dark', outline: false, shadow: false, decal: true }));
      };
      for (const a of [Math.PI * 0.15, Math.PI * 0.82, Math.PI * 1.48]) ring(0.152, 0.17, a - 0.5, 1.0, 24);
      ring(0.104, 0.108, 0, Math.PI * 2, 64);
      ring(0.052, 0.056);
      return g;
    },
  }),
  define({
    id: 'lib:ps2026-shade', category: 'special',
    description: 'Pantalla cónica: r (boca), h',
    defaults: { r: 0.105, h: 0.17 },
    build: p => {
      const R = p.r, H = p.h;
      const pts = [[0.001, -0.03], [0.016, -0.03], [R - 0.0035, -0.012 - H], [R, -0.012 - H], [0.019, -0.012], [0.001, -0.012]];
      return styledMesh(new THREE.LatheGeometry(pts.map(([x, y]) => new THREE.Vector2(x, y)), 72), { edges: 35 });
    },
  }),
];
