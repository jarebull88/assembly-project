/**
 * Catálogo sin dependencias de Vite: lo usan el navegador (products.ts) y el
 * generador de páginas estáticas (scripts/prerender.ts).
 */
import { product as productSchema, productText, type Product, type ProductText } from '../engine/schema';

export interface Entry { product: Product; texts: Record<string, ProductText> }

/** todas las referencias de una guía: la principal primero y después las variantes */
export const refsOf = (e: Entry): string[] => [e.product.reference, ...e.product.variants.map(v => v.reference)];
/** datos de una referencia (la principal o una variante) */
export function variantData(e: Entry, ref: string): { reference: string; photo?: string; officialUrl?: string } {
  const v = e.product.variants.find(x => x.reference === ref);
  return v ? { reference: v.reference, photo: v.photo ?? e.product.media.photo, officialUrl: v.officialUrl ?? e.product.officialUrl }
    : { reference: e.product.reference, photo: e.product.media.photo, officialUrl: e.product.officialUrl };
}

export function buildCatalog(products: Record<string, unknown>, texts: Record<string, Record<string, unknown>>): Map<string, Entry> {
  const out = new Map<string, Entry>();
  for (const [folder, raw] of Object.entries(products)) {
    const parsed = productSchema.safeParse(raw);
    if (!parsed.success) { console.error(`Producto inválido (${folder})`, parsed.error.issues); continue; }
    if (parsed.data.id !== folder) { console.error(`La carpeta ${folder} no coincide con el id ${parsed.data.id}`); continue; }
    const tx: Record<string, ProductText> = {};
    for (const [l, d] of Object.entries(texts[folder] ?? {})) tx[l] = productText.parse(d);
    out.set(folder, { product: parsed.data, texts: tx });
  }
  return out;
}

declare global { interface Window { __MEDIA__?: Record<string, string> } }
const BASE = (typeof import.meta !== 'undefined' && import.meta.env?.BASE_URL) || '/';

/**
 * URL de una imagen de products/<id>/media/. En la web publicada y en desarrollo
 * es la misma ruta; la vista previa de un solo archivo las lleva incrustadas.
 */
export function mediaUrl(id: string, file?: string): string | undefined {
  if (!file) return undefined;
  const key = `${id}/${file}`;
  if (typeof window !== 'undefined' && window.__MEDIA__?.[key]) return window.__MEDIA__[key];
  return `${BASE}products/${id}/media/${file}`;
}
