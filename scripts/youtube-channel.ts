/**
 * Pone el banner y la descripción del canal de YouTube con la API (una sola vez; herramienta interna).
 *
 *   npm run youtube:channel -- --dry-run          muestra lo que se enviaría
 *   npm run youtube:channel -- --auth-url         enlace de autorización (permiso AMPLIO, solo para esto)
 *   npm run youtube:channel -- --auth-code '<dirección>'   recibe la dirección a la que Google redirige y APLICA los cambios
 *
 * Usa el alcance completo `youtube`, que el de subir vídeos no cubre (channels.update y channelBanners.insert). Ese permiso se
 * usa en el momento y NO se guarda: no se escribe ningún token en disco. La foto de perfil no se puede cambiar por la API.
 * Lee assets/youtube/banner.png y assets/youtube/canal.json (se generan con `npm run video -- --channel`).
 */
import { createHash, randomBytes } from 'node:crypto';
import { existsSync, readFileSync, statSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { channelKeywords, credentialDirs, findCredentialDir, parseAuthPaste, parseClient } from './youtube-lib';

const args = process.argv.slice(2);
const opt = (n: string) => { const i = args.indexOf(`--${n}`); return i >= 0 ? args[i + 1] : undefined; };
const SCOPE = 'https://www.googleapis.com/auth/youtube';
const REDIRECT = 'http://127.0.0.1:8085';
const PENDING = join(tmpdir(), 'houssembly-youtube-channel-pending.json');
const fail = (m: string): never => { console.error(m); process.exit(1); };
const b64 = (b: Buffer) => b.toString('base64url');

const canal = JSON.parse(readFileSync('assets/youtube/canal.json', 'utf8')) as { descripcion: string; palabras_clave: string; idioma: string };
const BANNER = 'assets/youtube/banner.png';
if (!existsSync(BANNER)) fail(`Falta ${BANNER}: genera las imágenes con  npm run video -- --channel`);
const bannerMB = statSync(BANNER).size / 1048576;
if (bannerMB > 6) fail(`El banner pesa ${bannerMB.toFixed(1)} MB (máximo 6)`);
const keywords = channelKeywords(canal.palabras_clave);

if (args.includes('--dry-run')) {
  console.log(`Simulación (no se envía nada)\n  banner: ${BANNER} (${bannerMB.toFixed(2)} MB)\n  idioma: ${canal.idioma}\n  palabras clave (${keywords.length}/500): ${keywords}\n  descripción (${canal.descripcion.length}/1000):\n${canal.descripcion.replace(/^/gm, '    ')}`);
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
      code_challenge: b64(createHash('sha256').update(verifier).digest()), code_challenge_method: 'S256',
    })}\n\nGoogle te llevará a una página que da error: es normal. Copia la dirección COMPLETA y pégala.`);
    return;
  }
  const pasted = opt('auth-code');
  if (!pasted) fail('Uso: --dry-run | --auth-url | --auth-code <dirección>');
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

  // canal actual: se conserva todo lo que ya tiene (título, país…) y solo se cambian descripción, palabras clave, idioma y banner
  const cur = await api(await fetch('https://www.googleapis.com/youtube/v3/channels?part=id,snippet,brandingSettings&mine=true', { headers: auth }), 'Leer el canal');
  const ch = cur.items?.[0];
  if (!ch) throw new Error('Esta cuenta no tiene canal de YouTube.');
  console.log(`Canal: ${ch.snippet?.title} (${ch.id})`);

  const up = await api(await fetch('https://www.googleapis.com/upload/youtube/v3/channelBanners/insert?uploadType=media', {
    method: 'POST', headers: { ...auth, 'content-type': 'image/png' }, body: readFileSync(BANNER) }), 'Subir el banner');
  console.log('Banner subido.');

  const branding = ch.brandingSettings ?? {};
  const body = { id: ch.id, brandingSettings: {
    ...branding,
    channel: { ...(branding.channel ?? {}), description: canal.descripcion, keywords, defaultLanguage: canal.idioma },
    image: { ...(branding.image ?? {}), bannerExternalUrl: up.url },
  } };
  await api(await fetch('https://www.googleapis.com/youtube/v3/channels?part=brandingSettings', {
    method: 'PUT', headers: { ...auth, 'content-type': 'application/json' }, body: JSON.stringify(body) }), 'Actualizar el canal');
  const after = await api(await fetch('https://www.googleapis.com/youtube/v3/channels?part=brandingSettings&mine=true', { headers: auth }), 'Comprobar');
  const b = after.items?.[0]?.brandingSettings;
  console.log(`Hecho.\n  descripción: ${(b?.channel?.description ?? '').slice(0, 80).replace(/\n/g, ' ')}…\n  palabras clave: ${b?.channel?.keywords}\n  banner: ${b?.image?.bannerExternalUrl ? 'puesto' : 'NO aparece'}`);
}
main().catch(e => fail(`\n${(e as Error).message}`));
