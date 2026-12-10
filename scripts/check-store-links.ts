/**
 * Comprueba que la búsqueda de IKEA responde en cada mercado de src/markets.ts y que el mercado existe:
 * si IKEA redirige fuera de /<país>/ (p. ej. a la portada global), ese país no tiene web.
 * (necesita salida a ikea.com: ejecutar en tu ordenador):
 *   npm run check:store              todos los mercados
 *   npm run check:store -- mx us     solo esos (por id)
 */
import { MARKETS, storeSearchUrl } from '../src/markets';

const only = process.argv.slice(2);
const markets = only.length ? MARKETS.filter(x => only.includes(x.id)) : MARKETS;
let bad = 0;
for (const mk of markets) {
  const url = storeSearchUrl(mk, 'KALLAX');
  try {
    const r = await fetch(url, { redirect: 'follow', headers: { 'user-agent': 'Mozilla/5.0 (comprobación de enlaces)' } });
    const final = new URL(r.url);
    if (r.status !== 200) { bad++; console.log(`✗ ${mk.id} → ${r.status} ${url}`); }
    else if (!final.pathname.startsWith(`/${mk.cc}/`)) { bad++; console.log(`✗ ${mk.id} → redirige a ${r.url} (¿el país no existe o cambió de idioma?)`); }
  } catch (e) { bad++; console.log(`✗ ${mk.id} ${url} → ${(e as Error).message}`); }
  await new Promise(res => setTimeout(res, 300)); // sin saturar la web
}
console.log(bad ? `⚠ ${bad} de ${markets.length} mercados con problemas` : `✓ la búsqueda responde en los ${markets.length} mercados`);
process.exitCode = bad ? 1 : 0;
