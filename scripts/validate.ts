/**
 * Valida todos los productos: esquema, carpeta = id, referencias a piezas,
 * biblioteca, cámaras, estados, imágenes y textos completos en cada idioma.
 * Se ejecuta en `npm run build`; un error para el build.
 */
import { existsSync, readdirSync, readFileSync } from 'node:fs';
import { join } from 'node:path';
import { LIBRARY } from '../library';
import { LANGS } from '../src/config';
import { buildCatalog, refsOf } from '../src/app/catalog';
import { slug } from '../src/app/routes';
import { product as productSchema, productText, type ModelNode, type Product } from '../src/engine/schema';

const root = join(import.meta.dirname, '..');
const errors: string[] = [];
const err = (where: string, msg: string) => errors.push(`✗ ${where}: ${msg}`);
const readJson = (p: string) => JSON.parse(readFileSync(p, 'utf8'));

function get(obj: unknown, key: string): unknown {
  return key.split('.').reduce<unknown>((o, k) => (o && typeof o === 'object' ? (o as Record<string, unknown>)[k] : undefined), obj);
}

/* textos de interfaz: mismas claves en todos los idiomas */
const uiKeys = (o: unknown, pre = ''): string[] => Object.entries(o as object).flatMap(([k, v]) =>
  typeof v === 'object' ? uiKeys(v, `${pre}${k}.`) : [`${pre}${k}`]);
const ui = Object.fromEntries(LANGS.map(l => [l, readJson(join(root, 'src/i18n', `${l}.json`))]));
for (const l of LANGS) for (const k of uiKeys(ui.es)) if (get(ui[l], k) === undefined) err(`src/i18n/${l}.json`, `falta "${k}"`);

const dirs = readdirSync(join(root, 'products'), { withFileTypes: true }).filter(d => d.isDirectory()).map(d => d.name);
let checked = 0;

for (const dir of dirs) {
  const base = join(root, 'products', dir);
  const where = `products/${dir}`;
  if (!existsSync(join(base, 'product.json'))) {
    console.log(`· ${where}: sin product.json (solo material de trabajo), se omite`);
    continue;
  }
  const parsed = productSchema.safeParse(readJson(join(base, 'product.json')));
  if (!parsed.success) {
    parsed.error.issues.forEach(i => err(where, `${i.path.join('.')}: ${i.message}`));
    continue;
  }
  const p: Product = parsed.data;
  checked++;
  if (p.id !== dir) err(where, `la carpeta debe llamarse como el id (${p.id})`);

  // piezas del modelo
  const ids = new Set<string>();
  const uses = new Map<string, string>();
  const partNames: { part: string; lib?: string }[] = [];
  const walk = (n: ModelNode) => {
    uses.set(n.id, n.use);
    if (ids.has(n.id)) err(where, `id de pieza repetido: ${n.id}`);
    ids.add(n.id);
    if (n.use !== 'group' && !LIBRARY.has(n.use)) err(where, `"${n.use}" no existe en la biblioteca (pieza ${n.id})`);
    n.children?.forEach(walk);
  };
  p.model.forEach(walk);
  const part = (ctx: string, id?: string) => { if (id && !ids.has(id)) err(where, `${ctx}: pieza desconocida "${id}"`); };

  // claves de texto que el producto necesita
  const keys = new Set<string>(['subtitle', ...p.assembly.tools]);
  // variantes: nombre del acabado de cada referencia (también la principal) y subtítulo de la tienda de cada variante
  if (p.variants.length) {
    keys.add(`variants.${p.reference}.label`);
    p.variants.forEach(v => { keys.add(`variants.${v.reference}.label`); keys.add(`variants.${v.reference}.subtitle`); });
  }
  p.variants.forEach(v => { if (v.photo && !existsSync(join(base, 'media', v.photo))) err(where, `variants ${v.reference}: no existe media/${v.photo}`); });
  const checkActions = (ctx: string, actions: Product['steps'][number]['actions']) => actions.forEach((a, i) => {
    const c = `${ctx} acción ${i} (${a.do})`;
    if ('part' in a && a.part) (Array.isArray(a.part) ? a.part : [a.part]).forEach(x => part(c, x));
    if ('in' in a) part(c, a.in);
    if (a.do === 'label') keys.add(a.text);
    if (a.do === 'cable' && a.keys.some(k => k.pts.length !== a.keys[0].pts.length)) err(where, `${c}: todos los fotogramas del cable deben tener los mismos puntos`);
  });
  for (const [name, st] of Object.entries(p.states)) {
    Object.keys(st.nodes).forEach(k => part(`estado ${name}`, k));
    checkActions(`estado ${name}`, st.actions);
  }
  const stepIds = new Set<string>();
  for (const s of p.steps) {
    if (stepIds.has(s.id)) err(where, `paso repetido: ${s.id}`);
    stepIds.add(s.id);
    if (typeof s.camera === 'string' && !p.cameras[s.camera]) err(where, `paso ${s.id}: cámara desconocida "${s.camera}"`);
    s.use.forEach(u => { if (!p.states[u]) err(where, `paso ${s.id}: estado desconocido "${u}"`); });
    Object.keys(s.state).forEach(k => part(`paso ${s.id}`, k));
    checkActions(`paso ${s.id}`, s.actions);
    s.zoom.forEach((z, i) => part(`paso ${s.id} detalle ${i}`, z.in));
    s.actions.forEach(a => { if (a.t[1] > s.duration + 0.001 && a.do !== 'cable') err(where, `paso ${s.id}: acción ${a.do} termina después de la duración`); });
    keys.add(`steps.${s.id}.title`);
    s.parts.forEach(x => {
      part(`paso ${s.id} piezas`, x.part);
      const use = uses.get(x.part);
      partNames.push({ part: x.part, lib: use?.startsWith('lib:') ? `lib.${use.slice(4)}` : undefined });
    });
    s.notes.forEach(n => keys.add(n.text));
  }

  // tutoriales (tutorials): pasos existentes, ids únicos, enlaces sin ambigüedad y un nombre por idioma
  const vids = new Set<string>();
  p.tutorials.forEach((v, i) => {
    if (vids.has(v.id)) err(where, `tutorial repetido: ${v.id}`);
    vids.add(v.id);
    keys.add(`tutorials.${v.id}`);
    v.steps.forEach(sid => { if (!stepIds.has(sid)) err(where, `tutorial ${v.id}: paso desconocido "${sid}"`); });
    if (new Set(v.steps).size !== v.steps.length) err(where, `tutorial ${v.id}: paso repetido`);
    // los pasos de los demás tutoriales se enlazan como #<id>-<paso>: ningún paso puede empezar así
    if (i > 0) p.steps.forEach(s => { if (s.id.startsWith(`${v.id}-`)) err(where, `paso ${s.id}: no puede empezar por "${v.id}-" (es el prefijo del tutorial ${v.id})`); });
  });
  if (p.tutorials.length) p.steps.forEach(s => { if (!p.tutorials.some(v => v.steps.includes(s.id))) err(where, `paso ${s.id}: no está en ningún tutorial`); });

  // imágenes
  for (const [k, f] of Object.entries(p.media)) if (f && !existsSync(join(base, 'media', f))) err(where, `media.${k}: no existe media/${f}`);

  // textos por idioma
  for (const l of LANGS) {
    const file = join(base, 'i18n', `${l}.json`);
    if (!existsSync(file)) { err(where, `falta i18n/${l}.json`); continue; }
    const tp = productText.safeParse(readJson(file));
    if (!tp.success) { tp.error.issues.forEach(i => err(`${where}/i18n/${l}.json`, `${i.path.join('.')}: ${i.message}`)); continue; }
    for (const k of keys) if (get(tp.data, k) === undefined && get(ui[l], k) === undefined) err(`${where}/i18n/${l}.json`, `falta "${k}"`);
    for (const { part: id, lib } of partNames)
      if (get(tp.data, `parts.${id}`) === undefined && !(lib && get(ui[l], lib) !== undefined))
        err(`${where}/i18n/${l}.json`, `falta el nombre de la pieza "${id}" (parts.${id}${lib ? ` o ${lib} en src/i18n` : ''})`);
  }
}

