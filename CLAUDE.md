# Guías de montaje 3D (nombre provisional)

Web de tutoriales interactivos para montar productos que requieren ensamblaje. Cada guía muestra el montaje paso a paso con una animación 3D en bucle, más clara que un manual en papel. Empezamos por IKEA (marca por defecto, la más estandarizada); más adelante, otros productos conocidos.

**Objetivo del sistema:** cuando esté bien armado, añadir un producto debe consistir en aportar el manual (PDF), las fotos y las medidas. Claude escribe el archivo de datos del producto reutilizando la biblioteca de piezas y solo modela lo que todavía no exista.

## Decisiones tomadas

- **IKEA por defecto.** Los manuales y las fotos son información pública; el proyecto es un tutorial que enseña a montar el producto.
- **Sin logo de IKEA** en ninguna parte y **sin el manual para descargar**. Como mucho, un enlace a la ficha del producto en ikea.com.
- **Multidioma desde el inicio.** Ningún texto de interfaz ni de pasos va escrito directamente en el código; todo sale de archivos de traducción. Idioma base: español.
- **Repositorio en GitHub.** Se trabaja desde varios ordenadores.
- **Nombre provisional.** Se decidirá al comprar el dominio; no fijarlo en el código (una sola constante o config).
- **Prioridad actual: UX y sistema**, no la fidelidad del modelado. La lámpara del prototipo se queda como está por ahora (sirve como primer producto de prueba).
- **Sin colores de producto.** Las piezas son blancas, todo muy técnico. No hay selector de color. El color se usa **solo con intención**: un único acento (naranja) para resaltar la pieza que se mueve, la zona donde encaja una con otra o un clic (`highlight`, `click`).
- **Identidad de cada producto:** nombre, subtítulo y referencia, tal y como figuran en la ficha de la tienda (Jorge los aporta). Ej.: `IKEA PS 2026` · `Lámpara luz indirecta, rojo oscuro, 182 cm` · `40608505` (se muestra `406.085.05`). El subtítulo va en los textos por idioma.
- **Una carpeta por producto: `products/<tienda>-<referencia>/`** (p. ej. `ikea-40608505`). Dentro: datos, textos, `media/` (foto sobre fondo blanco para portada y buscador; plano de medidas opcional) y `source/` (manual PDF y originales).
- **`source/` no se sube** (`.gitignore`): el repositorio es público y el manual no debe poder descargarse. Pendiente decidir dónde se sincroniza ese material entre ordenadores (repo privado o carpeta compartida).

## Arquitectura (4 capas)

1. **Biblioteca de piezas** (`/library`): se modela una vez y se reutiliza.
   - Herrajes identificados por el **código IKEA impreso en los manuales** (tornillos, espigas, excéntricas, pernos, arandelas, tuercas, llaves Allen, bisagras, patas…). Ese código es la clave.
   - **Generadores con medidas:** tablero (ancho × alto × grosor + agujeros), tubo (Ø × largo), cono (r1, r2, h), etc. Cubren la mayoría del catálogo.
   - Piezas especiales de un producto (p. ej. una pantalla) también se guardan y quedan disponibles.
2. **Producto = solo datos** (`/products/<tienda>-<referencia>/product.json` + textos en `i18n/<lang>.json` + imágenes en `media/`): nombre, referencia, medidas, enlace a la tienda, árbol de piezas (referencias a la biblioteca), cámaras, estados y pasos.
3. **Motor de animación** (`/src/engine`): lee el producto y lo anima. Cada acción se programa una vez y sirve para todos: `move`/`insert`/`slide`, `rotate`, `screw`, `lay` (tumbar), `flip`, `scale`, `show`/`hide`, `highlight`, `click`, `glow`, `arrow`, `label`, `cable`, más cámara por paso.
4. **Web** (`/src/app`): páginas estáticas generadas al publicar (`scripts/prerender.ts`), con todo el contenido en el HTML para SEO: portada con buscador y una **página de guía por producto e idioma** (`/es/montaje/<slug>-<referencia>/`) con pasos, piezas, medidas y preguntas frecuentes. El reproductor 3D se abre encima (`…/#paso-3`, enlace propio por paso para QR) y solo entonces se descarga Three.js. Pendiente: PWA.
   - **SEO:** ver `docs/seo.md` (lo implementado y las recomendaciones). Cada página lleva título, meta description, canonical, hreflang, Open Graph y JSON-LD (HowTo, FAQPage, BreadcrumbList). Dominio en `SITE_URL` (`src/config.ts`), provisional.

