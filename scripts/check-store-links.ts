/**
 * Comprueba que el enlace a la ficha de cada producto funciona en cada web de IKEA
 * (src/markets.ts): `npm run check:store` (necesita salida a ikea.com; ejecutar en tu ordenador).
 *   npm run check:store              todos los productos en todos los mercados
 *   npm run check:store -- mx us     solo esos mercados (por id)
 * Un enlace «falla» si la respuesta final no es 200 o si IKEA lo manda a la portada o a una búsqueda.
 */
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { MARKETS, storeUrl } from '../src/markets';

const root = join(import.meta.dirname, '..');
const only = process.argv.slice(2);
const markets = only.length ? MARKETS.filter(x => only.includes(x.id)) : MARKETS;

const refs: string[] = [];
for (const dir of readdirSync(join(root, 'products'))) {
  const f = join(root, 'products', dir, 'product.json');
  if (!existsSync(f)) continue;
  const p = JSON.parse(readFileSync(f, 'utf8'));
  refs.push(p.reference, ...(p.variants ?? []).map((v: { reference: string }) => v.reference));
}

let bad = 0;
for (const mk of markets) {
  for (const ref of refs) {
    const url = storeUrl(mk, ref);
    try {
      const r = await fetch(url, { redirect: 'follow', headers: { 'user-agent': 'Mozilla/5.0 (comprobación de enlaces)' } });
      const final = new URL(r.url);
      const ok = r.status === 200 && final.pathname.includes('/p/') && final.pathname.includes(ref);
      if (!ok) { bad++; console.log(`✗ ${mk.id} ${ref} → ${r.status} ${r.url}`); }
    } catch (e) { bad++; console.log(`✗ ${mk.id} ${ref} → ${(e as Error).message}`); }
    await new Promise(res => setTimeout(res, 300)); // sin saturar la web
  }
  console.log(`· ${mk.id} revisado`);
}
console.log(bad ? `⚠ ${bad} enlaces con problemas` : `✓ ${markets.length * refs.length} enlaces correctos`);
process.exitCode = bad ? 1 : 0;
