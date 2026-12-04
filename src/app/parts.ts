/** nombre, código y tipo de cada pieza de un producto (para listas, fichas y SEO) */
import { LIBRARY } from '../../library';
import { has, pt, t } from '../i18n';
import type { ModelNode } from '../engine/schema';
import type { Entry } from './catalog';

function find(model: ModelNode[], id: string): ModelNode | undefined {
  for (const n of model) {
    if (n.id === id) return n;
    const f = n.children && find(n.children, id);
    if (f) return f;
  }
  return undefined;
}
const libOf = (e: Entry, id: string) => { const n = find(e.product.model, id); return n ? LIBRARY.get(n.use) : undefined; };

export function partName(e: Entry, id: string): string {
  const k = `parts.${id}`, v = pt(e.texts, k);
  if (v !== k) return v;
  const lib = libOf(e, id);
  const lk = lib ? `lib.${lib.id.replace(/^(lib|gen):/, '')}` : '';
  return lk && has(lk) ? t(lk) : id;
}
export const partCode = (e: Entry, id: string) => libOf(e, id)?.ikeaCode || undefined;
export const isTool = (e: Entry, id: string) => libOf(e, id)?.category === 'tool';

/** herramientas que aparecen en el montaje pero no vienen en la caja (p. ej. destornillador) */
export function extraTools(e: Entry): string[] {
  const inBox = new Set(inventory(e).map(p => libOf(e, p.part)?.id));
  const out = new Map<string, string>();
  const walk = (ns: ModelNode[]) => ns.forEach(n => {
    const lib = LIBRARY.get(n.use);
    if (lib?.category === 'tool' && !inBox.has(lib.id)) out.set(lib.id, partName(e, n.id));
    if (n.children) walk(n.children);
  });
  walk(e.product.model);
  return [...out.values(), ...e.product.assembly.tools.map(k => pt(e.texts, k))];
}

/**
 * Herramientas para la ficha: primero las que vienen en la caja (con su miniatura del modelo),
 * después las que hay que tener (con un icono de TOOL_ICON). Sin repetir nombres.
 */
export interface ToolItem { name: string; inBox: boolean; part?: string; icon?: string }
export function toolItems(e: Entry): ToolItem[] {
  const out: ToolItem[] = [];
  const seen = new Set<string>();
  const add = (t: ToolItem) => { const k = t.name.toLowerCase(); if (!seen.has(k)) { seen.add(k); out.push(t); } };
  for (const p of inventory(e)) if (isTool(e, p.part)) add({ name: partName(e, p.part), inBox: true, part: p.part });
  const inBox = new Set(inventory(e).map(p => libOf(e, p.part)?.id));
  const walk = (ns: ModelNode[]) => ns.forEach(n => {
    const lib = LIBRARY.get(n.use);
    if (lib?.category === 'tool' && !inBox.has(lib.id)) add({ name: partName(e, n.id), inBox: false, icon: lib.id.replace(/^lib:/, '') });
    if (n.children) walk(n.children);
  });
  walk(e.product.model);
  for (const k of e.product.assembly.tools) add({ name: pt(e.texts, k), inBox: false, icon: k.replace(/^tools\./, '') });
  return out;
}

/** contenido de la caja: piezas del paso de inventario */
export const inventory = (e: Entry) => e.product.steps.find(s => s.inventory)?.parts ?? [];
