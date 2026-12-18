/**
 * Pone el banner y la descripción del canal de YouTube con la API (una sola vez; herramienta interna).
 *
 *   npm run youtube:channel -- --dry-run          muestra lo que se enviaría
 *   npm run youtube:channel -- --auth-url         enlace de autorización (permiso AMPLIO, solo para esto)
 *   npm run youtube:channel -- --auth-code '<dirección>'   recibe la dirección a la que Google redirige y APLICA los cambios
 *
 * Usa el alcance completo `youtube`, que el de subir vídeos no cubre (channels.update y channelBanners.insert). Ese permiso se
 * autoriza una vez y se guarda en houssembly-secrets (youtube-token-full.json, ver youtube-full.ts). La foto de perfil no se puede cambiar por la API.
 * Lee assets/youtube/banner.png y assets/youtube/canal.json (se generan con `npm run video -- --channel`).
 */
import { existsSync, readFileSync, statSync } from 'node:fs';
import { join } from 'node:path';
import { authUrl, exchange, savedAccess } from './youtube-full';
import { channelKeywords, credentialDirs, findCredentialDir, parseClient } from './youtube-lib';

const args = process.argv.slice(2);
const opt = (n: string) => { const i = args.indexOf(`--${n}`); return i >= 0 ? args[i + 1] : undefined; };
const fail = (m: string): never => { console.error(m); process.exit(1); };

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
    console.log(`Abre este enlace con la cuenta del canal y autoriza (permiso amplio, se guarda en el repositorio privado):\n\n${authUrl(client)}\n\nGoogle te llevará a una página que da error: es normal. Copia la dirección COMPLETA y pégala.`);
    return;
  }
  const pasted = opt('auth-code');
  const access = pasted ? await exchange(client, dir!, pasted) : await savedAccess(client, dir!);
  if (!access) fail('Falta el permiso amplio: ejecuta --auth-url y después --auth-code <dirección> (solo la primera vez).');
  const auth = { authorization: `Bearer ${access}` };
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
