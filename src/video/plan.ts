/**
 * Línea de tiempo del vídeo (pura, sin Three.js): intro con la foto, un tramo por paso
 * (la animación una sola vez, a `speed`, y luego la pausa para asimilarla) y, en el último
 * paso, el cierre con el panel al lado. Los capítulos para YouTube salen de aquí.
 */
export interface VideoOpts {
  fps: number;
  /** velocidad de la animación (0,95 = algo más pausada que el tiempo real) */
  speed: number;
  /** segundos de la portada con la foto del producto */
  intro: number;
  /** segundos que el paso se queda quieto al terminar su animación */
  hold: number;
  /** segundos del cierre (en el último paso, después de su animación) */
  outro: number;
  /** capítulo mínimo: YouTube solo los acepta de 10 s o más */
  minChapter: number;
  /** por debajo de esta duración total no se proponen capítulos (en un vídeo corto no aportan) */
  chaptersFrom: number;
}

export const VIDEO_DEFAULTS: VideoOpts = { fps: 30, speed: 0.95, intro: 4, hold: 2, outro: 10, minChapter: 10, chaptersFrom: 120 };

export interface StepSeg {
  step: number;
  start: number;
  /** fin de la animación (empieza la pausa o el cierre) */
  playEnd: number;
  end: number;
  /** tiempo del paso (el del modelo, no el del vídeo) al final de la animación */
  duration: number;
  last: boolean;
}
export interface Plan { opts: VideoOpts; segs: StepSeg[]; total: number; frames: number }

export function buildPlan(durations: number[], o: VideoOpts = VIDEO_DEFAULTS): Plan {
  let at = o.intro;
  const segs = durations.map((duration, step) => {
    const last = step === durations.length - 1;
    const start = at, playEnd = start + duration / o.speed, end = playEnd + (last ? o.outro : o.hold);
    at = end;
    return { step, start, playEnd, end, duration, last };
  });
  return { opts: o, segs, total: at, frames: Math.ceil(at * o.fps) };
}

export type Where =
  | { kind: 'intro'; T: number }
  | { kind: 'step'; seg: StepSeg; T: number; /** instante del modelo */ t: number; /** segundos desde el inicio del paso */ local: number; /** segundos desde el inicio del cierre, o -1 */ outro: number };

export function whereIs(p: Plan, frame: number): Where {
  const T = Math.min(frame / p.opts.fps, p.total - 1e-6);
  if (T < p.opts.intro) return { kind: 'intro', T };
  const seg = p.segs.find(s => T < s.end) ?? p.segs[p.segs.length - 1];
  const local = T - seg.start;
  return { kind: 'step', seg, T, local, t: Math.min(local * p.opts.speed, seg.duration), outro: seg.last && T >= seg.playEnd ? T - seg.playEnd : -1 };
}

export interface Chapter { start: number; title: string }

/** capítulos de YouTube: el primero en 0:00 y cada uno de al menos `minChapter` s (se agrupan pasos seguidos) */
export function chapters(p: Plan, titles: string[]): Chapter[] {
  const out: Chapter[] = [];
  let from = 0, first = 0;
  p.segs.forEach((s, i) => {
    const isLast = i === p.segs.length - 1;
    if (s.end - from >= p.opts.minChapter || isLast) {
      if (isLast && out.length && s.end - from < p.opts.minChapter) return; // el resto se une al capítulo anterior
      out.push({ start: from, title: titles[first] });
      from = s.end; first = i + 1;
    }
  });
  return out;
}

/** m:ss (o h:mm:ss) como lo pide YouTube */
export function clock(sec: number): string {
  const s = Math.floor(sec), h = Math.floor(s / 3600), m = Math.floor((s % 3600) / 60), r = s % 60;
  return h ? `${h}:${String(m).padStart(2, '0')}:${String(r).padStart(2, '0')}` : `${m}:${String(r).padStart(2, '0')}`;
}
/** duración ISO 8601 para VideoObject */
export function iso(sec: number): string {
  const s = Math.round(sec);
  return `PT${s >= 3600 ? `${Math.floor(s / 3600)}H` : ''}${Math.floor((s % 3600) / 60)}M${s % 60}S`;
}
