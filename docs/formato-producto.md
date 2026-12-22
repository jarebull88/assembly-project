# Formato de producto

Un producto es **solo datos**. La fuente de verdad del formato es `src/engine/schema.ts` (Zod); este documento lo resume. `npm run validate` comprueba todos los productos.

Convenciones: **metros, grados, segundos**. Y es arriba. Los ids van en minúsculas con guiones.

## Carpeta del producto

```
products/<marca>-<referencia>/        p. ej. products/ikea-20611127/
  product.json                         datos (se publica)
  i18n/es.json, i18n/en.json           textos por idioma (se publican)
  media/                               imágenes que se muestran en la web (se publican)
    photo.webp                         foto sobre fondo blanco: portada, buscador, ficha (WebP: python3 scripts/compress-media.py)
    dimensions.webp                    plano técnico con medidas (opcional)
  source/                              material de trabajo: manual PDF, fotos originales…
                                       NO se sube al repositorio (ver .gitignore)
```

`product.json` se genera con `scripts/products/<id>.py` (Python, sin dependencias): `python3 scripts/products/<id>.py products/<id>/product.json`. Se edita el script y se regenera; el JSON no se toca a mano.

El nombre de la carpeta y el `id` coinciden y siguen la regla `<marca en minúsculas>-<referencia>`. El validador lo exige.

## Identidad (`product.json`)

| campo | ejemplo | notas |
|---|---|---|
| `id` | `ikea-20611127` | = carpeta |
| `brand` | `IKEA` | |
| `name` | `RAGGBERG` | nombre comercial, no se traduce |
| `reference` | `20611127` | 8 dígitos sin puntos; la web muestra `206.111.27` |
| `category` | `lighting` | clave traducida en `src/i18n/<lang>.json → categories` |
| `media` | `{ "photo": "photo.webp" }` | rutas dentro de `media/` |
| `officialUrl` | `https://www.ikea.com/…` | ficha de la tienda de origen (informativo: el botón de la ficha busca el nombre en la web de IKEA del país del visitante, porque la referencia cambia de un país a otro) |
| `manual` | `AA-2550268-2` | código del manual (referencia interna, no se enlaza) |

### Variantes: mismo manual, otra referencia (`variants`)

Cuando varias referencias se montan exactamente igual y solo cambia el color o el acabado (KALLAX blanco, efecto roble, nogal…), **una sola guía** las cubre. No se crea otra carpeta ni se vuelve a subir el manual.

- `reference`, `media.photo` y `officialUrl` describen la referencia **principal** (la del `id` y la carpeta).
- `variants` lista las demás: `[{ "reference": "00324518", "photo": "photo-roble.jpg", "officialUrl": "https://…" }]`. La foto (en color, sobre fondo blanco) va en `media/` con un nombre propio; si falta, se usa la principal. El 3D no cambia: sigue blanco.
- Textos por idioma (`i18n/<lang>.json`), obligatorios en todos los idiomas cuando hay variantes: `"variants": { "<referencia>": { "label": "efecto roble tinte blanco", "subtitle": "Estantería, efecto roble tinte blanco, 77x147 cm" } }`. `label` es obligatorio para **todas** las referencias, la principal incluida; `subtitle` (el de la ficha de la tienda) solo para las variantes, la principal usa el `subtitle` de siempre.
- La web genera **una dirección por referencia y por idioma** (`…/<slug>-<referencia>/`, con el acabado en el slug), todas con el mismo contenido. Las variantes llevan `canonical` a la guía principal y no entran en el sitemap ni llevan hreflang; la ficha muestra chips con la foto, el acabado y la referencia de cada una, y el buscador de la portada las encuentra todas.
- `npm run validate` comprueba que ninguna referencia se repita (ni dentro de la guía ni entre guías), que existan las fotos y los textos y que no haya direcciones duplicadas.

### Complementos (`addon`)

