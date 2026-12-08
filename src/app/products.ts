/**
 * Navegador: productos bajo demanda. Cada producto (con todas sus referencias de color) y sus textos son un archivo
 * aparte, así que abrir una guía solo descarga esa guía, aunque el catálogo tenga cientos de productos.
 * La portada y las páginas generadas en el navegador (desarrollo y vista previa de un solo archivo) cargan el catálogo entero.
 */
import REF_INDEX from 'virtual:product-index';
import { buildCatalog, type Entry } from './catalog';

const productFiles = import.meta.glob<unknown>('/products/*/product.json', { import: 'default' });
const textFiles = import.meta.glob<unknown>('/products/*/i18n/*.json', { import: 'default' });

/** carpeta del producto al que pertenece una referencia (la principal o la de un acabado) */
export const folderOf = (ref?: string): string | undefined => (ref ? (REF_INDEX as Record<string, string>)[ref] : undefined);

const cache = new Map<string, Promise<Entry | undefined>>();

/** un producto con sus textos; undefined si no existe */
export function loadProduct(folder: string): Promise<Entry | undefined> {
  let p = cache.get(folder);
  if (!p) {
    p = (async () => {
      const load = productFiles[`/products/${folder}/product.json`];
      if (!load) return undefined;
      const texts: Record<string, unknown> = {};
      await Promise.all(Object.entries(textFiles).map(async ([path, f]) => {
        const m = path.match(/^\/products\/([^/]+)\/i18n\/(\w+)\.json$/);
        if (m && m[1] === folder) texts[m[2]] = await f();
      }));
      return buildCatalog({ [folder]: await load() }, { [folder]: texts }).get(folder);
    })();
    cache.set(folder, p);
  }
  return p;
}

/** la guía que tiene esa referencia (principal o acabado) */
export const loadEntry = (ref?: string) => {
  const folder = folderOf(ref);
  return folder ? loadProduct(folder) : Promise.resolve(undefined);
};

/** todos los productos (portada y artículos relacionados) */
export async function loadCatalog(): Promise<Map<string, Entry>> {
  const folders = [...new Set(Object.values(REF_INDEX as Record<string, string>))];
  const entries = await Promise.all(folders.map(loadProduct));
  return new Map(entries.filter((e): e is Entry => !!e).map(e => [e.product.id, e]));
}
