/**
 * Páginas con su contenido completo en HTML: las genera scripts/prerender.ts al
 * publicar (lo que leen Google y las redes sociales) y el navegador en desarrollo
 * y en la vista previa. El reproductor 3D se carga aparte, solo al abrirlo.
 */
import { BASE_LANG, GA_ID, HOME_LATEST, INFO_PAGES, LANGS, LOCALE, SITE_NAME, type InfoPage, type Lang } from '../config';
import { defaultMarket, flagUrl, storeSearchUrl } from '../markets';
import { esc, formatRef, pt, t } from '../i18n';
import type { Entry } from './catalog';
import { mediaUrl, refsOf, relatedOf, seriesOf, variantData } from './catalog';
import { assemblyMinutes, isoDuration, timeLabel } from './assemblytime';
import { ICON, LOGO, TOOL_ICON } from './icons';
import { FLAT_FILE, flatUrl } from '../engine/flaticons';
import { difficulty, manualSteps, type Difficulty } from './difficulty';
import { extraTools, inventory, isTool, partCode, partName, toolItems } from './parts';
import { absolute, fullName, guidePath, homePath, href, infoPath, playerHref, slugify } from './routes';
import { stepHash, tutorials, type Tutorial } from './tutorials';

/** icono de herramienta de la ficha: la misma ilustración que flota en la animación, o el icono de trazo si no la hay */
const FLAT_ALIAS: Record<string, string> = { screwdriver: 'screwdriver-cross', 'allen-key': 'allen' };
function toolIcon(icon?: string): string {
  const file = (FLAT_FILE as Record<string, string>)[FLAT_ALIAS[icon ?? ''] ?? icon ?? ''];
  return file ? `<img src="${flatUrl(file)}" alt="" width="36" height="36" loading="lazy">` : TOOL_ICON[icon ?? ''] ?? TOOL_ICON.wrench;
}

export interface Page {
  title: string;
  description: string;
  /** ruta de esta página (sin dominio) */
  path: string;
  /** si la página es una variante: la ruta canónica es la de la guía principal (sin hreflang propio) */
  canonicalPath?: string;
  /** misma página en cada idioma */
  alternates: Partial<Record<Lang, string>>;
  image?: string;
  jsonld: object[];
  noindex?: boolean;
  /** marcador para que el navegador sepa que el contenido ya viene generado */
  key: string;
  body: string;
}

/* ---------- piezas comunes ---------- */

function siteMenus(alternates: Partial<Record<Lang, string>>, current: Lang) {
  const own = (l: Lang) => { const n = new Intl.DisplayNames([l], { type: 'language' }).of(l) ?? l; return n.charAt(0).toUpperCase() + n.slice(1); };
  const mk = defaultMarket(current);
  return `<div class="head-menus">
    <details class="menu lang-menu">
      <summary aria-label="${esc(t('menus.language'))}">${ICON.language}<span class="mono">${current.toUpperCase()}</span>${ICON.down}</summary>
      <ul class="menu-panel" role="list">${LANGS.filter(l => alternates[l]).map(l =>
        `<li><a href="${href(alternates[l]!)}" hreflang="${l}" lang="${l}"${l === current ? ' aria-current="true"' : ''}><span class="mono">${l.toUpperCase()}</span>${esc(own(l))}${l === current ? ICON.check : ''}</a></li>`).join('')}</ul>
    </details>
    <details class="menu market-menu" data-market-menu>
      <summary aria-label="${esc(t('menus.country'))}"><img class="flag" src="${flagUrl(mk.cc)}" alt="" width="20" height="14"><span class="mono">${mk.cc.toUpperCase()}</span>${ICON.down}</summary>
    </details>
  </div>`;
}
const siteHead = (lang: Lang, alternates: Partial<Record<Lang, string>>, back?: string) => `
  <header class="site-head"><div class="wrap head-in">
    ${back ? `<a class="head-back" href="${back}" aria-label="${esc(t('player.back'))}">${ICON.back}</a>` : ''}
    <a class="site-name" href="${href(homePath(lang))}"><span class="logo">${LOGO}</span><span class="site-word">${esc(SITE_NAME)}</span></a>
    ${siteMenus(alternates, lang)}
  </div></header>`;
