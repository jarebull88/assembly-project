/**
 * Selector de país de la cabecera y enlaces a la tienda.
 * El país solo decide a qué web de IKEA lleva «Ficha del producto»; no cambia el idioma ni la dirección.
 * Sin elección guardada se usa el país de la conexión (Cloudflare, /api/geo; no se guarda) y, si no hay, la región
 * del navegador (es-MX → México). Solo se guarda lo que el
 * visitante elige a mano (localStorage, clave «market»): es una preferencia, no un seguimiento.
 */
import type { Lang } from '../config';
import { t } from '../i18n';
import { MARKETS, detectMarket, flagUrl, marketById, marketForCountry, marketLabel, storeSearchUrl, type Market } from '../markets';
import { HASH_MODE } from './routes';
import { ICON } from './icons';

const KEY = 'market';
const norm = (s: string) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '');

const stored = (): Market | undefined => { try { return marketById(localStorage.getItem(KEY)); } catch { return undefined; } };
let chosen: Market | undefined = stored();
/** país por IP (Cloudflare lo da en /api/geo): solo cuando el visitante no ha elegido; no se guarda en ningún sitio */
let geo: Market | undefined;
let geoAsked = false;
export const currentMarket = (lang: Lang): Market => chosen ?? geo ?? detectMarket(navigator.languages ?? [], lang);
async function askGeo(root: HTMLElement, lang: Lang) {
  if (geoAsked || chosen || HASH_MODE) return;
  geoAsked = true;
  try {
    const res = await fetch('/api/geo', { headers: { accept: 'application/json' } });
    if (!res.ok) return;
    const found = marketForCountry(((await res.json()) as { country?: string }).country, navigator.languages ?? []);
    if (found && !chosen) { geo = found; apply(root, lang); }
  } catch { /* sin red o sin función: se queda el país del navegador */ }
}

/** pinta el país actual en el selector y en los enlaces a la tienda de la página */
function apply(root: HTMLElement, lang: Lang) {
  const mk = currentMarket(lang);
  const btn = root.querySelector<HTMLElement>('[data-market-menu] summary');
  if (btn) {
    btn.querySelector('img')?.setAttribute('src', flagUrl(mk.cc));
    btn.querySelector('span')!.textContent = mk.cc.toUpperCase();
    btn.setAttribute('aria-label', `${t('menus.country')}: ${marketLabel(mk, lang)}`);
  }
  root.querySelectorAll<HTMLAnchorElement>('a[data-query]').forEach(a => {
    a.href = storeSearchUrl(mk, a.dataset.query!);
    a.querySelector('img')?.setAttribute('src', flagUrl(mk.cc));
  });
  root.querySelectorAll<HTMLElement>('[data-market]').forEach(b => b.toggleAttribute('aria-current', b.dataset.market === mk.id));
}

let closers = false;
/** un solo oyente para toda la página: clic fuera o Escape cierran los menús abiertos */
function closeOnOutside() {
  if (closers) return;
  closers = true;
  document.addEventListener('click', e => document.querySelectorAll<HTMLDetailsElement>('details.menu[open]').forEach(d => { if (!d.contains(e.target as Node)) d.open = false; }));
  document.addEventListener('keydown', e => { if (e.key === 'Escape') document.querySelectorAll<HTMLDetailsElement>('details.menu[open]').forEach(d => { d.open = false; (d.querySelector('summary') as HTMLElement | null)?.focus(); }); });
}

export function bindMenus(root: HTMLElement, lang: Lang) {
  closeOnOutside();
  void askGeo(root, lang);
  const menu = root.querySelector<HTMLDetailsElement>('[data-market-menu]');
  if (menu && !menu.querySelector('.menu-panel')) {
    const items = MARKETS.map(mk => ({ mk, label: marketLabel(mk, lang) })).sort((a, b) => a.label.localeCompare(b.label, lang));
    const panel = document.createElement('div');
    panel.className = 'menu-panel market-panel';
    panel.innerHTML = `<label class="menu-search">${ICON.search}<span class="sr">${t('menus.searchCountry')}</span><input type="search" placeholder="${t('menus.searchCountry')}" autocomplete="off"></label>
      <ul role="list">${items.map(({ mk, label }) => `<li data-q="${norm(label)} ${mk.cc}"><button type="button" data-market="${mk.id}"><img class="flag" src="${flagUrl(mk.cc)}" alt="" width="20" height="14" loading="lazy"><span>${label}</span>${ICON.check}</button></li>`).join('')}</ul>
      <p class="menu-empty" hidden>${t('menus.noCountry')}</p>`;
    menu.append(panel);
    const input = panel.querySelector('input')!;
    input.addEventListener('input', () => {
      const q = norm(input.value).trim();
      let n = 0;
      panel.querySelectorAll<HTMLElement>('li').forEach(li => { const ok = !q || li.dataset.q!.includes(q); li.hidden = !ok; if (ok) n++; });
      panel.querySelector<HTMLElement>('.menu-empty')!.hidden = n > 0;
    });
    panel.addEventListener('click', e => {
      const b = (e.target as HTMLElement).closest<HTMLElement>('[data-market]');
      if (!b) return;
      chosen = marketById(b.dataset.market);
      try { localStorage.setItem(KEY, b.dataset.market!); } catch { /* sin almacenamiento: vale solo para esta visita */ }
      apply(root, lang);
      menu.open = false;
      menu.querySelector('summary')?.focus();
    });
    menu.addEventListener('toggle', () => {
      if (!menu.open) return;
      // centra el país actual en la lista sin mover la página
      const list = panel.querySelector('ul')!, cur = panel.querySelector('[aria-current]');
      if (cur) list.scrollTop += cur.getBoundingClientRect().top - list.getBoundingClientRect().top - (list.clientHeight - cur.clientHeight) / 2;
      if (matchMedia('(pointer: fine)').matches) input.focus();
    });
  }
  // abrir uno cierra el otro
  root.querySelectorAll<HTMLDetailsElement>('details.menu').forEach(d => d.addEventListener('toggle', () => {
    if (d.open) root.querySelectorAll<HTMLDetailsElement>('details.menu[open]').forEach(o => { if (o !== d) o.open = false; });
  }));
  apply(root, lang);
}
