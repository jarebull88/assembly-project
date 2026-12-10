/**
 * Copia a public/flags/<país>.svg las banderas de los mercados de src/markets.ts
 * (del paquete country-flag-icons, MIT, solo como herramienta de desarrollo).
 * Se ejecuta a mano al cambiar la lista de mercados: `npm run flags`.
 */
import { copyFileSync, existsSync, mkdirSync, readdirSync, rmSync } from 'node:fs';
import { join } from 'node:path';
import { MARKETS } from '../src/markets';

const root = join(import.meta.dirname, '..');
const out = join(root, 'public', 'flags');
mkdirSync(out, { recursive: true });
const wanted = new Set(MARKETS.map(x => x.cc));
for (const f of readdirSync(out)) if (!wanted.has(f.replace(/\.svg$/, ''))) { rmSync(join(out, f)); console.log(`− ${f} (ya no hay mercado)`); }
let n = 0;
for (const cc of new Set(MARKETS.map(x => x.cc))) {
  const from = join(root, 'node_modules', 'country-flag-icons', '3x2', `${cc.toUpperCase()}.svg`);
  if (!existsSync(from)) { console.error(`✗ sin bandera para ${cc}`); process.exitCode = 1; continue; }
  copyFileSync(from, join(out, `${cc}.svg`));
  n++;
}
console.log(`✓ ${n} banderas en public/flags/`);