/** enlaces del pie a las páginas informativas */
const footLinks = (lang: Lang) => `<nav class="foot-links" aria-label="${esc(t('pages.footLabel'))}">${(Object.keys(INFO_PAGES) as InfoPage[])
  .map(k => `<a href="${href(infoPath(k, lang))}">${esc(t(`pages.${k}.link`))}</a>`).join('')}${GA_ID ? `<button type="button" class="foot-consent" data-consent-open>${esc(t('consent.manage'))}</button>` : ''}</nav>`;
const siteFoot = (lang: Lang) => `
  <footer class="site-foot"><div class="wrap">
    ${footLinks(lang)}
    <p class="legal">${esc(t('seo.disclaimer'))}</p>
  </div></footer>`;
const cap = (s: string) => s.charAt(0).toUpperCase() + s.slice(1);

/** indicador de dificultad: un cuadrado del color del nivel (verde → rojo) y el nombre del nivel */
function meter(d: Difficulty, compact = false) {
  const level = t(`difficulty.levels.${d.level}`);
  return `<span class="difficulty${compact ? ' compact' : ''}" role="img" aria-label="${esc(`${t('difficulty.label')}: ${level} (${d.level}/5)`)}">
    <i class="diff-dot l${d.level}" aria-hidden="true"></i>
    <span class="diff-label" aria-hidden="true">${esc(level)}</span>
  </span>`;
}

/** frase con los motivos de la dificultad (pregunta frecuente) */
function difficultyFacts(d: Difficulty) {
  return [
    t('difficulty.steps', { n: d.steps }),
    d.items ? t('difficulty.items', { n: d.items }) : '',
    d.people > 1 ? t('difficulty.people', { n: d.people }) : t('difficulty.onePerson'),
    d.tools.length ? t('difficulty.tools', { list: d.tools.join(', ').toLowerCase() }) : '',
    d.wallFix ? t('difficulty.wallFix') : '',
    d.modules ? t('difficulty.modules', { n: d.modules }) : '',
    d.size >= 150 ? t('difficulty.size', { n: d.size }) : '',
  ].filter(Boolean).join(', ');
}

const allLangs = (fn: (l: Lang) => string) => Object.fromEntries(LANGS.map(l => [l, fn(l)])) as Record<Lang, string>;

/** tarjeta de una guía (portada y artículos relacionados); `ref` elige el acabado si es una variante */
function card(e: Entry, lang: Lang, ref: string = e.product.reference) {
  const isVariant = ref !== e.product.reference;
  const vsub = isVariant ? pt(e.texts, `variants.${ref}.subtitle`) : '';
  const sub = vsub && vsub !== `variants.${ref}.subtitle` ? vsub : pt(e.texts, 'subtitle');
  const photo = mediaUrl(e.product.id, variantData(e, ref).photo);
  return `<a class="card" href="${href(guidePath(e, lang, ref))}">
        <span class="card-img">${photo ? `<img src="${photo}" alt="${esc(t('seo.photoAlt', { name: fullName(e), subtitle: sub }))}" width="190" height="190" loading="lazy">` : ICON.cube}</span>
        <span class="card-txt">
          <b>${esc(e.product.name)}</b>
          <span class="card-sub">${esc(sub)}</span>
          <span class="card-meta"><span class="mono" aria-label="${esc(t('player.reference'))} ${formatRef(ref)}">${formatRef(ref)}</span>${meter(difficulty(e), true)}</span>
        </span>
      </a>`;
}

/* ---------- portada ---------- */

