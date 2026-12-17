/**
 * Página interna de exportación a vídeo (video.html, no se publica). No tiene reloj propio: el script
 * scripts/video.ts le pide el fotograma N y hace la captura, así el resultado no depende de la velocidad del ordenador.
 * Sin interfaz del reproductor: solo la escena 3D, el subtítulo del paso, la portada con la foto y el cierre.
 */
import '@fontsource/ibm-plex-sans/400.css';
import '@fontsource/ibm-plex-sans/500.css';
import '@fontsource/ibm-plex-sans/600.css';
import '@fontsource/ibm-plex-mono/400.css';
import '@fontsource/ibm-plex-mono/500.css';
import '../app/styles.css';
import './video.css';
import '../i18n/load';
import { SITE_URL, type Lang } from '../config';
import { LOGO } from '../app/icons';
import { Stage, LOOP_HOLD } from '../engine/stage';
import { esc, formatRef, pt, setLang, t } from '../i18n';
import { mediaUrl, refsOf, variantData } from '../app/catalog';
import { loadProduct } from '../app/products';
import { absolute, fullName, guidePath } from '../app/routes';
import { stepHash, tutorials } from '../app/tutorials';
import { renderBanner, renderLogo, renderThumb } from './assets';
import { VIDEO_DEFAULTS, buildPlan, chapters, clock, iso, whereIs } from './plan';

const q = new URLSearchParams(location.search);
const folder = q.get('id') ?? '', lang = (q.get('lang') ?? 'en') as Lang, tutorialId = q.get('tutorial') ?? '';
/** giro del modelo en el cierre (grados por segundo, con arranque suave) */
const SPIN = 14;
/** escenas con pared: amplitud (grados) y periodo (s) del balanceo del cierre */
const SWAY = 24, SWAY_PERIOD = 14;
const SUB_RESERVE = 0.19, PANEL = 0.45, FADE_INTRO = 0.6, FADE_SUB = 0.3, FADE_STEP = 0.45, SLIDE = 0.8;
const clamp01 = (x: number) => Math.max(0, Math.min(1, x));
const ease = (x: number) => (x < 0.5 ? 4 * x * x * x : 1 - Math.pow(-2 * x + 2, 3) / 2);

