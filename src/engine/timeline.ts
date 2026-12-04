/**
 * Evaluación pura de un paso en el instante t (sin Three.js, testeable).
 *
 * Orden: pose de reposo del modelo → estados nombrados (`use`) → estado del paso
 * → acciones ordenadas por inicio.
 *
 * Regla de encadenado: por cada (pieza, canal) la primera acción en el tiempo se
 * aplica siempre (fija el valor "antes de empezar"); las siguientes solo cuando
 * t ha llegado a su inicio. Así varias acciones sobre la misma pieza se suceden
 * sin pisarse, y si una acción no indica `from` parte del valor actual.
 */
import type { Action, Ease, NodeOverride, Product, Step, Vec3 } from './schema';
import type { ModelNode } from './schema';

export interface NodeState {
  visible: boolean;
  pos: Vec3;
  /** radianes */
  rot: Vec3;
  scale: number;
}

export interface ArrowOut { key: string; scale: number }
export interface ToolOut { key: string; scale: number; bob: number }
export interface LabelOut { key: string; text: string; in?: string; at: Vec3; style: 'normal' | 'accent'; dy: number }
export interface CableOut { key: string; in?: string; r: number; pts: Vec3[] }

export interface Frame {
  nodes: Map<string, NodeState>;
  highlight: Map<string, number>;
  glow: Map<string, number>;
  arrows: ArrowOut[];
  tools: ToolOut[];
  labels: LabelOut[];
  cables: CableOut[];
}

/* ---------- utilidades ---------- */

export const DEG = Math.PI / 180;
export const clamp = (x: number, a = 0, b = 1) => Math.max(a, Math.min(b, x));
const easeFn: Record<Ease, (x: number) => number> = {
  linear: x => x,
  in: x => x * x * x,
  out: x => 1 - Math.pow(1 - x, 3),
  inOut: x => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2),
  back: x => {
    if (x <= 0) return 0;
    const c = 1.70158;
    return 1 + (c + 1) * Math.pow(x - 1, 3) + c * Math.pow(x - 1, 2);
  },
};
/** progreso 0..1 de t dentro de [a, b] con suavizado */
export const progress = (t: number, [a, b]: [number, number], e: Ease = 'inOut') =>
  b <= a ? (t >= a ? 1 : 0) : easeFn[e](clamp((t - a) / (b - a)));
/** ventana con entrada y salida suaves */
const envelope = (t: number, [a, b]: [number, number], f = 0.25) => clamp((t - a) / f) * clamp((b - t) / f);
const lerp = (a: number, b: number, k: number) => a + (b - a) * k;
const lerp3 = (a: Vec3, b: Vec3, k: number): Vec3 => [lerp(a[0], b[0], k), lerp(a[1], b[1], k), lerp(a[2], b[2], k)];
const add3 = (a: Vec3, b: Vec3): Vec3 => [a[0] + b[0], a[1] + b[1], a[2] + b[2]];
const deg3 = (v: Vec3): Vec3 => [v[0] * DEG, v[1] * DEG, v[2] * DEG];
const AX = { x: 0, y: 1, z: 2 } as const;

/* ---------- pose de reposo ---------- */

export function restPose(model: ModelNode[]): Map<string, NodeState> {
  const out = new Map<string, NodeState>();
  const walk = (n: ModelNode) => {
    out.set(n.id, {
      visible: n.visible ?? true,
      pos: [...(n.pos ?? [0, 0, 0])] as Vec3,
      rot: deg3(n.rot ?? [0, 0, 0]),
      scale: n.scale ?? 1,
    });
    n.children?.forEach(walk);
  };
  model.forEach(walk);
  return out;
}

function applyOverride(s: NodeState, o: NodeOverride) {
  if (o.visible !== undefined) s.visible = o.visible;
  if (o.pos) s.pos = [...o.pos] as Vec3;
  if (o.rot) s.rot = deg3(o.rot);
  if (o.scale !== undefined) s.scale = o.scale;
}

/** acciones efectivas del paso (las de los estados primero), ordenadas de forma estable */
export function stepActions(product: Product, step: Step): { a: Action; key: string }[] {
  const list: { a: Action; key: string }[] = [];
  step.use.forEach(name => product.states[name]?.actions.forEach((a, i) => list.push({ a, key: `${step.id}:${name}:${i}` })));
  step.actions.forEach((a, i) => list.push({ a, key: `${step.id}:${i}` }));
  return list.map((x, i) => ({ ...x, i })).sort((p, q) => p.a.t[0] - q.a.t[0] || p.i - q.i);
}

/* ---------- evaluación ---------- */