/** «¿No encuentras tu producto?»: el formulario envía el email y el enlace a /api/request (functions/api/request.ts) */
const requestBlock = (lang: Lang) => `
  <section class="request" id="request" aria-labelledby="request-title">
    <h2 id="request-title">${esc(t('request.title'))}</h2>
    <p>${esc(t('request.text'))}</p>
    <form data-request novalidate>
      <label>${esc(t('request.url'))}<input type="url" name="url" required maxlength="500" inputmode="url" autocomplete="off" placeholder="${esc(t('request.urlPh'))}"></label>
      <label>${esc(t('request.email'))}<input type="email" name="email" required maxlength="254" autocomplete="email"></label>
      <input type="text" name="website" class="hp" tabindex="-1" autocomplete="off" aria-hidden="true">
      <label class="check"><input type="checkbox" name="consent" required><span>${esc(t('request.consent'))} <a href="${href(infoPath('privacy', lang))}">${esc(t('request.consentLink'))}</a>.</span></label>
      <button type="submit" class="btn primary" data-sending="${esc(t('request.sending'))}"><span>${esc(t('request.send'))}</span>${ICON.stepNext}</button>
      <p class="request-msg" role="status" aria-live="polite" hidden data-ok="${esc(t('request.ok'))}" data-invalid="${esc(t('request.errInvalid'))}" data-limit="${esc(t('request.errLimit'))}" data-error="${esc(t('request.errGeneric'))}"></p>
    </form>
  </section>`;

export function homePage(catalog: Map<string, Entry>, lang: Lang): Page {
  const alternates = allLangs(homePath);
  // las más recientes primero (`added`); a igualdad, por referencia. Solo se enseñan las HOME_LATEST últimas; el resto va oculto en el HTML (buscador, enlaces y Google las ven) tras «Ver todas»
  const entries = [...catalog.values()].sort((a, b) => (b.product.added ?? '').localeCompare(a.product.added ?? '') || b.product.reference.localeCompare(a.product.reference));
  const more = Math.max(0, entries.length - HOME_LATEST);
  const cards = entries.map((e, i) => {
    const refs = refsOf(e);
    const vtexts = e.product.variants.map(v => `${pt(e.texts, `variants.${v.reference}.subtitle`)} ${pt(e.texts, `variants.${v.reference}.label`)}`);
    const q = [fullName(e), pt(e.texts, 'subtitle'), ...vtexts, ...refs, ...refs.map(formatRef), t(`categories.${e.product.category}`)].join(' ');
    return `<li data-q="${esc(slugify(q).replace(/-/g, ' '))} ${refs.join(' ')}"${i >= HOME_LATEST ? ' class="more" hidden' : ''}>${card(e, lang)}</li>`;
  }).join('');
  const path = homePath(lang);
  return {
    key: `home:${lang}`,
    title: `${t('seo.homeTitle')} | ${SITE_NAME}`,
    description: t('seo.homeDescription'),
    path, alternates,
    image: entries.map(e => mediaUrl(e.product.id, e.product.media.photo)).find(Boolean),
    jsonld: [{ '@context': 'https://schema.org', '@type': 'WebSite', name: SITE_NAME, url: absolute(path), inLanguage: lang }],
    body: `${siteHead(lang, alternates)}
      <section class="home-hero"><div class="wrap">
        <p class="eyebrow mono">${esc(t('home.eyebrow'))}</p>
        <h1>${esc(t('seo.homeH1'))}</h1>
        <p class="lead">${esc(t('seo.homeIntro'))}</p>
        <label class="search">
          <span class="sr">${esc(t('home.searchLabel'))}</span>
          ${ICON.search}
          <input type="search" placeholder="${esc(t('home.search'))}" autocomplete="off" enterkeyhint="search">
        </label>
      </div></section>
      <main class="wrap home">
        <div class="block-head"><h2 data-title-latest="${esc(t('home.latestTitle'))}" data-title-all="${esc(t('home.guidesTitle'))}">${esc(more ? t('home.latestTitle') : t('home.guidesTitle'))}</h2><span class="count mono">${esc(t('home.countRefs', { n: entries.length, r: entries.reduce((n, e) => n + refsOf(e).length, 0) }))}</span></div>
        <ul class="cards">${cards}</ul>
        ${more ? `<p class="show-all"><button type="button" class="btn" data-show-all aria-expanded="false" data-less="${esc(t('home.showLatest'))}"><span>${esc(t('home.showAll', { n: entries.length }))}</span></button></p>` : ''}
        <p class="empty" hidden>${esc(t('home.empty'))} <button type="button" class="linkbtn" data-request-focus>${esc(t('request.cta'))}</button></p>
        ${requestBlock(lang)}
      </main>
      ${siteFoot(lang)}`,
  };
}

/* ---------- guía de un producto ---------- */

