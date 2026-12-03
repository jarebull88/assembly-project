import { readFileSync } from 'node:fs';
import { describe, expect, it } from 'vitest';
import { buildCatalog, refsOf } from '../src/app/catalog';
import { guidePage, headTags, homePage } from '../src/app/pages';
import { findByRef, guidePath, parseLocation, slug } from '../src/app/routes';
import { initI18n, setLang } from '../src/i18n';
import { product as productSchema } from '../src/engine/schema';

const json = (p: string) => JSON.parse(readFileSync(p, 'utf8'));
initI18n({ es: json('src/i18n/es.json'), en: json('src/i18n/en.json') });
setLang('es');

const ID = 'ikea-20611127';
const raw = { ...json(`products/${ID}/product.json`), variants: [
  { reference: '00324518', photo: 'photo.jpg', officialUrl: 'https://www.ikea.com/es/es/p/x-00324518/' },
  { reference: '90653326' },
] };
const es = { ...json(`products/${ID}/i18n/es.json`), variants: {
  '20611127': { label: 'pino' },
  '00324518': { label: 'efecto roble', subtitle: 'Banco zapatero, efecto roble, 60x35x45 cm' },
  '90653326': { label: 'marrón nogal', subtitle: 'Banco zapatero, marrón nogal, 60x35x45 cm' },
} };
const cat = buildCatalog({ [ID]: raw }, { [ID]: { es } });
const e = cat.get(ID)!;

describe('variantes: una guía con varias referencias', () => {
  it('el catálogo las acepta y las lista con la principal primero', () => {
    expect(refsOf(e)).toEqual(['20611127', '00324518', '90653326']);
    expect(findByRef(cat, '00324518')).toBe(e);
    expect(findByRef(cat, '99999999')).toBeUndefined();
  });
  it('el esquema rechaza referencias repetidas', () => {
    expect(productSchema.safeParse({ ...raw, variants: [{ reference: '20611127' }] }).success).toBe(false);
    expect(productSchema.safeParse({ ...raw, variants: [{ reference: '00324518' }, { reference: '00324518' }] }).success).toBe(false);
  });
  it('cada referencia tiene su dirección y se reconoce al leerla', () => {
    const paths = refsOf(e).map(r => guidePath(e, 'es', r));
    expect(new Set(paths).size).toBe(3);
    expect(paths[1]).toContain('efecto-roble');
    expect(paths[1].endsWith('-00324518/')).toBe(true);
    expect(parseLocation({ pathname: paths[1], hash: '' }).ref).toBe('00324518');
    expect(slug(e, 'es')).toBe(slug(e, 'es', '20611127')); // la principal no cambia
  });
  it('la página de una variante lleva canonical a la principal y sin hreflang propio', () => {
    const main = guidePage(e, 'es');
    const v = guidePage(e, 'es', '00324518');
    expect(main.canonicalPath).toBeUndefined();
    expect(v.canonicalPath).toBe(main.path);
    const head = headTags(v, 'es');
    expect(head).toContain(`rel="canonical" href="https://`);
    expect(head).toContain(main.path);
    expect(head).not.toContain('hreflang');
    expect(headTags(main, 'es')).toContain('hreflang="es"');
    expect(v.title).toContain('efecto roble');
    expect(v.title).toContain('003.245.18');
  });
  it('todas las páginas muestran los chips con las tres referencias y marcan la actual', () => {
    for (const r of refsOf(e)) {
      const html = guidePage(e, 'es', r).body;
      expect(html).toContain('003.245.18');
      expect(html).toContain('906.533.26');
      expect(html).toContain('206.111.27');
      expect(html.match(/aria-current="true"/g)?.length).toBeGreaterThanOrEqual(2); // chip + idioma
    }
    expect(guidePage(e, 'es', '00324518').body).toContain('Banco zapatero, efecto roble');
  });
  it('el buscador de la portada encuentra cualquier referencia y acabado', () => {
    const home = homePage(cat, 'es').body;
    const q = home.match(/data-q="([^"]*)"/)![1];
    for (const needle of ['00324518', '90653326', 'efecto roble', 'marron nogal']) expect(q).toContain(needle);
  });
  it('un producto sin variantes no cambia', () => {
    const plain = buildCatalog({ [ID]: json(`products/${ID}/product.json`) }, { [ID]: { es: json(`products/${ID}/i18n/es.json`) } }).get(ID)!;
    const page = guidePage(plain, 'es');
    expect(page.body).not.toContain('class="variants"');
    expect(page.canonicalPath).toBeUndefined();
  });
});
