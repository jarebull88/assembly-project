/**
 * Mercados de la tienda: país de la web de IKEA al que enviamos el botón «Buscar este producto».
 * No tiene que ver con el idioma de esta web (se elige aparte): una persona que ve la guía en
 * inglés desde México sigue yendo a ikea.com/mx/es.
 *
 * La lista es la del selector oficial de IKEA (https://www.ikea.com/global/en/international-sales/), que pegó Jorge.
 * `lang` es el idioma original del país (no el inglés de cortesía que tengan algunas webs). Los países con varios
 * idiomas tienen una entrada por idioma; la primera de cada país es la principal. Los nombres de país salen de
 * Intl.DisplayNames, no están escritos aquí.
 *
 * La mayoría de webs cuelgan de ikea.com/<país>/<idioma>/ y buscan en <web>search/?q=<nombre>. Los países con web
 * propia llevan `site` (mismo buscador en otro dominio: ikea.cn, ikea.is…) o `search` (su dirección de búsqueda
 * entera, con {q} donde va el nombre: ikea.gr, ikea.com.tr… tienen otra estructura). Las 10 comprobadas por Jorge.
 * Comprobar con `npm run check:store` (necesita internet) y corregir lo que falle.
 */
import type { Lang } from './config';

export interface Market { id: string; cc: string; lang: string; site?: string; search?: string }

const m = (cc: string, lang: string, extra: Partial<Market> & { id?: string } = {}): Market => ({ id: cc, cc, lang, ...extra });

export const MARKETS: Market[] = [
  m('ae', 'ar'), m('at', 'de'), m('au', 'en'),
  m('be', 'nl'), m('be', 'fr', { id: 'be-fr' }), m('bg', 'bg', { search: 'https://www.ikea.bg/search-results/?query={q}' }), m('bh', 'ar'),
  m('ca', 'en'), m('ca', 'fr', { id: 'ca-fr' }),
  m('ch', 'de'), m('ch', 'fr', { id: 'ch-fr' }), m('ch', 'it', { id: 'ch-it' }),
  m('cl', 'es'), m('cn', 'zh', { site: 'https://www.ikea.cn/cn/zh/' }), m('co', 'es'),
  m('cy', 'el', { search: 'https://www.ikea.com.cy/apotelesmata-anazitisis/?query={q}' }), m('cz', 'cs'),
  m('de', 'de'), m('dk', 'da'), m('do', 'es', { site: 'https://www.ikea.com.do/es/' }),
  m('ee', 'et'), m('eg', 'ar'), m('es', 'es'),
  m('fi', 'fi'), m('fi', 'sv', { id: 'fi-sv' }), m('fr', 'fr'),
  m('gb', 'en'), m('gr', 'el', { search: 'https://www.ikea.gr/apotelesmata-anazitisis/?query={q}' }),
  m('hr', 'hr'), m('hu', 'hu'),
  m('id', 'id', { search: 'https://www.ikea.co.id/in/search?q={q}' }), m('ie', 'en'), m('il', 'he'), m('in', 'en'),
  m('is', 'is', { site: 'https://www.ikea.is/is/' }), m('it', 'it'),
  m('jo', 'ar'), m('jp', 'ja'),
  m('kr', 'ko'), m('kw', 'ar'),
  m('lt', 'lt'), m('lv', 'lv'),
  m('ma', 'ar'), m('mx', 'es'), m('my', 'ms'),
  m('nl', 'nl'), m('no', 'no'), m('nz', 'en'),
  m('om', 'ar'),
  m('ph', 'en'), m('pl', 'pl'), m('pr', 'es', { site: 'https://www.ikea.pr/puertorico/es/' }), m('pt', 'pt'),
  m('qa', 'ar'),
  m('ro', 'ro'), m('rs', 'sr'),
  m('sa', 'ar'), m('se', 'sv'), m('sg', 'en'), m('si', 'sl'), m('sk', 'sk'),
  m('th', 'th'), m('tr', 'tr', { search: 'https://www.ikea.com.tr/arama?k={q}' }), m('tw', 'zh', { search: 'https://www.ikea.com.tw/zh/search?q={q}' }),
  m('ua', 'uk'), m('us', 'en'),
];

