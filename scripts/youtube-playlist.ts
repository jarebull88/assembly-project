/**
 * Crea (o completa) la lista de reproducción de un producto con todos sus vídeos subidos (herramienta interna).
 *
 *   npm run youtube:playlist -- <NOMBRE> [--lang en] [--privacy private|unlisted|public] --dry-run
 *   npm run youtube:playlist -- <NOMBRE> --auth-url
 *   npm run youtube:playlist -- <NOMBRE> --auth-code '<dirección>'     crea la lista y añade los vídeos que falten
 *
 * <NOMBRE> es el nombre del producto (LACK, KALLAX…): entran los vídeos de `video/<id>/<idioma>/*.youtube.json` (los que sube
 * `npm run youtube`) de todos los productos con ese nombre. Crear listas exige el permiso amplio `youtube` (el de subir no
 * basta): se usa en el momento y no se guarda ningún token. Si la lista ya existe (mismo título) solo añade los que faltan.
 */
import { createHash, randomBytes } from 'node:crypto';
import { existsSync, readdirSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { credentialDirs, findCredentialDir, parseAuthPaste, parseClient, planPlaylist } from './youtube-lib';

const args = process.argv.slice(2);
const opt = (n: string) => { const i = args.indexOf(`--${n}`); return i >= 0 ? args[i + 1] : undefined; };
const NAME = args.find((a, i) => !a.startsWith('--') && !['--lang', '--privacy', '--auth-code'].includes(args[i - 1] ?? ''));
const lang = opt('lang') ?? 'en', privacy = opt('privacy') ?? 'private';
const SCOPE = 'https://www.googleapis.com/auth/youtube', REDIRECT = 'http://127.0.0.1:8085';
const PENDING = join(tmpdir(), 'houssembly-youtube-playlist-pending.json');
const fail = (m: string): never => { console.error(m); process.exit(1); };
const b64 = (b: Buffer) => b.toString('base64url');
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
    const verifier = b64(randomBytes(48)), state = b64(randomBytes(16));
    writeFileSync(PENDING, JSON.stringify({ verifier, state }), { mode: 0o600 });
    console.log(`Abre este enlace con la cuenta del canal y autoriza (permiso amplio, de un solo uso):\n\n${client.auth_uri}?${new URLSearchParams({
      client_id: client.client_id, redirect_uri: REDIRECT, response_type: 'code', scope: SCOPE, prompt: 'consent', state,
      code_challenge: b64(createHash('sha256').update(verifier).digest()), code_challenge_method: 'S256' })}\n\nGoogle te llevará a una página que da error: es normal. Copia la dirección COMPLETA y pégala.`);
    return;
  }
  const pasted = opt('auth-code');
  if (!pasted) fail('Falta --auth-url o --auth-code <dirección>');
  if (!existsSync(PENDING)) fail('Primero ejecuta --auth-url (en esta misma sesión).');
  const p = JSON.parse(readFileSync(PENDING, 'utf8')) as { verifier: string; state: string };
  const { code, state } = parseAuthPaste(pasted!);
  if (state && state !== p.state) fail('El «state» no coincide: usa el enlace más reciente de --auth-url.');
  const r = await fetch(client.token_uri, { method: 'POST', body: new URLSearchParams({
    client_id: client.client_id, client_secret: client.client_secret, grant_type: 'authorization_code', code, code_verifier: p.verifier, redirect_uri: REDIRECT }) });
  const tok = await r.json() as { access_token?: string; error?: string; error_description?: string };
  if (!r.ok || !tok.access_token) fail(`OAuth: ${tok.error ?? r.status} ${tok.error_description ?? ''}`);
  const auth = { authorization: `Bearer ${tok.access_token}` };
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
