/**
 * Mercados de la tienda: país de la web de IKEA al que enviamos el enlace «Ficha del producto».
 * No tiene que ver con el idioma de esta web (se elige aparte): una persona que ve la guía en
 * inglés desde México sigue yendo a ikea.com/mx/es.
 *
 * `lang` es el idioma original del país (no el inglés de cortesía que tengan algunas webs).
 * Los países con varios idiomas oficiales tienen una entrada por idioma; la primera es la
 * principal. Los nombres de país salen de Intl.DisplayNames, no están escritos aquí.
 *
 * ¡Cuidado! La lista se escribió de memoria y ya hubo un país inventado (Brasil: IKEA no tiene web allí): contrastarla con el
 * selector de país de ikea.com y con `npm run check:store`, que avisa de los mercados que no existen.
 */
import type { Lang } from './config';

export interface Market { id: string; cc: string; lang: string }

const m = (cc: string, lang: string, id = cc): Market => ({ id, cc, lang });

export const MARKETS: Market[] = [
  m('ae', 'ar'), m('at', 'de'), m('au', 'en'),
  m('be', 'nl'), m('be', 'fr', 'be-fr'), m('bg', 'bg'), m('bh', 'ar'),
  m('ca', 'en'), m('ca', 'fr', 'ca-fr'),
  m('ch', 'de'), m('ch', 'fr', 'ch-fr'), m('ch', 'it', 'ch-it'),
  m('cl', 'es'), m('cn', 'zh'), m('co', 'es'), m('cy', 'en'), m('cz', 'cs'),
  m('de', 'de'), m('dk', 'da'), m('do', 'es'),
  m('ee', 'et'), m('eg', 'ar'), m('es', 'es'),
  m('fi', 'fi'), m('fi', 'sv', 'fi-sv'), m('fr', 'fr'),
  m('gb', 'en'), m('gr', 'el'),
  m('hk', 'zh'), m('hr', 'hr'), m('hu', 'hu'),
  m('id', 'id'), m('ie', 'en'), m('il', 'he'), m('in', 'en'), m('is', 'is'), m('it', 'it'),
  m('jo', 'ar'), m('jp', 'ja'),
  m('kr', 'ko'), m('kw', 'ar'),
  m('lt', 'lt'), m('lv', 'lv'),
  m('mt', 'en'), m('mx', 'es'), m('my', 'en'),
  m('nl', 'nl'), m('no', 'no'), m('nz', 'en'),
  m('pe', 'es'), m('ph', 'en'), m('pl', 'pl'), m('pt', 'pt'),
  m('qa', 'ar'),
  m('ro', 'ro'), m('rs', 'sr'),
  m('sa', 'ar'), m('se', 'sv'), m('sg', 'en'), m('si', 'sl'), m('sk', 'sk'),
  m('th', 'th'), m('tr', 'tr'), m('tw', 'zh'),
  m('ua', 'uk'), m('us', 'en'),
];

export const marketById = (id: string | null | undefined) => MARKETS.find(x => x.id === id);

/** mercado inicial según el idioma de la web cuando no sabemos nada más */
const DEFAULT_MARKET: Record<Lang, string> = { es: 'es', en: 'gb', fr: 'fr' };
export const defaultMarket = (lang: Lang): Market => marketById(DEFAULT_MARKET[lang])!;

/**
 * Mercado que sugiere el navegador: la región del primer idioma que la lleve (es-MX → mx).
 * Sin llamadas externas ni geolocalización.
 */
export function detectMarket(languages: readonly string[], lang: Lang): Market {
  for (const tag of languages) {
    const region = tag.split('-')[1]?.toLowerCase();
    const found = region && MARKETS.find(x => x.cc === region);
    if (found) return found;
  }
  return defaultMarket(lang);
}

/**
 * Enlace de «Buscar este producto en tu web de IKEA»: la búsqueda del nombre en la web del país, en su idioma original.
 * No enlazamos la ficha: la referencia y el nombre del artículo cambian de un país a otro (RAGGBERG: 20611127 en España,
 * 50611159 en México), puede no haber stock y nada de eso depende de esta web. La búsqueda funciona igual en todas.
 */
export const storeSearchUrl = (market: Market, query: string): string =>
  `https://www.ikea.com/${market.cc}/${market.lang}/search/?q=${encodeURIComponent(query)}`;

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
