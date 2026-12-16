/**
 * Contenido de /llms.txt (https://llmstxt.org): resumen de la web en Markdown para modelos y asistentes.
 * El texto fijo está en scripts/llms.template.md; aquí solo se rellenan los idiomas, las guías (desde el catálogo,
 * así que lo aparcado no sale) y las páginas de información. Función pura: la usa scripts/prerender.ts y se prueba en tests/llms.test.ts.
 */
import { BASE_LANG, INFO_PAGES, LANGS, SITE_URL, type InfoPage, type Lang } from './config';
import { formatRef, pt, setLang, t, tIn } from './i18n';
import { refsOf, type Entry } from './app/catalog';
import { fullName, guidePath, homePath, infoPath } from './app/routes';

const abs = (p: string) => `${SITE_URL}${p}`;

export function buildLlmsTxt(catalog: Map<string, Entry>, template: string): string {
  setLang(BASE_LANG as Lang);
  const guides = [...catalog.values()]
    .sort((a, b) => fullName(a).localeCompare(fullName(b)) || a.product.reference.localeCompare(b.product.reference))
    .map(e => {
      const p = e.product, sub = pt(e.texts, 'subtitle');
      const finishes = p.variants.length ? ` Acabados: ${refsOf(e).map(r => `${pt(e.texts, `variants.${r}.label`)} ${formatRef(r)}`).join(', ')}.` : '';
      const d = p.dimensions, a = p.assembly;
      const facts = [
        d?.width_cm && d?.height_cm ? `${[d.width_cm, d.height_cm, d.depth_cm].filter(Boolean).map(n => String(n).replace('.', ',')).join('×')} cm` : '',
        a ? `${a.people} ${a.people === 1 ? 'persona' : 'personas'}` : '',
        a?.wallFix ? 'se fija a la pared' : '',
      ].filter(Boolean).join(', ');
      return `- [${fullName(e)}, ${sub} (${formatRef(p.reference)})](${abs(guidePath(e, BASE_LANG as Lang))}):${facts ? ` ${facts}.` : ''}${finishes}`;
    }).join('\n');
  const info = (Object.keys(INFO_PAGES) as InfoPage[]).map(k => `- [${t(`pages.${k}.title`)}](${abs(infoPath(k, BASE_LANG as Lang))})`).join('\n');
  return template
    .replace('{{LANGS}}', LANGS.map(l => `- [${tIn(l, 'langName')}](${abs(homePath(l))})`).join('\n'))
    .replace('{{GUIDES}}', guides)
    .replace('{{INFO}}', info)
    .replaceAll('{{SITE}}', SITE_URL)
    .replace(/\n{3,}/g, '\n\n').trimEnd() + '\n';
}
