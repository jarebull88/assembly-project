/** Nombre provisional del sitio: se decide al comprar el dominio. Único lugar donde aparece. */
export const SITE_NAME = 'Guías de montaje';

/** idioma base y disponibles (cada uno necesita src/i18n/<lang>.json y los textos de cada producto) */
export const BASE_LANG = 'es';
export const LANGS = ['es', 'en'] as const;
export type Lang = (typeof LANGS)[number];

/** velocidad de las animaciones (fija, no se muestra al usuario) */
export const DEFAULT_SPEED = 1.5;

/**
 * Dominio público (sin barra final). Se usa en canonical, hreflang, sitemap y
 * Open Graph. PROVISIONAL: cambiar al comprar el dominio.
 */
export const SITE_URL = 'https://guias-montaje.example';

/** palabra de la ruta de las guías en cada idioma: /es/montaje/…, /en/assembly/… */
export const GUIDE_PATH: Record<Lang, string> = { es: 'montaje', en: 'assembly' };
