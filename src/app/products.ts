/** navegador: catálogo a partir de los archivos empaquetados por Vite */
import { buildCatalog } from './catalog';

const files = import.meta.glob<unknown>('/products/*/product.json', { eager: true, import: 'default' });
const textFiles = import.meta.glob<unknown>('/products/*/i18n/*.json', { eager: true, import: 'default' });

const products: Record<string, unknown> = {};
const texts: Record<string, Record<string, unknown>> = {};
for (const [p, d] of Object.entries(files)) products[p.split('/')[2]] = d;
for (const [p, d] of Object.entries(textFiles)) {
  const m = p.match(/^\/products\/([^/]+)\/i18n\/(\w+)\.json$/);
  if (m) (texts[m[1]] ??= {})[m[2]] = d;
}

export const CATALOG = buildCatalog(products, texts);