// direcciones únicas por idioma
{
  const prods: Record<string, unknown> = {}, txs: Record<string, Record<string, unknown>> = {};
  for (const dir of dirs) {
    const f = join(root, 'products', dir, 'product.json');
    if (!existsSync(f)) continue;
    prods[dir] = readJson(f);
    txs[dir] = Object.fromEntries(LANGS.filter(l => existsSync(join(root, 'products', dir, 'i18n', `${l}.json`))).map(l => [l, readJson(join(root, 'products', dir, 'i18n', `${l}.json`))]));
  }
  const cat = buildCatalog(prods, txs);
  for (const l of LANGS) {
    const seen = new Map<string, string>();
    for (const e of cat.values()) {
      for (const ref of refsOf(e)) {
        const s = slug(e, l, ref);
        if (seen.has(s)) err(`products/${e.product.id}`, `la dirección /${l}/…/${s}/ ya la usa ${seen.get(s)}`);
        seen.set(s, e.product.id);
      }
    }
  }
  // artículos relacionados: nunca a sí mismo; los que aún no tienen guía se avisan (aparecerán al publicarla)
  const known = new Set([...cat.values()].flatMap(refsOf));
  for (const e of cat.values()) if (!e.product.added) err(`products/${e.product.id}`, 'falta `added` (fecha de alta ISO en UTC, p. ej. 2026-12-11T11:31:09Z): ordena «Últimas guías añadidas» en la portada');
  for (const e of cat.values()) for (const r of e.product.related) {
    if (refsOf(e).includes(r)) err(`products/${e.product.id}`, `related: ${r} es una referencia del propio producto`);
    else if (!known.has(r)) console.log(`· products/${e.product.id}: related ${r} aún no tiene guía (se mostrará cuando exista)`);
  }
  // una referencia no puede estar en dos guías
  const owner = new Map<string, string>();
  for (const e of cat.values()) for (const ref of refsOf(e)) {
    if (owner.has(ref)) err(`products/${e.product.id}`, `la referencia ${ref} ya está en ${owner.get(ref)}`);
    owner.set(ref, e.product.id);
  }
}

if (errors.length) {
  console.error(errors.join('\n'));
  console.error(`\n${errors.length} error(es).`);
  process.exit(1);
}
console.log(`✓ ${checked} producto(s) válidos · ${LIBRARY.size} piezas en la biblioteca · idiomas: ${LANGS.join(', ')}`);
