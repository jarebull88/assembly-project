/**
 * Direcciones del sitio (una por idioma, legibles y con palabras clave):
 *   /es/                                   portada
 *   /es/montaje/<slug>-<referencia>/       guía (ficha con todos los pasos)
 *   /es/montaje/<slug>-<referencia>/#paso-3  abre el reproductor en ese paso (QR)
 *   /es/cookies/, /es/sobre-el-proyecto/   páginas informativas (INFO_PAGES)
 * La vista previa de un solo archivo usa las mismas rutas detrás de "#".
 */
import { BASE_LANG, GUIDE_PATH, INFO_PAGES, LANGS, SITE_URL, type InfoPage, type Lang } from '../config';
import { lookup } from '../i18n';
import type { Entry } from './catalog';

export const HASH_MODE = typeof import.meta !== 'undefined' && import.meta.env?.MODE === 'single';
const BASE = (typeof import.meta !== 'undefined' && import.meta.env?.BASE_URL) || '/';

/** minúsculas y sin acentos; las letras alemanas se escriben como se teclean sin ellas: ß → ss, ä → ae, ö → oe, ü → ue */
export const fold = (s: string) => s.toLowerCase().replace(/ß/g, 'ss').replace(/ä/g, 'ae').replace(/ö/g, 'oe').replace(/ü/g, 'ue')
  .normalize('NFD').replace(/[̀-ͯ]/g, '');
export const slugify = (s: string) => fold(s)
  .replace(/[^a-z0-9]+/g, '-').replace(/^-|-$/g, '');

/** nombre completo con la marca delante (IKEA RAGGBERG) */
export const fullName = (e: Entry) =>
  e.product.name.toLowerCase().startsWith(e.product.brand.toLowerCase()) ? e.product.name : `${e.product.brand} ${e.product.name}`;

/** slug por idioma: el de los textos o uno automático (marca + nombre + tipo y material, sin medidas) + referencia */
export function slug(e: Entry, lang: Lang, ref: string = e.product.reference): string {
  const tx = e.texts[lang] ?? e.texts[BASE_LANG];
  const custom = tx && lookup(tx, 'slug');
  const isVariant = ref !== e.product.reference;
  const vsub = isVariant && tx ? lookup(tx, `variants.${ref}.subtitle`) : undefined;
  if (custom) return `${slugify(isVariant ? `${custom} ${(tx && lookup(tx, `variants.${ref}.label`)) ?? ''}` : custom)}-${ref}`;
  const sub = ((vsub ?? tx?.subtitle) ?? '').split(',').map(x => x.trim()).filter(x => x && !/\d/.test(x)).join(' ');
  return `${slugify(`${fullName(e)} ${sub}`)}-${ref}`;
}

export const homePath = (lang: Lang) => `/${lang}/`;
export const infoPath = (page: InfoPage, lang: Lang) => `/${lang}/${INFO_PAGES[page][lang]}/`;
export const guidePath = (e: Entry, lang: Lang, ref?: string) => `/${lang}/${GUIDE_PATH[lang]}/${slug(e, lang, ref)}/`;

/** enlace interno para un href */
export const href = (path: string) => (HASH_MODE ? `#${path}` : `${BASE}${path.slice(1)}`);
/** enlace que abre el reproductor en un paso */
export const playerHref = (e: Entry, lang: Lang, stepId: string, ref?: string) =>
  HASH_MODE ? `#${guidePath(e, lang, ref)}${stepId}` : `#${stepId}`;
/** URL absoluta (canonical, hreflang, sitemap) */
export const absolute = (path: string) => `${SITE_URL}${path}`;

export interface Route { lang: Lang; kind: 'home' | 'guide' | 'info' | 'notfound'; ref?: string; stepId?: string; page?: InfoPage }

/** interpreta la dirección actual */
export function parseLocation(loc: { pathname: string; hash: string }): Route {
  let path = loc.pathname.startsWith(BASE) ? '/' + loc.pathname.slice(BASE.length) : loc.pathname;
  let stepId = loc.hash.replace(/^#/, '') || undefined;
  if (HASH_MODE) {
    const h = loc.hash.replace(/^#/, '') || '/';
    const m = h.match(/^(\/[^#]*?\/)([^/]*)$/);
    path = m ? m[1] : h;
    stepId = m && m[2] ? m[2] : undefined;
  }
  // enlaces antiguos #/g/<id>/<paso>
  const legacy = loc.hash.match(/^#\/g\/[a-z]+-(\d{8})\/?([^/]*)$/);
  if (legacy) return { lang: BASE_LANG as Lang, kind: 'guide', ref: legacy[1], stepId: legacy[2] || undefined };
  const seg = path.split('/').filter(Boolean);
  const lang = (LANGS as readonly string[]).includes(seg[0]) ? (seg[0] as Lang) : (BASE_LANG as Lang);
  if (seg.length <= 1) return { lang, kind: 'home' };
  const info = (Object.keys(INFO_PAGES) as InfoPage[]).find(k => INFO_PAGES[k][lang] === seg[1]);
  if (seg.length === 2 && info) return { lang, kind: 'info', page: info };
  const ref = seg[2]?.match(/(\d{8})$/)?.[1];
  if (seg.length === 3 && seg[1] === GUIDE_PATH[lang] && ref) return { lang, kind: 'guide', ref, stepId };
  return { lang, kind: 'notfound' };
}

export const findByRef = (catalog: Map<string, Entry>, ref?: string) =>
  [...catalog.values()].find(e => e.product.reference === ref || e.product.variants.some(v => v.reference === ref));
