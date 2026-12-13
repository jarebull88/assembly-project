import '@fontsource/ibm-plex-sans/400.css';
import '@fontsource/ibm-plex-sans/500.css';
import '@fontsource/ibm-plex-sans/600.css';
import '@fontsource/ibm-plex-mono/400.css';
import '@fontsource/ibm-plex-mono/500.css';
import './styles.css';
import '../i18n/load';
import { SITE_URL } from '../config';
import { setLang } from '../i18n';
import { bindMenus } from './menus';
import { initConsent } from './consent';
import { initLangBar } from './langbar';
import { HASH_MODE, fold, guidePath, parseLocation, type Route } from './routes';

/**
 * Arranque. En la web publicada cada página llega ya generada (scripts/prerender.ts)
 * y aquí solo se activan el buscador y el reproductor. En desarrollo y en la vista
 * previa de un solo archivo, la página se genera en el navegador.
 * El reproductor 3D (Three.js) se descarga solo al abrirlo.
 */
const app = document.getElementById('app')!;
/** la función vive en el mismo dominio; en la vista previa de un solo archivo no existe y el formulario muestra el error */
const SITE_API = HASH_MODE ? SITE_URL : '';
let route: Route = parseLocation(location);
let closePlayer: (() => void) | undefined;
let playerStep: string | undefined;
let playerTutorial: string | undefined;
let playAllNext = false;
let heroes: import('./hero3d').Hero[] = [];

/** la guía de una referencia, descargando solo ese producto */
const entryOf = async (ref?: string) => (await import('./products')).loadEntry(ref);

const pageKey = (r: Route) => (r.kind === 'guide' ? `guide:${r.ref}:${r.lang}` : r.kind === 'info' ? `info:${r.page}:${r.lang}` : `${r.kind === 'home' ? 'home' : '404'}:${r.lang}`);

async function render() {
  route = parseLocation(location);
  setLang(route.lang);
  const key = pageKey(route);
  if (app.dataset.page !== key) {
    closePlayerNow();
    const [{ homePage, guidePage, infoPage, notFoundPage }, { loadCatalog }, { findByRef }] = await Promise.all([import('./pages'), import('./products'), import('./routes')]);
    const CATALOG = await loadCatalog();
    const entry = route.kind === 'guide' ? findByRef(CATALOG, route.ref) : undefined;
    const page = route.kind === 'home' ? homePage(CATALOG, route.lang) : route.kind === 'info' && route.page ? infoPage(route.page, route.lang) : entry ? guidePage(entry, route.lang, route.ref, CATALOG) : notFoundPage(route.lang);
    app.innerHTML = page.body;
    app.dataset.page = key;
    document.title = page.title;
    window.scrollTo(0, 0);
  }
  bind();
  initConsent(route.lang);
  initLangBar(app, route.lang);
  await syncPlayer();
}

/* ---------- «¿No encuentras tu producto?» ---------- */
function bindRequest() {
  const form = app.querySelector<HTMLFormElement>('form[data-request]');
  if (!form) return;
  app.querySelector('[data-request-focus]')?.addEventListener('click', () => {
    form.scrollIntoView({ behavior: matchMedia('(prefers-reduced-motion: reduce)').matches ? 'auto' : 'smooth', block: 'center' });
    form.querySelector<HTMLInputElement>('input[name=url]')?.focus({ preventScroll: true });
  });
  const msg = form.querySelector<HTMLElement>('.request-msg')!, btn = form.querySelector<HTMLButtonElement>('button[type=submit]')!;
  const label = btn.querySelector('span')!, idle = label.textContent ?? '';
  const say = (key: 'ok' | 'invalid' | 'limit' | 'error') => { msg.textContent = msg.dataset[key] ?? ''; msg.dataset.state = key; msg.hidden = false; };
  form.addEventListener('submit', async e => {
    e.preventDefault();
    const f = new FormData(form);
    if (!form.checkValidity()) { say('invalid'); return; }
    btn.disabled = true; label.textContent = btn.dataset.sending ?? idle;
    try {
      const res = await fetch(`${SITE_API}/api/request`, {
        method: 'POST', headers: { 'content-type': 'application/json' },
        body: JSON.stringify({ email: f.get('email'), url: f.get('url'), website: f.get('website'), consent: f.get('consent') === 'on', lang: route.lang }),
      });
      if (res.ok) { say('ok'); form.reset(); } else say(res.status === 429 ? 'limit' : res.status === 400 ? 'invalid' : 'error');
    } catch { say('error'); }
    btn.disabled = false; label.textContent = idle;
  });
}

