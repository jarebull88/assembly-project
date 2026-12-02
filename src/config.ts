/** Nombre provisional del sitio: se decide al comprar el dominio. Único lugar donde aparece. */
export const SITE_NAME = 'Guías de montaje';

/** idioma base y disponibles (cada uno necesita src/i18n/<lang>.json y los textos de cada producto) */
export const BASE_LANG = 'es';
export const LANGS = ['es', 'en'] as const;
export type Lang = (typeof LANGS)[number];

export const SPEEDS = [0.5, 1, 1.5] as const;
