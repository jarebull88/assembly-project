import { readdirSync, readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { buildCatalog } from '../src/app/catalog';
import { INFO_PAGES, LANGS, SITE_URL } from '../src/config';
import { initI18n, setLang, type Dict } from '../src/i18n';
import { buildLlmsTxt } from '../src/llms';

const json = (p: string) => JSON.parse(readFileSync(p, 'utf8'));
initI18n(Object.fromEntries(LANGS.map(l => [l, json(`src/i18n/${l}.json`) as Dict])));
setLang('es');

const ids = readdirSync('products', { withFileTypes: true }).filter(d => d.isDirectory()).map(d => d.name);
const cat = buildCatalog(Object.fromEntries(ids.map(id => [id, json(`products/${id}/product.json`)])), Object.fromEntries(ids.map(id => [id, { es: json(`products/${id}/i18n/es.json`) }])));
const txt = buildLlmsTxt(cat, readFileSync('scripts/llms.template.md', 'utf8'));

describe('llms.txt', () => {
  it('sigue el formato de llmstxt.org: título, resumen en cita y secciones con enlaces', () => {
    expect(txt.startsWith('# houssembly\n\n> ')).toBe(true);
    for (const h of ['## Idiomas', '## Guías', '## Información', '## Optional']) expect(txt).toContain(h);
    expect(txt).not.toMatch(/\{\{\w+\}\}/);
  });
  it('lista cada producto del catálogo una vez, con su enlace absoluto', () => {
    const guides = txt.split('## Guías')[1].split('## Información')[0].split('\n').filter(l => l.startsWith('- ['));
    expect(guides.length).toBe(ids.length);
    for (const l of guides) expect(l).toMatch(new RegExp(`\\]\\(${SITE_URL}/es/montaje/[^)]+-\\d{8}/\\)`));
  });
  it('enlaza los seis idiomas y las páginas de información', () => {
    for (const l of LANGS) expect(txt).toContain(`${SITE_URL}/${l}/)`);
    for (const k of Object.keys(INFO_PAGES)) expect(txt).toContain(`/es/${(INFO_PAGES as Record<string, Record<string, string>>)[k].es}/`);
  });
  it('lo aparcado no sale', () => {
    expect(txt).not.toContain('PAX');
  });
});