`"addon": true` en un producto que es un **complemento opcional** de otro: estructura inferior de una KALLAX, altillo de una BILLY… No entra en «Otras medidas» de la serie (ni las demás estructuras en el de una estantería); sale en «Se puede montar con» de los productos con los que encaja (`related`). Cuando Jorge suba uno nuevo, lo avisa; ponerle `addon` en el generador junto a `added`.

### Artículos relacionados (`related`)

Otros productos que **van con este**: la base de una estantería, insertos, puertas, bisagras… `"related": ["40501892"]` (referencias de 8 dígitos).

- **Siempre explícitos**, nunca por el nombre de la serie: no todo KALLAX encaja con todo KALLAX (la base de 4 casillas va con la KALLAX 2×4 en horizontal o la 4×4, no con una 2×2).
- **Basta declararlo en uno de los dos**: la ficha de cada uno muestra al otro en «Artículos relacionados» (tarjetas como las de la portada, antes de las preguntas frecuentes).
- **Cubre todas las variantes:** la relación es entre productos; declarar la referencia principal vincula también sus acabados (`variants`), y la ficha de cada acabado muestra los relacionados.
- Puede apuntar a una referencia **sin guía todavía**: no se muestra y aparece sola cuando se publique (`npm run validate` lo avisa). Si apunta a una **variante**, la tarjeta enlaza a ese acabado.

### Montaje y dificultad (`assembly`)

```json
"assembly": { "people": 1, "wallFix": false, "modules": 0 }
```

Solo lo que no se deduce del modelo: personas necesarias (dibujo de dos personas en el manual), si hay que fijarlo a la pared y cuántos módulos se montan aparte (cajones, puertas…). Todo es opcional (por defecto 1 persona, sin pared, sin módulos).

La dificultad (1 Muy fácil · 2 Fácil · 3 Medio · 4 Difícil · 5 Experto) se calcula en `src/app/difficulty.ts` sumando puntos:

| factor | puntos |
|---|---|
| pasos del manual | >15: 1 · >30: 2 · >50: 3 · >80: 4 |
| piezas y herrajes de la caja | >50: 1 · >100: 2 · >200: 3 |
| personas | +2 por cada persona extra |
| herramientas que no vienen en la caja | +0,25 cada una (máx. 1,5) |
| fijación a la pared | +1 |
| módulos aparte | 1–3: +1 · 4 o más: +2 |
| medida mayor | ≥150 cm: +1 · ≥200 cm: +2 |

Nivel: <2 Muy fácil · <4 Fácil · <6 Medio · <8 Difícil · resto Experto. Si el cálculo no encaja con la realidad, `"difficulty": 1–5` lo fuerza. Se muestra en la ficha, en las tarjetas de la portada y como pregunta frecuente («¿Es difícil montar…?»).

El **subtítulo** (`Banco zapatero, pino, 60x35x45 cm`) va en `i18n/<lang>.json → subtitle` porque se traduce.

## Modelo

Árbol de nodos. Cada nodo:

```json
{ "id": "lower", "use": "group", "pos": [0, 0.09, 0], "rot": [0, 0, 0], "children": [ … ] }
{ "id": "stem",  "use": "gen:threaded-rod", "params": { "r": 0.0048, "h": 0.12 }, "pos": [0, -0.115, 0] }
{ "id": "nut",   "use": "lib:hex-nut", "visible": false }
```

- `use`: `group` (solo agrupa / pivote), `gen:<generador>` (pieza por medidas) o `lib:<pieza>` (pieza modelada de la biblioteca).
- `material`: **tono técnico**, nunca un color de producto: `body` (blanco, por defecto), `metal`, `dark` (agujeros, ranuras), `cable`, `black` (plástico negro o gris oscuro), `soft` (manta), `tool` (gris medio: herramienta que no viene en la caja).
- La jerarquía define los pivotes: rotar `arm` mueve todo lo que cuelga de él.
- La posición del modelo es la del **producto montado**. Cada paso parte de ahí.

Biblioteca disponible: `library/index.ts` (cada entrada tiene `description` y `defaults`).

### Técnicas útiles