/* ---------- comportamiento de las páginas ---------- */
function bind() {
  if (app.dataset.bound === app.dataset.page) return;
  app.dataset.bound = app.dataset.page;
  const input = app.querySelector<HTMLInputElement>('.search input');
  if (input) {
    const norm = (s: string) => fold(s).replace(/[.\s-]+/g, ' ').trim();
    const cards = [...app.querySelectorAll<HTMLElement>('.cards li')];
    const showAll = app.querySelector<HTMLButtonElement>('[data-show-all]');
    const title = app.querySelector<HTMLElement>('[data-title-latest]');
    let expanded = false;
    /** sin búsqueda: las últimas (o todas si se ha pulsado «Ver todas»); con búsqueda: las que coinciden, de todas */
    const refresh = () => {
      const q = norm(input.value).split(' ').filter(Boolean);
      let n = 0;
      cards.forEach(li => {
        const hay = norm(li.dataset.q ?? '') + ' ' + (li.dataset.q ?? '').replace(/\D/g, '');
        const ok = q.length ? q.every(w => hay.includes(w.replace(/\./g, ''))) : expanded || !li.classList.contains('more');
        li.hidden = !ok;
        if (ok) n++;
      });
      app.querySelector<HTMLElement>('.empty')!.hidden = n > 0;
      if (showAll) showAll.parentElement!.hidden = q.length > 0;
      if (title) title.textContent = (q.length || expanded ? title.dataset.titleAll : title.dataset.titleLatest) ?? '';
    };
    input.addEventListener('input', refresh);
    showAll?.addEventListener('click', () => {
      expanded = !expanded;
      showAll.setAttribute('aria-expanded', String(expanded));
      const label = showAll.querySelector('span')!;
      [label.textContent, showAll.dataset.less] = [showAll.dataset.less ?? '', label.textContent ?? ''];
      refresh();
    });
  }
  bindRequest();
  app.querySelectorAll<HTMLElement>('[data-play-all]').forEach(a => a.addEventListener('click', () => { playAllNext = true; }));
  bindMenus(app, route.lang);
  void mountHeroModel();
  partThumbs();
  // «Ver las N piezas»: muestra u oculta las que pasan de las cuatro primeras
  app.querySelectorAll<HTMLButtonElement>('[data-more]').forEach(btn => btn.addEventListener('click', () => {
    const open = btn.getAttribute('aria-expanded') !== 'true';
    btn.closest('section')?.querySelectorAll<HTMLElement>('li.more').forEach(li => { li.hidden = !open; });
    btn.setAttribute('aria-expanded', String(open));
    const label = btn.querySelector('span')!;
    [label.textContent, btn.dataset.less] = [btn.dataset.less ?? '', label.textContent ?? ''];
  }));
  app.querySelectorAll<HTMLAnchorElement>('a[data-zoom]').forEach(a => a.addEventListener('click', e => { e.preventDefault(); openLightbox(a); }));
  app.querySelector('.parts-grid')?.addEventListener('click', async e => {
    const b = (e.target as HTMLElement).closest<HTMLElement>('[data-pi]');
    if (!b || route.kind !== 'guide') return;
    const [{ openPartDialog }, entry] = await Promise.all([import('./partdialog'), entryOf(route.ref)]);
    if (entry) void openPartDialog(entry, +b.dataset.pi!, b);
  });
}

/* ---------- foto y plano ampliados (sin JavaScript, el enlace abre la imagen) ---------- */
async function openLightbox(opener: HTMLAnchorElement) {
  const [{ t }, { ICON }] = await Promise.all([import('../i18n'), import('./icons')]);
  const box = document.createElement('div');
  box.className = 'lightbox';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-modal', 'true');
  const alt = opener.dataset.alt ?? opener.querySelector('img')?.alt ?? '';
  box.innerHTML = `<img src="${opener.href}" alt=""><button class="ibtn lb-close" aria-label="${t('player.close')}">${ICON.close}</button>`;
  box.querySelector('img')!.alt = alt;
  box.setAttribute('aria-label', alt);
  const close = () => { document.removeEventListener('keydown', onKey, true); box.remove(); document.body.classList.remove('player-open'); opener.focus(); };
  const onKey = (e: KeyboardEvent) => { if (e.key === 'Escape' || e.key === 'Tab') { e.preventDefault(); if (e.key === 'Escape') close(); } };
  box.addEventListener('click', e => { if (e.target !== box.querySelector('img')) close(); });
  document.addEventListener('keydown', onKey, true);
  document.body.append(box);
  document.body.classList.add('player-open');
  box.querySelector<HTMLButtonElement>('.lb-close')!.focus();
}