/** texto de una variante en el idioma actual, o undefined si no existe */
function variantText(e: Entry, ref: string, field: 'label' | 'subtitle'): string | undefined {
  const k = `variants.${ref}.${field}`, v = pt(e.texts, k);
  return v === k ? undefined : v;
}

/** `ref`: referencia de la dirección (la principal o una variante); el contenido es el mismo salvo foto, acabado y tienda */
export function guidePage(e: Entry, lang: Lang, ref: string = e.product.reference, catalog?: Map<string, Entry>): Page {
  const P = e.product;
  const isVariant = ref !== P.reference;
  const vdata = variantData(e, ref);
  const name = fullName(e);
  const sub = (isVariant && variantText(e, ref, 'subtitle')) || pt(e.texts, 'subtitle');
  const label = variantText(e, ref, 'label') ?? sub;
  const subLc = sub.charAt(0).toLowerCase() + sub.slice(1); // a mitad de frase
  // medidas del subtítulo («42x112 cm»): distinguen en el título los muebles que se llaman igual (todas las KALLAX)
  const sizeMatch = sub.match(/\d+(?:[.,]\d+)?(?:x\d+(?:[.,]\d+)?)+\s*cm/i);
  const size = sizeMatch ? ` ${sizeMatch[0].replace(/\s+/g, ' ')}` : '';
  const refFmt = formatRef(ref);
  const numbered = manualSteps(e);
  const diff = difficulty(e);
  const path = guidePath(e, lang, ref);
  const mainPath = guidePath(e, lang);
  const canonical = absolute(mainPath);
  const alternates = allLangs(l => guidePath(e, l, ref));
  const photo = mediaUrl(P.id, vdata.photo);
  const allRefs = refsOf(e);
  const related = catalog ? relatedOf(catalog, e) : [];
  const series = catalog ? seriesOf(catalog, e) : [];
  const minutes = assemblyMinutes(e);
  const time = timeLabel(minutes);
  const dimsImg = mediaUrl(P.id, P.media.dimensions);
  const box = inventory(e);
  const total = box.reduce((n, p) => n + p.qty, 0);
  const tools = box.filter(p => isTool(e, p.part)).map(p => partName(e, p.part));
  const extra = extraTools(e);
  const tuts = tutorials(e);
  const multi = tuts.length > 1;
  const tutName = (tu: Tutorial) => pt(e.texts, `tutorials.${tu.id}`);
  const stepText = (id: string) => pt(e.texts, `steps.${id}.title`);
  const stepDetail = (id: string) => pt(e.texts, `steps.${id}.detail`);

  // preguntas frecuentes generadas a partir de los datos
  const faq: { q: string; qs: string; a: string }[] = [
    { q: t('difficulty.faqQ', { name }), qs: t('seo.faqShort.difficulty'), a: t('difficulty.faqA', { level: t(`difficulty.levels.${diff.level}`).toLowerCase(), facts: difficultyFacts(diff) }) },
  ];
  faq.push({ q: t('seo.faqTimeQ', { name }), qs: t('seo.faqShort.time'), a: t('seo.faqTimeA', { time }) });
  if (tools.length || extra.length) faq.push({
    q: t('seo.faqToolsQ', { name }), qs: t('seo.faqShort.tools'),
    a: [tools.length ? t('seo.faqToolsIncluded', { list: tools.join(', ') }) : '', extra.length ? t('seo.faqToolsExtra', { list: extra.join(', ') }) : ''].filter(Boolean).join(' '),
  });
  if (box.length) faq.push({
    q: t('seo.faqPartsQ', { name }), qs: t('seo.faqShort.parts'),
    a: t('seo.faqPartsA', { total, list: box.map(p => `${p.qty} × ${partName(e, p.part)}`).join(', ') }),
  });
  const coded = box.find(p => partCode(e, p.part));
  if (coded) faq.push({ q: t('seo.faqMissingQ', { name }), qs: t('seo.faqShort.missing'), a: t('seo.faqMissingA', { code: partCode(e, coded.part)!, part: partName(e, coded.part).toLowerCase() }) });
  if (P.manual) faq.push({ q: t('seo.faqManualQ', { name }), qs: t('seo.faqShort.manual'), a: t('seo.faqManualA', { manual: P.manual }) });

  // otras referencias de la misma guía (colores y acabados): enlaces con su foto, en la ficha
  if (allRefs.length > 1) faq.push({
    q: t('seo.faqVariantsQ', { name }), qs: t('seo.faqShort.variants'),
    a: t('seo.faqVariantsA', { name, list: allRefs.map(r => `${variantText(e, r, 'label') ?? r} (${formatRef(r)})`).join(', ') }),
  });
  const variantsBlock = allRefs.length > 1 ? `<div class="variants" role="group" aria-label="${esc(t('seo.variantsTitle'))}">
            <ul>${allRefs.map(r => {
              const vp = mediaUrl(P.id, variantData(e, r).photo);
              return `<li><a class="vchip" href="${href(guidePath(e, lang, r))}"${r === ref ? ' aria-current="true"' : ''}>${vp ? `<img src="${vp}" alt="" width="44" height="44" loading="lazy">` : ''}<span><b>${esc(variantText(e, r, 'label') ?? r)}</b><small class="mono">${formatRef(r)}</small></span></a></li>`;
            }).join('')}</ul>
          </div>` : '';

  const dims = Object.entries(P.dimensions).filter(([k]) => t(`seo.dims.${k}`) !== `seo.dims.${k}`);
  const dimValue = (k: string, v: number) => `${new Intl.NumberFormat(lang, { maximumFractionDigits: 2 }).format(v)} ${k.endsWith('_m') ? 'm' : 'cm'}`;

  const jsonld: object[] = [
    ...tuts.map((tu, ti) => ({
      '@context': 'https://schema.org', '@type': 'HowTo',
      totalTime: isoDuration(assemblyMinutes(e, ti)),
      name: multi ? `${t('seo.guideH1', { name })} (${tutName(tu)})` : t('seo.guideH1', { name }),
      // los pasos y la dirección son los de cada tutorial, no los del principal
      description: t('seo.guideDescription', { name, subtitle: subLc, ref: refFmt, time: timeLabel(assemblyMinutes(e, ti)), steps: tu.product.steps.filter((s, i) => !s.inventory && i < tu.product.steps.length - 1).length }),
      inLanguage: lang,
      url: tu.main ? canonical : `${canonical}#${stepHash(tu, tu.product.steps.find(s => !s.inventory)!.id)}`,
      ...(photo ? { image: [absoluteMedia(photo)] } : {}),
      about: { '@type': 'Thing', name: `${name}, ${sub}`, identifier: allRefs.length > 1 ? allRefs : P.reference },
      supply: box.filter(p => !isTool(e, p.part)).map(p => ({ '@type': 'HowToSupply', name: partName(e, p.part), requiredQuantity: p.qty })),
      tool: [...tools, ...extra].map(n => ({ '@type': 'HowToTool', name: n })),
      step: tu.product.steps.map((s, i) => ({
        '@type': 'HowToStep', position: i + 1, name: stepText(s.id),
        text: [stepText(s.id), stepDetail(s.id), ...s.notes.map(n => pt(e.texts, n.text))].filter(Boolean).map(x => /[.!?:]$/.test(x) ? x : `${x}.`).join(' '),
        url: `${canonical}#${stepHash(tu, s.id)}`,
      })),
    })),
    {
      '@context': 'https://schema.org', '@type': 'BreadcrumbList',
      itemListElement: [
        { '@type': 'ListItem', position: 1, name: t('seo.breadcrumbHome'), item: absolute(homePath(lang)) },
        { '@type': 'ListItem', position: 2, name, item: canonical },
      ],
    },
    ...(faq.length ? [{
      '@context': 'https://schema.org', '@type': 'FAQPage',
      mainEntity: faq.map(f => ({ '@type': 'Question', name: f.q, acceptedAnswer: { '@type': 'Answer', text: f.a } })),
    }] : []),
  ];

  const idBlock = `<div class="g-id">
            <div>
              <p class="g-ref mono"><span class="sr">${esc(t('player.reference'))} </span>${refFmt}</p>
              <h1>${esc(P.name)}</h1>
              <p class="sub">${esc(sub)}</p>
            </div>
            ${photo ? `<a class="hero-photo" href="${photo}" data-zoom aria-label="${esc(t('seo.photoZoom'))}"><img src="${photo}" alt="${esc(t('seo.photoAlt', { name, subtitle: subLc }))}" width="80" height="80"></a>` : ''}
          </div>`;
  const facts = `<dl class="facts">
            <div><dt>${esc(t('difficulty.label'))}</dt><dd><i class="diff-dot l${diff.level}" aria-hidden="true"></i>${esc(t(`difficulty.levels.${diff.level}`))}</dd></div>
            <div><dt>${esc(t('seo.factSteps'))}</dt><dd>${numbered}</dd></div>
            <div><dt>${esc(t('seo.factTime'))}</dt><dd>~${esc(time)}</dd></div>
            <div><dt>${esc(t('seo.factPeople'))}</dt><dd>${diff.people}</dd></div>
            ${P.assembly.wallFix ? `<div><dt>${esc(t('seo.factWall'))}</dt><dd>${esc(t('seo.yes'))}</dd></div>` : ''}
          </dl>`;
  const toolList = toolItems(e);
  const toolsBlock = toolList.length ? `<div class="tools-block">
            <p class="g-label">${esc(t('seo.toolsTitle'))}</p>
            <ul class="tools">${toolList.map(tl => `<li class="tool"><span class="tool-ic">${tl.inBox ? `<img data-part="${tl.part}" alt="" width="36" height="36">` : toolIcon(tl.icon)}</span><span class="tool-name">${esc(cap(tl.name))}${tl.inBox ? `<small class="in-box">${ICON.check}${esc(t('seo.inBox'))}</small>` : ''}</span></li>`).join('')}</ul>
          </div>` : '';
  // búsqueda del producto en la web de IKEA del país del visitante (menus.ts la ajusta en el navegador; aquí, la del idioma de la página)
  const mkt = defaultMarket(lang);
  const official = `<a class="official" href="${esc(storeSearchUrl(mkt, e.product.name))}" data-query="${esc(e.product.name)}" rel="noopener nofollow" target="_blank">${ICON.store}<span>${esc(t('seo.storeSearch'))}</span><img class="flag" src="${flagUrl(mkt.cc)}" alt="" width="20" height="14"></a>`;

  const body = `${siteHead(lang, alternates, href(homePath(lang)))}
    <section class="g-hero${multi ? ' multi' : ''}"><div class="wrap g-hero-in">
      ${multi ? `<div class="g-main">${idBlock}${variantsBlock}</div>
        <div class="g-side">${facts}${toolsBlock}${official}</div>`
      : `<div class="g-media">${heroFigure(tuts[0], name)}</div>
        <div class="g-info">${idBlock}${facts}${variantsBlock}${toolsBlock}${official}${ctaButtons(e, lang, tuts[0], ref)}</div>`}
    </div></section>
    ${multi ? `<section class="wrap tutorials" aria-label="${esc(t('seo.tutorials'))}">${tuts.map(tu => `
      <article class="tut">
        ${heroFigure(tu, `${name} · ${tutName(tu)}`, tutName(tu))}
        ${ctaButtons(e, lang, tu, ref)}
      </article>`).join('')}
    </section>` : ''}

    <main class="wrap guide">
      ${dims.length || dimsImg ? `<section class="block media">
        <div class="block-head">
          <h2>${esc(t('seo.dimsTitle'))}</h2>
          ${dimsImg ? `<a class="plan-link" href="${dimsImg}" data-zoom data-alt="${esc(t('seo.dimensionsAlt', { name }))}">${ICON.plan}<span>${esc(t('seo.dimensionsOpen'))}</span></a>` : ''}
        </div>
        ${dims.length ? `<dl class="dims-row">${dims.map(([k, v]) => `<div><dt>${esc(t(`seo.dims.${k}`))}</dt><dd class="mono">${dimValue(k, v)}</dd></div>`).join('')}</dl>` : ''}
      </section>` : ''}

      <div class="g-cols">
        ${box.length ? `<section class="block parts-block">
          <div class="block-head"><h2>${esc(t('seo.partsTitle'))}</h2><span class="count mono">${esc(t('seo.partsCount', { types: box.length, n: total }))}</span></div>
          <ul class="parts-grid">${box.map((p, i) => {
            const code = partCode(e, p.part);
            return `<li${i >= 4 ? ' class="more" hidden' : ''}><button type="button" class="pbtn" data-pi="${i}" aria-label="${esc(t('player.openPart', { name: partName(e, p.part) }))} · ×${p.qty}"><img class="pt" data-part="${p.part}" alt="" width="48" height="48"><span class="pn">${esc(partName(e, p.part))}${code ? `<small class="mono">${code}</small>` : ''}</span><span class="pq mono">×${p.qty}</span></button></li>`;
          }).join('')}</ul>
          ${box.length > 4 ? `<button type="button" class="more-btn" data-more aria-expanded="false" data-less="${esc(t('seo.partsLess'))}"><span>${esc(t('seo.partsMore', { n: box.length }))}</span>${ICON.down}</button>` : ''}
        </section>` : ''}

        ${faq.length ? `<section class="block faq-block">
          <h2>${esc(t('seo.faqTitle'))}</h2>
          ${faq.map(f => `<details class="faq"><summary>${esc(f.qs)}${ICON.down}</summary><p>${esc(f.a)}</p></details>`).join('')}
        </section>` : ''}
      </div>

      ${related.length ? `<section class="block related">
        <h2>${esc(t('seo.relatedTitle'))}</h2>
        <ul class="cards">${related.map(r => `<li>${card(r.entry, lang, r.ref)}</li>`).join('')}</ul>
      </section>` : ''}
      ${series.length ? `<section class="block related series">
        <h2>${esc(t('seo.seriesTitle'))}</h2>
        <ul class="cards">${series.map(r => `<li>${card(r.entry, lang, r.ref)}</li>`).join('')}</ul>
      </section>` : ''}
    </main>
    <footer class="site-foot guide-foot"><div class="wrap">
      ${footLinks(lang)}
      <p class="about">${esc(t('seo.guideIntro', { name, subtitle: subLc }))}</p>
      <p class="legal">${esc(t('seo.disclaimer'))}</p>
    </div></footer>
    <div class="player-root" hidden></div>`;

  return {
    key: `guide:${ref}:${lang}`,
    title: isVariant ? t('seo.guideTitleVariant', { name, size, label, ref: refFmt }) : t('seo.guideTitle', { name, size }),
    description: t('seo.guideDescription', { name, subtitle: subLc, ref: refFmt, time, steps: numbered }),
    path, canonicalPath: isVariant ? mainPath : undefined, alternates, image: photo, jsonld, body,
  };
}