- **Piezas que vienen unidas y se despliegan** (p. ej. PAX): un grupo «bisagra» en el eje de giro con la pieza dentro; un estado (`folded`) gira la bisagra y una acción `rotate` la abre.
- **Pared** para los pasos de fijación: un `gen:box` con `material: soft`, oculto por defecto y mostrado con un estado. No lo pongas en el paso final: con el giro automático la cámara pasa por detrás y la tapa.
- **Filas de agujeros** de estanterías y armarios: `gen:hole-row` (count, pitch, r, depth): se colocan en la cara de la tabla mirando a +Z y el motor los perfora (ciegos, `depth` de fondo).
- **Agujeros donde encaja cada pieza:** no se dibujan a mano. Las piezas de la biblioteca declaran `holes` y el motor los marca en las tablas (`gen:box`, `gen:panel`) que atraviesan con el mueble montado. Para pivotes que salen de una tabla y entran en otra usa `gen:pin`; para varillas que atraviesan tablas, `gen:cylinder` con `"hole": true`. Las tablas ocultas por defecto (manta, pared) no se perforan. Una tabla con un rebaje en una esquina (los laterales de BILLY, abajo atrás, para el rodapié) es un `gen:box` con `"notch": [alto, fondo]` (esquina −Y −Z de la tabla): se perfora igual. Un listón con muescas transversales en una cara (patas de KRONÖREN, donde encajan los travesaños) es un `gen:box` con `"grooves": [[y0, y1, hondo, lado], …]` (y en coordenadas de la caja, centrada; lado ±1 = cara ±X; todo el fondo en z): los agujeros que caen en la muesca se perforan en su fondo. Listones con los extremos cortados en ángulo (patas en X de BOLLPOJKE, que apoyan planas en el suelo): `gen:prism` con `pts` (perfil [[z, y], …] en el plano YZ) y `w` (grosor en x); no se perfora.
- **Ranuras en bocallave** (la pieza entra por una boca ancha y se desliza hasta quedar enganchada, como las patas de PAX): el `HoleSpec` lleva `slot: { dir, len, entryR }` y se dibuja la boca y el canal. Si el sentido depende de cada pieza montada, pásalo por `params` del nodo (p. ej. `slotZ`).
- **Pasos simétricos** (lo mismo en las dos piezas opuestas): un solo paso con las dos animaciones escalonadas unas décimas.
- **Herramientas que no vienen ni se modelan** (nivel, escalera): `assembly.tools` con claves de texto (`tools.level`).

### Vistas de detalle (`zoom`)

```json
"zoom": [{ "in": "foot-fl", "at": [-0.012, 0, 0], "radius": 0.055, "t": [1.6, 5.9] }]
```

Círculo ampliado arriba a la izquierda, con borde negro y una línea guía hasta el punto, como las lupas del manual. `at` está en el marco del nodo `in` (sigue a la pieza mientras se mueve), `radius` es el tamaño de la zona en metros y `t` cuándo se muestra (si falta, todo el paso). Se ven **hasta dos a la vez** (el segundo, a la derecha del primero). Úsalo en pivotes que entran en ranuras, clips, excéntricas, tornillos y en los avisos con lupa del manual.

**«Sí / no» del manual** (lo que NO hay que hacer: este tornillo no, no apretarlo del todo…): dos círculos, el correcto y el incorrecto con `"mark": "no"` (aspa negra encima). Los ejemplos son nodos sueltos lejos de la escena (p. ej. a `y = −50`, visibles solo en ese paso) y el círculo los pinta aislados con `"only": [ids]` (sin línea guía); `"view"` fija la dirección de la mirada (hacia dónde mira la cámara, en coordenadas del mundo, no del mueble tumbado).

```json
"zoom": [{ "in": "ex-ws-ok", "at": [0, 0, 0.004], "radius": 0.028, "only": ["ex-ws-ok"], "view": [-1, -0.3, -0.45] },
         { "in": "ex-ws-no", "at": [0, 0, 0.002], "radius": 0.028, "only": ["ex-ws-no"], "view": [-1, -0.3, -0.45], "mark": "no" }]
```

