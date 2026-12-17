/**
 * Exporta la guía de un producto a MP4 (herramienta interna, no se publica).
 *
 *   npm run video -- <id> [--lang en] [--tutorial <id>] [--size 1080|720] [--still <segundos>] [--out video]
 *
 * Abre video.html con Chromium (Playwright), pide al motor cada fotograma por número (reloj manual: no depende
 * de la velocidad del ordenador), lo captura y se lo pasa a ffmpeg. Escribe en video/<id>/<idioma>/:
 *   <tutorial|assembly>.mp4 · youtube.txt (título, descripción y capítulos) · videoobject.json · thumbnail.jpg
 * Música: si existe `assets/music/track.mp3` (o `--music <archivo>`) se mezcla al final (fundido de entrada y salida, loudnorm
 * a -20 LUFS; se repite si el vídeo es más largo). `--mux` solo mezcla la música en un vídeo ya renderizado, sin volver a renderizar.
 * `--thumb-only` regenera solo la miniatura (plantilla común 1280×720). `npm run video -- --channel` genera la foto de perfil (800×800) y
 * el banner (2560×1440) del canal en assets/youtube/.
 * `--text-only` regenera solo el .youtube.txt y el .videoobject.json (sin renderizar).
 * `--still 12.5` solo guarda una imagen de ese instante (revisar la composición sin renderizar el vídeo).
 */
import { spawn, spawnSync } from 'node:child_process';
import { existsSync, mkdirSync, renameSync, writeFileSync } from 'node:fs';
import { join } from 'node:path';
import { chromium } from 'playwright';
import { createServer } from 'vite';

interface Meta {
  id: string; lang: string; tutorial: string; site: string; guideUrl: string; subtitle: string; name: string; reference: string;
  refs: { ref: string; label: string }[]; title: string; intro: string; linkLabel: string; moreLabel: string; siteUrl: string; hashtags: string[]; disclaimer: string; tagline: string; duration: number; durationIso: string;
  chapters: { at: string; start: number; title: string }[]; clips: { name: string; startOffset: number; endOffset: number; url: string }[];
}

const args = process.argv.slice(2);
const opt = (n: string, d?: string) => { const i = args.indexOf(`--${n}`); return i >= 0 ? args[i + 1] : d; };
const channel = args.includes('--channel');
const id = args.find(a => !a.startsWith('--') && args[args.indexOf(a) - 1]?.startsWith('--') !== true);
if (!id && !channel) { console.error('Uso: npm run video -- <id> [--lang en] [--tutorial <id>] [--size 1080|720] [--still <s>]'); process.exit(1); }
const lang = opt('lang', 'en')!, tutorial = opt('tutorial', '')!, size = Number(opt('size', '1080')), still = opt('still');
const MUSIC = opt('music', 'assets/music/track.mp3')!;
const muxOnly = args.includes('--mux');
const [W, H] = size === 720 ? [1280, 720] : [1920, 1080];
const outDir = join(opt('out', 'video')!, id ?? 'canal', lang);
mkdirSync(outDir, { recursive: true });

const server = await createServer({ server: { port: 0, host: '127.0.0.1' }, logLevel: 'error' });
await server.listen();
const base = server.resolvedUrls!.local[0].replace(/\/$/, '');
const browser = await chromium.launch({ args: ['--use-gl=angle', '--use-angle=swiftshader', '--enable-unsafe-swiftshader', '--ignore-gpu-blocklist'] });
/** captura una imagen fija de video.html?asset=… con el tamaño exacto */
async function shoot(query: string, w: number, h: number, file: string, type: 'png' | 'jpeg' = 'jpeg') {
  const pg = await browser.newPage({ viewport: { width: w, height: h }, deviceScaleFactor: 1 });
  pg.on('console', m => { if (m.type() === 'error') console.error('[página]', m.text()); });
  await pg.goto(`${base}/video.html?${query}`);
  await pg.waitForSelector('body[data-ready], body[data-error]', { timeout: 60_000 });
  const e = await pg.evaluate(() => document.body.dataset.error);
  if (e) throw new Error(e);
  await pg.screenshot({ path: file, type, ...(type === 'jpeg' ? { quality: 92 } : {}) });
  await pg.close();
}
const productQuery = (asset: string) => `asset=${asset}&id=${encodeURIComponent(id ?? '')}&lang=${lang}&tutorial=${encodeURIComponent(tutorial)}`;

