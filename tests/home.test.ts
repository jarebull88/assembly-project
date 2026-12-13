import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { buildCatalog } from '../src/app/catalog';
import { homePage } from '../src/app/pages';
import { HOME_LATEST } from '../src/config';
import { initI18n, setLang } from '../src/i18n';

const json = (p: string) => JSON.parse(readFileSync(p, 'utf8'));
initI18n({ es: json('src/i18n/es.json') });
setLang('es');

const ids = readdirSync('products', { withFileTypes: true }).filter(d => d.isDirectory()).map(d => d.name);
const products = Object.fromEntries(ids.map(id => [id, json(`products/${id}/product.json`)]));
const texts = Object.fromEntries(ids.map(id => [id, { es: json(`products/${id}/i18n/es.json`) }]));
const cat = buildCatalog(products, texts);
const html = homePage(cat, 'es').body;
const items = [...html.matchAll(/<li data-q="[^"]*"([^>]*)>/g)].map(m => m[1]);

describe('portada: últimas guías añadidas', () => {
  it('todos los productos tienen fecha de alta', () => {
    for (const id of ids) expect(products[id].added, id).toMatch(/^\d{4}-\d{2}-\d{2}T\d{2}:\d{2}:\d{2}Z$/);
  });
  it('enseña solo las HOME_LATEST más recientes y deja el resto oculto en el HTML', () => {
    expect(items.length).toBe(ids.length);
    expect(items.filter(a => !a.includes('hidden')).length).toBe(Math.min(HOME_LATEST, ids.length));
    expect(items.slice(0, HOME_LATEST).every(a => !a.includes('hidden'))).toBe(true);
    expect(items.slice(HOME_LATEST).every(a => a.includes('hidden'))).toBe(true);
  });
  it('la primera es la más reciente', () => {
    const newest = [...ids].sort((a, b) => products[b].added.localeCompare(products[a].added))[0];
    expect(html.indexOf(products[newest].reference.replace(/^(\d{3})(\d{3})(\d{2})$/, '$1.$2.$3'))).toBeGreaterThan(-1);
    const first = html.indexOf('<li data-q'), pos = html.indexOf(products[newest].reference.replace(/^(\d{3})(\d{3})(\d{2})$/, '$1.$2.$3'));
    expect(pos - first).toBeLessThan(2500);   // cae dentro de la primera tarjeta
  });
  it('con más de HOME_LATEST productos hay botón «Ver todas»', () => {
    expect(html.includes('data-show-all')).toBe(ids.length > HOME_LATEST);
  });
});
