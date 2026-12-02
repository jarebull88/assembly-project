import '@fontsource/ibm-plex-sans/400.css';
import '@fontsource/ibm-plex-sans/500.css';
import '@fontsource/ibm-plex-sans/600.css';
import '@fontsource/ibm-plex-mono/400.css';
import '@fontsource/ibm-plex-mono/500.css';
import './styles.css';
import { getLang } from '../i18n';
import { renderHome } from './home';
import { renderPlayer } from './player';

/**
 * Rutas con hash (funciona en cualquier hosting estático):
 *   #/                       portada
 *   #/g/<producto>/<paso>    guía, con enlace propio por paso (QR en caja o tienda)
 */
const app = document.getElementById('app')!;
document.documentElement.lang = getLang();
let cleanup: (() => void) | undefined;
let currentGuide = '';

function route() {
  const [, kind, id, stepId] = location.hash.replace(/^#\/?/, '/').split('/');
  if (kind === 'g' && id) {
    // cambiar de paso dentro de la misma guía no recarga el reproductor
    if (currentGuide === id && cleanup) return;
    cleanup?.();
    currentGuide = id;
    cleanup = renderPlayer(app, id, stepId);
  } else {
    cleanup?.();
    currentGuide = '';
    cleanup = renderHome(app);
  }
}
addEventListener('hashchange', route);
route();
