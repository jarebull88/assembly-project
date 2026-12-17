/**
 * Sube a YouTube el vídeo de un producto (herramienta interna). Hay que haber generado antes el vídeo con `npm run video`.
 *
 *   npm run youtube -- <id> [--lang en] [--tutorial <id>] [--privacy private|unlisted|public] [--dry-run] [--force]
 *   npm run youtube -- <id> --set-thumbnail   pone la miniatura (thumbnail.jpg) al vídeo ya subido (lee su id de <nombre>.youtube.json)
 *   npm run youtube -- --auth        solo autoriza la cuenta (abre el navegador) y guarda el permiso
 *   Sin navegador en la misma máquina (sesión en la nube), en dos pasos:
 *   npm run youtube -- --auth-url                 imprime el enlace; se abre en cualquier navegador
 *   npm run youtube -- --auth-code '<dirección>'  recibe la dirección (o el código) a la que Google redirige y guarda el permiso
 *
 * Credenciales (fuera del repositorio, ver credentials/README.md): `youtube-client.json` (cliente OAuth de escritorio) en
 * $YOUTUBE_CREDENTIALS_DIR, ~/Documents/houssembly-credentials o credentials/. El permiso que concede la cuenta se guarda al
 * lado como `youtube-token.json`. Solo pide el alcance `youtube.upload` (subir; no puede borrar ni leer nada del canal).
 *
 * Por defecto el vídeo queda en PRIVADO: los proyectos de API sin auditar no pueden publicar, y así se revisa antes en
 * YouTube Studio. Sube vídeo, título, descripción y miniatura (la miniatura propia exige el canal verificado por teléfono).
 * Deja `<nombre>.youtube.json` con el id del vídeo (y no vuelve a subirlo salvo con --force).
 */
