/**
 * Modelo 3D del producto montado en la cabecera de la ficha (gira solo; se puede
 * arrastrar). Usa el último paso de la guía. Se carga después del contenido y se
 * detiene cuando no se ve o cuando el reproductor está abierto.
 */
import { pt } from '../i18n';
import { Stage } from '../engine/stage';
import type { Entry } from './catalog';

export interface Hero { suspend(): void; resume(): void; dispose(): void }

export function mountHero(fig: HTMLElement, entry: Entry): Hero | undefined {
  const host = fig.querySelector<HTMLElement>('.hero-stage')!;
  let stage: Stage;
  try {
    stage = new Stage(host.querySelector('canvas')!, host, host.querySelector('.labels')!, { wheel: false, zoom: 1.3 });
  } catch {
    return undefined; // sin WebGL: se queda el icono
  }
  stage.translate = k => pt(entry.texts, k);
  stage.load(entry.product, entry.product.steps.length - 1);
  stage.play();
  fig.classList.add('ready');
  let visible = true, blocked = false;
  const sync = () => (visible && !blocked ? stage.resume() : stage.suspend());
  const io = new IntersectionObserver(([e]) => { visible = e.isIntersecting; sync(); });
  io.observe(fig);
  return {
    suspend() { blocked = true; sync(); },
    resume() { blocked = false; sync(); },
    dispose() { io.disconnect(); stage.dispose(); },
  };
}
