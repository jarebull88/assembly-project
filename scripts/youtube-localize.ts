/**
 * Traduce el título y la descripción de los vídeos ya subidos (YouTube «localizations»): cada espectador ve la ficha en su
 * idioma aunque el vídeo esté en inglés. El enlace de cada traducción apunta a la ficha de la web en ese idioma.
 *
 *   npm run youtube:localize -- --all [--langs es,fr,de,it,pt] [--dry-run]
 *   npm run youtube:localize -- <id> [--tutorial <id>] [--dry-run]
 *
 * Lee los vídeos subidos de video/<id>/en/<nombre>.youtube.json y actualiza cada uno (videos.update, ~50 unidades de cuota),
 * con el permiso amplio guardado (youtube-full.ts). No toca el vídeo ni el texto en inglés: solo añade las traducciones.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { createServer } from 'vite';
import { savedAccess } from './youtube-full';
import { credentialDirs, findCredentialDir, parseClient } from './youtube-lib';
import { youtubeDescription, youtubeTitle, type TextMeta } from './youtube-text';

const args = process.argv.slice(2);
const opt = (n: string) => { const i = args.indexOf(`--${n}`); return i >= 0 ? args[i + 1] : undefined; };
const fail = (m: string): never => { console.error(m); process.exit(1); };
const langs = (opt('langs') ?? 'es,fr,de,it,pt').split(',').filter(l => l !== 'en');
const all = args.includes('--all'), dry = args.includes('--dry-run');
const id = args.find((a, i) => !a.startsWith('--') && !['--langs', '--tutorial'].includes(args[i - 1] ?? ''));
if (!all && !id) fail('Uso: npm run youtube:localize -- --all | <id> [--tutorial <id>]  [--langs es,fr,de,it,pt] [--dry-run]');

interface Item { id: string; tutorial: string; videoId: string }
const items: Item[] = [];
for (const pid of existsSync('video') ? readdirSync('video') : []) {
  if (!all && pid !== id) continue;
  const dir = join('video', pid, 'en');
  for (const f of existsSync(dir) ? readdirSync(dir).filter(x => x.endsWith('.youtube.json')) : []) {
    const name = f.replace('.youtube.json', '');
    if (opt('tutorial') !== undefined && name !== opt('tutorial')) continue;
    items.push({ id: pid, tutorial: name === 'assembly' ? '' : name, videoId: (JSON.parse(readFileSync(join(dir, f), 'utf8')) as { videoId: string }).videoId });
  }
}
if (!items.length) fail('No hay vídeos subidos que traducir (video/*/en/*.youtube.json).');

const dir = findCredentialDir(credentialDirs());
if (!dir && !dry) fail('No encuentro youtube-client.json (ver credentials/README.md).');
const access = dry ? undefined : await savedAccess(parseClient(readFileSync(join(dir!, 'youtube-client.json'), 'utf8')), dir!);
if (!dry && !access) fail('Falta el permiso amplio guardado (youtube-token-full.json): ver scripts/youtube-full.ts');

const server = await createServer({ server: { port: 0, host: '127.0.0.1' }, logLevel: 'error' });
await server.listen();
const base = server.resolvedUrls!.local[0].replace(/\/$/, '');
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
let done = 0;
try {
  const page = await browser.newPage({ viewport: { width: 640, height: 360 } });
  for (const it of items) {
    const localizations: Record<string, { title: string; description: string }> = {};
    for (const lang of langs) {
      await page.goto(`${base}/video.html?id=${encodeURIComponent(it.id)}&lang=${lang}&tutorial=${encodeURIComponent(it.tutorial)}`);
      await page.waitForSelector('body[data-ready], body[data-error]', { timeout: 60_000 });
      const err = await page.evaluate(() => document.body.dataset.error);
      if (err) throw new Error(`${it.id} (${lang}): ${err}`);
      const m = await page.evaluate(() => (window as unknown as { __video: { meta: unknown } }).__video.meta) as TextMeta;
      localizations[lang] = { title: youtubeTitle(m), description: youtubeDescription(m) };
    }
    if (dry) {
      console.log(`\n== ${it.id}${it.tutorial ? ` (${it.tutorial})` : ''} → https://youtu.be/${it.videoId}`);
      for (const [l, v] of Object.entries(localizations)) console.log(`  [${l}] ${v.title}`);
      if (items.length === 1 || args.includes('--verbose')) console.log(`\n[${langs[0]}] descripción:\n${localizations[langs[0]].description}`);
      continue;
    }
    const auth = { authorization: `Bearer ${access}` };
    const cur = await (await fetch(`https://www.googleapis.com/youtube/v3/videos?part=snippet&id=${it.videoId}`, { headers: auth })).json() as { items?: { snippet: Record<string, unknown> }[]; error?: unknown };
    const sn = cur.items?.[0]?.snippet;
    if (!sn) throw new Error(`No encuentro el vídeo ${it.videoId} (${JSON.stringify(cur.error ?? '').slice(0, 200)})`);
    const body = { id: it.videoId, snippet: { title: sn.title, description: sn.description, categoryId: sn.categoryId, tags: sn.tags, defaultLanguage: 'en' }, localizations };
    const r = await fetch('https://www.googleapis.com/youtube/v3/videos?part=snippet,localizations', { method: 'PUT', headers: { ...auth, 'content-type': 'application/json' }, body: JSON.stringify(body) });
    if (!r.ok) throw new Error(`${it.id}${it.tutorial ? ` (${it.tutorial})` : ''}: HTTP ${r.status} ${(await r.text()).slice(0, 400)}`);
    done++;
    console.log(`✓ ${it.id}${it.tutorial ? ` (${it.tutorial})` : ''} → ${langs.join(', ')}`);
  }
  if (!dry) console.log(`\nHecho: ${done} vídeo(s) con traducciones.`);
} finally {
  await browser.close();
  await server.close();
}