**Personas y herramientas en uso** no se modelan en 3D ni se animan: son ilustraciones planas (acción `tool`, ver abajo). En los scripts, `scripts/products/flat_tools.py` da `tool()`, `people()` (dos figuras a los lados del mueble), `fit_tools()` (las ilustraciones sin final duran hasta el final del paso) y `widen()` (alejar la cámara de los pasos con personas). Las herramientas que no vienen en la caja van en `assembly.tools` para la ficha.

**Herramientas que no vienen en la caja**, también en la animación: `lib:hammer` (empuja las espigas), `lib:level` (encima del mueble al marcar), `lib:pencil` (marca la pared), además del destornillador `lib:screwdriver-cross`.

## Cámaras y estados

```json
"cameras": { "under": { "pos": [-0.95, 0.42, 0.62], "target": [-0.06, 0.2, 0.02] } },
"states": {
  "laid": { "nodes": { "lay": { "pos": [-0.28, 0.205, 0], "rot": [0, 0, -84.84] } } },
  "floor-cable": { "nodes": { … }, "actions": [ { "do": "cable", … } ] }
}
```

Un estado es una pose con nombre (y, si hace falta, acciones fijas como un cable) que varios pasos reutilizan con `"use": ["laid", "floor-cable"]`.

## Pasos

```json
{
  "id": "paso-4", "duration": 6.5, "camera": "under",
  "use": ["laid"],
  "state": { "washer": { "visible": true, "pos": [0.18, -0.058, -0.128] } },
  "actions": [ … ],
  "parts": [{ "part": "washer", "qty": 1 }],
  "notes": [{ "type": "warning", "text": "notes.gu10-only" }]
}
```

Un paso por viñeta del manual. Para el instante `t` se aplica: reposo del modelo → estados `use` → `state` → acciones.

- `parts`: piezas del paso con cantidad. El nombre sale de `parts.<id>` en los textos del producto o, si el nodo usa un herraje de la biblioteca, de `lib.<pieza>` en `src/i18n/<lang>.json` (compartido por todos los productos). El código IKEA se toma de la biblioteca.
- `inventory: true`: paso de comprobar la caja. Muestra la tira de miniaturas y la cantidad se lee «en la caja».
- La miniatura y el visor 3D de cada pieza se generan del modelo: el nodo con sus hijos, sin herrajes/herramientas montados ni nodos ocultos por defecto. Para enseñar un herraje suelto en la mesa (paso de piezas) se usa un nodo propio oculto por defecto (p. ej. `show-bolt`, con `scale` para que se vea).
- Herramientas (`category: tool`) colgadas de una pieza (destornillador hijo de una excéntrica) no se tiñen al resaltar la pieza.

Textos del paso en `i18n/<lang>.json → steps.<id>.title` (la línea de instrucción, corta) y `detail` (se ve al tocar la línea).

## Varios tutoriales (`tutorials`)

Cuando el manual trae dos formas de montar el mismo producto (KALLAX de pie o en horizontal), la ficha muestra **un tutorial por forma**, cada uno con su modelo 3D y sus botones; la información del producto (nombre, fotos, piezas, preguntas) sale una sola vez.

```json
"tutorials": [
  { "id": "de-pie",     "steps": ["piezas", "paso-1", "…", "paso-14", "paso-15", "…", "fin"] },
  { "id": "horizontal", "steps": ["piezas", "paso-1", "…", "paso-14", "h-paso-15", "…", "h-fin"] }
]
```