async function init() {
  setLang(lang);
  const asset = q.get('asset');
  // imágenes fijas del canal que no dependen de un producto
  if (asset === 'logo' || asset === 'banner') {
    await (asset === 'logo' ? renderLogo : renderBanner)(document.getElementById('v')!);
    document.body.dataset.ready = '1';
    return;
  }
  const entry = await loadProduct(folder);
  if (!entry) throw new Error(`Producto desconocido: ${folder}`);
  const tu = tutorials(entry).find(x => x.id === tutorialId) ?? tutorials(entry)[0];
  const P = tu.product, texts = entry.texts;
  const refs = refsOf(entry);
  // el último paso («Montado») no tiene acciones: solo repite el estado final. En el vídeo se une al cierre:
  // el texto de «montado» sale en el panel y no hay una pantalla más
  const finIdx = P.steps.length - 1, fin = P.steps[finIdx];
  const mergeEnd = P.steps.length > 1 && /^fin/.test(fin.id) && fin.actions.length === 0;
  const plan = buildPlan(P.steps.slice(0, mergeEnd ? finIdx : undefined).map(s => s.duration), { ...VIDEO_DEFAULTS, hold: LOOP_HOLD });
  const site = new URL(SITE_URL).host;
  const subtitle = pt(texts, 'subtitle');
  const label = (ref: string) => pt(texts, `variants.${ref}.label`);
  const hasVariants = refs.length > 1;
  const wallScene = P.model.some(n => n.id === 'wall');
  if (asset === 'thumb') {
    await renderThumb(document.getElementById('v')!, { name: P.name, subtitle, photo: mediaUrl(P.id, P.media.photo) });
    document.body.dataset.ready = '1';
    return;
  }

  // textos de cada paso: subtítulo y, si el paso tiene un aviso, una segunda línea
  // el paso de comprobar la caja dice «toca una pieza…» en la web: en vídeo no se puede tocar
  const title = (i: number) => (P.steps[i].inventory ? t('video.inventory') : pt(texts, `steps.${P.steps[i].id}.title`));
  const warn = (i: number) => P.steps[i].notes.filter(n => n.type === 'warning').map(n => pt(texts, n.text)).join(' ');
  const brand = `<div class="brand"><span class="logo">${LOGO}</span></div>`;
  const root = document.getElementById('v')!;
  const photo = mediaUrl(P.id, P.media.photo);
  root.innerHTML = `
    <div class="stage"><canvas></canvas><div class="labels"></div></div>
    <div class="sub"><p class="t"></p><p class="w"></p></div>
    <section class="intro">
      <div class="photo">${photo ? `<img src="${photo}" alt="">` : ''}</div>
      <div class="panel">
        ${brand}
        <div class="kicker">${esc(t('video.kicker'))}</div>
        <h1>${esc(P.name)}</h1>
        <div class="sub2">${esc(subtitle)}</div>
        <div class="rule"></div>
        <div class="refs-h">${esc(t('video.refs'))}</div>
        <ul class="refs">${refs.map(r => {
          const img = hasVariants ? mediaUrl(P.id, variantData(entry, r).photo) : undefined;
          return `<li>${img ? `<img src="${img}" alt="">` : ''}<span class="n">${formatRef(r)}</span>${hasVariants ? `<span class="l">${esc(label(r))}</span>` : ''}</li>`;
        }).join('')}</ul>
      </div>
    </section>
    <aside class="panel outro">
      ${brand}
      <h2>${esc(mergeEnd ? title(finIdx) : t('video.outroTitle'))}</h2>
      <div class="rule"></div>
      <div class="big">${esc(t('video.outroBody', { site: '\u0000' })).replace('\u0000', `<b>${esc(site)}</b>`)}</div>
      <div class="note">${esc(t('video.outroNote'))}</div>
      <div class="who">${esc(P.name)} · ${formatRef(P.reference)}</div>
    </aside>`;
  const $ = <E extends HTMLElement>(s: string) => root.querySelector(s) as E;
  const stageEl = $('.stage'), canvas = $('canvas') as HTMLCanvasElement;
  const subEl = $('.sub'), introEl = $('.intro'), outroEl = $('.outro');

  await document.fonts.ready;
  await Promise.all([...root.querySelectorAll('img')].map(i => i.decode().catch(() => undefined)));

  const stage = new Stage(canvas, stageEl, $('.labels'), { wheel: false, manual: true });
  stage.translate = k => pt(texts, k);
  stage.load(P, 0);

  let shown = -1, lastInsets = '';
  const W = () => root.clientWidth, H = () => root.clientHeight;

  async function frame(i: number, snap = i === 0) {
    const w = whereIs(plan, i), dt = 1 / plan.opts.fps, o = plan.opts;
    let subA = 0, canvasA = 1, introA = 0, outroA = 0, outroK = 0;
    if (w.kind === 'intro') {
      introA = 1 - ease(clamp01((w.T - (o.intro - FADE_INTRO)) / FADE_INTRO));
    } else {
      const { seg } = w;
      if (shown !== seg.step) {
        shown = seg.step;
        $('.sub .t').textContent = title(seg.step);
        $('.sub .w').textContent = warn(seg.step);
      }
      subA = Math.min(clamp01(w.local / FADE_SUB), clamp01((seg.end - w.T) / FADE_SUB));
      if (w.outro >= 0) {
        subA = Math.min(subA, 1 - clamp01(w.outro / FADE_SUB));
        outroK = ease(clamp01(w.outro / SLIDE));
        outroA = ease(clamp01((w.outro - 0.2) / 0.6));
      }
      // fundido corto al cambiar de paso, como en la web
      if (seg.step > 0 && w.local < FADE_STEP) canvasA = 0.15 + 0.85 * (w.local / FADE_STEP);
    }
    // márgenes del encuadre: el subtítulo abajo y, en el cierre, el panel a la derecha
    const ins = `${Math.round(H() * SUB_RESERVE)},${Math.round(W() * PANEL * outroK)}`;
    if (ins !== lastInsets) { lastInsets = ins; const [b, r] = ins.split(',').map(Number); stage.setInsets(0, b, 0, r); }
    // cierre: el modelo gira despacio (la integral de una velocidad que sube en 1,5 s hasta SPIN)
    const so = w.kind === 'step' && w.outro > 0 ? w.outro : 0, ramp = 1.5;
    // con una pared en la escena, girar 130° dejaría la cámara detrás del muro: el modelo se balancea unos grados a cada lado
    const deg = wallScene ? SWAY * Math.sin((2 * Math.PI * so) / SWAY_PERIOD) * Math.min(1, so / ramp) : (so < ramp ? (so * so) / (2 * ramp) : so - ramp / 2) * SPIN;
    const orbit = (deg * Math.PI) / 180;
    if (w.kind === 'intro') stage.manualFrame(0, 0, dt, snap, orbit);
    else if (mergeEnd && w.outro >= 0) stage.manualFrame(finIdx, 0, dt, snap, orbit); // el estado final (la cámara viaja a su encuadre)
    else stage.manualFrame(w.seg.step, w.t, dt, snap, orbit);
    canvas.style.opacity = String(canvasA);
    subEl.style.opacity = String(subA);
    introEl.style.opacity = String(introA);
    introEl.style.visibility = introA > 0 ? 'visible' : 'hidden';
    outroEl.style.opacity = String(outroA);
    outroEl.style.transform = `translateX(${(1 - outroK) * 4}vh)`;
    // dos fotogramas del navegador: que el lienzo y el DOM estén presentados antes de la captura
    await new Promise<void>(r => requestAnimationFrame(() => requestAnimationFrame(() => r())));
  }

  // metadatos para YouTube y VideoObject
  const first = (s: string) => { const x = s.split(/(?<=[.!?])\s/)[0].replace(/[.]$/, ''); return x.length > 70 ? `${x.slice(0, 70).replace(/\s+\S*$/, '')}…` : x; };
  const titles = P.steps.map((_, i) => first(title(i)));
  const chs = plan.total >= plan.opts.chaptersFrom ? chapters(plan, titles) : [];
  // en un producto con varios tutoriales, el enlace abre el reproductor de ese tutorial
  const pageUrl = absolute(guidePath(entry, lang));
  const guideUrl = pageUrl + (tu.id ? `#${stepHash(tu, P.steps[0].id)}` : '');
  const meta = {
    id: P.id, lang, tutorial: tu.id, site, guideUrl, subtitle,
    name: fullName(entry), reference: formatRef(P.reference),
    refs: refs.map(r => ({ ref: formatRef(r), label: hasVariants ? label(r) : '' })),
    // título y descripción para YouTube: palabras clave al principio (marca, producto, medidas) y «instrucciones de montaje»
    title: `${fullName(entry)}, ${subtitle}${tu.id ? ` (${pt(texts, `tutorials.${tu.id}`)})` : ''}`.slice(0, 100 - 3 - t('video.ytTitleEnd').length) + ` – ${t('video.ytTitleEnd')}`,
    intro: t('video.ytIntro', { name: `${fullName(entry)} ${subtitle}`, ref: formatRef(P.reference) }),
    linkLabel: t('video.ytLink'), moreLabel: t('video.ytMore'), siteUrl: SITE_URL,
    hashtags: [fullName(entry).split(' ')[0], P.name, t('video.ytTag')].map(h => `#${h.replace(/[^\p{L}\p{N}]/gu, '')}`),
    disclaimer: t('seo.disclaimer'),
    tagline: t('home.tagline'),
    duration: plan.total, durationIso: iso(plan.total),
    chapters: chs.map(c => ({ at: clock(c.start), start: c.start, title: c.title })),
    clips: plan.segs.map(s => ({ name: titles[s.step], startOffset: Math.round(s.start * 10) / 10, endOffset: Math.round(s.end * 10) / 10, url: `${pageUrl}#${stepHash(tu, P.steps[s.step].id)}` })),
  };
  Object.assign(window, { __video: { frames: plan.frames, fps: plan.opts.fps, meta, frame } });
  document.body.dataset.ready = '1';
}

init().catch(e => { console.error(e); document.body.dataset.error = String(e?.message ?? e); });
