/** nombres de las ilustraciones planas (sin Three.js, para el esquema) */
export const FLAT_ICONS = ['hammer', 'screwdriver-cross', 'screwdriver-flat', 'allen', 'allen-z', 'level', 'pencil', 'person'] as const;
export type FlatIcon = (typeof FLAT_ICONS)[number];