export const marketById = (id: string | null | undefined) => MARKETS.find(x => x.id === id);

/** mercado inicial según el idioma de la web cuando no sabemos nada más */
const DEFAULT_MARKET: Record<Lang, string> = { es: 'es', en: 'gb', fr: 'fr', de: 'de', it: 'it', pt: 'pt' };
export const defaultMarket = (lang: Lang): Market => marketById(DEFAULT_MARKET[lang])!;

/**
 * Mercado que sugiere el navegador: la región del primer idioma que la lleve (es-MX → mx). Si el país tiene
 * varios idiomas, el del navegador (fr-BE → be-fr; sin coincidencia, el principal). Sin llamadas externas.
 */
export function detectMarket(languages: readonly string[], lang: Lang): Market {
  for (const tag of languages) {
    const [language, ...rest] = tag.toLowerCase().split('-');
    const region = rest.find(p => p.length === 2); // es-MX, zh-Hant-TW
    const inCountry = region ? MARKETS.filter(x => x.cc === region) : [];
    const found = inCountry.find(x => x.lang === language) ?? inCountry[0];
    if (found) return found;
  }
  return defaultMarket(lang);
}

/**
 * Mercado de un país conocido por su código (el que da Cloudflare por la IP, p. ej. «MX»). Si el país tiene varios
 * idiomas, el del navegador; sin coincidencia, el principal. Si IKEA no tiene web allí, undefined.
 */
export function marketForCountry(country: string | null | undefined, languages: readonly string[]): Market | undefined {
  const cc = (country ?? '').toLowerCase();
  const inCountry = MARKETS.filter(x => x.cc === cc);
  if (!inCountry.length) return undefined;
  const wanted = languages.map(l => l.toLowerCase().split('-')[0]);
  return wanted.map(l => inCountry.find(x => x.lang === l)).find(Boolean) ?? inCountry[0];
}

/**
 * Enlace de «Buscar este producto en tu web de IKEA»: la búsqueda del nombre en la web del país, en su idioma original.
 * No enlazamos la ficha: la referencia y el nombre del artículo cambian de un país a otro (RAGGBERG: 20611127 en España,
 * 50611159 en México), puede no haber stock y nada de eso depende de esta web.
 */
export function storeSearchUrl(market: Market, query: string): string {
  const q = encodeURIComponent(query);
  if (market.search) return market.search.replace('{q}', q);
  const base = market.site ?? `https://www.ikea.com/${market.cc}/${market.lang}/`;
  return `${base}search/?q=${q}`;
}

/** URL de la bandera (public/flags/<cc>.svg; la vista previa de un solo archivo las lleva incrustadas) */
const BASE = (typeof import.meta !== 'undefined' && import.meta.env?.BASE_URL) || '/';
export function flagUrl(cc: string): string {
  const media = typeof window !== 'undefined' ? (window as { __MEDIA__?: Record<string, string> }).__MEDIA__ : undefined;
  return media?.[`flags/${cc}.svg`] ?? `${BASE}flags/${cc}.svg`;
}

/** nombre del país en el idioma de la web, y del idioma en su propio idioma (para distinguir las entradas de un mismo país) */
export function marketLabel(market: Market, lang: Lang): string {
  const country = new Intl.DisplayNames([lang], { type: 'region' }).of(market.cc.toUpperCase()) ?? market.cc.toUpperCase();
  if (MARKETS.filter(x => x.cc === market.cc).length < 2) return country;
  const native = new Intl.DisplayNames([market.lang], { type: 'language' }).of(market.lang) ?? market.lang;
  return `${country} · ${native.charAt(0).toUpperCase()}${native.slice(1)}`;
}
