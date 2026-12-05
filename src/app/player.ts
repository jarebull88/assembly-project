/**
 * Reproductor de guía. La animación ocupa toda la pantalla; encima solo:
 * contador de paso, barra de progreso fina y una línea de instrucción con
 * anterior/siguiente. Detalles del paso (piezas, avisos) al tocar la línea;
 * ajustes (velocidad, pausa, idioma, centrar) en el menú.
 */
import { DEFAULT_SPEED } from '../config';
import { PartViewer, buildPartPreview } from '../engine/partview';
import { Stage } from '../engine/stage';
import { formatRef, pt, t } from '../i18n';
import { refsOf, type Entry } from './catalog';
import { partCode as codeOf, partName as nameOf } from './parts';
import { parseLocation, playerHref } from './routes';
import { ICON } from './icons';
import { stepHash, type Tutorial } from './tutorials';
import { warningsHtml, warningsOf } from './warnings';
import type { Lang } from '../config';

const pad = (n: number) => String(n).padStart(2, '0');

export interface PlayerOptions {
  onClose: () => void; playAll?: boolean;
  /** referencia de la dirección (principal o variante de color) */
  ref?: string;
  /** tutorial que se reproduce (si el producto tiene varios): da el id de cada paso en la dirección */
  tutorial?: Tutorial;
}

