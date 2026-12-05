/**
 * Avisos «antes de empezar»: parejas sí / no con ilustraciones planas (public/flat/warn-<id>-ok|no.webp,
 * ver docs/ilustraciones-prompts.md). Se deducen de los datos de montaje del producto, sin campo propio:
 * pared si hay que fijarlo, dos personas si el manual las pide y superficie blanda siempre.
 */
import { flatUrl } from '../engine/flaticons';
import { t } from '../i18n';
import type { Product } from '../engine/schema';

export type WarningId = 'wall' | 'two' | 'floor';

export function warningsOf(p: Product): WarningId[] {
  const a = p.assembly;
  return [...(a.people >= 2 ? ['two' as const] : []), 'floor' as const, ...(a.wallFix ? ['wall' as const] : [])];
}

const MARK = {
  ok: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M5 12.5l4.5 4.5L19 7.5" fill="none" stroke="currentColor" stroke-width="3"/></svg>',
  no: '<svg viewBox="0 0 24 24" aria-hidden="true"><path d="M6 6l12 12M18 6L6 18" fill="none" stroke="currentColor" stroke-width="3"/></svg>',
};

const fig = (id: WarningId, k: 'ok' | 'no') =>
  `<figure class="wn-${k}"><img src="${flatUrl(`warn-${id}-${k}`)}" alt="${t(`warn.${id}.${k}`)}" width="320" height="320"><i>${MARK[k]}</i></figure>`;

export function warningsHtml(ids: WarningId[]): string {
  return `<h2>${t('warn.title')}</h2>
    <ul class="wn-list">${ids.map(id => `<li><div class="wn-pair">${fig(id, 'ok')}${fig(id, 'no')}</div><p>${t(`warn.${id}.text`)}</p></li>`).join('')}</ul>`;
}
