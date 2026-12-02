import { describe, expect, it } from 'vitest';
import { product as schema } from '../src/engine/schema';
import { DEG, evaluate } from '../src/engine/timeline';

const P = schema.parse({
  id: 'test-12345678', brand: 'test', name: 'Test', reference: '12345678', category: 'furniture',
  model: [{ id: 'a', use: 'group', children: [{ id: 'b', use: 'group', pos: [0, 1, 0], visible: false }] }],
  states: { up: { nodes: { a: { pos: [0, 2, 0] } } } },
  steps: [
    { id: 's1', duration: 6, camera: { pos: [1, 1, 1], target: [0, 0, 0] }, actions: [
      { do: 'move', part: 'a', from: [0, 0, 0], to: [1, 0, 0], t: [1, 2] },
      { do: 'move', part: 'a', to: [1, 1, 0], t: [3, 4] },
      { do: 'rotate', part: 'a', axis: 'y', by: 90, t: [0, 1] },
      { do: 'show', part: 'b', t: [2, 2.5] },
      { do: 'highlight', part: 'b', t: [2, 3] },
      { do: 'label', text: 'x', at: [0, 0, 0], t: [1, 2] },
    ] },
    { id: 's2', duration: 2, camera: { pos: [1, 1, 1], target: [0, 0, 0] }, use: ['up'], state: { b: { visible: true } } },
  ],
});

const at = (i: number, t: number) => evaluate(P, P.steps[i], t);

describe('timeline', () => {
  it('la primera acción fija el valor antes de empezar', () => {
    expect(at(0, 0).nodes.get('a')!.pos).toEqual([0, 0, 0]);
  });
  it('las acciones encadenadas no se pisan', () => {
    expect(at(0, 2.5).nodes.get('a')!.pos).toEqual([1, 0, 0]);
    expect(at(0, 5).nodes.get('a')!.pos).toEqual([1, 1, 0]);
  });
  it('rotate con by es relativo y en grados', () => {
    expect(at(0, 1).nodes.get('a')!.rot[1]).toBeCloseTo(90 * DEG);
  });
  it('show oculta antes y muestra después', () => {
    expect(at(0, 1).nodes.get('b')!.visible).toBe(false);
    expect(at(0, 3).nodes.get('b')!.visible).toBe(true);
    expect(at(0, 3).nodes.get('b')!.scale).toBeCloseTo(1);
  });
  it('resaltado y etiquetas solo dentro de su ventana', () => {
    expect(at(0, 2.5).highlight.get('b')).toBeGreaterThan(0.9);
    expect(at(0, 4).highlight.has('b')).toBe(false);
    expect(at(0, 1.5).labels).toHaveLength(1);
    expect(at(0, 3).labels).toHaveLength(0);
  });
  it('estados nombrados y estado del paso', () => {
    const f = at(1, 0);
    expect(f.nodes.get('a')!.pos).toEqual([0, 2, 0]);
    expect(f.nodes.get('b')!.visible).toBe(true);
  });
});
