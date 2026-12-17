/**
 * Piezas puras de la subida a YouTube (sin red): dónde están las credenciales, cómo se lee el
 * `.youtube.txt` que genera `npm run video` y qué metadatos se envían. Probado en tests/youtube.test.ts.
 */
import { existsSync, readFileSync } from 'node:fs';
import { homedir } from 'node:os';
import { join } from 'node:path';

/** carpetas donde se busca (en la nube, el repositorio privado `houssembly-secrets` clonado al lado del proyecto) `youtube-client.json`, por orden (ver credentials/README.md) */
export function credentialDirs(env: Record<string, string | undefined> = process.env, home = homedir(), repo = process.cwd()): string[] {
  return [env.YOUTUBE_CREDENTIALS_DIR, join(repo, '..', 'houssembly-secrets'), join(home, 'Documents', 'houssembly-credentials'), join(repo, 'credentials')].filter((d): d is string => !!d);
}

/** la primera carpeta que tiene el cliente OAuth; el token se guarda al lado */
export function findCredentialDir(dirs: string[], exists: (p: string) => boolean = existsSync): string | undefined {
  return dirs.find(d => exists(join(d, 'youtube-client.json')));
}

export interface OAuthClient { client_id: string; client_secret: string; auth_uri: string; token_uri: string }

/** el JSON que descarga Google Cloud para una «aplicación de escritorio» (`installed`) */
export function parseClient(json: string): OAuthClient {
  const raw = JSON.parse(json) as { installed?: Partial<OAuthClient>; web?: unknown };
  const c = raw.installed;
  if (!c) throw new Error('El JSON no es de una «aplicación de escritorio» (falta la clave "installed"). Crea el cliente OAuth de ese tipo en Google Cloud.');
  if (!c.client_id || !c.client_secret) throw new Error('Al JSON del cliente le faltan client_id o client_secret.');
  return { client_id: c.client_id, client_secret: c.client_secret, auth_uri: c.auth_uri ?? 'https://accounts.google.com/o/oauth2/v2/auth', token_uri: c.token_uri ?? 'https://oauth2.googleapis.com/token' };
}

/** YouTube no admite < ni > en título y descripción */
const clean = (s: string) => s.replace(/[<>]/g, '');

/** `.youtube.txt`: primera línea = título; el resto (tras la línea en blanco) = descripción */
export function parseYoutubeTxt(txt: string): { title: string; description: string } {
  const [first, ...rest] = txt.replace(/\r\n/g, '\n').split('\n');
  const title = clean(first.trim()).slice(0, 100);
  if (!title) throw new Error('El .youtube.txt no tiene título en la primera línea.');
  return { title, description: clean(rest.join('\n').trim()).slice(0, 5000) };
}

export type Privacy = 'private' | 'unlisted' | 'public';

export interface UploadMeta { id: string; lang: string; reference: string; name: string }

/** cuerpo de `videos.insert`: por defecto en privado (los proyectos de API sin auditar no pueden publicar) */
export function buildMetadata(txt: string, m: UploadMeta, privacy: Privacy = 'private') {
  const { title, description } = parseYoutubeTxt(txt);
  return {
    snippet: {
      title, description, categoryId: '26', defaultLanguage: m.lang, defaultAudioLanguage: m.lang,
      tags: [m.name, `${m.name} assembly`, `${m.name} instructions`, m.reference, 'assembly instructions', 'how to assemble', 'furniture assembly', '3D'].slice(0, 15),
    },
    status: { privacyStatus: privacy, selfDeclaredMadeForKids: false, embeddable: true, license: 'youtube' },
  };
}

/** vídeo y archivos de `npm run video` para un producto */
export function videoFiles(root: string, id: string, lang: string, name: string) {
  const dir = join(root, id, lang);
  return { dir, mp4: join(dir, `${name}.mp4`), txt: join(dir, `${name}.youtube.txt`), thumb: join(dir, 'thumbnail.jpg'), done: join(dir, `${name}.youtube.json`) };
}

export const readText = (p: string) => readFileSync(p, 'utf8');

/** de lo que pega el usuario (la dirección entera a la que Google redirige, o solo el código) saca el código y el state */
export function parseAuthPaste(pasted: string): { code: string; state?: string } {
  const t = pasted.trim();
  if (/^https?:\/\//.test(t)) {
    const q = new URL(t).searchParams;
    if (q.get('error')) throw new Error(`Google respondió: ${q.get('error')}`);
    const code = q.get('code');
    if (!code) throw new Error('La dirección no trae «code=…». Copia la dirección completa de la barra del navegador.');
    return { code, state: q.get('state') ?? undefined };
  }
  const code = t.replace(/^code=/, '').split('&')[0];
  if (!code) throw new Error('No hay código');
  return { code };
}

/** palabras clave del canal como las pide YouTube: separadas por espacios y, si tienen espacios, entre comillas */
export function channelKeywords(csv: string): string {
  return csv.split(',').map(k => k.trim()).filter(Boolean).map(k => (/\s/.test(k) ? `"${k}"` : k)).join(' ');
}

/** qué vídeos faltan en la lista: los de `wanted` que no están ya (sin repetir) */
export function planPlaylist(existing: string[], wanted: string[]): string[] {
  const have = new Set(existing);
  return [...new Set(wanted)].filter(v => !have.has(v));
}
