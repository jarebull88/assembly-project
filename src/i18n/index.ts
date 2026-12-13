/**
 * Traducciones: ningún texto visible vive en el código.
 * Núcleo sin dependencias de Vite: el navegador carga los diccionarios con
 * src/i18n/load.ts y el generador de páginas (scripts/prerender.ts) desde disco.
 * El idioma lo fija la URL (/es/…, /en/…).
 */
import { BASE_LANG, type Lang } from '../config';
import type { ProductText } from '../engine/schema';

export type Dict = { [k: string]: string | Dict };
let dicts: Record<string, Dict> = {};
let lang: Lang = BASE_LANG as Lang;

export const initI18n = (d: Record<string, Dict>) => { dicts = d; };
export const getLang = () => lang;
export function setLang(l: Lang) {
  lang = l;
  if (typeof document !== 'undefined') document.documentElement.lang = l;
}

export function lookup(d: unknown, key: string): string | undefined {
  let cur: unknown = d;
  for (const part of key.split('.')) cur = cur && typeof cur === 'object' ? (cur as Dict)[part] : undefined;
  return typeof cur === 'string' ? cur : undefined;
}
const fill = (s: string, vars?: Record<string, string | number>) =>
  vars ? s.replace(/\{(\w+)\}/g, (_, k) => String(vars[k] ?? `{${k}}`)) : s;

/** texto de interfaz */
export function t(key: string, vars?: Record<string, string | number>): string {
  return fill(lookup(dicts[lang], key) ?? lookup(dicts[BASE_LANG], key) ?? key, vars);
}

/** texto de interfaz en un idioma concreto (para avisos que se escriben en otro idioma distinto al de la página) */
export const tIn = (l: Lang, key: string) => lookup(dicts[l], key) ?? lookup(dicts[BASE_LANG], key) ?? key;

/** ¿existe la clave en la interfaz? */
export const has = (key: string) => lookup(dicts[lang], key) !== undefined || lookup(dicts[BASE_LANG], key) !== undefined;

/** texto de producto (con caída al idioma base y luego a la interfaz) */
export function pt(texts: Record<string, ProductText>, key: string, vars?: Record<string, string | number>): string {
  const get = (l: string) => texts[l] && lookup(texts[l], key);
  return fill(get(lang) ?? get(BASE_LANG) ?? lookup(dicts[lang], key) ?? lookup(dicts[BASE_LANG], key) ?? key, vars);
}

/** referencia de 8 dígitos con el formato habitual: 20611127 → 206.111.27 */
export const formatRef = (r: string) => r.replace(/^(\d{3})(\d{3})(\d{2})$/, '$1.$2.$3');

/** escapa texto para insertarlo en HTML */
export const esc = (s: string) => s.replace(/[&<>"']/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;', "'": '&#39;' })[c]!);
