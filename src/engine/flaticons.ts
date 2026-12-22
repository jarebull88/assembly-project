/** nombres de las ilustraciones planas (sin Three.js, para el esquema) */
export const FLAT_ICONS = ['hammer', 'screwdriver-cross', 'screwdriver-flat', 'allen', 'allen-z', 'level', 'pencil', 'tape', 'wrench', 'person'] as const;
export type FlatIcon = (typeof FLAT_ICONS)[number];
/** posturas de las personas (una ilustración por postura, mirando a la derecha) */
export const PERSON_POSES = ['lift', 'carry', 'tilt', 'wall'] as const;
export type PersonPose = (typeof PERSON_POSES)[number];

/** archivo de cada ilustración (public/flat/<archivo>.webp); las personas, uno por postura */
export const FLAT_FILE: Record<Exclude<FlatIcon, 'person'>, string> = {
  hammer: 'tool-hammer', 'screwdriver-cross': 'tool-screwdriver-cross', 'screwdriver-flat': 'tool-screwdriver-flat',
  allen: 'tool-allen', 'allen-z': 'tool-allen-z', level: 'tool-level', pencil: 'tool-pencil', tape: 'tool-tape', wrench: 'tool-wrench',
};
export const personFile = (pose: PersonPose) => `person-${pose}`;

const BASE = (typeof import.meta !== 'undefined' && import.meta.env?.BASE_URL) || '/';
/** URL de una ilustración; la vista previa de un solo archivo las lleva incrustadas (window.__MEDIA__) */
export function flatUrl(file: string): string {
  const media = typeof window !== 'undefined' ? (window as { __MEDIA__?: Record<string, string> }).__MEDIA__ : undefined;
  return media?.[`flat/${file}.webp`] ?? `${BASE}flat/${file}.webp`;
}