export function evaluate(product: Product, step: Step, t: number, rest = restPose(product.model)): Frame {
  const nodes = new Map<string, NodeState>();
  rest.forEach((s, k) => nodes.set(k, { ...s, pos: [...s.pos] as Vec3, rot: [...s.rot] as Vec3 }));
  const node = (id: string) => {
    const s = nodes.get(id);
    if (!s) throw new Error(`Pieza desconocida: ${id}`);
    return s;
  };
  for (const name of step.use) {
    const st = product.states[name];
    if (!st) throw new Error(`Estado desconocido: ${name}`);
    for (const [k, o] of Object.entries(st.nodes)) applyOverride(node(k), o);
  }
  for (const [k, o] of Object.entries(step.state)) applyOverride(node(k), o);

  const frame: Frame = { nodes, highlight: new Map(), glow: new Map(), arrows: [], tools: [], labels: [], cables: [] };
  const seen = new Set<string>();
  /** ¿debe aplicarse esta acción a este canal ahora? */
  const gate = (part: string, ch: string, t0: number) => {
    const k = `${part}:${ch}`;
    if (!seen.has(k)) { seen.add(k); return true; }
    return t >= t0;
  };
  const hl = (part: string, k: number) => frame.highlight.set(part, Math.max(frame.highlight.get(part) ?? 0, k));

  for (const { a, key } of stepActions(product, step)) {
    const [t0, t1] = a.t;
    switch (a.do) {
      case 'move': case 'insert': case 'slide': {
        if (!gate(a.part, 'pos', t0)) break;
        const s = node(a.part);
        const from = a.from ?? s.pos;
        const to = a.to ?? (a.by ? add3(from, a.by) : from);
        s.pos = lerp3(from, to, progress(t, a.t, a.ease));
        break;
      }
      case 'rotate': {
        if (!gate(a.part, 'rot', t0)) break;
        const s = node(a.part), i = AX[a.axis];
        const from = a.from !== undefined ? a.from * DEG : s.rot[i];
        const to = a.to !== undefined ? a.to * DEG : from + (a.by ?? 0) * DEG;
        s.rot[i] = lerp(from, to, progress(t, a.t, a.ease));
        break;
      }
      case 'screw': {
        const s = node(a.part), i = AX[a.axis], k = progress(t, a.t, a.ease ?? 'linear');
        if (gate(a.part, 'rot', t0)) s.rot[i] += a.turns * 2 * Math.PI * k;
        if (gate(a.part, 'pos', t0)) s.pos[i] += a.advance * k;
        break;
      }
      case 'lay': {
        const s = node(a.part), k = progress(t, a.t, a.ease);
        if (a.to.pos && gate(a.part, 'pos', t0)) s.pos = lerp3(a.from?.pos ?? s.pos, a.to.pos, k);
        if (a.to.rot && gate(a.part, 'rot', t0)) s.rot = lerp3(a.from?.rot ? deg3(a.from.rot) : s.rot, deg3(a.to.rot), k);
        break;
      }
      case 'flip': {
        if (!gate(a.part, 'rot', t0)) break;
        node(a.part).rot[AX[a.axis]] += Math.PI * progress(t, a.t, a.ease);
        break;
      }
      case 'scale': {
        if (!gate(a.part, 'scale', t0)) break;
        const s = node(a.part);
        s.scale = lerp(a.from ?? s.scale, a.to, progress(t, a.t, a.ease));
        break;
      }
      case 'show': {
        if (!gate(a.part, 'scale', t0)) break;
        const s = node(a.part), k = progress(t, a.t, 'back');
        s.visible = t >= t0;
        s.scale = Math.max(0.001, a.scale * k);
        break;
      }
      case 'hide': {
        if (!gate(a.part, 'scale', t0)) break;
        const s = node(a.part), k = progress(t, a.t, 'in');
        s.scale = Math.max(0.001, s.scale * (1 - k));
        if (t >= t1) s.visible = false;
        break;
      }
      case 'highlight': {
        const k = envelope(t, a.t);
        if (k <= 0) break;
        const pulse = a.pulse ? 0.75 + 0.25 * Math.sin((t - t0) * 7) : 1;
        (Array.isArray(a.part) ? a.part : [a.part]).forEach(p => hl(p, k * pulse));
        break;
      }
      case 'click': {
        if (t >= t0 && t <= t1) frame.labels.push({ key, text: 'common.click', in: a.in, at: a.at, style: 'accent', dy: 0 });
        if (a.part) { const k = envelope(t, [t0, t0 + 0.9], 0.15); if (k > 0) hl(a.part, k); }
        break;
      }
      case 'glow': {
        frame.glow.set(a.part, lerp(a.from, a.to, progress(t, a.t)));
        break;
      }
      case 'arrow': {
        const s = progress(t, [t0, t0 + 0.4], 'back') * clamp((t1 - t) / 0.3);
        if (s > 0.01) frame.arrows.push({ key, scale: s });
        break;
      }
      case 'tool': {
        const s = progress(t, [t0, t0 + 0.35], 'back') * clamp((t1 - t) / 0.25);
        if (s > 0.01) frame.tools.push({ key, scale: s, bob: Math.sin((t - t0) * 4.5) });
        break;
      }
      case 'label': {
        if (t >= t0 && t <= t1) frame.labels.push({ key, text: a.text, in: a.in, at: a.at, style: a.style, dy: a.dy });
        break;
      }
      case 'cable': {
        if (t < t0 || t > t1) break;
        frame.cables.push({ key, in: a.in, r: a.r, pts: cablePoints(a.keys, t, a.ease) });
        break;
      }
    }
  }
  return frame;
}

/** interpola entre fotogramas clave de puntos (mismo número de puntos) */
export function cablePoints(keys: { t: number; pts: Vec3[] }[], t: number, e: Ease = 'inOut'): Vec3[] {
  if (keys.length === 1 || t <= keys[0].t) return keys[0].pts;
  for (let i = 0; i < keys.length - 1; i++) {
    const A = keys[i], B = keys[i + 1];
    if (t <= B.t) {
      const k = progress(t, [A.t, B.t], e);
      return A.pts.map((p, j) => lerp3(p, B.pts[j] ?? p, k));
    }
  }
  return keys[keys.length - 1].pts;
}

/** instante que se enseña en pausa / movimiento reducido */
export const posterTime = (s: Step) => s.poster ?? s.duration * 0.75;
