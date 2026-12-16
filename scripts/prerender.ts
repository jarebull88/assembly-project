/**
 * Genera las páginas estáticas a partir del build de Vite (dist/index.html como
 * plantilla): una por idioma y producto, con todo el contenido en el HTML, más
 * sitemap.xml, robots.txt, llms.txt, 404.html y las imágenes de products/<id>/media/.
 * Se ejecuta al final de `npm run build`.
 */
import { execSync } from 'node:child_process';
import { cpSync, existsSync, mkdirSync, readFileSync, readdirSync, writeFileSync } from 'node:fs';
import { dirname, join } from 'node:path';
import { BASE_LANG, INFO_PAGES, LANGS, SITE_URL, type InfoPage, type Lang } from '../src/config';
import { initI18n, setLang, type Dict } from '../src/i18n';
import { buildCatalog, mediaUrl, refsOf, variantData } from '../src/app/catalog';
import { guidePage, headTags, homePage, infoPage, notFoundPage, type Page } from '../src/app/pages';
import { absolute } from '../src/app/routes';
import { buildLlmsTxt } from '../src/llms';

const root = join(import.meta.dirname, '..');
const dist = join(root, 'dist');
const json = (p: string) => JSON.parse(readFileSync(p, 'utf8'));

initI18n(Object.fromEntries(LANGS.map(l => [l, json(join(root, 'src/i18n', `${l}.json`)) as Dict])));

const products: Record<string, unknown> = {};
const texts: Record<string, Record<string, unknown>> = {};
for (const dir of readdirSync(join(root, 'products'))) {
  const f = join(root, 'products', dir, 'product.json');
  if (!existsSync(f)) continue;
  products[dir] = json(f);
  texts[dir] = Object.fromEntries(LANGS.filter(l => existsSync(join(root, 'products', dir, 'i18n', `${l}.json`)))
    .map(l => [l, json(join(root, 'products', dir, 'i18n', `${l}.json`))]));
}
const catalog = buildCatalog(products, texts);

const template = readFileSync(join(dist, 'index.html'), 'utf8');
if (!template.includes('<!--app-head-->') || !template.includes('<!--app-body-->')) throw new Error('dist/index.html sin marcadores <!--app-head--> / <!--app-body-->');

function write(path: string, page: Page, lang: Lang) {
  const html = template
    .replace('<html lang="es">', `<html lang="${lang}">`)
    .replace('<!--app-head-->', headTags(page, lang))
    .replace('<div id="app"><!--app-body--></div>', `<div id="app" data-page="${page.key}">${page.body}</div>`);
  const file = join(dist, path.endsWith('.html') ? path : join(path, 'index.html'));
  mkdirSync(dirname(file), { recursive: true });
  writeFileSync(file, html);
}

const lastmod = (dir?: string) => {
  try { return execSync(`git log -1 --format=%cs -- ${dir ?? '.'}`, { cwd: root }).toString().trim() || today; } catch { return today; }
};
const today = new Date().toISOString().slice(0, 10);
const urls: { loc: string; alternates: Partial<Record<Lang, string>>; lastmod: string; images: string[] }[] = [];

for (const lang of LANGS) {
  setLang(lang);
  const home = homePage(catalog, lang);
  write(home.path, home, lang);
  urls.push({ loc: home.path, alternates: home.alternates, lastmod: lastmod('products'), images: [] });
  if (lang === BASE_LANG) write('/', home, lang); // la raíz muestra la portada en el idioma base (canonical → /es/)
  for (const k of Object.keys(INFO_PAGES) as InfoPage[]) {
    const page = infoPage(k, lang);
    write(page.path, page, lang);
    urls.push({ loc: page.path, alternates: page.alternates, lastmod: lastmod('src/i18n'), images: [] });
  }
  for (const e of catalog.values()) {
    // una página por referencia (principal y variantes); solo la principal va al sitemap, las demás llevan canonical a ella
    for (const ref of refsOf(e)) {
      const page = guidePage(e, lang, ref, catalog);
      write(page.path, page, lang);
      if (ref !== e.product.reference) continue;
      const imgs = [...refsOf(e).map(r => mediaUrl(e.product.id, variantData(e, r).photo)), mediaUrl(e.product.id, e.product.media.dimensions)].filter(Boolean) as string[];
      urls.push({ loc: page.path, alternates: page.alternates, lastmod: lastmod(`products/${e.product.id}`), images: [...new Set(imgs)] });
    }
  }
}
setLang(BASE_LANG as Lang);
write('/404.html', notFoundPage(BASE_LANG as Lang), BASE_LANG as Lang);

// imágenes publicables (solo media/, nunca source/)
for (const e of catalog.values()) {
  const from = join(root, 'products', e.product.id, 'media');
  if (existsSync(from)) cpSync(from, join(dist, 'products', e.product.id, 'media'), { recursive: true, filter: f => !f.endsWith('.gitkeep') });
}

const xml = (s: string) => s.replace(/&/g, '&amp;').replace(/</g, '&lt;');
writeFileSync(join(dist, 'sitemap.xml'), `<?xml version="1.0" encoding="UTF-8"?>
<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9" xmlns:xhtml="http://www.w3.org/1999/xhtml" xmlns:image="http://www.google.com/schemas/sitemap-image/1.1">
${urls.map(u => `  <url>
    <loc>${xml(absolute(u.loc))}</loc>
    <lastmod>${u.lastmod}</lastmod>
${Object.entries(u.alternates).map(([l, p]) => `    <xhtml:link rel="alternate" hreflang="${l}" href="${xml(absolute(p!))}"/>`).join('\n')}
    <xhtml:link rel="alternate" hreflang="x-default" href="${xml(absolute(u.alternates[BASE_LANG as Lang]!))}"/>
${u.images.map(i => `    <image:image><image:loc>${xml(absolute(i))}</image:loc></image:image>\n`).join('')}  </url>`).join('\n')}
</urlset>
`);
writeFileSync(join(dist, 'llms.txt'), buildLlmsTxt(catalog, readFileSync(join(root, 'scripts/llms.template.md'), 'utf8')));
writeFileSync(join(dist, 'robots.txt'), `User-agent: *\nAllow: /\n\nSitemap: ${SITE_URL}/sitemap.xml\n`);

const variantPages = [...catalog.values()].reduce((n, e) => n + e.product.variants.length, 0) * LANGS.length;
console.log(`✓ ${urls.length} páginas${variantPages ? ` + ${variantPages} de variantes` : ''} + raíz + 404 · sitemap.xml · robots.txt · llms.txt (${SITE_URL})`);
if (SITE_URL.includes('.example')) console.warn('⚠ SITE_URL es provisional (src/config.ts): cámbialo antes de publicar.');
