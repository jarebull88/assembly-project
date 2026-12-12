/**
 * Consentimiento de cookies y Google Analytics 4.
 * Con GA_ID vacío no hace nada. Con GA_ID, muestra un aviso (Aceptar / Rechazar, con el mismo peso) y solo carga
 * Google Analytics si el visitante acepta. La respuesta se guarda en localStorage («consent»: granted | denied)
 * y se puede cambiar con el botón «Configurar cookies» del pie. Analytics solo se carga en el dominio público.
 */
import { GA_ID, SITE_URL, type Lang } from '../config';
import { t } from '../i18n';
import { href, infoPath } from './routes';

const KEY = 'consent';
const read = () => { try { return localStorage.getItem(KEY); } catch { return null; } };
const write = (v: string) => { try { localStorage.setItem(KEY, v); } catch { /* sin almacenamiento: se vuelve a preguntar */ } };
const onPublicSite = () => location.hostname === new URL(SITE_URL).hostname;
const enabled = () => !!GA_ID && (onPublicSite() || import.meta.env.DEV);

type Gtag = (...a: unknown[]) => void;
const w = window as unknown as { dataLayer?: unknown[]; gtag?: Gtag };
let loaded = false;

function loadAnalytics() {
  if (loaded || !onPublicSite()) return;
  loaded = true;
  w.dataLayer = w.dataLayer ?? [];
  w.gtag = function gtag() { w.dataLayer!.push(arguments); };   // Google exige el objeto `arguments`
  w.gtag('consent', 'default', { ad_storage: 'denied', ad_user_data: 'denied', ad_personalization: 'denied', analytics_storage: 'denied' });
  w.gtag('js', new Date());
  w.gtag('consent', 'update', { analytics_storage: 'granted' });
  w.gtag('config', GA_ID);
  const s = document.createElement('script');
  s.async = true;
  s.src = `https://www.googletagmanager.com/gtag/js?id=${encodeURIComponent(GA_ID)}`;
  document.head.appendChild(s);
}

/** retirar el permiso: Google deja de medir y se borran sus cookies (_ga, _ga_<id>) */
function revokeAnalytics() {
  w.gtag?.('consent', 'update', { analytics_storage: 'denied' });
  const host = location.hostname, parts = host.split('.');
  const domains = ['', host, '.' + host, '.' + parts.slice(-2).join('.')];
  document.cookie.split(';').map(c => c.split('=')[0].trim()).filter(n => n === '_ga' || n.startsWith('_ga_')).forEach(n => {
    domains.forEach(d => { document.cookie = `${n}=; expires=Thu, 01 Jan 1970 00:00:00 GMT; path=/${d ? `; domain=${d}` : ''}`; });
  });
}

function hideBanner() { document.getElementById('consent')?.remove(); }

function showBanner(lang: Lang) {
  hideBanner();
  const box = document.createElement('div');
  box.id = 'consent';
  box.setAttribute('role', 'dialog');
  box.setAttribute('aria-label', t('consent.label'));
  box.innerHTML = `<p>${t('consent.text')} <a href="${href(infoPath('cookies', lang))}">${t('consent.more')}</a></p>
    <div class="consent-actions"><button type="button" class="btn" data-consent="denied">${t('consent.reject')}</button><button type="button" class="btn" data-consent="granted">${t('consent.accept')}</button></div>`;
  box.addEventListener('click', e => {
    const v = (e.target as HTMLElement).closest<HTMLElement>('[data-consent]')?.dataset.consent;
    if (v !== 'granted' && v !== 'denied') return;
    write(v);
    hideBanner();
    if (v === 'granted') loadAnalytics(); else revokeAnalytics();
  });
  document.body.appendChild(box);
}

let wired = false;
/** se llama en cada página: muestra el aviso si aún no hay respuesta y carga Analytics si ya se aceptó */
export function initConsent(lang: Lang) {
  if (!enabled()) return;
  if (!wired) {
    wired = true;
    document.addEventListener('click', e => {
      if ((e.target as HTMLElement).closest('[data-consent-open]')) showBanner(document.documentElement.lang as Lang);
    });
  }
  const v = read();
  if (v === 'granted') loadAnalytics();
  if (v === null) showBanner(lang); else if (document.getElementById('consent')) showBanner(lang);
}
