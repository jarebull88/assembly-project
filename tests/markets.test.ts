import { describe, expect, it } from 'vitest';
import { MARKETS, defaultMarket, detectMarket, marketById, marketLabel, storeUrl } from '../src/markets';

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

  it('el enlace va a la web del país en su idioma original, aunque la nuestra esté en otro', () => {
    expect(storeUrl(marketById('mx')!, '20611127')).toBe('https://www.ikea.com/mx/es/p/-20611127/');
    expect(storeUrl(marketById('be-fr')!, '20611127')).toBe('https://www.ikea.com/be/fr/p/-20611127/');
    expect(storeUrl(marketById('de')!, '80275887')).toBe('https://www.ikea.com/de/de/p/-80275887/');
  });

  it('España usa el enlace exacto del producto si existe', () => {
    const exact = 'https://www.ikea.com/es/es/p/raggberg-banco-zapatero-pino-20611127/';
    expect(storeUrl(marketById('es')!, '20611127', exact)).toBe(exact);
    expect(storeUrl(marketById('mx')!, '20611127', exact)).toContain('/mx/es/');
  });

  it('distingue las entradas de un país con varios idiomas', () => {
    expect(marketLabel(marketById('mx')!, 'es')).toBe('México');
    expect(marketLabel(marketById('be-fr')!, 'es')).toBe('Bélgica · Français');
    expect(marketLabel(marketById('de')!, 'en')).toBe('Germany');
  });
});
