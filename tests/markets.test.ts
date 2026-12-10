import { describe, expect, it } from 'vitest';
import { MARKETS, defaultMarket, detectMarket, marketById, marketLabel, parseStoreUrl, storeLink } from '../src/markets';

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
  });

  it('el enlace sale de las fichas conocidas: mismo país e idioma, o mismo país', () => {
    const urls = [
      'https://www.ikea.com/es/es/p/raggberg-banco-zapatero-pino-20611127/',
      'https://www.ikea.com/mx/es/p/raggberg-banca-con-zapatero-pino-50611159/',
      'https://www.ikea.com/be/nl/p/raggberg-bank-pijn-10611130/',
    ];
    expect(storeLink(marketById('mx')!, urls, 'RAGGBERG')).toEqual({ url: urls[1], exact: true });
    expect(storeLink(marketById('es')!, urls, 'RAGGBERG')).toEqual({ url: urls[0], exact: true });
    expect(storeLink(marketById('be-fr')!, urls, 'RAGGBERG')).toEqual({ url: urls[2], exact: true }); // mismo país, otro idioma
  });

  it('sin ficha conocida en ese país, busca el nombre en su web y en su idioma original', () => {
    const urls = ['https://www.ikea.com/es/es/p/raggberg-banco-zapatero-pino-20611127/'];
    expect(storeLink(marketById('de')!, urls, 'RAGGBERG')).toEqual({ url: 'https://www.ikea.com/de/de/search/?q=RAGGBERG', exact: false });
    expect(storeLink(marketById('us')!, [], 'KALLAX TV')).toEqual({ url: 'https://www.ikea.com/us/en/search/?q=KALLAX%20TV', exact: false });
  });

  it('lee país, idioma y referencia de un enlace de ficha', () => {
    expect(parseStoreUrl('https://www.ikea.com/mx/es/p/raggberg-banca-con-zapatero-pino-50611159/')).toEqual({ cc: 'mx', lang: 'es', ref: '50611159' });
    expect(parseStoreUrl('https://www.ikea.com/mx/es/cat/estanterias/')).toBeUndefined();
  });

  it('distingue las entradas de un país con varios idiomas', () => {
    expect(marketLabel(marketById('mx')!, 'es')).toBe('México');
    expect(marketLabel(marketById('be-fr')!, 'es')).toBe('Bélgica · Français');
    expect(marketLabel(marketById('de')!, 'en')).toBe('Germany');
  });
});
