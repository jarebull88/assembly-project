/** iconos de trazo, 24×24, color heredado */
const s = (d: string) => `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.8" stroke-linecap="round" stroke-linejoin="round">${d}</svg>`;
/** iconos de herramientas que no vienen en la caja: parte maciza + contorno, en el gris de las herramientas del 3D */
const tool = (fill: string, stroke: string) => `<svg viewBox="0 0 24 24" aria-hidden="true" fill="none" stroke="currentColor" stroke-width="1.5" stroke-linejoin="round" stroke-linecap="round"><path d="${fill}" fill="currentColor" stroke="none"/><path d="${stroke}"/></svg>`;
export const TOOL_ICON: Record<string, string> = {
  hammer: tool('M4 4h11v5H4zM11 9h2v11.5a1 1 0 0 1-2 0z', 'M15 5.5c2.5 0 4.5 1 5.5 3l-5.5.5'),
  'screwdriver-flat': tool('M9.5 2.5h5v6.5l-1.2 2h-2.6l-1.2-2z', 'M12 11v8M11 19h2v2.5h-2z'),
  'screwdriver-cross': tool('M9.5 2.5h5v6.5l-1.2 2h-2.6l-1.2-2z', 'M12 11v8M10.5 19.5h3M12 18v4'),
  screwdriver: tool('M9.5 2.5h5v6.5l-1.2 2h-2.6l-1.2-2z', 'M12 11v8M10.5 19.5h3M12 18v4'),
  pencil: tool('M3 21l1.5-5.5 4 4z', 'M3 21l1.5-5.5L16 4l4 4L8.5 19.5zM14 6l4 4'),
  level: tool('M10 10.5h4a1.5 1.5 0 0 1 0 3h-4a1.5 1.5 0 0 1 0-3z', 'M3 8h18a1 1 0 0 1 1 1v6a1 1 0 0 1-1 1H3a1 1 0 0 1-1-1V9a1 1 0 0 1 1-1zM6 8v3M18 8v3'),
  tape: tool('M4 7h11a2 2 0 0 1 2 2v7H4z', 'M4 9a2 2 0 0 1 2-2M17 14h4.5M17 16h4.5M9.5 11.5a2 2 0 1 0 0 .01zM17 12h2.5'),
  ladder: tool('M7 3h1.6v18H7zM15.4 3H17v18h-1.6z', 'M8 7h8M8 11.5h8M8 16h8'),
  wrench: tool('M14.5 3.5a5 5 0 0 0-4.8 6.6L3.5 16.3a1.8 1.8 0 0 0 2.6 2.6l6.2-6.2a5 5 0 0 0 6.6-4.8l-3 3-2.8-.4-.4-2.8z', ''),
};

/** logotipo: el cuerpo toma el color del texto; play y pausa, el naranja de la web */
export const LOGO = `<svg viewBox="12 11 593 497" aria-hidden="true"><rect x="32.5" y="31.5" width="552" height="394" rx="70" fill="none" stroke="currentColor" stroke-width="41"/><rect x="40" y="213" width="537" height="37" fill="currentColor"/><path d="M107.5 443v40.5M508.5 443v40.5" fill="none" stroke="currentColor" stroke-width="49" stroke-linecap="round"/><path d="M269 91l86 44-86 45z" fill="#EB6B47" stroke="#EB6B47" stroke-width="20" stroke-linejoin="round"/><rect x="258" y="275" width="42" height="104" rx="21" fill="#EB6B47"/><rect x="317" y="275" width="42" height="104" rx="21" fill="#EB6B47"/></svg>`;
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
  store: s('<path d="M4 9l1.5-5h13L20 9M4 9h16M5 9v11h14V9M10 20v-5h4v5"/>'),
  external: s('<path d="M14 4h6v6M20 4l-9 9M18 14v6H4V6h6"/>'),
  cube: s('<path d="M12 3l8 4.5v9L12 21l-8-4.5v-9z"/><path d="M4 7.5l8 4.5 8-4.5M12 12v9"/>'),
  expand: s('<path d="M6 15l6-6 6 6"/>'),
  /** idioma: globo de diálogo (el mundo se lee como «país») */
  language: s('<path d="M4 5.5h16v11H11l-4.5 4v-4H4z"/><path d="M8 10h8M8 13h5"/>'),
  down: s('<path d="M6 9l6 6 6-6"/>'),
  plan: s('<rect x="3" y="4" width="18" height="16"/><path d="M3 9h18M8 9v11M12 13h5M12 16h3"/>'),
  check: s('<path d="M4.5 12.5l4.5 4.5 10-10"/>'),
};
