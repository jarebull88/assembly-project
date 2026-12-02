# SEO

Objetivo: aparecer arriba cuando alguien busca «montaje ikea raggberg», «cómo montar banco zapatero ikea», «instrucciones montaje 206.111.27», «raggberg assembly»…

## Lo que ya está implementado

| | dónde |
|---|---|
| **Páginas reales por idioma**, generadas al publicar con todo el contenido en el HTML (Google no tiene que ejecutar JavaScript) | `scripts/prerender.ts`, `src/app/pages.ts` |
| **URL con palabras clave y referencia**: `/es/montaje/ikea-raggberg-banco-zapatero-pino-20611127/`, `/en/assembly/ikea-raggberg-shoe-bench-pine-20611127/` | `src/app/routes.ts` (slug automático o `slug` en los textos del producto) |
| **Título y meta description** por plantilla: «Montaje IKEA RAGGBERG: instrucciones paso a paso en 3D» · «Cómo montar IKEA RAGGBERG (banco zapatero, pino, 60x35x45 cm, ref. 206.111.27): 14 pasos…» | `src/i18n/<lang>.json → seo.*` |
| **Canonical**, **hreflang** (es, en, x-default) | `headTags()` |
| **Open Graph / Twitter** (título, descripción, imagen) para compartir en WhatsApp, redes… | `headTags()` |
| **Datos estructurados**: `HowTo` (pasos, piezas, herramientas), `FAQPage`, `BreadcrumbList`, `WebSite` | `guidePage()`, `homePage()` |
| **Contenido indexable** en cada guía: introducción, los pasos con avisos, tabla de piezas con código IKEA, medidas, preguntas frecuentes (herramientas, número de piezas, qué hacer si falta una pieza, dónde está el manual oficial) | `guidePage()` |
| **Un H1 por página**, H2 por sección, H3 por paso | |
| **sitemap.xml** con alternativas de idioma, fecha (último cambio en git) e imágenes; **robots.txt**; **404** sin indexar | `scripts/prerender.ts` |
| **Velocidad**: una guía carga 15 KB de JS; el 3D (≈520 KB) solo al abrir el reproductor. Imágenes con `width/height`, `alt` y `fetchpriority` | `src/app/main.ts` |
| **Enlace por paso** (`…/#paso-6`) sin crear páginas duplicadas | |
| **Aviso de no afiliación** con IKEA en el pie | `seo.disclaimer` |

Antes de publicar: poner el dominio real en `SITE_URL` (`src/config.ts`). El build avisa mientras sea el provisional.

## Recomendaciones, por impacto

### 1. Vídeo (la mayor palanca)
Google muestra vídeos arriba en casi todas las búsquedas de «montaje …».
- Canal de YouTube con un vídeo por producto exportado desde «Reproducir todo» (herramienta interna, pendiente).
- Título: «Montaje IKEA RAGGBERG paso a paso | Instrucciones 3D»; descripción con enlace a la guía; **capítulos por paso** (los tiempos exactos salen del motor).
- Incrustar el vídeo en la guía y añadir `VideoObject` con un `Clip` por paso → «momentos clave» en Google.

### 2. Páginas de herrajes por código
Mucha gente busca el código de la pieza que le falta («ikea 118331», «tornillo 100214»).
- `/es/herrajes/ikea-118331/`: qué es, medidas, imagen 3D, en qué productos se usa (enlaces a sus guías) y cómo pedir el repuesto.
- Sale gratis de la biblioteca y crea enlazado interno entre guías.

### 3. Imágenes propias
- Render estático de cada paso (WebP) en la guía y en el sitemap de imágenes → Google Imágenes y Pinterest.
- Imagen Open Graph propia por producto (render 1200×630) en lugar de la foto de la tienda.

### 4. Más contenido útil por guía (datos del producto)
- Tiempo estimado, número de personas, dificultad.
- Consejos y errores frecuentes en los pasos delicados (texto propio = valor único frente a otras webs).
- **Otras referencias del mismo modelo** (colores, acabados): mismas instrucciones, y la gente busca por la referencia de su caja.
- Código del manual (AA-…) visible: también se busca.

### 5. Arquitectura y enlazado
- Páginas de categoría y de serie (`/es/ikea/muebles/`, `/es/ikea/serie/kallax/`) con todas sus guías.
- Migas de pan con la categoría enlazada; bloque «otras guías» al final de cada guía.
- Priorizar el catálogo por volumen de búsqueda: KALLAX, MALM, PAX, BILLY, HEMNES, BRIMNES… (comprobar en Search Console, Google Trends o Semrush).

### 6. Idiomas
- Añadir mercados con volumen (fr, de, it, pt, pl, nl…). Todo está preparado: hreflang, slugs y textos por idioma.
- Traducciones revisadas por una persona; los textos de pasos son el contenido principal.

### 7. Técnico
- Hosting estático con HTTPS y CDN (Cloudflare Pages o Netlify); una sola versión del dominio (con o sin www) y barra final consistente (ya la usan todas las URL).
- Caché larga para `/assets/` (los archivos llevan hash).
- Fotos en WebP/AVIF con `srcset`; precargar la fuente principal.
- Revisar con Lighthouse y PageSpeed Insights tras publicar.
- PWA (fase 2): uso sin conexión, útil junto al mueble.

### 8. Confianza (E-E-A-T)
- Página «Cómo hacemos las guías» / quiénes somos, contacto, privacidad y cookies si hay analítica.
- **El dominio no debe contener «ikea»** (riesgo de reclamación de marca). «IKEA» en títulos y textos es uso descriptivo y está bien; sin logo ni tipografía de la marca (ya es así).

### 9. Medición
- Google Search Console y Bing Webmaster Tools: verificar el dominio, enviar `sitemap.xml`, vigilar consultas y errores de indexación y de datos estructurados.
- Analítica respetuosa (Plausible o Umami, sin cookies) con eventos: abrir el 3D, terminar el montaje, reproducir todo.

### 10. Difusión
- Responder en foros y Reddit cuando alguien pregunte cómo montar un producto que tengamos; Pinterest con las imágenes de los pasos; QR en tiendas o cajas (enlaces por paso).
- Nada de compra de enlaces.