/** modelo 3D montado de un tutorial (se activa en main.ts) */
function heroFigure(tu: Tutorial, label: string, note?: string) {
  return `<figure class="hero-3d" data-hero3d="${tu.id}" aria-label="${esc(t('seo.model3d', { name: label }))}">
          <div class="hero-stage"><canvas></canvas><div class="labels" aria-hidden="true"></div></div>
          <span class="hero-wait" aria-hidden="true">${ICON.cube}</span>
          ${note ? `<figcaption class="hero-note">${esc(note)}</figcaption>` : ''}
        </figure>`;
}

/** «Ver el montaje en 3D» y «Reproducir todo» de un tutorial */
function ctaButtons(e: Entry, lang: Lang, tu: Tutorial, ref?: string) {
  const first = stepHash(tu, tu.product.steps[0].id);
  return `<div class="cta">
            <a class="btn primary" href="${playerHref(e, lang, first, ref)}" data-play="${first}">${ICON.play}<span>${esc(t('seo.start'))}</span></a>
            <a class="btn" href="${playerHref(e, lang, first, ref)}" data-play-all>${ICON.playAll}<span>${esc(t('seo.playAll'))}</span></a>
          </div>`;
}

export function notFoundPage(lang: Lang): Page {
  const alternates = allLangs(homePath);
  return {
    key: `404:${lang}`, title: `${t('seo.notFoundTitle')} | ${SITE_NAME}`, description: t('seo.notFoundText'),
    path: '/404.html', alternates: {}, jsonld: [], noindex: true,
    body: `${siteHead(lang, alternates)}
      <main class="wrap home notfound"><h1>${esc(t('seo.notFoundTitle'))}</h1><p class="lead">${esc(t('seo.notFoundText'))}</p>
      <p><a class="btn primary" href="${href(homePath(lang))}">${esc(t('player.back'))}</a></p></main>
      ${siteFoot(lang)}`,
  };
}

