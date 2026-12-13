/** Nombre del sitio (siempre en minúsculas). Único lugar donde aparece. */
export const SITE_NAME = 'houssembly';

/** idioma base y disponibles (cada uno necesita src/i18n/<lang>.json y los textos de cada producto) */
export const BASE_LANG = 'es';
export const LANGS = ['es', 'en', 'fr', 'de', 'it', 'pt'] as const;
export type Lang = (typeof LANGS)[number];
/** `og:locale` de cada idioma */
export const LOCALE: Record<Lang, string> = { es: 'es_ES', en: 'en_GB', fr: 'fr_FR', de: 'de_DE', it: 'it_IT', pt: 'pt_PT' };

/** guías que se enseñan en la portada («Últimas guías añadidas», las más recientes por `added`); las demás quedan tras «Ver todas» */
export const HOME_LATEST = 12;

/** velocidad de las animaciones (fija, no se muestra al usuario) */
export const DEFAULT_SPEED = 1.5;

/**
 * Dominio público (sin barra final). Se usa en canonical, hreflang, sitemap y
 * Open Graph. PROVISIONAL: cambiar al comprar el dominio.
 */
export const SITE_URL = 'https://houssembly.com';

/**
 * ID de medición de Google Analytics 4 (G-XXXXXXXXXX). Vacío = Analytics apagado: no hay banner de consentimiento
 * ni se carga nada de Google. Si se rellena, la política de cookies (src/i18n/<lang>.json → pages.cookies) debe decirlo.
 */
export const GA_ID = 'G-EFZHTJHGZZ';

/** palabra de la ruta de las guías en cada idioma: /es/montaje/…, /en/assembly/… */
export const GUIDE_PATH: Record<Lang, string> = { es: 'montaje', en: 'assembly', fr: 'montage', de: 'aufbau', it: 'montaggio', pt: 'montagem' };

/**
 * Páginas informativas (texto en src/i18n/<lang>.json → pages.<clave>) y su ruta en cada idioma.
 * Pendiente: aviso legal (solo hace falta si hay actividad económica; Jorge seguirá como particular).
 */
export const INFO_PAGES = {
  about: { es: 'sobre-el-proyecto', en: 'about', fr: 'a-propos', de: 'ueber-das-projekt', it: 'il-progetto', pt: 'sobre-o-projeto' },
  cookies: { es: 'cookies', en: 'cookies', fr: 'cookies', de: 'cookies', it: 'cookie', pt: 'cookies' },
  privacy: { es: 'privacidad', en: 'privacy', fr: 'confidentialite', de: 'datenschutz', it: 'privacy', pt: 'privacidade' },
} as const satisfies Record<string, Record<Lang, string>>;
export type InfoPage = keyof typeof INFO_PAGES;
