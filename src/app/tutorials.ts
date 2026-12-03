/**
 * Tutoriales de un producto. Un producto puede tener varios (`tutorials`: KALLAX de
 * pie o en horizontal) que comparten pasos. Para el reproductor y la cabecera de la
 * ficha, cada tutorial es una vista del producto con solo sus pasos, en su orden:
 * así el motor no necesita saber nada de tutoriales.
 */
import type { Product } from '../engine/schema';
import type { Entry } from './catalog';

export interface Tutorial {
  /** id del tutorial ('' si el producto tiene uno solo) */
  id: string;
  /** el producto con solo los pasos de este tutorial */
  product: Product;
  entry: Entry;
  /** es el principal (el primero): sus pasos se enlazan sin prefijo */
  main: boolean;
}

export function tutorials(e: Entry): Tutorial[] {
  const P = e.product;
  if (!P.tutorials.length) return [{ id: '', product: P, entry: e, main: true }];
  const byId = new Map(P.steps.map(s => [s.id, s]));
  return P.tutorials.map((v, i) => {
    const product: Product = { ...P, steps: v.steps.map(id => byId.get(id)!).filter(Boolean) };
    return { id: v.id, product, entry: { ...e, product }, main: i === 0 };
  });
}

/** id del paso en la dirección (#paso-3 en el principal, #horizontal-paso-3 en los demás) */
export const stepHash = (tu: Tutorial, stepId: string) => (tu.main ? stepId : `${tu.id}-${stepId}`);

/** a partir del id de la dirección, el tutorial y el paso (o nada si no existe) */
export function resolveStep(e: Entry, hashId?: string): { tutorial: Tutorial; stepId: string } | undefined {
  if (!hashId) return undefined;
  const all = tutorials(e);
  for (const tu of all.filter(t => !t.main)) {
    const pre = `${tu.id}-`;
    if (hashId.startsWith(pre) && tu.product.steps.some(s => s.id === hashId.slice(pre.length))) return { tutorial: tu, stepId: hashId.slice(pre.length) };
  }
  const main = all[0];
  return main.product.steps.some(s => s.id === hashId) ? { tutorial: main, stepId: hashId } : undefined;
}