- Cada tutorial es una **lista ordenada de ids de `steps`**: los pasos comunes se escriben una vez y se repiten en las dos listas. Todo paso debe estar en algún tutorial.
- El **primero es el principal**: su modelo de la cabecera se carga primero, la dificultad cuenta sus pasos y sus enlaces son `#paso-3`. Los de los demás llevan el id delante: `#horizontal-paso-3` (por eso ningún paso puede empezar por `<id del tutorial>-`).
- El nombre de cada uno va en los textos: `i18n/<lang>.json → tutorials.<id>` («De pie», «En horizontal»).
- El modelo 3D de la cabecera de cada tutorial es su último paso (el mueble montado en esa posición).
- Sin `tutorials`, hay un solo tutorial con todos los pasos (como hasta ahora).

## Acciones

Todas llevan `t: [inicio, fin]` en segundos.

| `do` | campos | uso |
|---|---|---|
| `move` / `insert` / `slide` | `part`, `to` \| `by`, `from?`, `ease?` | desplazar (mismo efecto; el nombre indica la intención) |
| `rotate` | `part`, `axis`, `to` \| `by`, `from?` | girar en grados |
| `screw` | `part`, `axis`, `turns`, `advance?` | girar y avanzar por el eje |
| `lay` | `part`, `to: {pos?, rot?}`, `from?` | pose completa (tumbar, levantar) |
| `flip` | `part`, `axis?` | dar la vuelta (180°) |
| `scale` | `part`, `to`, `from?` | p. ej. pulsador que se hunde |
| `show` / `hide` | `part` | aparecer o desaparecer con escala |
| `highlight` | `part` \| `[parts]`, `pulse?` | **color de intención**: zona de unión, pieza que se mueve |
| `click` | `at`, `in?`, `part?` | etiqueta «¡Clic!» y pulso de resaltado |
| `glow` | `part`, `from`, `to` | encender bombilla y haz |
| `arrow` | `type: straight\|arc`, `at`, `rot?`, `in?`, `length` \| `radius,from,to` | flechas negras del manual |
| `tool` | `icon`, `at`, `in?`, `size?`, `tilt?` (grados en pantalla), `flip?`, `hand?` (personas: altura de las manos, fracción del alto), `pose?` (personas: `lift` levantar en cuclillas, `carry` llevar, `tilt` empujar para inclinar o tumbar, `wall` sujetar en alto contra la pared; sin ella se elige por `hand`) | ilustración plana (imagen de `public/flat/`: contorno negro, blanco y un gris) que aparece flotando: «ahora toca usar esto». Iconos: `hammer`, `screwdriver-cross`, `screwdriver-flat`, `allen`, `allen-z`, `level`, `pencil`, `person`. Las herramientas miran a la cámara y se dibujan siempre encima (como una viñeta); las personas, de pie en el suelo, giran solo sobre el eje vertical y quedan delante o detrás del mueble. La pieza hace el gesto sola (el tornillo gira y entra), la herramienta no se anima |
| `label` | `text`, `at`, `in?`, `style?`, `dy?` | etiqueta (clave de texto) |
| `cable` | `keys: [{t, pts}]`, `in?`, `r?` | cable flexible por fotogramas clave |

`in` indica el nodo cuyo sistema de coordenadas se usa (la flecha o la etiqueta se mueven con él).

**Encadenado:** para cada pieza y canal (posición, rotación, escala) la primera acción en el tiempo fija el valor de partida y las siguientes actúan al llegar su inicio. Si falta `from`, se parte del valor actual. Así se escriben secuencias sin repetir posiciones.

**Color:** las piezas son blancas. El acento (naranja) solo aparece con `highlight` y `click`, cuando aporta algo: qué pieza se mueve, dónde encaja, qué hay que apretar.

## Revisión visual

En desarrollo (`npm run dev`), desde la consola del navegador:

```js
__stage.seek(3.2)   // salta al segundo 3,2 del paso actual y pausa
```


## `added` (fecha de alta)

Campo del producto, obligatorio (lo exige `npm run validate`): cuándo se añadió la guía, en ISO y UTC (`"added": "2026-12-11T11:31:09Z"`). La portada enseña las `HOME_LATEST` (12) guías con `added` más reciente y deja el resto tras «Ver todas las guías». Se escribe en el generador `scripts/products/<id>.py`, junto al `id`.