import { createHash, randomBytes } from 'node:crypto';
import { spawn } from 'node:child_process';
import { chmodSync, existsSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { createServer } from 'node:http';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { buildMetadata, credentialDirs, findCredentialDir, parseAuthPaste, parseClient, readText, videoFiles, type OAuthClient, type Privacy } from './youtube-lib';

const args = process.argv.slice(2);
const opt = (n: string, d?: string) => { const i = args.indexOf(`--${n}`); return i >= 0 ? args[i + 1] : d; };
const flag = (n: string) => args.includes(`--${n}`);
const SCOPE = 'https://www.googleapis.com/auth/youtube.upload';

const dirs = credentialDirs();
const credDir = findCredentialDir(dirs);
const id = args.find((a, i) => !a.startsWith('--') && !['--lang', '--tutorial', '--privacy', '--auth-code'].includes(args[i - 1] ?? ''));
const authOnly = flag('auth');
const authUrl = flag('auth-url'), authCode = opt('auth-code');
const PENDING = join(tmpdir(), 'houssembly-youtube-pending.json');
const MANUAL_REDIRECT = 'http://127.0.0.1:8085';
const dry = flag('dry-run');
if (!id && !authOnly && !authUrl && !authCode) fail('Uso: npm run youtube -- <id> [--lang en] [--tutorial <id>] [--privacy private] [--dry-run]   |   npm run youtube -- --auth');

function fail(msg: string): never { console.error(msg); process.exit(1); }

/* ---------- vídeo y metadatos ---------- */
let meta: ReturnType<typeof buildMetadata> | undefined;
let files: ReturnType<typeof videoFiles> | undefined;
if (id) {
  const lang = opt('lang', 'en')!, tutorial = opt('tutorial', '')!, privacy = opt('privacy', 'private') as Privacy;
  if (!['private', 'unlisted', 'public'].includes(privacy)) fail('--privacy debe ser private, unlisted o public');
  files = videoFiles(opt('out', 'video')!, id, lang, tutorial || 'assembly');
  for (const f of [files.mp4, files.txt]) if (!existsSync(f)) fail(`Falta ${f}: genera el vídeo antes con  npm run video -- ${id}`);
  const product = JSON.parse(readFileSync(join('products', id, 'product.json'), 'utf8')) as { name: string; reference: string };
  const ref = product.reference.replace(/^(\d{3})(\d{3})(\d{2})$/, '$1.$2.$3');
  meta = buildMetadata(readText(files.txt), { id, lang, reference: ref, name: product.name }, privacy);
  if (existsSync(files.done) && !flag('force') && !dry && !flag('set-thumbnail')) fail(`Ya está subido (${files.done}). Usa --force para subirlo de nuevo.`);
}

if (dry) {
  const mb = (statSync(files!.mp4).size / 1048576).toFixed(1);
  console.log(`Simulación (no se sube nada)\n  vídeo: ${files!.mp4} (${mb} MB)\n  miniatura: ${existsSync(files!.thumb) ? files!.thumb : '(no hay)'}`);
  console.log(`  privacidad: ${meta!.status.privacyStatus}\n  título: ${meta!.snippet.title}\n  etiquetas: ${meta!.snippet.tags.join(', ')}\n  descripción:\n${meta!.snippet.description.replace(/^/gm, '    ')}`);
  console.log(`\n  credenciales: ${credDir ?? `NO encontradas (se busca en: ${dirs.join(' · ')})`}`);
  process.exit(0);
}

if (!credDir) fail(`No encuentro youtube-client.json. Se busca en:\n  ${dirs.join('\n  ')}\nVer credentials/README.md.`);
const client: OAuthClient = parseClient(readFileSync(join(credDir, 'youtube-client.json'), 'utf8'));
const tokenFile = join(credDir, 'youtube-token.json');

/* ---------- OAuth: navegador + servidor local en 127.0.0.1 (PKCE) ---------- */
const b64 = (b: Buffer) => b.toString('base64url');

async function authorize(): Promise<void> {
  const verifier = b64(randomBytes(48)), state = b64(randomBytes(16));
  const server = createServer();
  await new Promise<void>(r => server.listen(0, '127.0.0.1', r));
  const port = (server.address() as { port: number }).port, redirect = `http://127.0.0.1:${port}`;
  const url = `${client.auth_uri}?${new URLSearchParams({
    client_id: client.client_id, redirect_uri: redirect, response_type: 'code', scope: SCOPE, access_type: 'offline', prompt: 'consent',
    state, code_challenge: b64(createHash('sha256').update(verifier).digest()), code_challenge_method: 'S256',
  })}`;
  console.log(`Abre este enlace para autorizar tu cuenta (se intenta abrir solo):\n\n${url}\n`);
  const opener = process.platform === 'darwin' ? ['open', [url]] : process.platform === 'win32' ? ['cmd', ['/c', 'start', '', url.replace(/&/g, '^&')]] : ['xdg-open', [url]];
  spawn(opener[0] as string, opener[1] as string[], { stdio: 'ignore', detached: true }).on('error', () => undefined).unref();
  const code = await new Promise<string>((resolve, reject) => {
    const t = setTimeout(() => reject(new Error('Pasaron 5 minutos sin autorizar')), 300_000);
    server.on('request', (req, res) => {
      const q = new URL(req.url ?? '/', redirect).searchParams;
      if (!q.has('code') && !q.has('error')) { res.writeHead(404).end(); return; }
      res.writeHead(200, { 'content-type': 'text/html; charset=utf-8' }).end('<p style="font:16px sans-serif">Listo. Ya puedes cerrar esta pestaña y volver al terminal.</p>');
      clearTimeout(t);
      if (q.get('state') !== state) reject(new Error('Respuesta con un «state» distinto: se descarta'));
      else if (q.get('error')) reject(new Error(`Google respondió: ${q.get('error')}`));
      else resolve(q.get('code')!);
    });
  }).finally(() => server.close());
  const tok = await tokenRequest({ grant_type: 'authorization_code', code, code_verifier: verifier, redirect_uri: redirect });
  if (!tok.refresh_token) throw new Error('Google no devolvió refresh_token. Revoca el acceso de la app en tu cuenta (Seguridad → Acceso de terceros) y repite.');
  writeFileSync(tokenFile, JSON.stringify({ refresh_token: tok.refresh_token }, null, 2));
  try { chmodSync(tokenFile, 0o600); } catch { /* Windows */ }
  console.log(`Autorizado. Permiso guardado en ${tokenFile}`);
}

/** sesión en la nube: el enlace se abre en otro navegador y la dirección a la que Google redirige (que no carga) se pega después */
function manualUrl() {
  const verifier = b64(randomBytes(48)), state = b64(randomBytes(16));
  writeFileSync(PENDING, JSON.stringify({ verifier, state, redirect: MANUAL_REDIRECT }), { mode: 0o600 });
  console.log(`Abre este enlace en tu navegador y autoriza:\n\n${client.auth_uri}?${new URLSearchParams({
    client_id: client.client_id, redirect_uri: MANUAL_REDIRECT, response_type: 'code', scope: SCOPE, access_type: 'offline', prompt: 'consent',
    state, code_challenge: b64(createHash('sha256').update(verifier).digest()), code_challenge_method: 'S256',
  })}\n\nGoogle te llevará a una página que da error («no se puede conectar»): es normal. Copia la dirección COMPLETA de la barra y pégala.`);
}

async function manualCode(pasted: string) {
  if (!existsSync(PENDING)) throw new Error('Primero ejecuta --auth-url (y usa el enlace que da en esta misma sesión).');
  const p = JSON.parse(readFileSync(PENDING, 'utf8')) as { verifier: string; state: string; redirect: string };
  const { code, state } = parseAuthPaste(pasted);
  if (state && state !== p.state) throw new Error('El «state» no coincide: usa el enlace más reciente de --auth-url.');
  const tok = await tokenRequest({ grant_type: 'authorization_code', code, code_verifier: p.verifier, redirect_uri: p.redirect });
  if (!tok.refresh_token) throw new Error('Google no devolvió refresh_token. Revoca el acceso de la app en tu cuenta (Seguridad → Acceso de terceros) y repite.');
  writeFileSync(tokenFile, JSON.stringify({ refresh_token: tok.refresh_token }, null, 2));
  try { chmodSync(tokenFile, 0o600); } catch { /* Windows */ }
  console.log(`Autorizado. Permiso guardado en ${tokenFile}`);
}

async function tokenRequest(params: Record<string, string>): Promise<{ access_token: string; refresh_token?: string }> {
  const r = await fetch(client.token_uri, { method: 'POST', body: new URLSearchParams({ client_id: client.client_id, client_secret: client.client_secret, ...params }) });
  const j = await r.json() as { access_token?: string; refresh_token?: string; error?: string; error_description?: string };
  if (!r.ok || !j.access_token) throw new Error(`OAuth: ${j.error ?? r.status} ${j.error_description ?? ''}`.trim());
  return { access_token: j.access_token, refresh_token: j.refresh_token };
}

async function accessToken(): Promise<string> {
  if (!existsSync(tokenFile)) await authorize();
  const { refresh_token } = JSON.parse(readFileSync(tokenFile, 'utf8')) as { refresh_token: string };
  try { return (await tokenRequest({ grant_type: 'refresh_token', refresh_token })).access_token; }
  catch (e) { throw new Error(`${(e as Error).message}\nSi el permiso caducó o se revocó, borra ${tokenFile} y vuelve a ejecutar.`); }
}

/* ---------- subida: «resumable» (una sola petición con todo el archivo) + miniatura ---------- */
async function api(res: Response, what: string) {
  if (res.ok) return res;
  const t = await res.text();
  const quota = /quotaExceeded|uploadLimitExceeded/.test(t) ? '\n(Cuota diaria agotada: se reinicia a medianoche, hora del Pacífico.)' : '';
  throw new Error(`${what}: HTTP ${res.status} ${t.slice(0, 400)}${quota}`);
}

async function setThumbnail(token: string) {
  const f = files!;
  if (!existsSync(f.done)) fail(`No hay ${f.done}: el vídeo aún no se ha subido con este script.`);
  if (!existsSync(f.thumb)) fail(`Falta ${f.thumb}: genérala con  npm run video -- ${id} --thumb-only`);
  const { videoId } = JSON.parse(readFileSync(f.done, 'utf8')) as { videoId: string };
  await api(await fetch(`https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${videoId}&uploadType=media`, {
    method: 'POST', headers: { authorization: `Bearer ${token}`, 'content-type': 'image/jpeg' }, body: readFileSync(f.thumb) }), 'Poner la miniatura');
  console.log(`Miniatura puesta en https://youtu.be/${videoId}`);
}

async function upload(token: string) {
  const f = files!, m = meta!, size = statSync(f.mp4).size;
  const init = await api(await fetch('https://www.googleapis.com/upload/youtube/v3/videos?uploadType=resumable&part=snippet,status', {
    method: 'POST',
    headers: { authorization: `Bearer ${token}`, 'content-type': 'application/json; charset=UTF-8', 'x-upload-content-length': String(size), 'x-upload-content-type': 'video/mp4' },
    body: JSON.stringify(m),
  }), 'Iniciar la subida');
  const where = init.headers.get('location');
  if (!where) throw new Error('YouTube no devolvió la dirección de subida');
  console.log(`Subiendo ${(size / 1048576).toFixed(1)} MB…`);
  const done = await (await api(await fetch(where, { method: 'PUT', headers: { 'content-type': 'video/mp4', 'content-length': String(size) }, body: readFileSync(f.mp4) }), 'Subir el vídeo')).json() as { id: string; status?: { privacyStatus?: string } };
  let thumb = 'sin miniatura';
  if (existsSync(f.thumb)) {
    try {
      await api(await fetch(`https://www.googleapis.com/upload/youtube/v3/thumbnails/set?videoId=${done.id}&uploadType=media`, {
        method: 'POST', headers: { authorization: `Bearer ${token}`, 'content-type': 'image/jpeg' }, body: readFileSync(f.thumb) }), 'Poner la miniatura');
      thumb = 'miniatura puesta';
    } catch (e) { thumb = `miniatura NO puesta (${(e as Error).message.slice(0, 160)}); ¿canal verificado por teléfono?`; }
  }
  writeFileSync(f.done, JSON.stringify({ videoId: done.id, url: `https://youtu.be/${done.id}`, privacy: done.status?.privacyStatus ?? m.status.privacyStatus, uploadedAt: new Date().toISOString() }, null, 2) + '\n');
  console.log(`Subido (${thumb}): https://youtu.be/${done.id}\nRevísalo y publícalo en https://studio.youtube.com/video/${done.id}/edit`);
}

try {
  if (authUrl) manualUrl();
  else if (authCode) await manualCode(authCode);
  else if (authOnly) await authorize();
  else if (flag('set-thumbnail')) await setThumbnail(await accessToken());
  else await upload(await accessToken());
} catch (e) {
  fail(`\n${(e as Error).message}`);
}
