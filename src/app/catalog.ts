/**
 * Catálogo sin dependencias de Vite: lo usan el navegador (products.ts) y el
 * generador de páginas estáticas (scripts/prerender.ts).
 */
import { product as productSchema, productText, type Product, type ProductText } from '../engine/schema';

export interface Entry { product: Product; texts: Record<string, ProductText> }

/** todas las referencias de una guía: la principal primero y después las variantes */
export const refsOf = (e: Entry): string[] => [e.product.reference, ...e.product.variants.map(v => v.reference)];
/** datos de una referencia (la principal o una variante) */
export function variantData(e: Entry, ref: string): { reference: string; photo?: string; officialUrl?: string; storeUrls: string[] } {
  const v = e.product.variants.find(x => x.reference === ref);
  const own = v?.officialUrl ? v : undefined; // una variante sin enlace propio enseña el de la principal
  const src = own ?? e.product;
  return { reference: v?.reference ?? e.product.reference, photo: (v?.photo) ?? e.product.media.photo, officialUrl: src.officialUrl,
    storeUrls: [...(src.officialUrl ? [src.officialUrl] : []), ...src.storeUrls] };
}
/** referencias que el mismo artículo tiene en otras webs de IKEA (para encontrarlo con el código de la caja) */
export function storeRefsOf(e: Entry): string[] {
  const urls = [e.product, ...e.product.variants].flatMap(x => [x.officialUrl, ...x.storeUrls].filter((u): u is string => !!u));
  const mine = new Set(refsOf(e));
  return [...new Set(urls.map(u => /(\d{8})\/?$/.exec(u)?.[1]).filter((r): r is string => !!r && !mine.has(r)))];
}

/**
 * Artículos relacionados de una guía, en los dos sentidos: los que declara y los que la declaran a ella.
 * Solo devuelve los que tienen guía; `ref` es la referencia a enlazar (la variante si se declaró una variante).
 */
export function relatedOf(catalog: Map<string, Entry>, e: Entry): { entry: Entry; ref: string }[] {
  const out = new Map<string, { entry: Entry; ref: string }>();
  const mine = new Set(refsOf(e));
  for (const ref of e.product.related) {
    const other = [...catalog.values()].find(x => refsOf(x).includes(ref));
    if (other && other !== e && !out.has(other.product.id)) out.set(other.product.id, { entry: other, ref });
  }
  for (const other of catalog.values()) {
    if (other === e || out.has(other.product.id)) continue;
    if (other.product.related.some(r => mine.has(r))) out.set(other.product.id, { entry: other, ref: other.product.reference });
  }
  return [...out.values()];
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