/* ---------- páginas informativas ---------- */

/** texto con formato mínimo: «## » título, «- » viñeta, línea en blanco = párrafo nuevo */
function prose(src: string): string {
  return src.split(/\n{2,}/).map((block): string => {
    const lines = block.split('\n');
    if (lines[0].startsWith('## ')) return `<h2>${esc(lines[0].slice(3))}</h2>${lines.length > 1 ? prose(lines.slice(1).join('\n')) : ''}`;
    if (lines.every(l => l.startsWith('- '))) return `<ul>${lines.map(l => `<li>${esc(l.slice(2))}</li>`).join('')}</ul>`;
    return `<p>${esc(block)}</p>`;
  }).join('');
}

export function infoPage(page: InfoPage, lang: Lang): Page {
  const alternates = allLangs(l => infoPath(page, l));
  const path = infoPath(page, lang);
  const title = t(`pages.${page}.title`);
  return {
    key: `info:${page}:${lang}`,
    title: `${title} | ${SITE_NAME}`,
    description: t(`pages.${page}.description`),
    path, alternates,
    jsonld: [{ '@context': 'https://schema.org', '@type': page === 'about' ? 'AboutPage' : 'WebPage', name: title, url: absolute(path), inLanguage: lang, isPartOf: { '@type': 'WebSite', name: SITE_NAME } }],
    body: `${siteHead(lang, alternates, href(homePath(lang)))}
      <main class="wrap info">
        <h1>${esc(title)}</h1>
        <div class="prose">${prose(t(`pages.${page}.body`, { site: SITE_NAME }))}</div>
        <p class="updated mono">${esc(t('pages.updated', { date: t(`pages.${page}.date`) }))}</p>
      </main>
      ${siteFoot(lang)}`,
  };
}

