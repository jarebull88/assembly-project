/**
 * Personas para los pasos que el manual dibuja con dos personas (subir, sujetar, colgar).
 * Figura técnica de maniquí, blanca y con contorno como los dibujos del manual: no es una pieza.
 */
import * as THREE from 'three';
import { styledMesh, type Tone } from '../../src/engine/style';
import { define } from '../types';

const v = (x: number, y: number, z: number) => new THREE.Vector3(x, y, z);

/** cilindro con extremos redondeados entre dos puntos */
function limb(a: THREE.Vector3, b: THREE.Vector3, r: number, tone: Tone) {
  const len = a.distanceTo(b);
  const m = styledMesh(new THREE.CapsuleGeometry(r, Math.max(0.001, len), 4, 12), { tone, edges: false });
  m.position.copy(a).add(b).multiplyScalar(0.5);
  m.quaternion.setFromUnitVectors(v(0, 1, 0), b.clone().sub(a).normalize());
  return m;
}

/** codo/rodilla: punto a distancia l1 de a y l2 de b, desplazado hacia `pole` */
function joint(a: THREE.Vector3, b: THREE.Vector3, l1: number, l2: number, pole: THREE.Vector3) {
  const d = b.clone().sub(a); const L = Math.min(d.length(), l1 + l2 - 0.001); d.normalize();
  const x = (l1 * l1 - l2 * l2 + L * L) / (2 * L);
  const h = Math.sqrt(Math.max(0, l1 * l1 - x * x));
  const perp = pole.clone().sub(d.clone().multiplyScalar(pole.dot(d))).normalize();
  return a.clone().add(d.multiplyScalar(x)).add(perp.multiplyScalar(h));
}

export const people = [
  define({
    id: 'lib:person', category: 'tool', ikeaCode: null,
    description: 'Persona (maniquí técnico, 1,72 m) que sujeta algo con las dos manos. Pies en el origen, mirando hacia +Z. hand: altura de las manos; reach: distancia de las manos por delante; spread: media separación entre manos. Si las manos van bajas, flexiona las piernas',
    defaults: { hand: 1.0, reach: 0.3, spread: 0.18 },
    build: (p, c) => {
      const tone: Tone = c.tone ?? 'body';
      const g = new THREE.Group();
      const ARM = 0.29, LEG = 0.45;
      // cuánto baja el cuerpo para que las manos lleguen (rodillas flexionadas)
      const shoulder0 = 1.42, need = Math.sqrt(Math.max(0, (2 * ARM * 0.97) ** 2 - p.reach * p.reach));
      const drop = Math.min(0.42, Math.max(0, shoulder0 - (p.hand + need)));
      const hipY = 0.9 - drop, sh = shoulder0 - drop;
      for (const sx of [-1, 1]) {
        const hip = v(sx * 0.09, hipY, 0), foot = v(sx * 0.11, 0.05, drop * 0.3);
        const knee = joint(hip, foot, LEG, LEG, v(0, 0, 1));
        g.add(limb(hip, knee, 0.055, tone), limb(knee, foot, 0.045, tone));
        g.add(limb(foot, foot.clone().add(v(0, -0.02, 0.13)), 0.035, tone));          // pie
        const s = v(sx * 0.19, sh, 0), hand = v(sx * p.spread, p.hand, p.reach);
        const elbow = joint(s, hand, ARM, ARM, v(sx * 0.6, -1, -0.3));
        g.add(limb(s, elbow, 0.04, tone), limb(elbow, hand, 0.035, tone));
        const h = styledMesh(new THREE.SphereGeometry(0.04, 12, 8), { tone, edges: false }); h.position.copy(hand); g.add(h);
      }
      // tronco, cuello y cabeza (el tronco algo inclinado hacia delante si se agacha)
      const lean = drop * 0.35;
      g.add(limb(v(0, hipY + 0.06, 0), v(0, sh - 0.04, lean), 0.15, tone));
      g.add(limb(v(0, sh, lean), v(0, sh + 0.08, lean + 0.01), 0.045, tone));
      const head = styledMesh(new THREE.SphereGeometry(0.1, 16, 12), { tone, edges: false }); head.position.set(0, sh + 0.2, lean + 0.02); g.add(head);
      return g;
    },
  }),
];
