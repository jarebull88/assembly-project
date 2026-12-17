/**
 * Imágenes fijas del canal de YouTube (mismo estilo que el vídeo): miniatura de cada vídeo (plantilla común),
 * foto de perfil y banner. Se pintan en video.html (?asset=thumb|logo|banner) y scripts/video.ts / scripts/channel.ts las capturan.
 */
import { SITE_NAME, SITE_URL } from '../config';
import { LOGO } from '../app/icons';
import { esc, t } from '../i18n';

const brand = (cls = 'logo') => `<span class="${cls}">${LOGO}</span>`;

/** reduce la tipografía hasta que el texto quepa en su caja (nombres de producto largos) */
function fit(el: HTMLElement, maxPx: number) {
  let size = parseFloat(getComputedStyle(el).fontSize);
  while (el.scrollWidth > maxPx && size > 12) { size -= 2; el.style.fontSize = `${size}px`; }
}

/** foto de perfil: el imagotipo centrado con margen (YouTube la recorta en círculo) */
export async function renderLogo(root: HTMLElement) {
  root.innerHTML = `<div class="ca-logo">${brand('mark')}</div>`;
  await document.fonts.ready;
}

/** banner 2560×1440: todo dentro de la zona segura central (1546×423) para que se vea en móvil, ordenador y tele */
export async function renderBanner(root: HTMLElement) {
  root.innerHTML = `<div class="ca-banner"><div class="safe">${brand('mark')}<div class="txt"><b>${esc(SITE_NAME)}</b><span>${esc(t('home.tagline'))}</span></div></div></div>`;
  await document.fonts.ready;
}

export interface ThumbData { name: string; subtitle: string; photo?: string }

/** miniatura 1280×720 de un vídeo: foto a la izquierda y, a la derecha, «instrucciones de montaje», el nombre grande y el subtítulo */
export async function renderThumb(root: HTMLElement, d: ThumbData) {
  root.innerHTML = `<div class="th">
    <div class="th-photo">${d.photo ? `<img src="${d.photo}" alt="">` : ''}</div>
    <div class="th-side">
      <div class="th-pill">${esc(t('video.ytTitleEnd'))}</div>
      <h1>${esc(d.name)}</h1>
      <div class="th-rule"></div>
      <div class="th-sub">${esc(d.subtitle)}</div>
      <div class="th-foot">${brand('mark')}<span>${esc(new URL(SITE_URL).host)}</span></div>
    </div></div>`;
  await document.fonts.ready;
  await Promise.all([...root.querySelectorAll('img')].map(i => i.decode().catch(() => undefined)));
  const h1 = root.querySelector('h1') as HTMLElement;
  fit(h1, root.querySelector('.th-side')!.clientWidth * 0.86);
}
