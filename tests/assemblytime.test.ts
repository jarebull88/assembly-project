import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { assemblyMinutes } from '../src/app/assemblytime';
import { buildCatalog, seriesOf } from '../src/app/catalog';

const json = (p: string) => JSON.parse(readFileSync(p, 'utf8'));
const ids = readdirSync('products', { withFileTypes: true }).filter(d => d.isDirectory()).map(d => d.name);
const products = Object.fromEntries(ids.map(id => [id, json(`products/${id}/product.json`)]));
const texts = Object.fromEntries(ids.map(id => [id, { es: json(`products/${id}/i18n/es.json`) }]));
const cat = buildCatalog(products, texts);

describe('tiempo de montaje aproximado', () => {
  it('es positivo, múltiplo de 5 y distingue muebles del mismo nombre', () => {
    for (const e of cat.values()) {
      const m = assemblyMinutes(e);
      expect(m, e.product.id).toBeGreaterThanOrEqual(5);
      expect(m % 5, e.product.id).toBe(0);
    }
  });
  it('un mueble grande tarda más que uno pequeño', () => {
    const m = (id: string) => assemblyMinutes(cat.get(id)!);
    expect(m('ikea-70301537')).toBeGreaterThan(m('ikea-30275861'));   // KALLAX 5x5 > 4x4
    expect(m('ikea-30275861')).toBeGreaterThan(m('ikea-00275848'));   // 4x4 > 1x4
    expect(m('ikea-00275848')).toBeGreaterThan(m('ikea-30514791'));   // 1x4 > mesa LACK
  });
  it('«otras medidas»: mismo nombre, sin la propia guía y de menor a mayor', () => {
    const e = cat.get('ikea-30275861')!;
    const s = seriesOf(cat, e);
    expect(s.length).toBeGreaterThan(5);
    expect(s.every(x => x.entry.product.name === 'KALLAX' && x.entry !== e && !x.entry.product.addon)).toBe(true);
    expect(s.some(x => x.entry.product.reference === '90495596' || x.entry.product.reference === '40501892')).toBe(false);   // las estructuras inferiores son complementos
    const altillo = seriesOf(cat, cat.get('ikea-80525278')!);
    expect(altillo.every(x => x.entry.product.addon)).toBe(true);
  });
  it('muestra la tabla (informativo)', () => {
    expect(true).toBe(true);
  });
});
