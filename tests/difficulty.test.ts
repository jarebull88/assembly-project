import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { buildCatalog } from '../src/app/catalog';
import { difficulty } from '../src/app/difficulty';
import { initI18n } from '../src/i18n';

initI18n({ es: JSON.parse(readFileSync('src/i18n/es.json', 'utf8')) });
const json = (p: string) => JSON.parse(readFileSync(p, 'utf8'));
const raw = json('products/ikea-20611127/product.json');
const cat = buildCatalog({ 'ikea-20611127': raw }, { 'ikea-20611127': { es: json('products/ikea-20611127/i18n/es.json') } });
const bench = cat.get('ikea-20611127')!;

describe('dificultad', () => {
  it('RAGGBERG (14 pasos, 39 piezas, una persona) es muy fácil', () => {
    const d = difficulty(bench);
    expect(d.steps).toBe(14);
    expect(d.items).toBe(39);
    expect(d.level).toBe(1);
  });
  it('con el mismo número de pasos y piezas, dos personas, módulos, pared y gran tamaño lo suben a difícil', () => {
    const big = { ...bench, product: { ...bench.product, dimensions: { width_cm: 100, height_cm: 236, depth_cm: 60 }, assembly: { people: 2, wallFix: true, modules: 4, tools: [] } } };
    expect(difficulty(big).level).toBeGreaterThanOrEqual(4);
  });
  it('el nivel se puede forzar a mano', () => {
    const forced = { ...bench, product: { ...bench.product, assembly: { ...bench.product.assembly, difficulty: 3 } } };
    expect(difficulty(forced).level).toBe(3);
  });
});