/* ---------- miniaturas de piezas y herramientas de la caja (se generan del modelo al acercarse) ---------- */
function partThumbs() {
  const imgs = [...app.querySelectorAll<HTMLImageElement>('img[data-part]')];
  if (!imgs.length || route.kind !== 'guide') return;
  let loading: Promise<((img: HTMLImageElement) => void) | undefined> | undefined;
  const loader = () => (loading ??= (async () => {
    const [{ PartViewer, buildPartPreview }, entry] = await Promise.all([import('../engine/partview'), entryOf(route.ref)]);
    if (!entry) return undefined;
    const viewer = new PartViewer();
    return (img: HTMLImageElement) => {
      const obj = buildPartPreview(entry.product.model, img.dataset.part!);
      if (obj) img.src = viewer.thumbnail(obj, 112);
      img.removeAttribute('data-part');
    };
  })());
  let queue = Promise.resolve();
  const io = new IntersectionObserver(entries => {
    for (const en of entries) {
      if (!en.isIntersecting) continue;
      const img = en.target as HTMLImageElement;
      io.unobserve(img);
      // una a una, sin bloquear la página
      queue = queue.then(async () => { const draw = await loader(); await new Promise(r => setTimeout(r, 0)); if (draw && img.isConnected && img.dataset.part) draw(img); });
    }
  }, { rootMargin: '300px' });
  imgs.forEach(img => io.observe(img));
}

/* ---------- modelo 3D de la cabecera de la ficha ---------- */
async function mountHeroModel() {
  heroes.forEach(h => h.dispose());
  heroes = [];
  const figs = [...app.querySelectorAll<HTMLElement>('[data-hero3d]')];
  if (!figs.length || route.kind !== 'guide') return;
  const [{ mountHero }, entry, { tutorials }] = await Promise.all([import('./hero3d'), entryOf(route.ref), import('./tutorials')]);
  if (!entry) return;
  // un modelo por tutorial (data-hero3d="<id>"; vacío si hay uno solo), el principal primero
  const all = tutorials(entry);
  for (const fig of figs) {
    const tu = all.find(x => x.id === (fig.dataset.hero3d ?? '')) ?? all[0];
    if (!fig.isConnected) continue;
    const h = mountHero(fig, tu.entry);
    if (h) { heroes.push(h); if (closePlayer) h.suspend(); }
  }
}

/* ---------- reproductor: se abre cuando la dirección lleva un paso ---------- */
async function syncPlayer() {
  const rootEl = app.querySelector<HTMLElement>('.player-root');
  const step = route.kind === 'guide' ? route.stepId : undefined;
  if (!rootEl || !step) { closePlayerNow(); return; }
  const [{ renderPlayer }, entry] = await Promise.all([import('./player'), entryOf(route.ref)]);
  const { resolveStep } = await import('./tutorials');
  const found = entry && resolveStep(entry, step);
  if (!entry || !found) return;
  if (closePlayer) {
    // ya abierto: el reproductor sigue el hash; si el paso es de otro tutorial, se abre ese
    if (found.tutorial.id === playerTutorial) { playerStep = step; return; }
    closePlayerNow();
  }
  rootEl.hidden = false;
  document.body.classList.add('player-open');
  heroes.forEach(h => h.suspend());
  playerStep = step;
  const ref = route.ref;
  playerTutorial = found.tutorial.id;
  closePlayer = renderPlayer(rootEl, found.tutorial.entry, route.lang, found.stepId, {
    ref,
    playAll: playAllNext,
    tutorial: found.tutorial,
    onClose: () => {
      if (HASH_MODE) location.hash = guidePath(entry, route.lang, ref);
      else { history.pushState(null, '', location.pathname + location.search); route = parseLocation(location); closePlayerNow(); }
    },
  });
  playAllNext = false;
}
function closePlayerNow() {
  if (!closePlayer) return;
  closePlayer();
  closePlayer = undefined;
  playerStep = undefined;
  playerTutorial = undefined;
  const rootEl = app.querySelector<HTMLElement>('.player-root');
  if (rootEl) { rootEl.hidden = true; rootEl.innerHTML = ''; }
  document.body.classList.remove('player-open');
  heroes.forEach(h => h.resume());
}

addEventListener('hashchange', render);
addEventListener('popstate', render);
void playerStep;
render();
