/**
 * Genera preview/guias-montaje.html: la web entera en un solo archivo
 * (JS, CSS y tipografías incrustados) para compartir una vista previa.
 * Uso: npm run build:single
 */
import { mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';

const dist = 'dist-single';
const html = readFileSync(join(dist, 'index.html'), 'utf8');
const assets = readdirSync(join(dist, 'assets'));
const js = assets.filter(f => f.endsWith('.js')).map(f => readFileSync(join(dist, 'assets', f), 'utf8')).join('\n');
const css = assets.filter(f => f.endsWith('.css')).map(f => readFileSync(join(dist, 'assets', f), 'utf8')).join('\n');
const title = html.match(/<title>(.*?)<\/title>/)?.[1] ?? '';
const out = `<title>Guías de montaje</title>
<meta name="claude:viewport-fit-sides" content="cover">
<meta name="theme-color" content="#f4f3ef">
<style>${css}</style>
<div id="app"></div>
<script type="module">${js.replace(/<\/script/gi, '<\\/script')}</script>
`;
mkdirSync('preview', { recursive: true });
writeFileSync('preview/guias-montaje.html', out);
console.log(`preview/guias-montaje.html · ${(out.length / 1024).toFixed(0)} KB${title ? '' : ''}`);