### Formato de producto

Referencia completa: **`docs/formato-producto.md`**. Fuente de verdad: `src/engine/schema.ts` (Zod; los tipos se derivan de ahí). Ejemplo real: `products/ikea-40608505/product.json`.

## Principios de UX

- **Paso cero:** el reproductor empieza con el producto montado («Así queda una vez montado»), generado a partir del último paso; luego vienen las piezas. Los cambios de paso tienen un fundido corto.
- **Línea de instrucción en negro con texto blanco** para que destaque.
- **La animación manda.** Ocupa toda la pantalla. Encima solo: número de paso (02/06), barra de progreso fina y una línea de instrucción con anterior/siguiente.
- **Piezas con miniatura y visor 3D.** En el paso de comprobar la caja (`"inventory": true`) hay una tira de miniaturas sobre la barra; en los demás pasos, las piezas del detalle llevan miniatura. Al tocar una se abre la pieza sola en grande en 3D (se puede girar) con su nombre, código IKEA y cantidad («×10 en la caja» / «×2 en este paso»). Todo se genera desde el modelo: no hay que dibujar miniaturas.
- **Reproducir todo.** Desde el menú, los pasos se encadenan en una sola secuencia (cada paso una vez, pausa breve, la cámara viaja al siguiente encuadre), como un vídeo del montaje. Arriba aparece «■ Montaje completo» para detenerlo. Base para exportar a vídeo.
- **Controles que se descubren** si el usuario los pide: al tocar la línea de instrucción, detalle, avisos y piezas del paso; en el menú (⋯), pausa/repetir, velocidad, centrar vista, idioma y enlace a la tienda. Si el paso tiene avisos, la línea muestra un icono para que no pasen desapercibidos.
- **Estética minimalista y técnica**, tipo plano o ficha de ingeniería.
- **Mobile-first y responsive de verdad**: gestos (arrastrar para girar, pellizcar para hacer zoom, deslizar para cambiar de paso), áreas táctiles de 44 px como mínimo y orientación vertical y horizontal.
- Cámara con encuadre pensado para cada paso (fiel a la viñeta del manual); el usuario puede girar y vuelve al encuadre al cambiar de paso.
- Accesible: teclado (← → espacio), `prefers-reduced-motion`, contraste.

## Estilo 3D

Look tipo SketchUp, fiel a los dibujos del manual: piezas **blancas** (Lambert; tonos técnicos `body`, `metal`, `dark`, `cable`, `soft`), **contorno negro** (inverted hull en espacio de pantalla, ~1,7 px) y **aristas marcadas** (EdgesGeometry, umbral ~28°). Flechas negras como las del manual. Fondo tipo papel con rejilla técnica de 10 cm y sombra suave. Un único color de acento para resaltar con intención. Todo en `src/engine/style.ts`.

## Stack propuesto

- Vite + TypeScript + Three.js 0.170.0 (versiones exactas en `package.json`). Zod para el esquema. Tipografía IBM Plex Sans / Mono (empaquetada, sirve sin conexión).
- Sitio estático: un JSON por producto, índice de búsqueda generado en build (Fuse.js o Pagefind).
- i18n con archivos JSON por idioma.
- Despliegue estático (Vercel, Netlify o GitHub Pages) con previsualización por rama.

## Hoja de ruta

