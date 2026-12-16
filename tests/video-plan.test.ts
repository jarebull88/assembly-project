import { describe, expect, it } from 'vitest';
import { buildPlan, chapters, clock, iso, whereIs } from '../src/video/plan';

describe('plan del vídeo', () => {
  const p = buildPlan([10, 5, 4, 5, 3]);
  it('encadena intro, pasos (una vez, a 0,95×, con pausa) y cierre', () => {
    expect(p.segs[0].start).toBe(4);
    expect(p.segs[0].playEnd).toBeCloseTo(4 + 10 / 0.95);
    expect(p.segs[0].end).toBeCloseTo(4 + 10 / 0.95 + 2);
    expect(p.segs[1].start).toBeCloseTo(p.segs[0].end);
    const l = p.segs[4];
    expect(l.last).toBe(true);
    expect(l.end - l.playEnd).toBe(10);
    expect(p.total).toBeCloseTo(l.end);
  });
  it('localiza el instante del modelo en cada fotograma', () => {
    expect(whereIs(p, 0).kind).toBe('intro');
    const w = whereIs(p, Math.round((4 + 1) * 30));
    expect(w.kind === 'step' && w.seg.step === 0 && Math.abs(w.t - 0.95) < 0.04).toBe(true);
    const o = whereIs(p, p.frames - 1);
    expect(o.kind === 'step' && o.outro > 0 && o.t === 3).toBe(true);
  });
  it('capítulos de 10 s o más, el primero en 0:00', () => {
    const c = chapters(p, ['a', 'b', 'c', 'd', 'e']);
    expect(c[0].start).toBe(0);
    c.forEach((x, i) => { const end = i + 1 < c.length ? c[i + 1].start : p.total; expect(end - x.start).toBeGreaterThanOrEqual(10); });
  });
  it('formatos', () => { expect(clock(65)).toBe('1:05'); expect(iso(192)).toBe('PT3M12S'); });
});
