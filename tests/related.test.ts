import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { buildCatalog, relatedOf } from '../src/app/catalog';
import { guidePage } from '../src/app/pages';
import { initI18n, setLang } from '../src/i18n';

const json = (p: string) => JSON.parse(readFileSync(p, 'utf8'));
initI18n({ es: json('src/i18n/es.json') });
setLang('es');

const A = 'ikea-20611127', B = 'ikea-60458208';
const load = (id: string, extra: object = {}) => ({ ...json(`products/${id}/product.json`), ...extra });
const tx = (id: string) => ({ es: json(`products/${id}/i18n/es.json`) });

describe('artículos relacionados', () => {
  it('basta declararlo en uno: se muestra en los dos sentidos', () => {
    const cat = buildCatalog({ [A]: load(A, { related: ['60458208'] }), [B]: load(B) }, { [A]: tx(A), [B]: tx(B) });
    expect(relatedOf(cat, cat.get(A)!).map(r => r.entry.product.id)).toEqual([B]);
    expect(relatedOf(cat, cat.get(B)!).map(r => r.entry.product.id)).toEqual([A]);
    const html = guidePage(cat.get(B)!, 'es', undefined, cat).body;
    expect(html).toContain('class="block related"');
    expect(html).toContain('206.111.27');
  });
  it('una referencia sin guía no se muestra (aparecerá cuando exista)', () => {
    const cat = buildCatalog({ [A]: load(A, { related: ['99999999'] }) }, { [A]: tx(A) });
    expect(relatedOf(cat, cat.get(A)!)).toEqual([]);
    expect(guidePage(cat.get(A)!, 'es', undefined, cat).body).not.toContain('class="block related"');
  });
  it('sin relaciones declaradas no hay bloque, aunque compartan serie', () => {
    const cat = buildCatalog({ [A]: load(A), [B]: load(B) }, { [A]: tx(A), [B]: tx(B) });
    expect(relatedOf(cat, cat.get(A)!)).toEqual([]);
  });
  it('si apunta a una variante, enlaza a ese acabado', () => {
    const b = load(B, { variants: [{ reference: '00000001' }] });
    const btx = { es: { ...json(`products/${B}/i18n/es.json`), variants: { '60458208': { label: 'roble' }, '00000001': { label: 'blanco', subtitle: 'Estructura armario, blanco' } } } };
    const cat = buildCatalog({ [A]: load(A, { related: ['00000001'] }), [B]: b }, { [A]: tx(A), [B]: btx });
    const r = relatedOf(cat, cat.get(A)!);
    expect(r[0].ref).toBe('00000001');
    expect(guidePage(cat.get(A)!, 'es', undefined, cat).body).toContain('000.000.01');
  });
});
