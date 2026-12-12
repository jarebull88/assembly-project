/**
 * Validación de la petición «no encuentro mi producto» (formulario de la portada). Función pura: la usan
 * la función de Cloudflare Pages (functions/api/request.ts) y las pruebas.
 */
export interface RequestInput { email: string; url: string; lang: string; }
export type RequestResult = { ok: true; value: RequestInput } | { ok: false; error: 'invalid' | 'spam' };

const EMAIL = /^[^\s@<>]+@[^\s@<>]+\.[^\s@<>]{2,}$/;
const LANGS = ['es', 'en', 'fr', 'de', 'it', 'pt'];

export function validateRequest(body: unknown): RequestResult {
  if (!body || typeof body !== 'object') return { ok: false, error: 'invalid' };
  const b = body as Record<string, unknown>;
  if (typeof b.website === 'string' && b.website.trim() !== '') return { ok: false, error: 'spam' };   // campo oculto: solo lo rellenan los bots
  if (b.consent !== true) return { ok: false, error: 'invalid' };
  const email = typeof b.email === 'string' ? b.email.trim().toLowerCase() : '';
  const url = typeof b.url === 'string' ? b.url.trim() : '';
  const lang = typeof b.lang === 'string' && LANGS.includes(b.lang) ? b.lang : 'es';
  if (email.length > 254 || !EMAIL.test(email)) return { ok: false, error: 'invalid' };
  if (url.length > 500) return { ok: false, error: 'invalid' };
  try {
    const u = new URL(url);
    if (u.protocol !== 'https:' && u.protocol !== 'http:') return { ok: false, error: 'invalid' };
    if (!u.hostname.includes('.')) return { ok: false, error: 'invalid' };
  } catch { return { ok: false, error: 'invalid' }; }
  return { ok: true, value: { email, url, lang } };
}
