/**
 * Exporta la guía de un producto a MP4 (herramienta interna, no se publica).
 *
 *   npm run video -- <id> [--lang en] [--tutorial <id>] [--size 1080|720] [--still <segundos>] [--out video]
 *
 * Abre video.html con Chromium (Playwright), pide al motor cada fotograma por número (reloj manual: no depende
 * de la velocidad del ordenador), lo captura y se lo pasa a ffmpeg. Escribe en video/<id>/<idioma>/:
 *   <tutorial|assembly>.mp4 · youtube.txt (título, descripción y capítulos) · videoobject.json · thumbnail.jpg
 * `--still 12.5` solo guarda una imagen de ese instante (revisar la composición sin renderizar el vídeo).
 */
import { spawn } from 'node:child_process';
import { mkdirSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { createServer } from 'vite';

interface Meta {
  id: string; lang: string; tutorial: string; site: string; guideUrl: string; subtitle: string; name: string; reference: string;
  refs: { ref: string; label: string }[]; title: string; disclaimer: string; tagline: string; duration: number; durationIso: string;
  chapters: { at: string; start: number; title: string }[]; clips: { name: string; startOffset: number; endOffset: number; url: string }[];
}

const args = process.argv.slice(2);
const opt = (n: string, d?: string) => { const i = args.indexOf(`--${n}`); return i >= 0 ? args[i + 1] : d; };
const id = args.find(a => !a.startsWith('--') && args[args.indexOf(a) - 1]?.startsWith('--') !== true);
if (!id) { console.error('Uso: npm run video -- <id> [--lang en] [--tutorial <id>] [--size 1080|720] [--still <s>]'); process.exit(1); }
const lang = opt('lang', 'en')!, tutorial = opt('tutorial', '')!, size = Number(opt('size', '1080')), still = opt('still');
const [W, H] = size === 720 ? [1280, 720] : [1920, 1080];
const outDir = join(opt('out', 'video')!, id, lang);
mkdirSync(outDir, { recursive: true });

const server = await createServer({ server: { port: 0, host: '127.0.0.1' }, logLevel: 'error' });
await server.listen();
const base = server.resolvedUrls!.local[0].replace(/\/$/, '');
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
try {
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error') console.error('[página]', m.text()); });
  await page.goto(`${base}/video.html?id=${encodeURIComponent(id)}&lang=${lang}&tutorial=${encodeURIComponent(tutorial)}`);
  await page.waitForSelector('body[data-ready], body[data-error]', { timeout: 60_000 });
  const err = await page.evaluate(() => document.body.dataset.error);
  if (err) throw new Error(err);
  const { frames, fps, meta } = await page.evaluate(() => (window as unknown as { __video: { frames: number; fps: number; meta: unknown } }).__video) as { frames: number; fps: number; meta: Meta };
  const name = meta.tutorial || 'assembly';

  if (still !== undefined) {
    const f = Math.min(frames - 1, Math.round(Number(still) * fps));
    await page.evaluate(i => (window as unknown as { __video: { frame(i: number, snap: boolean): Promise<void> } }).__video.frame(i, true), f);
    const file = join(outDir, `still-${still}.png`);
    await page.screenshot({ path: file });
    console.log(`${file}  (${meta.duration.toFixed(1)} s en total, ${frames} fotogramas)`);
  } else {
    const mp4 = join(outDir, `${name}.mp4`);
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', size === 720 ? 'veryfast' : 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise<number>(r => ff.on('close', c => r(c ?? 1)));
    const t0 = Date.now();
    for (let i = 0; i < frames; i++) {
      await page.evaluate(n => (window as unknown as { __video: { frame(i: number): Promise<void> } }).__video.frame(n), i);
      const jpg = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (i === Math.round(fps * 2)) writeFileSync(join(outDir, 'thumbnail.jpg'), jpg);
      if (!ff.stdin.write(jpg)) await new Promise<void>(r => ff.stdin.once('drain', () => r()));
      if (i % 60 === 0 || i === frames - 1) process.stdout.write(`\r${i + 1}/${frames} fotogramas · ${Math.round((Date.now() - t0) / 1000)} s`);
    }
    ff.stdin.end();
    if (await done) throw new Error('ffmpeg falló');
    console.log(`\n${mp4}`);
    writeFileSync(join(outDir, `${name}.youtube.txt`), youtube(meta));
    writeFileSync(join(outDir, `${name}.videoobject.json`), JSON.stringify(videoObject(meta), null, 2) + '\n');
  }
} finally {
  await browser.close();
  await server.close();
}

/** título y descripción para pegar en YouTube (los capítulos son las líneas «m:ss título») */
function youtube(m: Meta): string {
  const refs = m.refs.map(r => `${r.ref}${r.label ? ` ${r.label}` : ''}`).join('\n');
  return `${m.title}

${m.tagline}: ${m.name}, ${m.subtitle}.

${m.refs.length > 1 ? 'Article numbers' : 'Article number'}:
${refs}

Interactive guide: ${m.guideUrl}

${m.chapters.length ? `${m.chapters.map(c => `${c.at} ${c.title}`).join('\n')}\n\n` : ''}${m.disclaimer}
`;
}

/** datos para el JSON-LD VideoObject de la ficha (contentUrl, embedUrl, thumbnailUrl y uploadDate se completan al subir el vídeo) */
function videoObject(m: Meta) {
  return {
    '@context': 'https://schema.org', '@type': 'VideoObject',
    name: m.title, description: `${m.tagline}: ${m.name}, ${m.subtitle}.`, inLanguage: m.lang, duration: m.durationIso,
    thumbnailUrl: 'TODO', uploadDate: 'TODO', embedUrl: 'TODO', contentUrl: 'TODO',
    hasPart: m.clips.map(c => ({ '@type': 'Clip', name: c.name, startOffset: c.startOffset, endOffset: c.endOffset, url: c.url })),
  };
}
