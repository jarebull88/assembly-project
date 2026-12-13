/**
 * Aviso de idioma: si el navegador pide un idioma que la web tiene y la página abierta está en otro, una barra
 * dice (en ese idioma) que existe esa versión. No redirige ni guarda nada: solo se ofrece al llegar a la web
 * (no cuando se navega dentro de ella) y se cierra con la X.
 */
import { LANGS, type Lang } from '../config';
import { tIn } from '../i18n';
import { HASH_MODE } from './routes';

const wanted = (languages: readonly string[]): Lang | undefined =>
  languages.map(l => l.toLowerCase().split('-')[0]).find((l): l is Lang => (LANGS as readonly string[]).includes(l));

let shown = false;
export function initLangBar(app: HTMLElement, lang: Lang) {
  if (shown || HASH_MODE) return;
  shown = true;    // una sola vez por carga: si no encaja ahora, no se vuelve a plantear al navegar
  let internal = false;
  try { internal = !!document.referrer && new URL(document.referrer).origin === location.origin; } catch { /* sin referrer */ }
  const other = wanted(navigator.languages ?? []);
  if (internal || !other || other === lang) return;
  const href = app.querySelector<HTMLAnchorElement>(`.site-head a[hreflang="${other}"]`)?.getAttribute('href');
  if (!href) return;
  const bar = document.createElement('div');
  bar.id = 'langbar';
  bar.setAttribute('role', 'region');
  bar.lang = other;
  bar.innerHTML = `<p>${tIn(other, 'langSuggest.text')}</p><a class="btn" href="${href}" hreflang="${other}">${tIn(other, 'langSuggest.go')}</a>
    <button type="button" class="ibtn" aria-label="${tIn(other, 'langSuggest.close')}">×</button>`;
  bar.querySelector('button')!.addEventListener('click', () => bar.remove());
  document.body.prepend(bar);
}
