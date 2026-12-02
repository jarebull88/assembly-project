/**
 * Reproductor de guía. La animación ocupa toda la pantalla; encima solo:
 * contador de paso, barra de progreso fina y una línea de instrucción con
 * anterior/siguiente. Detalles del paso (piezas, avisos) al tocar la línea;
 * ajustes (velocidad, pausa, idioma, centrar) en el menú.
 */
import { SITE_NAME, SPEEDS } from '../config';
import { Stage } from '../engine/stage';
import { formatRef, onLang, pt, t } from '../i18n';
import { ICON } from './icons';
import { CATALOG } from './products';
import { langSelect } from './ui';

const pad = (n: number) => String(n).padStart(2, '0');

export function renderPlayer(root: HTMLElement, id: string, stepId?: string): () => void {
  const entry = CATALOG.get(id);
  if (!entry) {
    root.innerHTML = `<main class="notfound"><p>${t('player.notFound')}</p><a href="#/">${t('player.back')}</a></main>`;
    return () => {};
  }
  const { product: P, texts } = entry;
  const total = P.steps.length;
  const stepIndex = (sid?: string) => Math.max(0, P.steps.findIndex(s => s.id === sid));

  root.innerHTML = `
    <div class="player">
      <div class="stage"><canvas></canvas><div class="labels" aria-hidden="true"></div></div>
      <header class="hud-top">
        <div class="progress">${P.steps.map(() => '<i><b></b></i>').join('')}</div>
        <div class="top-row">
          <a class="ibtn" href="#/" data-i18n-label="player.back">${ICON.back}</a>
          <div class="ident"><b></b><span class="mono"></span></div>
          <div class="counter mono" aria-live="polite"></div>
          <button class="ibtn menu-btn" aria-haspopup="dialog" aria-expanded="false" data-i18n-label="player.menu">${ICON.menu}</button>
        </div>
      </header>
      <footer class="hud-bottom">
        <section class="sheet" hidden></section>
        <div class="bar">
          <button class="ibtn prev" data-i18n-label="player.prev">${ICON.prev}</button>
          <button class="instr" aria-expanded="false">
            <span class="instr-ic"></span><span class="instr-txt" aria-live="polite"></span>
          </button>
          <button class="ibtn next" data-i18n-label="player.next">${ICON.next}</button>
        </div>
      </footer>
      <div class="menu" role="dialog" aria-modal="false" hidden></div>
    </div>`;

  const $ = <T extends HTMLElement>(s: string) => root.querySelector(s) as T;
  const player = $('.player'), sheet = $('.sheet'), menu = $('.menu'), instr = $('.instr');
  const segs = [...root.querySelectorAll<HTMLElement>('.progress b')];

  let stage: Stage;
  try {
    stage = new Stage($('canvas') as unknown as HTMLCanvasElement, $('.stage'), $('.labels'));
  } catch (e) {
    console.error(e);
    $('.stage').innerHTML = `<p class="stage-error">${t('player.error')}</p>`;
    return () => {};
  }
  stage.translate = k => pt(texts, k);
  // en desarrollo: window.__stage.seek(3.2) para revisar un instante concreto
  if (import.meta.env.DEV) (window as unknown as { __stage: Stage }).__stage = stage;
  let speed = 1;

  /* ---------- pintar textos (también al cambiar de idioma) ---------- */
  const paintStatic = () => {
    document.title = `${P.name} · ${SITE_NAME}`;
    root.querySelectorAll<HTMLElement>('[data-i18n-label]').forEach(el => el.setAttribute('aria-label', t(el.dataset.i18nLabel!)));
    $('.ident b').textContent = P.name;
    $('.ident span').textContent = formatRef(P.reference);
  };
  const paintStep = () => {
    const i = stage.step, s = P.steps[i];
    $('.counter').innerHTML = `${pad(i + 1)}<span>/${pad(total)}</span>`;
    $('.counter').setAttribute('aria-label', t('player.step', { n: i + 1, total }));
    $('.instr-txt').textContent = pt(texts, `steps.${s.id}.title`);
    const warn = s.notes.some(n => n.type === 'warning');
    $('.instr-ic').innerHTML = s.notes.length ? (warn ? ICON.warning : ICON.info) : '';
    $('.instr-ic').className = `instr-ic${warn ? ' warn' : ''}`;
    instr.setAttribute('aria-label', `${pt(texts, `steps.${s.id}.title`)}. ${t('player.details')}`);
    sheet.innerHTML = `
      ${pt(texts, `steps.${s.id}.detail`) ? `<p class="detail">${pt(texts, `steps.${s.id}.detail`)}</p>` : ''}
      ${s.notes.map(n => `<p class="note ${n.type}">${n.type === 'warning' ? ICON.warning : ICON.info}<span>${pt(texts, n.text)}</span></p>`).join('')}
      ${s.parts.length ? `<h2>${t('player.parts')}</h2><ul class="parts">${s.parts.map(p => `<li>${pt(texts, `parts.${p.part}`)}<span class="mono">×${p.qty}</span></li>`).join('')}</ul>` : ''}`;
    ($('.prev') as HTMLButtonElement).disabled = i === 0;
    ($('.next') as HTMLButtonElement).disabled = i === total - 1;
    segs.forEach((b, k) => { b.style.transform = `scaleX(${k < i ? 1 : 0})`; });
  };
  const paintMenu = () => {
    const playing = stage.isPlaying;
    menu.innerHTML = `
      <div class="menu-head"><b>${t('player.menu')}</b><button class="ibtn" data-act="close" aria-label="${t('player.close')}">${ICON.close}</button></div>
      <div class="menu-row two">
        <button class="mbtn" data-act="play">${playing ? ICON.pause : ICON.play}<span>${t(playing ? 'player.pause' : 'player.play')}</span></button>
        <button class="mbtn" data-act="replay">${ICON.replay}<span>${t('player.replay')}</span></button>
      </div>
      <div class="menu-row">
        <span class="mlabel">${t('player.speed')}</span>
        <div class="seg" role="group" aria-label="${t('player.speed')}">
          ${SPEEDS.map(v => `<button class="mono" data-speed="${v}" aria-pressed="${v === speed}">${v}×</button>`).join('')}
        </div>
      </div>
      <div class="menu-row"><button class="mbtn wide" data-act="center">${ICON.center}<span>${t('player.recenter')}</span></button></div>
      <div class="menu-row"><span class="mlabel">${t('player.language')}</span><span class="lang-slot"></span></div>
      ${P.officialUrl ? `<a class="mlink" href="${P.officialUrl}" target="_blank" rel="noopener">${t('player.official')} ${ICON.external}</a>` : ''}
      <p class="hint">${t('player.hint')}</p>`;
    menu.querySelector('.lang-slot')!.append(langSelect());
  };

  /* ---------- navegación ---------- */
  const go = (i: number, fromHash = false) => {
    if (i < 0 || i >= total) return;
    stage.setStep(i);
    closeSheet();
    paintStep();
    const hash = `#/g/${P.id}/${P.steps[i].id}`;
    if (!fromHash && location.hash !== hash) { try { history.replaceState(null, '', hash); } catch { /* entorno aislado */ } }
  };
  const openSheet = () => { if (!sheet.innerHTML.trim()) return; sheet.hidden = false; instr.setAttribute('aria-expanded', 'true'); player.classList.add('sheet-open'); measure(); };
  const closeSheet = () => { sheet.hidden = true; instr.setAttribute('aria-expanded', 'false'); player.classList.remove('sheet-open'); measure(); };
  const openMenu = () => { paintMenu(); menu.hidden = false; $('.menu-btn').setAttribute('aria-expanded', 'true'); (menu.querySelector('[data-act=close]') as HTMLElement).focus(); };
  const closeMenu = () => { if (menu.hidden) return; menu.hidden = true; $('.menu-btn').setAttribute('aria-expanded', 'false'); $('.menu-btn').focus(); };

  $('.prev').onclick = () => go(stage.step - 1);
  $('.next').onclick = () => go(stage.step + 1);
  instr.onclick = () => (sheet.hidden ? openSheet() : closeSheet());
  $('.menu-btn').onclick = () => (menu.hidden ? openMenu() : closeMenu());
  menu.addEventListener('click', e => {
    const b = (e.target as HTMLElement).closest('button');
    if (!b) return;
    if (b.dataset.speed) { speed = +b.dataset.speed; stage.setSpeed(speed); paintMenu(); return; }
    switch (b.dataset.act) {
      case 'close': closeMenu(); break;
      case 'play': stage.toggle(); paintMenu(); break;
      case 'replay': stage.replay(); paintMenu(); break;
      case 'center': stage.recenter(); break;
    }
  });

  // deslizar sobre la barra inferior cambia de paso
  const bar = $('.bar');
  let sx = 0, sy = 0, swiping = false;
  bar.addEventListener('pointerdown', e => { sx = e.clientX; sy = e.clientY; swiping = true; });
  bar.addEventListener('pointerup', e => {
    if (!swiping) return;
    swiping = false;
    const dx = e.clientX - sx, dy = e.clientY - sy;
    if (Math.abs(dx) > 50 && Math.abs(dx) > Math.abs(dy) * 1.5) {
      e.preventDefault();
      suppressClick = true;
      go(stage.step + (dx < 0 ? 1 : -1));
    }
  });
  let suppressClick = false;
  bar.addEventListener('click', e => { if (suppressClick) { e.stopPropagation(); e.preventDefault(); suppressClick = false; } }, true);

  const onKey = (e: KeyboardEvent) => {
    const tag = (e.target as HTMLElement).tagName;
    if (/INPUT|SELECT|TEXTAREA/.test(tag)) return;
    if (e.key === 'ArrowRight') go(stage.step + 1);
    else if (e.key === 'ArrowLeft') go(stage.step - 1);
    else if (e.key === ' ' && tag !== 'BUTTON') { e.preventDefault(); stage.toggle(); if (!menu.hidden) paintMenu(); }
    else if (e.key === 'Escape') { closeMenu(); closeSheet(); }
  };
  addEventListener('keydown', onKey);
  const onHash = () => {
    const m = location.hash.match(/^#\/g\/([^/]+)\/?([^/]*)$/);
    if (m && m[1] === P.id) { const i = stepIndex(m[2]); if (i !== stage.step) go(i, true); }
  };
  addEventListener('hashchange', onHash);

  /* ---------- encuadre: el modelo se centra en el hueco entre barras ---------- */
  const measure = () => stage.setInsets($('.hud-top').offsetHeight, $('.bar').offsetHeight + 16);
  const ro = new ResizeObserver(measure);
  ro.observe($('.hud-top')); ro.observe($('.bar'));

  // progreso del bucle en el segmento actual
  stage.onFrame = ({ step, t: time, duration }) => {
    const b = segs[step];
    if (b) b.style.transform = `scaleX(${Math.min(1, time / duration)})`;
  };

  const offLang = onLang(() => { paintStatic(); paintStep(); if (!menu.hidden) paintMenu(); stage.relabel(); });

  paintStatic();
  stage.load(P, stepIndex(stepId));
  go(stage.step, true);
  measure();

  return () => {
    offLang();
    ro.disconnect();
    removeEventListener('keydown', onKey);
    removeEventListener('hashchange', onHash);
    stage.dispose();
  };
}
