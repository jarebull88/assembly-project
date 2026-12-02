/**
 * Reproductor de guía. La animación ocupa toda la pantalla; encima solo:
 * contador de paso, barra de progreso fina y una línea de instrucción con
 * anterior/siguiente. Detalles del paso (piezas, avisos) al tocar la línea;
 * ajustes (velocidad, pausa, idioma, centrar) en el menú.
 */
import { SPEEDS } from '../config';
import { PartViewer, buildPartPreview } from '../engine/partview';
import { Stage } from '../engine/stage';
import { formatRef, pt, t } from '../i18n';
import type { Entry } from './catalog';
import { partCode as codeOf, partName as nameOf } from './parts';
import { HASH_MODE, INTRO_STEP, guidePath, href, parseLocation, playerHref } from './routes';
import { ICON } from './icons';
import { LANGS, type Lang } from '../config';

const pad = (n: number) => String(n).padStart(2, '0');

export interface PlayerOptions { onClose: () => void; playAll?: boolean }

export function renderPlayer(root: HTMLElement, entry: Entry, lang: Lang, stepId: string | undefined, opts: PlayerOptions): () => void {
  const { texts } = entry;
  // paso cero: el producto montado (igual que el último paso, sin avisos), antes de empezar
  const last = entry.product.steps[entry.product.steps.length - 1];
  const P = { ...entry.product, steps: [{ ...last, id: INTRO_STEP, notes: [], parts: [], inventory: false }, ...entry.product.steps] };
  const total = P.steps.length;
  const stepIndex = (sid?: string) => Math.max(0, P.steps.findIndex(s => s.id === sid));

  root.innerHTML = `
    <div class="player">
      <div class="stage"><canvas></canvas><div class="labels" aria-hidden="true"></div></div>
      <header class="hud-top">
        <div class="progress">${P.steps.map(() => '<i><b></b></i>').join('')}</div>
        <div class="top-row">
          <button class="ibtn back-btn" data-i18n-label="player.backGuide">${ICON.back}</button>
          <div class="ident"><b></b><span class="mono"></span></div>
          <button class="all-pill" hidden>${ICON.stop}<span></span></button>
          <div class="counter mono" aria-live="polite"></div>
          <button class="ibtn menu-btn" aria-haspopup="dialog" aria-expanded="false" data-i18n-label="player.menu">${ICON.menu}</button>
        </div>
      </header>
      <footer class="hud-bottom">
        <section class="sheet" hidden></section>
        <div class="strip" hidden></div>
        <div class="bar">
          <button class="ibtn prev" data-i18n-label="player.prev">${ICON.prev}</button>
          <button class="instr" aria-expanded="false">
            <span class="instr-ic"></span><span class="instr-txt" aria-live="polite"></span>
          </button>
          <button class="ibtn next" data-i18n-label="player.next">${ICON.next}</button>
        </div>
      </footer>
      <div class="menu" role="dialog" aria-modal="false" hidden></div>
      <div class="pv" role="dialog" aria-modal="true" aria-labelledby="pv-name" hidden>
        <div class="pv-card">
          <div class="pv-head">
            <div class="pv-title"><b id="pv-name"></b><span class="mono pv-code"></span></div>
            <button class="ibtn pv-close" data-i18n-label="player.close">${ICON.close}</button>
          </div>
          <div class="pv-stage"></div>
          <div class="pv-foot">
            <button class="ibtn pv-prev" data-i18n-label="player.prevPart">${ICON.prev}</button>
            <div class="pv-qty"></div>
            <button class="ibtn pv-next" data-i18n-label="player.nextPart">${ICON.next}</button>
          </div>
        </div>
      </div>
    </div>`;

  const $ = <T extends HTMLElement>(s: string) => root.querySelector(s) as T;
  const player = $('.player'), sheet = $('.sheet'), menu = $('.menu'), instr = $('.instr'), strip = $('.strip'), pv = $('.pv');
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

  /* ---------- piezas: nombre, código, miniatura y visor 3D ---------- */
  const viewer = new PartViewer();
  const thumbs = new Map<string, string>();
  const partName = (id: string) => nameOf(entry, id);
  const partCode = (_m: unknown, id: string) => codeOf(entry, id);
  const thumbOf = (id: string) => {
    if (!thumbs.has(id)) {
      const obj = buildPartPreview(P.model, id);
      thumbs.set(id, obj ? viewer.thumbnail(obj) : '');
    }
    return thumbs.get(id)!;
  };
  /** las miniaturas se generan después de pintar, para no frenar el cambio de paso */
  const fillThumbs = () => setTimeout(() => {
    root.querySelectorAll<HTMLImageElement>('img[data-thumb]').forEach(img => {
      const src = thumbOf(img.dataset.thumb!);
      if (src) img.src = src;
      img.removeAttribute('data-thumb');
    });
  }, 30);
  const partButton = (p: { part: string; qty: number }, i: number, compact: boolean) => {
    const name = partName(p.part), code = partCode(P.model, p.part);
    const cached = thumbs.get(p.part);
    return `<button class="pitem${compact ? ' compact' : ''}" data-pi="${i}" aria-label="${t('player.openPart', { name })} · ×${p.qty}">
      <img alt="" ${cached ? `src="${cached}"` : `data-thumb="${p.part}"`}>
      ${compact ? '' : `<span class="pname">${name}${code ? `<small class="mono">${code}</small>` : ''}</span>`}
      <span class="mono pqty">×${p.qty}</span>
    </button>`;
  };
  let pvIndex = -1;
  const paintPart = () => {
    const s = P.steps[stage.step], p = s.parts[pvIndex];
    if (!p) return;
    const code = partCode(P.model, p.part);
    $('#pv-name').textContent = partName(p.part);
    $('.pv-code').textContent = code ? t('player.code', { code }) : '';
    $('.pv-qty').textContent = t(s.inventory ? 'player.inBox' : 'player.needed', { n: `×${p.qty}` });
    ($('.pv-prev') as HTMLButtonElement).disabled = pvIndex === 0;
    ($('.pv-next') as HTMLButtonElement).disabled = pvIndex === s.parts.length - 1;
    const obj = buildPartPreview(P.model, p.part);
    if (!obj) return;
    if (pv.hidden) { pv.hidden = false; viewer.open($('.pv-stage'), obj); } else viewer.show(obj);
  };
  const openPart = (i: number) => { pvIndex = i; closeMenu(); paintPart(); ($('.pv-close') as HTMLElement).focus(); };
  const closePart = () => { if (pv.hidden) return; pv.hidden = true; viewer.close(); pvIndex = -1; };
  $('.pv-close').onclick = closePart;
  $('.pv-prev').onclick = () => { if (pvIndex > 0) { pvIndex--; paintPart(); } };
  $('.pv-next').onclick = () => { if (pvIndex < P.steps[stage.step].parts.length - 1) { pvIndex++; paintPart(); } };
  pv.addEventListener('click', e => { if (e.target === pv) closePart(); });
  const onPartClick = (e: Event) => {
    const b = (e.target as HTMLElement).closest<HTMLElement>('[data-pi]');
    if (b) openPart(+b.dataset.pi!);
  };

  /* ---------- pintar textos (también al cambiar de idioma) ---------- */
  const paintStatic = () => {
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
      ${s.parts.length ? `<h2>${t('player.parts')}</h2><div class="parts">${s.parts.map((p, i) => partButton(p, i, false)).join('')}</div>` : ''}`;
    // paso de comprobar la caja: tira de miniaturas siempre visible
    strip.hidden = !s.inventory || !s.parts.length;
    strip.innerHTML = s.inventory ? s.parts.map((p, i) => partButton(p, i, true)).join('') : '';
    strip.setAttribute('aria-label', t('player.parts'));
    fillThumbs();
    measure();
    ($('.prev') as HTMLButtonElement).disabled = i === 0;
    ($('.next') as HTMLButtonElement).disabled = i === total - 1;
    segs.forEach((b, k) => { b.style.transform = `scaleX(${k < i ? 1 : 0})`; });
  };
  const paintMenu = () => {
    const playing = stage.isPlaying;
    menu.innerHTML = `
      <div class="menu-head"><b>${t('player.menu')}</b><button class="ibtn" data-act="close" aria-label="${t('player.close')}">${ICON.close}</button></div>
      <div class="menu-row">
        <button class="mbtn wide primary" data-act="all">${playAll ? ICON.stop : ICON.playAll}<span>${t(playAll ? 'player.stopAll' : 'player.playAll')}</span></button>
      </div>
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
    // cambiar de idioma es ir a la misma guía (y paso) en el otro idioma
    const sel = document.createElement('select');
    sel.setAttribute('aria-label', t('player.language'));
    sel.className = 'lang-select mono';
    for (const l of LANGS) {
      const o = document.createElement('option');
      o.value = l; o.textContent = l.toUpperCase(); o.selected = l === lang;
      sel.append(o);
    }
    sel.addEventListener('change', () => {
      const l = sel.value as Lang, st = P.steps[stage.step].id;
      location.href = HASH_MODE ? playerHref(entry, l, st) : `${href(guidePath(entry, l))}#${st}`;
    });
    menu.querySelector('.lang-slot')!.append(sel);
  };

  /* ---------- reproducir todo: los pasos encadenados como un vídeo ---------- */
  let playAll = false;
  const paintAll = () => {
    const pill = $('.all-pill');
    pill.hidden = !playAll;
    pill.querySelector('span')!.textContent = t('player.playingAll');
    pill.setAttribute('aria-label', t('player.stopAll'));
    if (!menu.hidden) paintMenu();
  };
  function startAll() {
    playAll = true;
    stage.sequence = true;
    stage.play();
    go(0);
    paintAll();
  }
  function stopAll() {
    playAll = false;
    stage.sequence = false;
    paintAll();
  }
  stage.onStepEnd = () => {
    if (stage.step < total - 1) go(stage.step + 1);
    else stopAll(); // el último paso se queda en bucle
  };
  $('.all-pill').onclick = stopAll;

  /** fundido breve al cambiar de paso: evita el salto brusco de una escena a otra */
  const fade = () => {
    const c = $('.stage canvas');
    c.classList.remove('fade-in');
    void c.offsetWidth;
    c.classList.add('fade-in');
  };

  /* ---------- navegación ---------- */
  const go = (i: number, fromHash = false) => {
    if (i < 0 || i >= total) return;
    closePart();
    fade();
    stage.setStep(i);
    closeSheet();
    paintStep();
    const hash = playerHref(entry, lang, P.steps[i].id);
    if (!fromHash && location.hash !== hash) { try { history.replaceState(null, '', hash); } catch { /* entorno aislado */ } }
  };
  const openSheet = () => { if (!sheet.innerHTML.trim()) return; sheet.hidden = false; instr.setAttribute('aria-expanded', 'true'); player.classList.add('sheet-open'); measure(); };
  const closeSheet = () => { sheet.hidden = true; instr.setAttribute('aria-expanded', 'false'); player.classList.remove('sheet-open'); measure(); };
  const openMenu = () => { paintMenu(); menu.hidden = false; $('.menu-btn').setAttribute('aria-expanded', 'true'); (menu.querySelector('[data-act=close]') as HTMLElement).focus(); };
  const closeMenu = () => { if (menu.hidden) return; menu.hidden = true; $('.menu-btn').setAttribute('aria-expanded', 'false'); $('.menu-btn').focus(); };

  $('.prev').onclick = () => go(stage.step - 1);
  $('.next').onclick = () => go(stage.step + 1);
  instr.onclick = () => (sheet.hidden ? openSheet() : closeSheet());
  sheet.addEventListener('click', onPartClick);
  strip.addEventListener('click', onPartClick);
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
      case 'all': if (playAll) stopAll(); else { startAll(); closeMenu(); } break;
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
    if (!pv.hidden) {
      if (e.key === 'Escape') closePart();
      else if (e.key === 'ArrowRight') ($('.pv-next') as HTMLButtonElement).click();
      else if (e.key === 'ArrowLeft') ($('.pv-prev') as HTMLButtonElement).click();
      return;
    }
    if (e.key === 'ArrowRight') go(stage.step + 1);
    else if (e.key === 'ArrowLeft') go(stage.step - 1);
    else if (e.key === ' ' && tag !== 'BUTTON') { e.preventDefault(); stage.toggle(); if (!menu.hidden) paintMenu(); }
    else if (e.key === 'Escape') { closeMenu(); closeSheet(); }
  };
  addEventListener('keydown', onKey);
  const onHash = () => {
    const r = parseLocation(location);
    if (r.kind === 'guide' && r.ref === P.reference && r.stepId) { const i = stepIndex(r.stepId); if (i !== stage.step) go(i, true); }
  };
  addEventListener('hashchange', onHash);

  /* ---------- encuadre: el modelo se centra en el hueco entre barras ---------- */
  function measure() { stage.setInsets($('.hud-top').offsetHeight, $('.bar').offsetHeight + (strip.hidden ? 0 : strip.offsetHeight + 8) + 16); }
  const ro = new ResizeObserver(measure);
  ro.observe($('.hud-top')); ro.observe($('.bar')); ro.observe(strip);

  // progreso del bucle en el segmento actual
  stage.onFrame = ({ step, t: time, duration }) => {
    const b = segs[step];
    if (b) b.style.transform = `scaleX(${Math.min(1, time / duration)})`;
  };

  $('.back-btn').onclick = () => opts.onClose();

  paintStatic();
  stage.load(P, stepIndex(stepId));
  go(stage.step, true);
  measure();
  if (opts.playAll) startAll();

  return () => {
    ro.disconnect();
    removeEventListener('keydown', onKey);
    removeEventListener('hashchange', onHash);
    viewer.dispose();
    stage.dispose();
  };
}
