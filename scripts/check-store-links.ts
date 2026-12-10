/**
 * Comprueba que el botón «Buscar este producto» funciona en cada mercado de src/markets.ts
 * (necesita salida a ikea.com: ejecutar en tu ordenador):
 *   npm run check:store              todos los mercados
 *   npm run check:store -- mx cn     solo esos (por id)
 * Debe responder 200 y, salvo en las webs con `home`, acabar en una página de búsqueda.
 * Los mercados con `site` o `home` (webs propias) son los que más probablemente fallen: corregirlos en MARKETS.
 */
import { MARKETS, storeSearchUrl } from '../src/markets';

const only = process.argv.slice(2);
const markets = only.length ? MARKETS.filter(x => only.includes(x.id)) : MARKETS;
let bad = 0;
for (const mk of markets) {
  const url = storeSearchUrl(mk, 'KALLAX');
  try {
    const r = await fetch(url, { redirect: 'follow', headers: { 'user-agent': 'Mozilla/5.0 (comprobación de enlaces)' } });
    const searched = mk.home || /search|[?&]q=|arama|buscar|zoeken|cerca/i.test(r.url);
    if (r.status !== 200) { bad++; console.log(`✗ ${mk.id} → ${r.status} ${url}`); }
    else if (!searched) { bad++; console.log(`✗ ${mk.id} → redirige a ${r.url} (no es una búsqueda)`); }
  } catch (e) { bad++; console.log(`✗ ${mk.id} ${url} → ${(e as Error).message}`); }
  await new Promise(res => setTimeout(res, 300)); // sin saturar la web
}
console.log(bad ? `⚠ ${bad} de ${markets.length} mercados con problemas` : `✓ el botón responde en los ${markets.length} mercados`);
process.exitCode = bad ? 1 : 0;
