/**
 * Crea (o completa) la lista de reproducción de un producto con todos sus vídeos subidos (herramienta interna).
 *
 *   npm run youtube:playlist -- <NOMBRE> [--lang en] [--privacy private|unlisted|public] --dry-run
 *   npm run youtube:playlist -- <NOMBRE> --auth-url
 *   npm run youtube:playlist -- <NOMBRE> --auth-code '<dirección>'     crea la lista y añade los vídeos que falten
 *
 * <NOMBRE> es el nombre del producto (LACK, KALLAX…): entran los vídeos de `video/<id>/<idioma>/*.youtube.json` (los que sube
 * `npm run youtube`) de todos los productos con ese nombre. Crear listas exige el permiso amplio `youtube` (el de subir no
 * basta): se autoriza una vez y el permiso se guarda en houssembly-secrets (youtube-token-full.json, ver youtube-full.ts). Si la lista ya existe (mismo título) solo añade los que faltan.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { authUrl, exchange, savedAccess } from './youtube-full';
import { credentialDirs, findCredentialDir, parseClient, planPlaylist } from './youtube-lib';

const args = process.argv.slice(2);
const opt = (n: string) => { const i = args.indexOf(`--${n}`); return i >= 0 ? args[i + 1] : undefined; };
const NAME = args.find((a, i) => !a.startsWith('--') && !['--lang', '--privacy', '--auth-code'].includes(args[i - 1] ?? ''));
const lang = opt('lang') ?? 'en', privacy = opt('privacy') ?? 'private';
const fail = (m: string): never => { console.error(m); process.exit(1); };
if (!NAME) fail('Uso: npm run youtube:playlist -- <NOMBRE> [--dry-run | --auth-url | --auth-code <dirección>]');
if (!['private', 'unlisted', 'public'].includes(privacy)) fail('--privacy debe ser private, unlisted o public');

/** vídeos ya subidos de los productos con ese nombre */
const videos: { id: string; productId: string; videoId: string }[] = [];
for (const pid of existsSync('video') ? readdirSync('video') : []) {
  const pj = join('products', pid, 'product.json');
  if (!existsSync(pj) || (JSON.parse(readFileSync(pj, 'utf8')) as { name: string }).name.toLowerCase() !== NAME!.toLowerCase()) continue;
  const dir = join('video', pid, lang);
  for (const f of existsSync(dir) ? readdirSync(dir).filter(x => x.endsWith('.youtube.json')) : []) {
    videos.push({ id: f, productId: pid, videoId: (JSON.parse(readFileSync(join(dir, f), 'utf8')) as { videoId: string }).videoId });
  }
}
if (!videos.length) fail(`No hay vídeos subidos de «${NAME}» en video/*/${lang}/*.youtube.json`);
const title = NAME!;
const description = (await import('../src/i18n/' + lang + '.json', { with: { type: 'json' } })).default.video.playlistDesc.replace('{name}', NAME!) as string;

if (args.includes('--dry-run')) {
  console.log(`Simulación\n  lista: «${title}» (${privacy})\n  descripción: ${description}\n  vídeos:\n${videos.map(v => `    ${v.productId} → https://youtu.be/${v.videoId}`).join('\n')}`);
  process.exit(0);
}

const dir = findCredentialDir(credentialDirs());
if (!dir) fail('No encuentro youtube-client.json (ver credentials/README.md).');
const client = parseClient(readFileSync(join(dir!, 'youtube-client.json'), 'utf8'));

async function main() {
  if (args.includes('--auth-url')) {
    console.log(`Abre este enlace con la cuenta del canal y autoriza (permiso amplio, se guarda en el repositorio privado):\n\n${authUrl(client)}\n\nGoogle te llevará a una página que da error: es normal. Copia la dirección COMPLETA y pégala.`);
    return;
  }
  const pasted = opt('auth-code');
  const access = pasted ? await exchange(client, dir!, pasted) : await savedAccess(client, dir!);
  if (!access) fail('Falta el permiso amplio: ejecuta --auth-url y después --auth-code <dirección> (solo la primera vez).');
  const auth = { authorization: `Bearer ${access}` };
  const api = async (res: Response, what: string) => { if (!res.ok) throw new Error(`${what}: HTTP ${res.status} ${(await res.text()).slice(0, 500)}`); return res.json() as Promise<any>; };

  // ¿ya existe una lista con ese título?
  const mine = await api(await fetch('https://www.googleapis.com/youtube/v3/playlists?part=snippet&mine=true&maxResults=50', { headers: auth }), 'Leer las listas');
  let created = false;
  let listId: string | undefined = mine.items?.find((l: any) => l.snippet?.title?.toLowerCase() === title.toLowerCase())?.id;
  if (listId) console.log(`La lista «${title}» ya existe (${listId}).`);
  else {
    const c = await api(await fetch('https://www.googleapis.com/youtube/v3/playlists?part=snippet,status', { method: 'POST', headers: { ...auth, 'content-type': 'application/json' },
      body: JSON.stringify({ snippet: { title, description, defaultLanguage: lang }, status: { privacyStatus: privacy } }) }), 'Crear la lista');
    listId = c.id as string;
    created = true;
    console.log(`Lista «${title}» creada (${listId}).`);
  }
  // una lista recién creada tarda un instante en estar disponible: se sabe que está vacía y no se lee
  const items = created ? { items: [] } : await api(await fetch(`https://www.googleapis.com/youtube/v3/playlistItems?part=contentDetails&playlistId=${listId}&maxResults=50`, { headers: auth }), 'Leer la lista');
  const toAdd = planPlaylist((items.items ?? []).map((i: any) => i.contentDetails.videoId as string), videos.map(v => v.videoId));
  for (const videoId of toAdd) {
    // si la lista aún no se ve (404), se reintenta unos segundos
    for (let intento = 0; ; intento++) {
      const res = await fetch('https://www.googleapis.com/youtube/v3/playlistItems?part=snippet', { method: 'POST', headers: { ...auth, 'content-type': 'application/json' },
        body: JSON.stringify({ snippet: { playlistId: listId, resourceId: { kind: 'youtube#video', videoId } } }) });
      if (res.status === 404 && intento < 5) { await new Promise(r => setTimeout(r, 3000)); continue; }
      await api(res, `Añadir ${videoId}`);
      break;
    }
    console.log(`  añadido https://youtu.be/${videoId}`);
  }
  console.log(toAdd.length ? `Hecho: ${toAdd.length} vídeo(s) añadidos.` : 'No faltaba ningún vídeo.');
  console.log(`https://www.youtube.com/playlist?list=${listId}`);
}
main().catch(e => fail(`\n${(e as Error).message}`));