try {
  if (channel) {
    mkdirSync('assets/youtube', { recursive: true });
    await shoot(`asset=logo&lang=${lang}`, 800, 800, 'assets/youtube/logo.png', 'png');
    await shoot(`asset=banner&lang=${lang}`, 2560, 1440, 'assets/youtube/banner.png', 'png');
    console.log('assets/youtube/logo.png (800×800) y assets/youtube/banner.png (2560×1440)');
    process.exit(0);
  }
  if (args.includes('--thumb-only')) {
    const f = join(outDir, 'thumbnail.jpg');
    await shoot(productQuery('thumb'), 1280, 720, f);
    console.log(f);
    process.exit(0);
  }
  const page = await browser.newPage({ viewport: { width: W, height: H }, deviceScaleFactor: 1 });
  page.on('console', m => { if (m.type() === 'error') console.error('[página]', m.text()); });
  await page.goto(`${base}/video.html?id=${encodeURIComponent(id!)}&lang=${lang}&tutorial=${encodeURIComponent(tutorial)}`);
  await page.waitForSelector('body[data-ready], body[data-error]', { timeout: 60_000 });
  const err = await page.evaluate(() => document.body.dataset.error);
  if (err) throw new Error(err);
  const { frames, fps, meta } = await page.evaluate(() => (window as unknown as { __video: { frames: number; fps: number; meta: unknown } }).__video) as { frames: number; fps: number; meta: Meta };
  const name = meta.tutorial || 'assembly';

  if (args.includes('--text-only')) {
    writeFileSync(join(outDir, `${name}.youtube.txt`), youtube(meta));
    writeFileSync(join(outDir, `${name}.videoobject.json`), JSON.stringify(videoObject(meta), null, 2) + '\n');
    console.log(`Textos regenerados en ${outDir} (sin renderizar)`);
  } else if (muxOnly) {
    const mute = join(outDir, `${name}.mute.mp4`);
    if (!existsSync(mute)) throw new Error(`No hay ${mute}: renderiza primero el vídeo (se guarda sin música ahí cuando hay pista).`);
    mux(mute, join(outDir, `${name}.mp4`), meta.duration);
  } else if (still !== undefined) {
    const f = Math.min(frames - 1, Math.round(Number(still) * fps));
    await page.evaluate(i => (window as unknown as { __video: { frame(i: number, snap: boolean): Promise<void> } }).__video.frame(i, true), f);
    const file = join(outDir, `still-${still}.png`);
    await page.screenshot({ path: file });
    console.log(`${file}  (${meta.duration.toFixed(1)} s en total, ${frames} fotogramas)`);
  } else {
    const final = join(outDir, `${name}.mp4`);
    const withMusic = existsSync(MUSIC);
    const mp4 = withMusic ? join(outDir, `${name}.mute.mp4`) : final;
    const ff = spawn('ffmpeg', ['-y', '-loglevel', 'error', '-f', 'image2pipe', '-framerate', String(fps), '-c:v', 'mjpeg', '-i', '-',
      '-c:v', 'libx264', '-preset', size === 720 ? 'veryfast' : 'medium', '-crf', '18', '-pix_fmt', 'yuv420p', '-movflags', '+faststart', mp4], { stdio: ['pipe', 'inherit', 'inherit'] });
    const done = new Promise<number>(r => ff.on('close', c => r(c ?? 1)));
    const t0 = Date.now();
    for (let i = 0; i < frames; i++) {
      await page.evaluate(n => (window as unknown as { __video: { frame(i: number): Promise<void> } }).__video.frame(n), i);
      const jpg = await page.screenshot({ type: 'jpeg', quality: 93 });
      if (!ff.stdin.write(jpg)) await new Promise<void>(r => ff.stdin.once('drain', () => r()));
      if (i % 60 === 0 || i === frames - 1) process.stdout.write(`\r${i + 1}/${frames} fotogramas · ${Math.round((Date.now() - t0) / 1000)} s`);
    }
    ff.stdin.end();
    if (await done) throw new Error('ffmpeg falló');
    if (withMusic) mux(mp4, final, meta.duration);
    await shoot(productQuery('thumb'), 1280, 720, join(outDir, 'thumbnail.jpg'));
    console.log(`\n${final}`);
    writeFileSync(join(outDir, `${name}.youtube.txt`), youtube(meta));
    writeFileSync(join(outDir, `${name}.videoobject.json`), JSON.stringify(videoObject(meta), null, 2) + '\n');
  }
} finally {
  await browser.close();
  await server.close();
}

/** título y descripción para pegar en YouTube (los capítulos son las líneas «m:ss título») */
function youtube(m: Meta): string {
  const refs = m.refs.map(r => `${r.ref}${r.label ? ` · ${r.label}` : ''}`).join('\n');
  // lo importante en las dos primeras líneas (es lo que se ve sin desplegar): qué es y el enlace a la guía interactiva
  return `${m.title}

${m.intro}

▶ ${m.linkLabel} ${m.guideUrl}

${refs}

${m.moreLabel} ${m.siteUrl}

${m.chapters.length ? `${m.chapters.map(c => `${c.at} ${c.title}`).join('\n')}\n\n` : ''}${m.disclaimer}

${m.hashtags.join(' ')}
`;
}

/** datos para el JSON-LD VideoObject de la ficha (contentUrl, embedUrl, thumbnailUrl y uploadDate se completan al subir el vídeo) */
function videoObject(m: Meta) {
  return {
    '@context': 'https://schema.org', '@type': 'VideoObject',
    name: m.title, description: m.intro, inLanguage: m.lang, duration: m.durationIso,
    thumbnailUrl: 'TODO', uploadDate: 'TODO', embedUrl: 'TODO', contentUrl: 'TODO',
    hasPart: m.clips.map(c => ({ '@type': 'Clip', name: c.name, startOffset: c.startOffset, endOffset: c.endOffset, url: c.url })),
  };
}

/** mezcla la pista en el vídeo sin volver a codificar la imagen: se repite si hace falta, entra y sale con fundido */
function mux(video: string, out: string, seconds: number) {
  if (!existsSync(MUSIC)) throw new Error(`No hay música en ${MUSIC} (ver assets/music/README.md)`);
  const tmp = `${out}.tmp.mp4`;
  const filter = `[1:a]atrim=0:${seconds.toFixed(3)},asetpts=PTS-STARTPTS,loudnorm=I=-20:TP=-2:LRA=11,afade=t=in:d=1.5,afade=t=out:st=${(seconds - 3).toFixed(3)}:d=3[a]`;
  const r = spawnSync('ffmpeg', ['-y', '-loglevel', 'error', '-i', video, '-stream_loop', '-1', '-i', MUSIC, '-filter_complex', filter,
    '-map', '0:v', '-map', '[a]', '-c:v', 'copy', '-c:a', 'aac', '-b:a', '192k', '-t', seconds.toFixed(3), '-movflags', '+faststart', tmp], { stdio: 'inherit' });
  if (r.status !== 0) throw new Error('ffmpeg no pudo mezclar la música');
  renameSync(tmp, out);
  console.log(`con música: ${out}`);
}
