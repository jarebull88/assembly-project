/**
 * Tiempo de montaje aproximado (en minutos), calculado a partir de lo que ocurre en los pasos:
 * una duración típica por tarea (colocar una tabla, meter una espiga, atornillar, dar la vuelta…),
 * más un tiempo fijo por paso (leer y coger las piezas) y, si va a la pared, el de marcar y fijar.
 * Es una estimación, no una medición: se redondea a 5 minutos y se presenta como «aprox.».
 */
import { LIBRARY } from '../../library';
import type { ModelNode, Step } from '../engine/schema';
import type { Entry } from './catalog';
import { t } from '../i18n';
import { inventory } from './parts';
import { tutorials } from './tutorials';

/** segundos por tarea */
export const SECONDS = {
  step: 15,        // leer el paso y coger lo que toca
  board: 60,       // colocar y alinear una tabla o una pieza grande
  small: 15,       // meter una espiga, un perno, una excéntrica…
  screw: 30,       // atornillar (a mano o con destornillador)
  turn: 20,        // tumbar o dar la vuelta al mueble
  wall: 8 * 60,    // marcar, taladrar y fijar a la pared
};

function useMap(model: ModelNode[], out = new Map<string, string>()) {
  for (const n of model) { out.set(n.id, n.use); if (n.children) useMap(n.children, out); }
  return out;
}

/** segundos de un tutorial: contenido de la caja (cantidades reales) + pasos y giros del tutorial */
export function tutorialSeconds(e: Entry, steps: Step[]): number {
  const use = useMap(e.product.model);
  const lib = (id: string) => LIBRARY.get(use.get(id) ?? '');
  // piezas que se atornillan (según las animaciones): el resto de herrajes se meten o encajan
  const screwed = new Set<string>();
  for (const st of e.product.steps) for (const a of st.actions) if (a.do === 'screw') screwed.add(use.get(a.part) ?? '');
  const real = steps.filter((st, i) => !st.inventory && i < steps.length - 1);
  let s = real.length * SECONDS.step;
  for (const st of real) for (const a of st.actions) if (a.do === 'lay' || a.do === 'flip') s += SECONDS.turn;
  for (const { part, qty } of inventory(e)) {
    const u = use.get(part) ?? '';
    const l = lib(part);
    if (l?.category === 'tool') continue;
    if (!l || l.category === 'generator' || l.category === 'special') s += qty * SECONDS.board;   // tablas y grupos de piezas
    else s += qty * (screwed.has(u) ? SECONDS.screw : SECONDS.small);
  }
  if (e.product.assembly.wallFix) s += SECONDS.wall;
  return s;
}

/** minutos redondeados a 5 (mínimo 5) del tutorial principal o de uno concreto */
export function assemblyMinutes(e: Entry, tutorialIndex = 0): number {
  const tu = tutorials(e)[tutorialIndex] ?? tutorials(e)[0];
  const sec = tutorialSeconds(e, tu.product.steps);
  return Math.max(5, Math.round(sec / 60 / 5) * 5);
}

/** «45 min», «1 h», «1 h 15 min» en el idioma de la página */
export function timeLabel(min: number): string {
  const h = Math.floor(min / 60), m = min % 60;
  return h === 0 ? t('seo.time.min', { n: m }) : m === 0 ? t('seo.time.h', { h }) : t('seo.time.hm', { h, m });
}

/** duración ISO 8601 para schema.org (`totalTime`) */
export const isoDuration = (min: number) => `PT${Math.floor(min / 60) ? `${Math.floor(min / 60)}H` : ''}${min % 60 ? `${min % 60}M` : ''}`;
