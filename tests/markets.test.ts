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
  });

  it('el enlace busca el nombre en la web del país y en su idioma original, aunque la nuestra esté en otro', () => {
    expect(storeSearchUrl(marketById('mx')!, 'RAGGBERG')).toBe('https://www.ikea.com/mx/es/search/?q=RAGGBERG');
    expect(storeSearchUrl(marketById('us')!, 'RAGGBERG')).toBe('https://www.ikea.com/us/en/search/?q=RAGGBERG');
    expect(storeSearchUrl(marketById('be-fr')!, 'KALLAX TV')).toBe('https://www.ikea.com/be/fr/search/?q=KALLAX%20TV');
  });

  it('distingue las entradas de un país con varios idiomas', () => {
    expect(marketLabel(marketById('mx')!, 'es')).toBe('México');
    expect(marketLabel(marketById('be-fr')!, 'es')).toBe('Bélgica · Français');
    expect(marketLabel(marketById('de')!, 'en')).toBe('Germany');
  });
});
