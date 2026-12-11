# houssembly: guías de montaje 3D

Web de tutoriales interactivos para montar productos que requieren ensamblaje. Cada guía muestra el montaje paso a paso con una animación 3D en bucle, más clara que un manual en papel. Empezamos por IKEA (marca por defecto, la más estandarizada); más adelante, otros productos conocidos.

**Objetivo del sistema:** cuando esté bien armado, añadir un producto debe consistir en aportar el manual (PDF), las fotos y las medidas. Claude escribe el archivo de datos del producto reutilizando la biblioteca de piezas y solo modela lo que todavía no exista.

## Decisiones tomadas

- **IKEA por defecto.** Los manuales y las fotos son información pública; el proyecto es un tutorial que enseña a montar el producto.
- **Sin logo de IKEA** en ninguna parte y **sin el manual para descargar**. Como mucho, un enlace a la ficha del producto en ikea.com.
- **Multidioma desde el inicio.** Ningún texto de interfaz ni de pasos va escrito directamente en el código; todo sale de archivos de traducción. Idioma base: español.
- **Repositorio en GitHub.** Se trabaja desde varios ordenadores.
- **Nombre: «houssembly»** (siempre en minúsculas), con su logotipo (mueble con play y pausa, `public/logo.svg`; el cuerpo en grafito o en el color del texto sobre fondo oscuro, play y pausa en el naranja #EB6B47; versión en línea `LOGO` en `src/app/icons.ts`; favicon y apple-touch-icon salen de él). El nombre vive en una sola constante (`SITE_NAME` en `src/config.ts`). **Dominio todavía por fijar** en `SITE_URL`.
- **Prioridad actual: UX y sistema**, no la fidelidad del modelado.
- **Sin colores de producto.** Las piezas son blancas, todo muy técnico. No hay selector de color. El color se usa **solo con intención**: un único acento (naranja) para resaltar la pieza que se mueve, la zona donde encaja una con otra o un clic (`highlight`, `click`). Excepción en la interfaz: el indicador de dificultad (cuadrado) va de verde a rojo, y la etiqueta verde «✓ En la caja» de las herramientas.
- **Identidad de cada producto:** nombre, subtítulo y referencia, tal y como figuran en la ficha de la tienda (Jorge los aporta). Ej.: `RAGGBERG` · `Banco zapatero, pino, 60x35x45 cm` · `20611127` (se muestra `206.111.27`). El subtítulo va en los textos por idioma.
- **Una carpeta por producto: `products/<tienda>-<referencia>/`** (p. ej. `ikea-20611127`). Dentro: datos, textos, `media/` (foto sobre fondo blanco para portada y buscador; plano de medidas opcional) y `source/` (manual PDF y originales).
- **Variantes de color o acabado = una sola guía** (`variants` en el producto, ver `docs/formato-producto.md`): mismo manual y mismo modelo, varias referencias. Cada referencia tiene su dirección (canonical a la principal), su foto en color y su enlace a la tienda; el 3D sigue blanco. Una variante nunca duplica carpeta, datos ni manual. Si un acabado cambia el montaje, es otro producto.
- **El manual PDF es material de trabajo temporal:** se usa para hacer la guía y después se borra. Nunca se sube (`source/` está en `.gitignore`: el repositorio es público y el manual no debe poder descargarse). Si hace falta revisar una guía más adelante, Jorge lo vuelve a aportar.

## Arquitectura (4 capas)

1. **Biblioteca de piezas** (`/library`): se modela una vez y se reutiliza.
   - Herrajes identificados por el **código IKEA impreso en los manuales** (tornillos, espigas, excéntricas, pernos, arandelas, tuercas, llaves Allen, bisagras, patas…). Ese código es la clave.
   - **Generadores con medidas:** tablero (ancho × alto × grosor + agujeros), tubo (Ø × largo), cono (r1, r2, h), etc. Cubren la mayoría del catálogo.
   - Piezas especiales de un producto (p. ej. una pantalla) también se guardan y quedan disponibles.
   - **Fieles al manual:** se modelan a partir de los dibujos de la página de herrajes (proporciones incluidas): roscas con filete en V que se afinan en la punta (`screwThread`), cuerpos nervados (`ribbedCylinder`), huellas de estrella/hexágono, espigas con estrías finas, excéntricas con tapa y abertura inferior, mangos con canal… (`library/shapes.ts`). Cuanto más fiel la pieza, más clara la instrucción. Si el dibujo no basta, se piden fotos a Jorge.
   - **Fidelidad de forma donde importa para encajar:** si una pieza tiene una ranura, una guía o una forma por la que entra otra (zócalo de PAX con una ranura en cada extremo que baja sobre la lengüeta ondulada de la pata), se modela: es lo que explica el gesto.
   - **Agujeros automáticos:** cada herraje declara cómo entra (`holes`: dirección y radio). Con el mueble montado, el motor perfora el agujero donde atraviesa una tabla `gen:box` (cara recortada, paredes y fondo en sombra hasta donde llega el herraje, o pasante), así que las tablas muestran desde el principio los orificios donde encaja cada pieza (`addHoles` y `drillBoard` en `src/engine/build.ts`). Si un agujero se sale de la cara o se solapa con otro, se dibuja como círculo. Las filas para baldas (`gen:hole-row`) también se perforan. Pivotes que salen de una tabla: `gen:pin`; varillas que la atraviesan: `gen:cylinder` con `hole: true`; ranuras en bocallave (entrar y deslizar): `slot` en el `HoleSpec`.
2. **Producto = solo datos** (`/products/<tienda>-<referencia>/product.json` + textos en `i18n/<lang>.json` + imágenes en `media/`): nombre, referencia, medidas, enlace a la tienda, árbol de piezas (referencias a la biblioteca), cámaras, estados y pasos.
3. **Motor de animación** (`/src/engine`): lee el producto y lo anima. Cada acción se programa una vez y sirve para todos: `move`/`insert`/`slide`, `rotate`, `screw`, `lay` (tumbar), `flip`, `scale`, `show`/`hide`, `highlight`, `click`, `glow`, `arrow`, `tool` (ilustración plana de herramienta o persona), `label`, `cable`, más cámara por paso.
4. **Web** (`/src/app`): páginas estáticas generadas al publicar (`scripts/prerender.ts`), con todo el contenido en el HTML para SEO: portada con buscador y una **página de guía por producto e idioma** (`/es/montaje/<slug>-<referencia>/`): arriba el producto montado en 3D girando y el botón para empezar; debajo fotos y medidas (medidas en una fila), piezas en cuadrícula compacta (miniatura generada del modelo al acercarse, nombre, cantidad y código; al tocar una se abre el visor 3D de la pieza, `src/app/partdialog.ts`), preguntas frecuentes y «Sobre esta guía» (texto SEO y aviso de no afiliación, solo en las fichas). Sin listado de pasos: el objetivo es la animación (los pasos siguen en el JSON-LD HowTo). El reproductor 3D se abre encima (`…/#paso-3`, enlace propio por paso para QR) y solo entonces se descarga Three.js. Cada producto (con todas sus referencias de color) y sus textos son un archivo aparte (`src/app/products.ts`, índice de referencias en `vite.config.ts`): abrir una guía solo descarga ese producto, aunque haya cientos. Pendiente: PWA.
   - **Idiomas** (`LANGS` en `src/config.ts`; `es`, `en`, `fr`, `de`, `it`, `pt`): cada idioma necesita `src/i18n/<idioma>.json` (interfaz, a mano), `products/*/i18n/<idioma>.json` de **todos** los productos (`npm run validate` lo exige), su palabra de ruta en `GUIDE_PATH` y los slugs de `INFO_PAGES`, `LOCALE` (`og:locale`) y su mercado inicial en `DEFAULT_MARKET` (`src/markets.ts`). Los textos de producto se generan desde el español con una memoria de traducción por idioma (`scripts/i18n/memory_<idioma>.py` y `python3 scripts/i18n/make_lang.py <idioma>`): al añadir un producto, traducir sus frases nuevas en esa memoria. Un idioma solo se publica cuando todos los productos están traducidos.
   - **Páginas informativas** (`INFO_PAGES` en `src/config.ts`, texto en `src/i18n/<lang>.json → pages.<clave>` con formato mínimo: `## ` título, `- ` viñeta): «Sobre el proyecto» y «Política de cookies» (la web no usa cookies ni almacenamiento del navegador; si se añade analítica o publicidad, actualizarla). Enlazadas desde el pie de todas las páginas y en el sitemap. Para añadir una: clave y rutas en `INFO_PAGES` y textos en cada idioma.
   - **País de la tienda** (`src/markets.ts`, `src/app/menus.ts`): el botón «Buscar este producto en tu web de IKEA» abre la búsqueda del nombre del producto (`ikea.com/<país>/<idioma>/search/?q=RAGGBERG`) en la web de IKEA del país del visitante, **en el idioma original de ese país** (México → `ikea.com/mx/es`, aunque la web esté en inglés). **No enlazamos fichas**: la referencia y el nombre del artículo cambian de un país a otro (RAGGBERG: 20611127 en España, 50611159 en México), puede no haber stock y nada de eso depende de esta web (decisión de Jorge). Es independiente del idioma de la web y no cambia las direcciones (SEO). Cabecera: globo de diálogo + código para el idioma y bandera + código para el país (banderas SVG en `public/flags/`, de `country-flag-icons` con `npm run flags`; no se usan emoji porque Windows no los pinta). País inicial = región del navegador (es-MX → México); solo se guarda en `localStorage` («market») lo que el visitante elige, y la política de cookies lo explica. `npm run check:store` comprueba que el botón responde en cada mercado (necesita salida a ikea.com). Los países con web propia llevan en `MARKETS` `site` (su dirección base, si buscan igual: China, Rep. Dominicana, Islandia, Puerto Rico) o `search` (su dirección de búsqueda entera con `{q}`, si tienen otra estructura: Bulgaria, Chipre, Grecia, Indonesia, Taiwán, Turquía); Jorge las comprobó una a una. Para añadir un país o cambiar su idioma, editar `MARKETS` y ejecutar `npm run flags`.
   - **SEO:** ver `docs/seo.md` (lo implementado y las recomendaciones). Cada página lleva título, meta description, canonical, hreflang, Open Graph y JSON-LD (HowTo, FAQPage, BreadcrumbList). Dominio en `SITE_URL` (`src/config.ts`), pendiente de fijar.

### Formato de producto

Referencia completa: **`docs/formato-producto.md`**. Fuente de verdad: `src/engine/schema.ts` (Zod; los tipos se derivan de ahí). Ejemplo real: `products/ikea-20611127/product.json`.

## Diseño de la interfaz (implementado)

Jorge aprobó el diseño en el lienzo **https://claude.ai/artifact/37HNR5yEnwnbAGAcJSM5x4** (portada, ficha simple RAGGBERG, ficha compleja KALLAX con dos montajes, acabados y relacionados, y reproductor; en móvil y escritorio) y ya está en el código (`src/app/styles.css`, `pages.ts`, `player.ts`). Es la referencia visual para cambios futuros de la interfaz.

- **Estilo:** inspirado en IBM Carbon: esquinas rectas, rejilla estricta, separadores de 1 px, bloques de cabecera/pie en grafito, IBM Plex Sans/Mono.
- **Paleta «Grafito cálido»:** papel #F5F3EE, blanco, líneas #E4E0D6, grafito #1D1B18 (texto, barras), gris piedra #5F5A50 (texto secundario), #A8A296 (texto sobre grafito). Un solo color: el naranja coral **#EB6B47** (Jorge, dic. 2026) para la acción principal y para «ahora» (paso actual, pieza resaltada, acabado elegido); como no llega a 4,5:1 con texto blanco (3,1:1), **los botones naranjas llevan texto grafito** (5,5:1) y los **enlaces usan una versión más oscura del mismo tono, #C13B15** (4,9:1 sobre papel). Lo hornean también las siluetas de personas y los avisos (`public/flat/`; `scripts/flat-images.py` lo lleva a ese color) y el resalte del 3D (`THEME.accent` en `src/engine/style.ts`). Sin gris oscuro intermedio: el botón secundario es blanco con borde grafito. Dificultad de verde a rojo.
- **Ficha:** sin migas; solo la referencia encima del nombre; foto en color pequeña y sin contorno junto al nombre; fila de datos (dificultad, pasos, personas, a la pared); «Herramientas necesarias» con iconos (la que viene en la caja primero, con la miniatura real y la etiqueta verde «✓ En la caja»; las demás sin marca); piezas: 4 primeras y «Ver las 12 piezas»; «Ver el plano» con icono; preguntas frecuentes sin línea final; en escritorio, piezas y preguntas lado a lado.
- **Varios tutoriales:** el nombre («De pie», «En horizontal») como nota dentro del cuadro 3D y los dos botones del ancho del cuadro.
- **Portada:** titular y buscador centrados en el bloque grafito; tarjetas en rejilla con separadores de 1 px.
- **Pendiente para más adelante:** criterio para ordenar artículos (más buscados…); iconos de herramientas a partir de los modelos 3D cuando existan.

## Principios de UX

- **La ficha va al grano:** nombre, subtítulo, referencia y «Ver el montaje en 3D» junto al modelo 3D montado (se carga tras el contenido y se pausa fuera de pantalla). Nada de etiquetas ni textos largos arriba; el texto para SEO va al final. El reproductor empieza en el paso 1. Los cambios de paso tienen un fundido corto.
- **Línea de instrucción en negro con texto blanco** para que destaque.
- **Naranja = «lo que está pasando ahora»**, también en la interfaz: el segmento del paso actual en la barra de progreso, el número del paso, la miniatura de la tira cuya pieza está resaltada en la animación (se enlaza lo que se ve con lo que hay que coger) y el chip del acabado elegido. El botón principal sigue negro.
- **Sin redundancias:** cada dato aparece una vez por pantalla. Ficha: foto en color junto al nombre (se amplía), sin migas visibles (siguen en el JSON-LD), «Medidas» con el plano como miniatura ampliable, preguntas frecuentes cortas en pantalla (las completas en el JSON-LD) y un pie compacto con el texto SEO, el enlace a la tienda y el aviso. Reproductor: las piezas del paso solo en la tira, no en el detalle.
- **Dificultad** (Muy fácil … Experto) con un cuadrado del color del nivel (verde → rojo) en la ficha y en las tarjetas, calculada a partir de pasos, piezas, personas, herramientas extra, fijación a la pared, módulos y tamaño (`src/app/difficulty.ts`, campo `assembly` del producto). Ver `docs/formato-producto.md`.
- **Vistas de detalle como en el manual:** un círculo ampliado (con borde negro y línea guía hasta la zona) para los gestos pequeños: pivotes que entran en ranuras, clips, excéntricas, tornillos, avisos del manual. Siguen a la pieza mientras se mueve. Campo `zoom` de cada paso.
- **Lo que NO hay que hacer, también:** los avisos «sí / no» del manual van como dos círculos (el correcto con borde verde y ✓, el incorrecto con borde rojo y ✗ en una insignia sobre el borde, `mark: "no"`; sin aspa encima, para no tapar lo que se prohíbe), con ejemplos sueltos que el círculo pinta aislados (`only`). En las KALLAX: tornillo de pared de cabeza redonda que sobresale (sí) / cabeza plana enrasada (no); primera divisoria en el tablero superior (sí) / en el lateral (no); «no la cuelgues» (en el suelo sí / colgada no; 2x3 y 2x4); «no la gires apoyada en una esquina» (estructuras inferiores). Los sí/no se reutilizan desde `scripts/products/sino.py` (`sino`, `wall_screw_sino`, `first_divider_sino`, `hang_sino`, `tilt_sino`): no copiarlos en cada generador.
- **Herramientas y personas = ilustraciones planas** (acción `tool`, `src/engine/flat.ts`), el mismo lenguaje que las flechas: ilustraciones generadas con Gemini con un mismo sistema gráfico (contorno negro, blanco y un gris; prompts en `docs/ilustraciones-prompts.md`, preparadas con `scripts/flat-images.py` en `public/flat/`), que aparecen flotando junto a la zona para decir «ahora toca usar esto» (martillo con las espigas, destornillador, llave Allen o en Z, nivel encima del mueble, lápiz al marcar). No se animan: la pieza hace el gesto sola (el tornillo gira y entra). Se dibujan siempre encima, como una viñeta. Las mismas imágenes son los iconos de «Herramientas necesarias» en la ficha. Personas: siluetas de maniquí sin rasgos, de un solo naranja (#EB6B47, el de la interfaz) con contorno negro, una imagen por postura (`pose`: levantar, llevar, inclinar, pared), espejada para el otro lado, a escala de una persona de 1,75 m (alto de cada postura medido en su imagen: `PERSON_HEIGHT` en `flat.ts`; al rehacer una imagen, volver a medir).
- **Antes de empezar:** al abrir el reproductor en el primer paso sale una pantalla con avisos «sí / no» ilustrados (mismas siluetas naranjas; ✓ verde y ✗ roja los pone la web) y el botón «Empezar el montaje». Se deducen de `assembly`, sin campo propio: dos personas si `people ≥ 2`, superficie blanda siempre, fijar a la pared si `wallFix` (`src/app/warnings.ts`, imágenes `public/flat/warn-*.webp`, textos `warn.*` en `src/i18n`). No sale con «Reproducir todo».
- **Dos personas a la vista:** en los pasos que el manual dibuja con dos personas (subir a la estructura, levantar, poner en horizontal, colgar en la pared) salen dos figuras planas a los lados del mueble **desde el principio del paso** (antes de levantarlo), con la cámara algo más lejos para que se vean enteras.
- **La animación manda.** Ocupa toda la pantalla. Encima solo: número de paso (02/06), barra de progreso fina y el bloque de instrucción con anterior/siguiente.
- **Piezas con miniatura y visor 3D.** En todos los pasos hay una tira de miniaturas sobre la barra con las piezas que se usan en ese paso (en el de comprobar la caja, `"inventory": true`, el contenido de la caja). Al tocar una se abre la pieza sola en grande en 3D (se puede girar) con su nombre, código IKEA y cantidad («×10 en la caja» / «×2 en este paso»). Las tablas muestran sus agujeros y la vista se orienta hacia la cara grande que más tiene. Todo se genera desde el modelo: no hay que dibujar miniaturas.
- **Sin menú: tres controles arriba a la derecha** (simétricos al «volver» de la izquierda): centrar vista, pausa/reproducir y «Reproducir todo» (con texto en pantallas anchas, solo icono en móvil). Abajo solo se navega entre pasos. Velocidad fija 1,5× (`DEFAULT_SPEED`), sin mostrarla. El idioma y el enlace a la tienda están en la ficha.
- **Reproducir todo:** los pasos se encadenan en una sola secuencia (cada paso una vez, pausa breve, la cámara viaja al siguiente encuadre), como un vídeo del montaje. Mientras dura, el botón pasa a «■ Montaje completo» para detenerlo. Base para exportar a vídeo.
- **La instrucción completa siempre a la vista y con un solo estilo de texto:** quien monta tiene las manos ocupadas y mira desde el iPad o el ordenador, así que nada se esconde tras un toque. Si el paso es una sola instrucción, una línea; si tiene varias (título, `detail`, notas `info`), en viñetas. Los avisos `warning` van con el mismo texto sobre fondo rojo, sin icono.
- **Estética minimalista y técnica**, tipo plano o ficha de ingeniería.
- **Mobile-first y responsive de verdad**: gestos (arrastrar para girar, pellizcar para hacer zoom, deslizar para cambiar de paso), áreas táctiles de 44 px como mínimo y orientación vertical y horizontal.
- Cámara con encuadre pensado para cada paso (fiel a la viñeta del manual); el usuario puede girar y vuelve al encuadre al cambiar de paso.
- Accesible: teclado (← → espacio), `prefers-reduced-motion`, contraste.

## Estilo 3D

Look tipo SketchUp, fiel a los dibujos del manual: piezas **blancas** (Lambert; tonos técnicos `body`, `metal`, `dark`, `cable`, `black`, `soft`, y `tool`: gris medio solo para herramientas que no vienen en la caja, p. ej. el destornillador), **contorno negro** (inverted hull en espacio de pantalla, ~1,7 px) y **aristas marcadas** (EdgesGeometry, umbral ~28°). Flechas negras **planas** como las del manual (ilustración dentro de la escena 3D, no tubos ni conos; las rectas giran sobre su eje para mirar a la cámara). Suelo un tono más oscuro que las piezas y manta gris azulada, para que lo blanco se recorte; rejilla técnica de 10 cm y sombra suave. Un único color de acento para resaltar con intención. Todo en `src/engine/style.ts`.

## Stack propuesto

- Vite + TypeScript + Three.js 0.170.0 (versiones exactas en `package.json`). Zod para el esquema. Tipografía IBM Plex Sans / Mono (empaquetada, sirve sin conexión).
- Sitio estático: un JSON por producto, índice de búsqueda generado en build (Fuse.js o Pagefind).
- i18n con archivos JSON por idioma.
- Despliegue estático (Vercel, Netlify o GitHub Pages) con previsualización por rama.

## Hoja de ruta

1. ✅ **Base del sistema:** estructura del repo, formato de producto (con validación de esquema), motor con las acciones básicas, reproductor con la nueva UX. Primer producto de prueba (lámpara) retirado.
2. **Web:** ✅ portada, buscador, página de guía (ficha) indexable, i18n con URL por idioma, enlaces por paso, sitemap. Falta: PWA, dominio y despliegue.
3. **Biblioteca IKEA:** herrajes más frecuentes por código y generadores de tablero/tubo. Empezada: 7 herrajes con código verificado (`library/parts/ikea-hardware.ts`).
4. ✅ **Segundo producto:** RAGGBERG banco zapatero (`products/ikea-20611127`): 14 pasos + comprobación de piezas, solo con datos y herrajes nuevos en la biblioteca.
   ✅ **Tercer producto:** PAX estructura 100x58x236 (`products/ikea-60458208`): 19 pasos (21 viñetas, con las simétricas unidas), dos personas, fijación a la pared, estructura plegada (bisagras en el modelo), 14 herrajes nuevos y generador de filas de agujeros.
   ✅ **Cuarto producto:** KALLAX estantería 77x147 (`products/ikea-80275887`): **dos tutoriales** en la misma ficha (de pie y en horizontal; pasos 1–14 comunes y 15–19 de cada uno), 8 herrajes nuevos.
   ✅ **Quinto producto:** KALLAX estructura inferior 146x39x18 (`products/ikea-40501892`): estructura (3 pasos comunes) y dos tutoriales para subir encima una KALLAX en horizontal o la 4x4; 5 herrajes nuevos (`library/parts/ikea-kallax-frame.ts`).
   ✅ **Sexto producto:** KALLAX estructura inferior 76x39x18 (`products/ikea-90495596`): 11 pasos, la misma secuencia que la 4x4 de la de 146 con una KALLAX 2x4 de pie; relacionada con 80275887; sin herrajes nuevos.
   ✅ **Séptimo producto:** KALLAX estantería 77x77 (`products/ikea-20275814`): 8 pasos comunes y dos tutoriales (en el suelo / colgada en la pared); relacionada con la estructura de 76; sin herrajes nuevos.
   ✅ **Octavo producto:** KALLAX estantería 42x147 (`products/ikea-00275848`): 6 pasos comunes con pernos y excéntricas (sin espigas) y dos tutoriales (de pie / en horizontal); excéntrica 119250 nueva (misma forma que la 106720).
   ✅ **Noveno producto:** KALLAX estantería 77x112 (`products/ikea-90522420`): como la 2x4 con 3 filas (12 pasos comunes, 4 espigas por unión) y dos tutoriales (de pie / en horizontal); sin herrajes nuevos.
   ✅ **Décimo producto:** KALLAX estantería 42x112 (`products/ikea-30372188`): 6 pasos comunes con pernos, excéntricas y espigas, y **tres tutoriales** (de pie / en horizontal en el suelo / colgada en la pared en horizontal); espiga 101372 nueva (misma forma que la 101339).
   ✅ **Undécimo producto:** KALLAX estantería 77x41 (`products/ikea-90301555`): 2x1 para colgar en la pared en horizontal, un solo tutorial de 9 pasos con dos personas (sale del generador de la 2x2, sin balda ni fieltros ni martillo); sin herrajes nuevos; 3 acabados.
   ✅ **Duodécimo producto:** KALLAX estantería 112x147 (`products/ikea-10409932`): 3x4 como la 2x4 pero con dos divisorias por fila (32 espigas) y dos tutoriales (de pie / en horizontal); relacionada con la estructura de 146; 4 acabados; sin herrajes nuevos; `hang_sino` admite `cols`.
   ✅ **Decimotercer producto:** KALLAX estantería 42x41 (`products/ikea-20301554`): cubo 1x1 de 4 tablas y 8 tornillos para colgar en la pared (un tutorial de 7 pasos, dos personas); sale del generador de la 2x1; sin herrajes nuevos; 3 acabados.
5. Nombre, dominio e identidad visual definitivos.

Pendiente, sin fecha (más ideas descartadas o aplazadas, con su porqué, en `docs/ideas.md`):
- **Exportar el montaje a MP4** (para YouTube) a partir de «Reproducir todo». **Herramienta interna** (solo para Jorge, no un botón para usuarios): renderizado fotograma a fotograma, 1080p, con textos incrustados y capítulos por paso para YouTube y `VideoObject`.
- SEO, siguientes pasos por impacto: vídeo, páginas de herrajes por código, imágenes por paso, categorías (ver `docs/seo.md`).
- **Piezas más realistas** (espigas estriadas, roscas, cantos redondeados…) a partir de fotos que aportará Jorge, sin salir del estilo blanco y técnico: más detalle geométrico, no texturas.

## Cómo añadir un producto (flujo objetivo)

1. Jorge aporta: nombre, subtítulo y referencia (copiados de la ficha), PDF del manual, foto sobre fondo blanco, plano de medidas si lo hay y enlace a la tienda. Si va con otro producto (base, insertos, puertas…), las referencias con las que encaja: van en `related` (siempre explícitas; ver `docs/formato-producto.md`).
   - **«Vinculado a» una referencia = a ese producto con todas sus variantes de color:** `related` se resuelve por producto, así que basta una referencia (la principal) para cubrir sus acabados.
   - **Si falta un dato** (p. ej. la referencia), preguntarlo a Jorge en vez de buscarlo en la web. La referencia también viene en el propio enlace de la tienda (los 8 dígitos del final).
2. Claude crea `products/<tienda>-<referencia>/`, usa el manual de forma temporal (en `source/`, sin subir; se borra al terminar) y guarda las imágenes publicables en `media/`.
3. Claude identifica las piezas, reutiliza las de la biblioteca y modela solo las nuevas (que quedan en la biblioteca).
4. Claude escribe el generador `scripts/products/<id>.py` (que produce `product.json`) y los textos en cada idioma, con un paso por viñeta del manual. **Redacción:** `title` es la instrucción completa (frases con punto final; se une con «y» o punto y seguido lo que es una sola acción); `detail` solo si hay una segunda instrucción distinta; las notas no repiten lo que ya dicen el título o el detalle. **Excepción:** cuando dos viñetas hacen lo mismo con piezas opuestas o simétricas (abrir los dos laterales, herrajes L y R), van en un solo paso con las dos animaciones escalonadas.
5. Vistas de detalle (`zoom`) en los gestos pequeños y en los avisos con lupa del manual.
6. `npm run validate` y revisión visual de cada paso en el navegador (`__stage.seek(t)`) antes de publicar.

## Trabajo en varias conversaciones

El proyecto se trabaja en conversaciones separadas por área: **biblioteca de piezas**, **un producto por conversación**, **interfaz y web**, **lanzamiento** (nombre, dominio, despliegue, PWA, SEO) y **vídeo MP4**. Esta guía es la memoria común: cada conversación la lee al empezar y la actualiza al terminar (decisiones nuevas y la sección «Estado actual»).

- **Vista previa común (el único sitio donde Jorge ve el conjunto): https://claude.ai/artifact/TazAmnTaD3HhFAgd8Xzqbk.** Un cambio no está «hecho» hasta que está en `main` y publicado ahí. Al fusionar a `main`: `git pull` de `main` (para incluir lo de las demás conversaciones), `npm run build:single` y republicar `preview/guias-montaje.html` en ese mismo enlace con la herramienta Artifact (pasando `url`; leerlo antes si la conversación aún no lo ha leído). Publicar siempre desde `main` actualizado, nunca desde una rama, para no pisar el trabajo de otra conversación. Después, avisar a Jorge. (Además, GitHub Pages publica `main` en https://jarebull88.github.io/assembly-project/ si está activado.)
- **`main` es la rama de referencia.** Cada conversación trabaja en su propia rama creada desde `main` y la fusiona a `main` en cuanto su trabajo está probado (`npm test`, `npm run build`), sin acumular cambios mucho tiempo.
- **Archivos compartidos con cuidado:** `src/engine/schema.ts`, `stage.ts`, `build.ts`, `timeline.ts` y `library/shapes.ts` los usan todas las áreas. Cambios pequeños y compatibles con lo que ya existe; si se cambia el formato de producto, actualizar `docs/formato-producto.md` y regenerar los productos.
- **`product.json` se genera, no se edita a mano:** `python3 scripts/products/<id>.py products/<id>/product.json`. Editar el script y regenerar.
- **Lo que no está en el repositorio no existe** para la siguiente conversación: scripts, notas y decisiones se suben siempre (salvo el manual PDF, que nunca se sube).

## Estado actual

- **Productos publicables en vista previa:** RAGGBERG (`ikea-20611127`, 14 pasos + comprobación), PAX estructura (`ikea-60458208`, 19 pasos) y KALLAX estantería (`ikea-80275887`, 19 pasos en dos tutoriales: de pie y en horizontal) KALLAX estructura inferior 146 (`ikea-40501892`, 11 pasos en dos tutoriales: KALLAX en horizontal o 4x4; acabado negro) KALLAX estructura inferior 76 (`ikea-90495596`, 11 pasos; acabado negro) KALLAX estantería 77x77 (`ikea-20275814`, dos tutoriales: suelo o pared; 4 acabados) y KALLAX estantería 42x147 (`ikea-00275848`, dos tutoriales: de pie o en horizontal; 4 acabados; relacionada con la estructura de 146) y KALLAX estantería 77x112 (`ikea-90522420`, dos tutoriales: de pie o en horizontal; 3 acabados; relacionada con la estructura de 76) y KALLAX estantería 42x112 (`ikea-30372188`, tres tutoriales: de pie, en horizontal o colgada; 3 acabados) y KALLAX estantería 77x41 (`ikea-90301555`, un tutorial: colgada en horizontal; 3 acabados) y KALLAX estantería 42x41 (`ikea-20301554`, un tutorial: colgada; 3 acabados) y KALLAX estantería 112x147 (`ikea-10409932`, dos tutoriales: de pie o en horizontal; 4 acabados; relacionada con la estructura de 146). Notas de cada uno en su `NOTAS.md`.
- **Varios tutoriales por producto (`tutorials`):** cuando el manual trae dos formas de montar o de colocar el mismo producto, la ficha enseña la información una vez y un modelo 3D con sus botones por tutorial; cada tutorial es una lista de pasos (los comunes se comparten). Ver `docs/formato-producto.md` y `src/app/tutorials.ts`. (Distinto de `variants`: otras referencias de color con la misma guía.)
- **Biblioteca:** herrajes de RAGGBERG rehechos a partir de fotos de Jorge (excéntrica, perno 118331 con cabeza plana, mango 121030 hueco con la llave dentro). Herrajes de PAX modelados desde el manual; rehechos con fotos la pata 10108698 (negra) y los herrajes de esquina L/R 10042612/10042625 (blancos; tapa y separador de pared ajustados a ellos). Siguen pendientes de fotos clips, tapa, fijación delantera y soporte del fondo. Excéntricas (cuerpo común; 106720 de RAGGBERG con ranura para destornillador plano, 119250 de la KALLAX 1x4, también con ranura plana como dibuja su manual; la versión con hueco en cruz está en `camLock('cross')` por si un manual la pide) y perno 118331 rehechos con las proporciones de dos modelos CAD que aportó Jorge (excéntrica de 15 mm con cruz y perno de 41 mm): se miden del archivo y se modelan con generadores, el CAD no se incrusta ni se sube. Tapa 115754 corregida: L de dos alas de 3 mm, sin cara arriba.
- **Vista previa:** el enlace común de arriba, republicado desde `main` actualizado.

Pendientes concretos:
- **Prioridad: KALLAX** (Jorge, dic. 2026): PAX queda aparcado por ahora.
- **Más avisos «sí / no»** en las KALLAX: los que traen los manuales además del tornillo de pared (el de la primera divisoria ya está en la 2x2 y el de no apoyar la KALLAX en una esquina al girarla, en las dos estructuras inferiores); ya están revisados los seis manuales de las KALLAX.
- **Vista «manual»** (adaptación propia en dibujo de línea de cada viñeta; los dibujos de IKEA no se incrustan): falta que Jorge decida si la quiere.
- **PAX:** confirmar colores de los plásticos que faltan (clips, tapas, fijaciones; la pata ya es negra y las esquinas blancas) y fotos de esos herrajes para afinarlos.
- **Mango 121030:** el interior es del mismo negro; valorar aclararlo un poco para que se lea hueco.
- **Páginas legales que esperan los datos del titular** (Jorge decide si particular, autónomo o empresa): aviso legal (LSSI) y política de privacidad (RGPD); también un correo de contacto para errores y peticiones de productos.
- **Tienda por país:** la lista `MARKETS` (61 países) es la oficial del selector de IKEA (la pegó Jorge) y los 10 países con web propia están comprobados por él. Los demás usan `ikea.com/<país>/<idioma>/search/?q=`, probado por Jorge en jp, ca, us y mx: queda pasar `npm run check:store` desde un ordenador con internet para confirmar el resto (no bloquea la publicación).
- **Idiomas de la web:** seis hechos: español, inglés, **francés** («vous»), **alemán** («du», como IKEA Alemania), **italiano** («tu») y **portugués de Portugal** («tu»; IKEA solo tiene web allí, y se lee bien en Brasil). Francés, alemán, italiano y portugués están pendientes de que los revise un nativo, sobre todo las páginas legales y los subtítulos de producto, que son traducción nuestra y no están copiados de las webs de IKEA de cada país. **Cada producto nuevo necesita sus textos en los seis idiomas** (`npm run validate` falla si falta alguno): traducir sus frases nuevas en `scripts/i18n/memory_<idioma>.py` y ejecutar `make_lang.py` de cada idioma. Siguientes candidatos, según las visitas por país de Search Console: polaco y neerlandés; ver `docs/ideas.md`. En las direcciones y el buscador las letras alemanas se escriben ß→ss, ä→ae, ö→oe, ü→ue (`fold` en `routes.ts`).
- **Lanzamiento:** nombre y dominio (sin «ikea»), despliegue (recomendado Cloudflare Pages o Netlify), PWA, Search Console.
- Lo de «Pendiente, sin fecha» en la hoja de ruta (MP4, SEO, piezas más realistas).

## Cómo añadir variantes a un producto ya hecho

1. Jorge aporta, por cada referencia nueva: referencia, nombre del acabado y subtítulo de la ficha (copiados de la tienda), enlace a la tienda y foto sobre fondo blanco.
2. Las fotos van a `products/<id>/media/` (nombre propio, p. ej. `photo-roble.jpg`); el manual no se vuelve a pedir.
3. En el generador `scripts/products/<id>.py`: añadir `variants` al producto, y en cada `i18n/<lang>.json` el bloque `variants` (también con la `label` de la principal). Regenerar `product.json`.
4. `npm run validate`, `npm test`, `npm run build` y revisar la ficha de cada variante.

## Estructura y comandos

```
library/            biblioteca de piezas (generators.ts, parts/*.ts, index.ts)
products/<id>/      un producto por carpeta
src/engine/         schema.ts (formato), timeline.ts (evaluación pura), stage.ts (Three.js), style.ts, build.ts
src/app/            web: main.ts (arranque), routes.ts (URL), pages.ts (HTML de cada página + SEO), player.ts, catalog.ts, parts.ts, styles.css
scripts/prerender.ts genera dist/<idioma>/…/index.html, sitemap.xml, robots.txt, 404.html
src/i18n/           textos de interfaz por idioma
src/config.ts       nombre del sitio, dominio, idiomas, velocidades
scripts/validate.ts validación de productos (se ejecuta en el build)
scripts/products/   un generador por producto (<id>.py → products/<id>/product.json)
tests/              pruebas de la línea de tiempo (vitest)
docs/               formato de producto (formato-producto.md) y SEO (seo.md)
```

- `npm run dev` · `npm run validate` · `npm test` · `npm run typecheck` · `npm run build` (valida, compila y genera las páginas) · `npm run preview` (sirve `dist/` como la web publicada)
- `npm run build:single` → `preview/guias-montaje.html` (todo en un archivo) para la vista previa en claude.ai (Artifact privado; se republica en el mismo enlace).
- Nombres de herrajes compartidos entre productos: `src/i18n/<lang>.json → lib.<pieza>` (p. ej. `lib.ikea-118331`).
