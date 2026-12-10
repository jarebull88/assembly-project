/**
 * Genera preview/guias-montaje.html: la web entera en un solo archivo
 * (JS, CSS y tipografías incrustados) para compartir una vista previa.
 * Uso: npm run build:single
 */
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { extname, join } from 'node:path';

const dist = 'dist-single';
const html = readFileSync(join(dist, 'index.html'), 'utf8');
const assets = readdirSync(join(dist, 'assets'));
const js = assets.filter(f => f.endsWith('.js')).map(f => readFileSync(join(dist, 'assets', f), 'utf8')).join('\n');
const css = assets.filter(f => f.endsWith('.css')).map(f => readFileSync(join(dist, 'assets', f), 'utf8')).join('\n');
// imágenes de products/*/media incrustadas (la vista previa no puede cargar archivos sueltos)
const media = {};
const mime = { '.jpg': 'image/jpeg', '.jpeg': 'image/jpeg', '.png': 'image/png', '.webp': 'image/webp', '.svg': 'image/svg+xml' };
for (const id of readdirSync('products')) {
  let files = [];
  try { files = readdirSync(join('products', id, 'media')); } catch { continue; }
  for (const f of files) if (mime[extname(f)]) media[`${id}/${f}`] = `data:${mime[extname(f)]};base64,${readFileSync(join('products', id, 'media', f)).toString('base64')}`;
}
// ilustraciones de herramientas y personas (public/flat)
for (const f of readdirSync(join('public', 'flat'))) if (mime[extname(f)]) media[`flat/${f}`] = `data:${mime[extname(f)]};base64,${readFileSync(join('public', 'flat', f)).toString('base64')}`;
// banderas de los mercados (public/flags)
for (const f of readdirSync(join('public', 'flags'))) if (mime[extname(f)]) media[`flags/${f}`] = `data:${mime[extname(f)]};base64,${readFileSync(join('public', 'flags', f)).toString('base64')}`;
const out = `<title>Guías de montaje</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="theme-color" content="#f4f3ef">
<style>${css}</style>
<div id="app"></div>
<script>window.__MEDIA__=${JSON.stringify(media)}</script>
<script type="module">${js.replace(/<\/script/gi, '<\\/script')}</script>
`;
mkdirSync('preview', { recursive: true });
writeFileSync('preview/guias-montaje.html', out);
console.log(`preview/guias-montaje.html · ${(out.length / 1024).toFixed(0)} KB`);