export function renderPlayer(root: HTMLElement, entry: Entry, lang: Lang, stepId: string | undefined, opts: PlayerOptions): () => void {
  const { product: P, texts } = entry;
  const total = P.steps.length;
  const stepIndex = (sid?: string) => Math.max(0, P.steps.findIndex(s => s.id === sid));
  // id del paso en la dirección y al revés (los tutoriales que no son el principal llevan prefijo)
  const tu = opts.tutorial;
  const toHash = (sid: string) => (tu ? stepHash(tu, sid) : sid);
  const fromHash = (h: string) => (!tu || tu.main ? h : h.startsWith(`${tu.id}-`) ? h.slice(tu.id.length + 1) : undefined);

  root.innerHTML = `
    <div class="player">
      <div class="stage"><canvas></canvas><div class="labels" aria-hidden="true"></div></div>
      <header class="hud-top">
        <div class="top-row">
          <button class="ibtn back-btn" data-i18n-label="player.backGuide">${ICON.back}</button>
          <div class="ident"><b></b><span class="mono"></span></div>
          <div class="counter mono" aria-live="polite"></div>
          <div class="ctrls">
            <button class="ibtn ctrl-center" data-i18n-label="player.recenter">${ICON.center}<span class="lbl">${t('player.recenterShort')}</span></button>
            <button class="ibtn ctrl-play"></button>
            <button class="ibtn ctrl-all"></button>
          </div>
        </div>
        <div class="progress">${P.steps.map(() => '<i><b></b></i>').join('')}</div>
      </header>
      <footer class="hud-bottom">
        <div class="strip" hidden></div>
        <div class="bar">
          <button class="step-btn prev" data-i18n-label="player.prev"><span class="lbl">${t('player.prevShort')}</span>${ICON.stepPrev}</button>
          <div class="instr" aria-live="polite">
            <div class="instr-body"></div>
          </div>
          <button class="step-btn next" data-i18n-label="player.next"><span class="lbl">${t('player.nextShort')}</span>${ICON.stepNext}</button>
        </div>
      </footer>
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
      <div class="wn" role="dialog" aria-modal="true" aria-labelledby="wn-title" hidden>
        <div class="wn-card"><div class="wn-body"></div><div class="wn-foot"><button class="btn primary wn-go"></button></div></div>
      </div>
    </div>`;

  const $ = <T extends HTMLElement>(s: string) => root.querySelector(s) as T;
  const strip = $('.strip'), pv = $('.pv');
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
  // velocidad fija (no se muestra): 1,5× resulta más ágil que el tiempo real del bucle
  stage.setSpeed(DEFAULT_SPEED);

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
  const openPart = (i: number) => { pvIndex = i; paintPart(); ($('.pv-close') as HTMLElement).focus(); };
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
    $('.ident span').textContent = formatRef(opts.ref ?? P.reference);
  };
  const paintStep = () => {
    const i = stage.step, s = P.steps[i];
    $('.counter').innerHTML = `<span class="w">${t('player.stepWord')}</span> <b>${pad(i + 1)}</b><span> / ${pad(total)}</span>`;
    $('.counter').setAttribute('aria-label', t('player.step', { n: i + 1, total }));
    // la instrucción completa siempre a la vista: una línea si es una sola; si son varias (detalle y notas), en viñetas.
    // Los avisos de cuidado van aparte, con el mismo texto sobre fondo rojo, sin icono.
    const lines = [pt(texts, `steps.${s.id}.title`), pt(texts, `steps.${s.id}.detail`), ...s.notes.filter(n => n.type !== 'warning').map(n => pt(texts, n.text))].filter(Boolean);
    const warns = s.notes.filter(n => n.type === 'warning').map(n => pt(texts, n.text)).filter(Boolean);
    const esc = (x: string) => x.replace(/&/g, '&amp;').replace(/</g, '&lt;');
    $('.instr-body').innerHTML = (lines.length > 1 ? `<ul>${lines.map(l => `<li>${esc(l)}</li>`).join('')}</ul>` : `<p>${esc(lines[0] ?? '')}</p>`)
      + warns.map(w => `<p class="instr-warn">${esc(w)}</p>`).join('');
    // tira de miniaturas siempre visible: las piezas que se usan en este paso (o el contenido de la caja)
    strip.hidden = !s.parts.length;
    strip.innerHTML = s.parts.map((p, i) => partButton(p, i, true)).join('');
    strip.setAttribute('aria-label', t('player.parts'));
    fillThumbs();
    measure();
    ($('.prev') as HTMLButtonElement).disabled = i === 0;
    ($('.next') as HTMLButtonElement).disabled = i === total - 1;
    segs.forEach((b, k) => { b.style.transform = `scaleX(${k < i ? 1 : 0})`; b.parentElement!.classList.toggle('cur', k === i); });
  };
  /* ---------- controles de la vista: centrar, pausa y reproducir todo (arriba a la derecha) ---------- */
  const paintControls = () => {
    const playing = stage.isPlaying, play = $('.ctrl-play'), all = $('.ctrl-all');
    play.innerHTML = `${playing ? ICON.pause : ICON.play}<span class="lbl">${t(playing ? 'player.pause' : 'player.play')}</span>`;
    play.setAttribute('aria-label', t(playing ? 'player.pause' : 'player.play'));
    play.setAttribute('aria-pressed', String(!playing));
    all.classList.toggle('on', playAll);
    all.innerHTML = `${playAll ? ICON.stop : ICON.playAll}<span class="lbl">${t(playAll ? 'player.playingAll' : 'player.playAll')}</span>`;
    all.setAttribute('aria-label', t(playAll ? 'player.stopAll' : 'player.playAll'));
  };

  /* ---------- reproducir todo: los pasos encadenados como un vídeo ---------- */
  let playAll = false;
  const paintAll = () => paintControls();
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
  $('.ctrl-all').onclick = () => (playAll ? stopAll() : startAll());
  $('.ctrl-play').onclick = () => { stage.toggle(); paintControls(); };
  $('.ctrl-center').onclick = () => stage.recenter();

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
    paintStep();
    const hash = playerHref(entry, lang, toHash(P.steps[i].id), opts.ref);
    if (!fromHash && location.hash !== hash) { try { history.replaceState(null, '', hash); } catch { /* entorno aislado */ } }
  };

  $('.prev').onclick = () => go(stage.step - 1);
  $('.next').onclick = () => go(stage.step + 1);
  strip.addEventListener('click', onPartClick);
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
    if (!wn.hidden) { if (e.key === 'Escape' || e.key === 'Enter') { e.preventDefault(); closeWarnings(); } return; }
    if (!pv.hidden) {
      if (e.key === 'Escape') closePart();
      else if (e.key === 'ArrowRight') ($('.pv-next') as HTMLButtonElement).click();
      else if (e.key === 'ArrowLeft') ($('.pv-prev') as HTMLButtonElement).click();
      return;
    }
    if (e.key === 'ArrowRight') go(stage.step + 1);
    else if (e.key === 'ArrowLeft') go(stage.step - 1);
    else if (e.key === ' ' && tag !== 'BUTTON') { e.preventDefault(); stage.toggle(); paintControls(); }
  };
  addEventListener('keydown', onKey);
  const onHash = () => {
    const r = parseLocation(location);
    const sid = r.kind === 'guide' && refsOf(entry).includes(r.ref ?? '') && r.stepId ? fromHash(r.stepId) : undefined;
    if (sid && P.steps.some(s => s.id === sid)) { const i = stepIndex(sid); if (i !== stage.step) go(i, true); }
  };
  addEventListener('hashchange', onHash);

  /* ---------- encuadre: el modelo se centra en el hueco entre barras ---------- */
  function measure() { stage.setInsets($('.hud-top').offsetHeight, $('.bar').offsetHeight + 16, strip.hidden ? 0 : strip.offsetHeight + 8); }
  const ro = new ResizeObserver(measure);
  ro.observe($('.hud-top')); ro.observe($('.bar')); ro.observe(strip);

  // progreso del bucle en el segmento actual
  /* la miniatura de la pieza que está en naranja en la animación también se marca en naranja */
  const useOf = new Map<string, string>();
  const walk = (ns: typeof P.model) => ns.forEach(n => { useOf.set(n.id, n.use); if (n.children) walk(n.children); });
  walk(P.model);
  let litKey = '';
  stage.onFrame = ({ step, t: time, duration, highlight }) => {
    const b = segs[step];
    if (b) b.style.transform = `scaleX(${Math.min(1, time / duration)})`;
    const lit = new Set<string>();
    highlight.forEach((k, id) => { if (k > 0.35) { lit.add(id); const u = useOf.get(id); if (u && u !== 'group') lit.add(u); } });
    const key = [...lit].sort().join('|');
    if (key === litKey) return;
    litKey = key;
    const parts = P.steps[step]?.parts ?? [];
    strip.querySelectorAll<HTMLElement>('[data-pi]').forEach(el => {
      const p = parts[+el.dataset.pi!];
      el.classList.toggle('lit', !!p && (lit.has(p.part) || lit.has(useOf.get(p.part) ?? '')));
    });
  };

  $('.back-btn').onclick = () => opts.onClose();

  /* ---------- antes de empezar: avisos sí / no al abrir en el primer paso ---------- */
  const wn = $('.wn');
  const closeWarnings = () => { if (wn.hidden) return; wn.hidden = true; stage.play(); paintControls(); };
  const openWarnings = () => {
    $('.wn-body').innerHTML = warningsHtml(warningsOf(P));
    $('.wn-body h2').id = 'wn-title';
    $('.wn-go').textContent = t('warn.start');
    wn.hidden = false;
    stage.pause();
    ($('.wn-go') as HTMLElement).focus();
  };
  $('.wn-go').onclick = closeWarnings;
  wn.addEventListener('click', e => { if (e.target === wn) closeWarnings(); });

  paintStatic();
  stage.load(P, stepIndex(stepId));
  go(stage.step, true);
  paintControls();
  measure();
  if (opts.playAll) startAll();
  else if (stage.step === 0 && warningsOf(P).length) openWarnings();

  return () => {
    ro.disconnect();
    removeEventListener('keydown', onKey);
    removeEventListener('hashchange', onHash);
    viewer.dispose();
    stage.dispose();
  };
}
