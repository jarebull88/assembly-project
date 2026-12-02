/** iconos de trazo, 24×24, color heredado */
const s = (d: string) => `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
export const ICON = {
  back: s('<path d="M15 5l-7 7 7 7"/>'),
  prev: s('<path d="M15 5l-7 7 7 7"/>'),
  next: s('<path d="M9 5l7 7-7 7"/>'),
  /** paso anterior / siguiente: flecha con trazo (distinta del «volver» de arriba) */
  stepPrev: s('<path d="M19 12H5M11 6l-6 6 6 6"/>'),
  stepNext: s('<path d="M5 12h14M13 6l6 6-6 6"/>'),
  menu: s('<circle cx="12" cy="12" r="3.2"/><path d="M12 2.5v2.6M12 18.9v2.6M21.5 12h-2.6M5.1 12H2.5M18.7 5.3l-1.8 1.8M7.1 16.9l-1.8 1.8M18.7 18.7l-1.8-1.8M7.1 7.1L5.3 5.3"/><circle cx="12" cy="12" r="6.6"/>'),
  close: s('<path d="M6 6l12 12M18 6L6 18"/>'),
  play: s('<path d="M8 5l11 7-11 7z" fill="currentColor"/>'),
  pause: s('<path d="M8 5v14M16 5v14"/>'),
  playAll: s('<path d="M3 6h11M3 12h7M3 18h7"/><path d="M14 11l7 4.5-7 4.5z" fill="currentColor"/>'),
  stop: s('<rect x="6" y="6" width="12" height="12" rx="1" fill="currentColor"/>'),
  replay: s('<path d="M4 12a8 8 0 1 0 2.4-5.7"/><path d="M4 4v4h4"/>'),
  center: s('<circle cx="12" cy="12" r="3"/><path d="M12 2v4M12 18v4M2 12h4M18 12h4"/>'),
  info: s('<circle cx="12" cy="12" r="9"/><path d="M12 11v6M12 7.5v.01"/>'),
  warning: s('<path d="M12 3l10 18H2z"/><path d="M12 10v5M12 18v.01"/>'),
  search: s('<circle cx="11" cy="11" r="6.5"/><path d="M20 20l-4.2-4.2"/>'),
  external: s('<path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6"/>'),
  cube: s('<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>'),
  expand: s('<path d="M6 15l6-6 6 6"/>'),
};
