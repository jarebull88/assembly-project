import { SITE_NAME } from '../config';
import { formatRef, onLang, pt, t } from '../i18n';
import { ICON } from './icons';
import { CATALOG } from './products';
import { langSelect } from './ui';

const norm = (s: string) => s.toLowerCase().normalize('NFD').replace(/[̀-ͯ]/g, '').replace(/[.\s]/g, '');

export function renderHome(root: HTMLElement): () => void {
  let query = '';
  const draw = () => {
    document.title = SITE_NAME;
    root.innerHTML = `
      <main class="home">
        <header class="home-head">
          <div><h1>${SITE_NAME}</h1><p>${t('home.tagline')}</p></div>
          <div class="home-lang"></div>
        </header>
        <label class="search">
          <span class="sr">${t('home.searchLabel')}</span>
          ${ICON.search}
          <input type="search" placeholder="${t('home.search')}" autocomplete="off" enterkeyhint="search">
        </label>
        <p class="home-count mono"></p>
        <ul class="cards"></ul>
      </main>`;
    root.querySelector('.home-lang')!.append(langSelect());
    const input = root.querySelector('input')!;
    input.value = query;
    input.addEventListener('input', () => { query = input.value; list(); });
    list();
  };
  const list = () => {
    const q = norm(query);
    const items = [...CATALOG.values()].filter(({ product: p, texts }) =>
      !q || norm([p.name, pt(texts, 'subtitle'), p.reference, t(`categories.${p.category}`)].join(' ')).includes(q));
    root.querySelector('.home-count')!.textContent = t('home.count', { n: items.length });
    root.querySelector('.cards')!.innerHTML = items.length ? items.map(({ product: p, texts, media }) => `
      <li><a class="card" href="#/g/${p.id}">
        <div class="card-img">${media.photo ? `<img src="${media.photo}" alt="" loading="lazy">` : ICON.cube}</div>
        <div class="card-txt">
          <b>${p.name}</b>
          <span>${pt(texts, 'subtitle')}</span>
          <small class="mono">${formatRef(p.reference)} · ${t(`categories.${p.category}`)}</small>
        </div>
      </a></li>`).join('') : `<li class="empty">${t('home.empty')}</li>`;
  };
  draw();
  const off = onLang(draw);
  return () => { off(); };
}
