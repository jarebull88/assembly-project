/**
 * Comprueba los enlaces a la web de IKEA (necesita salida a ikea.com: ejecutar en tu ordenador):
 *   npm run check:store              fichas de todos los productos + búsqueda en todos los mercados
 *   npm run check:store -- mx us     la búsqueda solo en esos mercados (por id de src/markets.ts)
 * 1. Cada enlace de ficha (officialUrl y storeUrls de cada producto y variante) debe responder 200 y seguir siendo una ficha.
 * 2. La búsqueda de reserva (países sin ficha conocida) debe responder 200 en cada mercado.
 */
import { existsSync, readFileSync, readdirSync } from 'node:fs';
import { join } from 'node:path';
import { MARKETS, storeLink } from '../src/markets';

const root = join(import.meta.dirname, '..');
const only = process.argv.slice(2);
const markets = only.length ? MARKETS.filter(x => only.includes(x.id)) : MARKETS;

const urls: { id: string; url: string }[] = [];
let query = 'KALLAX';
for (const dir of readdirSync(join(root, 'products'))) {
  const f = join(root, 'products', dir, 'product.json');
  if (!existsSync(f)) continue;
  const p = JSON.parse(readFileSync(f, 'utf8'));
  query = p.name;
  for (const x of [p, ...(p.variants ?? [])]) for (const url of [x.officialUrl, ...(x.storeUrls ?? [])].filter(Boolean)) urls.push({ id: `${p.id} ${x.reference ?? ''}`.trim(), url });
}

const wait = () => new Promise(res => setTimeout(res, 300)); // sin saturar la web
async function get(url: string) {
  const r = await fetch(url, { redirect: 'follow', headers: { 'user-agent': 'Mozilla/5.0 (comprobación de enlaces)' } });
  return { status: r.status, final: r.url };
}

let bad = 0;
console.log(`Fichas (${urls.length})`);
for (const { id, url } of urls) {
  try {
    const { status, final } = await get(url);
    if (status !== 200 || !new URL(final).pathname.includes('/p/')) { bad++; console.log(`✗ ${id} → ${status} ${final}`); }
  } catch (e) { bad++; console.log(`✗ ${id} ${url} → ${(e as Error).message}`); }
  await wait();
}
console.log(`Búsqueda de reserva (${markets.length} mercados, «${query}»)`);
for (const mk of markets) {
  const { url } = storeLink(mk, [], query);
  try {
    const { status } = await get(url);
    if (status !== 200) { bad++; console.log(`✗ ${mk.id} → ${status} ${url}`); }
  } catch (e) { bad++; console.log(`✗ ${mk.id} ${url} → ${(e as Error).message}`); }
  await wait();
}
console.log(bad ? `⚠ ${bad} enlaces con problemas` : '✓ todos los enlaces responden');
process.exitCode = bad ? 1 : 0;
