/**
 * Visor 3D de una pieza abierto desde la ficha (misma vista que en el reproductor):
 * pieza sola en grande, se puede girar; anterior/siguiente recorre las piezas de la caja.
 * Three.js se descarga solo al abrirlo.
 */
import { t } from '../i18n';
import type { Entry } from './catalog';
import { ICON } from './icons';
import { partCode, partName, inventory } from './parts';

export async function openPartDialog(entry: Entry, start: number, opener: HTMLElement) {
  const { PartViewer, buildPartPreview } = await import('../engine/partview');
  const box = inventory(entry);
  if (!box[start]) return;
  const viewer = new PartViewer();
  const dlg = document.createElement('div');
  dlg.className = 'pv pv-fixed';
  dlg.setAttribute('role', 'dialog');
  dlg.setAttribute('aria-modal', 'true');
  dlg.setAttribute('aria-labelledby', 'pv-name');
  dlg.innerHTML = `
    <div class="pv-card">
      <div class="pv-head">
        <div class="pv-title"><b id="pv-name"></b><span class="mono pv-code"></span></div>
        <button class="ibtn pv-close" aria-label="${t('player.close')}">${ICON.close}</button>
      </div>
      <div class="pv-stage"></div>
      <div class="pv-foot">
        <button class="ibtn pv-prev" aria-label="${t('player.prevPart')}">${ICON.prev}</button>
        <div class="pv-qty"></div>
        <button class="ibtn pv-next" aria-label="${t('player.nextPart')}">${ICON.next}</button>
      </div>
    </div>`;
  const $ = <T extends HTMLElement>(s: string) => dlg.querySelector(s) as T;
  const prev = $<HTMLButtonElement>('.pv-prev'), next = $<HTMLButtonElement>('.pv-next');
  let i = start, opened = false;

  const paint = () => {
    const p = box[i], code = partCode(entry, p.part);
    $('#pv-name').textContent = partName(entry, p.part);
    $('.pv-code').textContent = code ? t('player.code', { code }) : '';
    $('.pv-qty').textContent = t('player.inBox', { n: `×${p.qty}` });
    prev.disabled = i === 0;
    next.disabled = i === box.length - 1;
    const obj = buildPartPreview(entry.product.model, p.part);
    if (!obj) return;
    if (opened) viewer.show(obj); else { viewer.open($('.pv-stage'), obj); opened = true; }
  };
  const close = () => {
    document.removeEventListener('keydown', onKey, true);
    viewer.dispose();
    dlg.remove();
    document.body.classList.remove('player-open');
    opener.focus();
  };
  const onKey = (e: KeyboardEvent) => {
    if (e.key === 'Escape') { e.preventDefault(); close(); }
    else if (e.key === 'ArrowLeft' && i > 0) { i--; paint(); }
    else if (e.key === 'ArrowRight' && i < box.length - 1) { i++; paint(); }
    else if (e.key === 'Tab') { // el foco se queda dentro del diálogo
      const f = [...dlg.querySelectorAll<HTMLButtonElement>('button:not(:disabled)')];
      const first = f[0], last = f[f.length - 1];
      if (e.shiftKey && document.activeElement === first) { e.preventDefault(); last.focus(); }
      else if (!e.shiftKey && document.activeElement === last) { e.preventDefault(); first.focus(); }
    }
  };
  $('.pv-close').onclick = close;
  prev.onclick = () => { if (i > 0) { i--; paint(); } };
  next.onclick = () => { if (i < box.length - 1) { i++; paint(); } };
  dlg.addEventListener('click', e => { if (e.target === dlg) close(); });
  document.addEventListener('keydown', onKey, true);
  document.body.append(dlg);
  document.body.classList.add('player-open'); // bloquea el scroll de la página
  paint();
  $('.pv-close').focus();
}
