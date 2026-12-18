/**
 * Permiso amplio de YouTube (alcance `youtube`: listas de reproducción y ajustes del canal). Se autoriza UNA vez
 * (`--auth-url` / `--auth-code '<dirección>'`) y el permiso de renovación se guarda como `youtube-token-full.json` junto al
 * cliente, en el repositorio privado `houssembly-secrets` (nunca en este repo público). Revocable en la cuenta de Google →
 * Seguridad → Acceso de terceros. Lo usan youtube-playlist.ts y youtube-channel.ts.
 */
import { createHash, randomBytes } from 'node:crypto';
import { chmodSync, existsSync, readFileSync, writeFileSync } from 'node:fs';
import { tmpdir } from 'node:os';
import { join } from 'node:path';
import { parseAuthPaste, type OAuthClient } from './youtube-lib';

export const SCOPE = 'https://www.googleapis.com/auth/youtube';
const REDIRECT = 'http://127.0.0.1:8085';
const PENDING = join(tmpdir(), 'houssembly-youtube-full-pending.json');
const b64 = (b: Buffer) => b.toString('base64url');
const tokenFile = (dir: string) => join(dir, 'youtube-token-full.json');

async function tokenRequest(client: OAuthClient, params: Record<string, string>) {
  const r = await fetch(client.token_uri, { method: 'POST', body: new URLSearchParams({ client_id: client.client_id, client_secret: client.client_secret, ...params }) });
  const j = await r.json() as { access_token?: string; refresh_token?: string; error?: string; error_description?: string };
  if (!r.ok || !j.access_token) throw new Error(`OAuth: ${j.error ?? r.status} ${j.error_description ?? ''}`.trim());
  return j as { access_token: string; refresh_token?: string };
}

/** enlace de autorización (guarda lo necesario para el paso siguiente) */
export function authUrl(client: OAuthClient): string {
  const verifier = b64(randomBytes(48)), state = b64(randomBytes(16));
  writeFileSync(PENDING, JSON.stringify({ verifier, state }), { mode: 0o600 });
  return `${client.auth_uri}?${new URLSearchParams({
    client_id: client.client_id, redirect_uri: REDIRECT, response_type: 'code', scope: SCOPE, access_type: 'offline', prompt: 'consent', state,
    code_challenge: b64(createHash('sha256').update(verifier).digest()), code_challenge_method: 'S256' })}`;
}

/** cambia la dirección pegada por un permiso, lo guarda en `dir` y devuelve un acceso para usarlo ya */
export async function exchange(client: OAuthClient, dir: string, pasted: string): Promise<string> {
  if (!existsSync(PENDING)) throw new Error('Primero ejecuta --auth-url (en esta misma sesión).');
  const p = JSON.parse(readFileSync(PENDING, 'utf8')) as { verifier: string; state: string };
  const { code, state } = parseAuthPaste(pasted);
  if (state && state !== p.state) throw new Error('El «state» no coincide: usa el enlace más reciente de --auth-url.');
  const tok = await tokenRequest(client, { grant_type: 'authorization_code', code, code_verifier: p.verifier, redirect_uri: REDIRECT });
  if (!tok.refresh_token) throw new Error('Google no devolvió refresh_token. Revoca el acceso de la app en tu cuenta (Seguridad → Acceso de terceros) y repite.');
  writeFileSync(tokenFile(dir), JSON.stringify({ refresh_token: tok.refresh_token }, null, 2));
  try { chmodSync(tokenFile(dir), 0o600); } catch { /* Windows */ }
  console.log(`Permiso amplio guardado en ${tokenFile(dir)}`);
  return tok.access_token;
}

/** acceso a partir del permiso guardado (undefined si todavía no se autorizó) */
export async function savedAccess(client: OAuthClient, dir: string): Promise<string | undefined> {
  if (!existsSync(tokenFile(dir))) return undefined;
  const { refresh_token } = JSON.parse(readFileSync(tokenFile(dir), 'utf8')) as { refresh_token: string };
  try { return (await tokenRequest(client, { grant_type: 'refresh_token', refresh_token })).access_token; }
  catch (e) { throw new Error(`${(e as Error).message}\nSi el permiso caducó o se revocó, borra ${tokenFile(dir)} y autoriza de nuevo (--auth-url).`); }
}
