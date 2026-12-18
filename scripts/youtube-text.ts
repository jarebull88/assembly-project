/** Título y descripción de YouTube a partir de los metadatos de video.html (misma plantilla que `npm run video`, para cualquier idioma). */
export interface TextMeta {
  title: string; intro: string; linkLabel: string; guideUrl: string; moreLabel: string; siteUrl: string; disclaimer: string; hashtags: string[];
  refs: { ref: string; label: string }[]; chapters: { at: string; title: string }[];
}

export function youtubeDescription(m: TextMeta): string {
  const refs = m.refs.map(r => `${r.ref}${r.label ? ` · ${r.label}` : ''}`).join('\n');
  return `${m.intro}

▶ ${m.linkLabel} ${m.guideUrl}

${refs}

${m.moreLabel} ${m.siteUrl}

${m.chapters.length ? `${m.chapters.map(c => `${c.at} ${c.title}`).join('\n')}\n\n` : ''}${m.disclaimer}

${m.hashtags.join(' ')}`.replace(/[<>]/g, '').slice(0, 5000);
}

export const youtubeTitle = (m: TextMeta) => m.title.replace(/[<>]/g, '').slice(0, 100);
