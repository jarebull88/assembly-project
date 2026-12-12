/**
 * POST /api/request — «¿No encuentras tu producto?»: guarda el email y el enlace del producto en D1 (binding DB,
 * tabla `requests`). Se consulta desde Cloudflare (D1) o pidiéndoselo a Claude. Límites: 5 al día por email y 300 al día en total.
 * Cloudflare Pages compila esta carpeta al desplegar; no la toca el build de Vite.
 */
import { validateRequest } from '../../src/requestValidation';

interface D1 {
  prepare(sql: string): { bind(...v: unknown[]): { first<T>(): Promise<T | null>; run(): Promise<unknown> } };
}
interface Env { DB: D1 }

const json = (body: object, status = 200) => new Response(JSON.stringify(body), { status, headers: { 'content-type': 'application/json', 'cache-control': 'no-store' } });
const ALLOWED = [/^https:\/\/houssembly\.com$/, /^https:\/\/([a-z0-9-]+\.)?houssembly\.pages\.dev$/, /^http:\/\/localhost(:\d+)?$/];

export const onRequestPost = async ({ request, env }: { request: Request; env: Env }) => {
  const origin = request.headers.get('origin') ?? '';
  if (!ALLOWED.some(r => r.test(origin))) return json({ ok: false, error: 'forbidden' }, 403);
  if (!(request.headers.get('content-type') ?? '').includes('application/json')) return json({ ok: false, error: 'invalid' }, 400);
  let body: unknown;
  try { body = await request.json(); } catch { return json({ ok: false, error: 'invalid' }, 400); }
  const v = validateRequest(body);
  if (!v.ok) return v.error === 'spam' ? json({ ok: true }) : json({ ok: false, error: 'invalid' }, 400);   // a los bots se les dice que bien y no se guarda
  const since = new Date(Date.now() - 24 * 3600 * 1000).toISOString();
  const mine = await env.DB.prepare('SELECT COUNT(*) AS n FROM requests WHERE email = ? AND created_at > ?').bind(v.value.email, since).first<{ n: number }>();
  const all = await env.DB.prepare('SELECT COUNT(*) AS n FROM requests WHERE created_at > ?').bind(since).first<{ n: number }>();
  if ((mine?.n ?? 0) >= 5 || (all?.n ?? 0) >= 300) return json({ ok: false, error: 'limit' }, 429);
  await env.DB.prepare('INSERT INTO requests (created_at, email, url, lang) VALUES (?, ?, ?, ?)').bind(new Date().toISOString(), v.value.email, v.value.url, v.value.lang).run();
  return json({ ok: true });
};

export const onRequest = () => json({ ok: false, error: 'method' }, 405);
