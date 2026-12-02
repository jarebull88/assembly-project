/**
 * Catálogo: cada carpeta products/<marca>-<referencia>/ es un producto.
 * Se valida con el esquema (que además rellena los valores por defecto).
 * TODO fase 2: índice de búsqueda generado en build y carga perezosa del modelo.
 */
import { product as productSchema, productText, type Product, type ProductText } from '../engine/schema';

export interface Entry { product: Product; texts: Record<string, ProductText>; media: { photo?: string; dimensions?: string } }

const files = import.meta.glob<unknown>('/products/*/product.json', { eager: true, import: 'default' });
const textFiles = import.meta.glob<unknown>('/products/*/i18n/*.json', { eager: true, import: 'default' });
const mediaFiles = import.meta.glob<string>('/products/*/media/*', { eager: true, query: '?url', import: 'default' });

export const CATALOG = new Map<string, Entry>();

for (const [path, raw] of Object.entries(files)) {
  const folder = path.split('/')[2];
  const parsed = productSchema.safeParse(raw);
  if (!parsed.success) { console.error(`Producto inválido (${folder})`, parsed.error.issues); continue; }
  const p = parsed.data;
  if (p.id !== folder) { console.error(`La carpeta ${folder} no coincide con el id ${p.id}`); continue; }
  const texts: Record<string, ProductText> = {};
  for (const [tp, tr] of Object.entries(textFiles)) {
    const m = tp.match(/^\/products\/([^/]+)\/i18n\/(\w+)\.json$/);
    if (m && m[1] === folder) texts[m[2]] = productText.parse(tr);
  }
  const url = (f?: string) => (f ? mediaFiles[`/products/${folder}/media/${f}`] : undefined);
  CATALOG.set(p.id, { product: p, texts, media: { photo: url(p.media.photo), dimensions: url(p.media.dimensions) } });
}
