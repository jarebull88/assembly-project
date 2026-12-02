import { LANGS, type Lang } from '../config';
import { getLang, setLang, t } from '../i18n';

/** selector de idioma; cada opción muestra su propio nombre */
export function langSelect(): HTMLElement {
  const wrap = document.createElement('label');
  wrap.className = 'lang';
  wrap.innerHTML = `<span class="sr">${t('player.language')}</span><select></select>`;
  const sel = wrap.querySelector('select')!;
  for (const l of LANGS) {
    const o = document.createElement('option');
    o.value = l;
    o.textContent = l.toUpperCase();
    o.selected = l === getLang();
    sel.append(o);
  }
  sel.addEventListener('change', () => setLang(sel.value as Lang));
  return wrap;
}
