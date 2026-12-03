/**
 * Dificultad de montaje (1 Muy fácil … 5 Experto), calculada a partir de los
 * datos del producto. Puntos por factor; los umbrales están pensados para que un
 * mueble pequeño de pocas piezas sea «Muy fácil» y un armario grande con módulos,
 * dos personas y fijación a la pared quede en «Difícil» o «Experto».
 */
import type { Entry } from './catalog';
import { tutorials } from './tutorials';
import { extraTools, inventory } from './parts';

export interface Difficulty {
  level: 1 | 2 | 3 | 4 | 5;
  score: number;
  steps: number;
  items: number;
  people: number;
  tools: string[];
  wallFix: boolean;
  modules: number;
  /** medida mayor en cm */
  size: number;
}

const tier = (v: number, limits: number[]) => limits.filter(l => v > l).length;

/** pasos del manual: sin la comprobación de piezas ni la pantalla final */
/** pasos del manual (sin comprobar la caja ni el final), contados en el tutorial principal */
export const manualSteps = (e: Entry) => {
  const steps = tutorials(e)[0].product.steps;
  return steps.filter((s, i) => !s.inventory && i < steps.length - 1).length;
};

export function difficulty(e: Entry): Difficulty {
  const a = e.product.assembly;
  const steps = manualSteps(e);
  const items = inventory(e).reduce((n, p) => n + p.qty, 0);
  const tools = extraTools(e);
  const size = Math.max(0, ...Object.entries(e.product.dimensions).filter(([k]) => k.endsWith('_cm')).map(([, v]) => v));
  const score =
    tier(steps, [15, 30, 50, 80]) +          // 0–4
    tier(items, [50, 100, 200]) +            // 0–3
    (a.people - 1) * 2 +                     // dos personas: +2
    Math.min(1.5, tools.length * 0.25) +     // herramientas que no vienen en la caja
    (a.wallFix ? 1 : 0) +
    tier(a.modules, [0, 3]) +                // 1–3 módulos: +1; 4 o más: +2
    tier(size, [150, 200]);                  // grande: +1; muy grande: +2
  const level = (a.difficulty ?? (score < 2 ? 1 : score < 4 ? 2 : score < 6 ? 3 : score < 8 ? 4 : 5)) as Difficulty['level'];
  return { level, score, steps, items, people: a.people, tools, wallFix: a.wallFix, modules: a.modules, size };
}