1. ✅ **Base del sistema:** estructura del repo, formato de producto (con validación de esquema), motor con las acciones básicas, reproductor con la nueva UX. Lámpara migrada al formato de datos (`products/ikea-40608505`).
2. **Web:** ✅ portada, buscador, página de guía (ficha) indexable, i18n con URL por idioma, enlaces por paso, sitemap. Falta: PWA, dominio y despliegue.
3. **Biblioteca IKEA:** herrajes más frecuentes por código y generadores de tablero/tubo. Empezada: 7 herrajes con código verificado (`library/parts/ikea-hardware.ts`).
4. ✅ **Segundo producto:** RAGGBERG banco zapatero (`products/ikea-20611127`): 14 pasos + comprobación de piezas, solo con datos y herrajes nuevos en la biblioteca.
5. Nombre, dominio e identidad visual definitivos.

Pendiente, sin fecha:
- **Exportar el montaje a MP4** (para YouTube) a partir de «Reproducir todo». **Herramienta interna** (solo para Jorge, no un botón para usuarios): renderizado fotograma a fotograma, 1080p, con textos incrustados y capítulos por paso para YouTube y `VideoObject`.
- SEO, siguientes pasos por impacto: vídeo, páginas de herrajes por código, imágenes por paso, categorías (ver `docs/seo.md`).
- **Piezas más realistas** (espigas estriadas, roscas, cantos redondeados…) a partir de fotos que aportará Jorge, sin salir del estilo blanco y técnico: más detalle geométrico, no texturas.

## Referencias

- `prototipo/ps2026-prototipo.html`: prototipo funcional (un solo archivo, Three.js 0.147) con la lámpara IKEA PS 2026: 11 pasos, animaciones en bucle, estilo SketchUp, selector de color. Sirve de referencia del motor y del estilo; **la UX se rehace**.
- Lámpara IKEA PS 2026 (lámpara de pie / luz indirecta): 182 cm de alto, pie Ø28 cm, pantalla Ø16 cm, cable 3,8 m, acero con pintura en polvo, bombilla GU10 LED que se vende aparte. Colores: rojo oscuro, azul, amarillo. Manual AA-2587913-4. El modelado del prototipo es aproximado (p. ej. la base real es un cono recto, no curvo); se corregirá más adelante.

## Cómo añadir un producto (flujo objetivo)

1. Jorge aporta: nombre, subtítulo y referencia (copiados de la ficha), PDF del manual, foto sobre fondo blanco, plano de medidas si lo hay y enlace a la tienda.
2. Claude crea `products/<tienda>-<referencia>/`, guarda el manual y originales en `source/` y las imágenes publicables en `media/`.
3. Claude identifica las piezas, reutiliza las de la biblioteca y modela solo las nuevas (que quedan en la biblioteca).
4. Claude escribe `product.json` y los textos en cada idioma, con un paso por viñeta del manual.
5. `npm run validate` y revisión visual de cada paso en el navegador (`__stage.seek(t)`) antes de publicar.

## Estructura y comandos

```
library/            biblioteca de piezas (generators.ts, parts/*.ts, index.ts)
products/<id>/      un producto por carpeta
src/engine/         schema.ts (formato), timeline.ts (evaluación pura), stage.ts (Three.js), style.ts, build.ts
src/app/            web: main.ts (arranque), routes.ts (URL), pages.ts (HTML de cada página + SEO), player.ts, catalog.ts, parts.ts, styles.css
scripts/prerender.ts genera dist/<idioma>/…/index.html, sitemap.xml, robots.txt, 404.html
src/i18n/           textos de interfaz por idioma
src/config.ts       nombre provisional del sitio, idiomas, velocidades
scripts/validate.ts validación de productos (se ejecuta en el build)
tests/              pruebas de la línea de tiempo (vitest)
docs/               formato de producto (formato-producto.md) y SEO (seo.md)
```

- `npm run dev` · `npm run validate` · `npm test` · `npm run typecheck` · `npm run build` (valida, compila y genera las páginas) · `npm run preview` (sirve `dist/` como la web publicada)
- `npm run build:single` → `preview/guias-montaje.html` (todo en un archivo) para la vista previa en claude.ai (Artifact privado; se republica en el mismo enlace).
- Nombres de herrajes compartidos entre productos: `src/i18n/<lang>.json → lib.<pieza>` (p. ej. `lib.ikea-118331`).
