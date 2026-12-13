import { describe, expect, it } from 'vitest';
import { MARKETS, defaultMarket, detectMarket, marketById, marketLabel, storeSearchUrl } from '../src/markets';

describe('mercados de la tienda', () => {
  it('los id son únicos y cada país tiene su principal', () => {
    expect(new Set(MARKETS.map(m => m.id)).size).toBe(MARKETS.length);
    for (const m of MARKETS) expect(marketById(m.cc)).toBeDefined();
  });

  it('detecta el país por la región del navegador y, si no hay, por el idioma de la web', () => {
    expect(detectMarket(['es-MX', 'en'], 'es').id).toBe('mx');
    expect(detectMarket(['en-US'], 'es').id).toBe('us');
    expect(detectMarket(['de-CH'], 'es').id).toBe('ch'); // la principal de Suiza
    expect(detectMarket(['es'], 'es').id).toBe('es');
    expect(detectMarket(['en'], 'en').id).toBe('gb');
    expect(detectMarket(['xx-ZZ'], 'en')).toEqual(defaultMarket('en'));
    expect(detectMarket(['pt-BR'], 'es')).toEqual(defaultMarket('es')); // IKEA no tiene web en Brasil
  });

  it('en un país con varios idiomas elige el del navegador', () => {
    expect(detectMarket(['fr-BE'], 'fr').id).toBe('be-fr');
    expect(detectMarket(['nl-BE'], 'es').id).toBe('be');
    expect(detectMarket(['fr-CA'], 'es').id).toBe('ca-fr');
    expect(detectMarket(['it-CH'], 'es').id).toBe('ch-it');
    expect(detectMarket(['en-CA'], 'es').id).toBe('ca');
    expect(detectMarket(['zh-Hant-TW'], 'es').id).toBe('tw');
  });

  it('el enlace busca el nombre en la web del país y en su idioma original, aunque la nuestra esté en otro', () => {
    expect(storeSearchUrl(marketById('mx')!, 'RAGGBERG')).toBe('https://www.ikea.com/mx/es/search/?q=RAGGBERG');
    expect(storeSearchUrl(marketById('us')!, 'RAGGBERG')).toBe('https://www.ikea.com/us/en/search/?q=RAGGBERG');
    expect(storeSearchUrl(marketById('jp')!, 'RAGGBERG')).toBe('https://www.ikea.com/jp/ja/search/?q=RAGGBERG');
    expect(storeSearchUrl(marketById('be-fr')!, 'KALLAX TV')).toBe('https://www.ikea.com/be/fr/search/?q=KALLAX%20TV');
    expect(storeSearchUrl(marketById('my')!, 'KALLAX')).toBe('https://www.ikea.com/my/ms/search/?q=KALLAX');
  });

  it('los países con web propia buscan en su dominio y con su propia estructura', () => {
    expect(storeSearchUrl(marketById('cn')!, 'KALLAX')).toBe('https://www.ikea.cn/cn/zh/search/?q=KALLAX');
    expect(storeSearchUrl(marketById('pr')!, 'KALLAX')).toBe('https://www.ikea.pr/puertorico/es/search/?q=KALLAX');
    expect(storeSearchUrl(marketById('bg')!, 'KALLAX')).toBe('https://www.ikea.bg/search-results/?query=KALLAX');
    expect(storeSearchUrl(marketById('gr')!, 'KALLAX')).toBe('https://www.ikea.gr/apotelesmata-anazitisis/?query=KALLAX');
    expect(storeSearchUrl(marketById('cy')!, 'KALLAX')).toBe('https://www.ikea.com.cy/apotelesmata-anazitisis/?query=KALLAX');
    expect(storeSearchUrl(marketById('tr')!, 'KALLAX')).toBe('https://www.ikea.com.tr/arama?k=KALLAX');
    expect(storeSearchUrl(marketById('tw')!, 'KALLAX')).toBe('https://www.ikea.com.tw/zh/search?q=KALLAX');
    expect(storeSearchUrl(marketById('id')!, 'KALLAX')).toBe('https://www.ikea.co.id/in/search?q=KALLAX');
    expect(storeSearchUrl(marketById('tr')!, 'KALLAX TV')).toBe('https://www.ikea.com.tr/arama?k=KALLAX%20TV');
  });

  it('la lista es la oficial: sin Brasil, Vietnam, Hong Kong, Malta ni Perú; con Marruecos, Omán y Puerto Rico', () => {
    const cc = new Set(MARKETS.map(x => x.cc));
    for (const gone of ['br', 'vn', 'hk', 'mt', 'pe']) expect(cc.has(gone)).toBe(false);
    for (const here of ['ma', 'om', 'pr', 'my', 'cy', 'is', 'tw']) expect(cc.has(here)).toBe(true);
    expect(cc.size).toBe(61);
  });

  it('distingue las entradas de un país con varios idiomas', () => {
    expect(marketLabel(marketById('mx')!, 'es')).toBe('México');
    expect(marketLabel(marketById('be-fr')!, 'es')).toBe('Bélgica · Français');
    expect(marketLabel(marketById('de')!, 'en')).toBe('Germany');
  });
});

import { marketForCountry } from '../src/markets';
describe('país por conexión (CF-IPCountry)', () => {
  it('devuelve el mercado del país y respeta el idioma del navegador cuando hay varios', () => {
    expect(marketForCountry('MX', ['en-US'])?.id).toBe('mx');
    expect(marketForCountry('es', [])?.id).toBe('es');
    expect(marketForCountry('BE', ['fr-FR'])?.lang).toBe('fr');
    expect(marketForCountry('BE', ['nl'])?.lang).toBe('nl');
  });
  it('sin web de IKEA en ese país o sin dato, nada', () => {
    expect(marketForCountry('KP', ['en'])).toBeUndefined();
    expect(marketForCountry(null, ['en'])).toBeUndefined();
    expect(marketForCountry('', [])).toBeUndefined();
  });
});
