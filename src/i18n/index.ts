/** Traducciones: ningún texto visible vive en el código. */
import { BASE_LANG, LANGS, type Lang } from '../config';
import type { ProductText } from '../engine/schema';

type Dict = { [k: string]: string | Dict };
const ui = import.meta.glob<Dict>('./*.json', { eager: true, import: 'default' });
const dict = (l: string) => ui[`./${l}.json`] ?? {};

const KEY = 'lang';
const detect = (): Lang => {
  let saved: string | null = null;
  try { saved = localStorage.getItem(KEY); } catch { /* sin almacenamiento */ }
  const cand = [saved, ...navigator.languages.map(l => l.slice(0, 2))];
  return (cand.find(c => c && (LANGS as readonly string[]).includes(c)) as Lang) ?? (BASE_LANG as Lang);
};

let lang: Lang = detect();
const listeners = new Set<() => void>();

export const getLang = () => lang;
export function setLang(l: Lang) {
  lang = l;
  try { localStorage.setItem(KEY, l); } catch { /* ignorar */ }
  document.documentElement.lang = l;
  listeners.forEach(f => f());
}
export const onLang = (f: () => void) => { listeners.add(f); return () => listeners.delete(f); };

function lookup(d: Dict, key: string): string | undefined {
  let cur: string | Dict | undefined = d;
  for (const part of key.split('.')) cur = typeof cur === 'object' ? cur[part] : undefined;
  return typeof cur === 'string' ? cur : undefined;
}
const fill = (s: string, vars?: Record<string, string | number>) =>
  vars ? s.replace(/\{(\w+)\}/g, (_, k) => String(vars[k] ?? `{${k}}`)) : s;

/** texto de interfaz */
export function t(key: string, vars?: Record<string, string | number>): string {
  return fill(lookup(dict(lang), key) ?? lookup(dict(BASE_LANG), key) ?? key, vars);
}

/** texto de producto (con caída al idioma base y luego a la interfaz) */
export function pt(texts: Record<string, ProductText>, key: string): string {
  const get = (l: string) => texts[l] && lookup(texts[l] as unknown as Dict, key);
  return get(lang) ?? get(BASE_LANG) ?? lookup(dict(lang), key) ?? lookup(dict(BASE_LANG), key) ?? key;
}

/** referencia de 8 dígitos con el formato habitual: 40608505 → 406.085.05 */
export const formatRef = (r: string) => r.replace(/^(\d{3})(\d{3})(\d{2})$/, '$1.$2.$3');