/** etiquetas del <head> de una página (título, descripción, canonical, hreflang, Open Graph, JSON-LD) */
export function headTags(p: Page, lang: Lang): string {
  const img = p.image ? absoluteMedia(p.image) : undefined;
  const alt = Object.entries(p.alternates);
  const tags = [
    `<title>${esc(p.title)}</title>`,
    `<meta name="description" content="${esc(p.description)}">`,
    p.noindex ? '<meta name="robots" content="noindex">' : `<link rel="canonical" href="${absolute(p.canonicalPath ?? p.path)}">`,
    // las variantes apuntan a la guía principal: el hreflang solo va en las páginas canónicas
    ...(p.canonicalPath ? [] : alt.map(([l, path]) => `<link rel="alternate" hreflang="${l}" href="${absolute(path!)}">`)),
    alt.length && !p.canonicalPath ? `<link rel="alternate" hreflang="x-default" href="${absolute(p.alternates[BASE_LANG as Lang]!)}">` : '',
    `<meta property="og:type" content="${p.key.startsWith('guide') ? 'article' : 'website'}">`,
    `<meta property="og:site_name" content="${esc(SITE_NAME)}">`,
    `<meta property="og:title" content="${esc(p.title)}">`,
    `<meta property="og:description" content="${esc(p.description)}">`,
    p.noindex ? '' : `<meta property="og:url" content="${absolute(p.canonicalPath ?? p.path)}">`,
    `<meta property="og:locale" content="${LOCALE[lang]}">`,
    img ? `<meta property="og:image" content="${img}">` : '',
    `<meta name="twitter:card" content="${img ? 'summary_large_image' : 'summary'}">`,
    ...p.jsonld.map(j => `<script type="application/ld+json">${JSON.stringify(j).replace(/</g, '\\u003c')}</script>`),
  ];
  return tags.filter(Boolean).join('\n  ');
}

/** las imágenes llevan ruta relativa al sitio; para Open Graph/JSON-LD hace falta absoluta */
function absoluteMedia(url: string) {
  return url.startsWith('http') || url.startsWith('data:') ? url : absolute(url.startsWith('/') ? url : `/${url}`);
}
