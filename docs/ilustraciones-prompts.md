# Ilustraciones de herramientas y personas: prompts para Gemini

Jorge las genera con Gemini y Claude las vectoriza y las usa en dos sitios: flotando en la animación
(acción `tool`) y en «Herramientas necesarias» de la ficha. Todas siguen el mismo sistema gráfico.

## Cómo generarlas

1. Generar primero la del **destornillador de estrella** (prompt 1). Cuando guste, usarla como
   **imagen de referencia de estilo** en todas las demás ("Match the style of the attached image exactly").
2. Una ilustración por imagen, cuadrada, fondo blanco liso.
3. Pegar siempre el **bloque de estilo** delante del prompt de cada pieza.
4. Guardar en PNG con el nombre indicado y pasárselas a Claude (van a `src/assets/flat/`).

## Bloque de estilo (va delante de cada prompt)

Importante: pedir **pictograma / icono vectorial plano**. Si no, Gemini hace una foto o un render 3D.
Por eso los prompts de cada pieza no hablan de materiales (acero, goma, madera, brillo): solo de formas.

```
Flat vector pictogram, icon style, for the tool icons of a furniture assembly guide.
NOT a photograph, NOT a 3D render, NOT realistic: a clean 2D line illustration like the pictograms
in a furniture instruction booklet or a modern icon set. Rules for every image in this set:
- One single subject, centred, filling about 80% of a square canvas, plain pure white background.
- Thick black outline (#1D1B18) of uniform weight (about 24 px on a 2048 px canvas) around every shape,
  round line caps and joins, a few inner lines for the main details only.
- Exactly two flat fills: white (#FFFFFF) and one warm light grey (#D9D4CA) for the shadow side.
  No other colours, no gradients, no shading, no highlights, no reflections, no textures, no shadow
  on the ground, no ground line, no perspective blur.
- Simplified, geometric, friendly shapes with correct proportions; few details, readable at 64 px.
- No text, no numbers, no logos, no brand names, no hands, no background objects.
```

## Herramientas

Todas en la misma orientación: en diagonal, la punta abajo a la izquierda, el mango arriba a la derecha (unos 40°).

1. `tool-screwdriver-cross.png`
```
A Phillips (cross-head) screwdriver: rounded handle with two grooves and a small hanging hole at the end, short
collar, long straight shaft, cross-shaped tip clearly visible. Handle white with grey on its shadow side,
shaft white.
```
2. `tool-screwdriver-flat.png`
```
A flat-head (slotted) screwdriver, identical in size, handle and pose to the Phillips screwdriver of this
set; only the tip changes: a flat blade tip, slightly wider than the shaft.
```
3. `tool-hammer.png`
```
A claw hammer: head with a round striking face and a curved split claw, straight handle with a grip on the
lower half. Head white with grey shadow side, grip grey.
```
4. `tool-level.png`
```
A small torpedo spirit level, about 25 cm long, lying diagonally: rectangular body with bevelled ends, three
vials (one in the centre, one at each end), the bubble in the centre vial drawn as a small circle.
Body white, vials grey.
```
5. `tool-pencil.png`
```
A carpenter's pencil, flat rectangular section, sharpened: a cone and a pointed tip.
Body white with grey shadow face, cone white, tip black.
```
6. `tool-allen.png`
```
An L-shaped hex (Allen) key, hexagonal section clearly visible at both ends, long arm and short arm with a
smooth rounded bend. White with grey shadow faces.
```
7. `tool-allen-z.png`
```
A Z-shaped crank hex key (like a small crank handle): a short arm at the bottom, a long straight middle
section and a short arm at the top pointing the opposite way, hexagonal section, smooth rounded bends.
White with grey shadow faces.
```
8. `tool-tape.png` (la cinta métrica; horizontal, como el nivel)
```
A retractable tape measure, lying horizontally, seen from the front at a slight three-quarter angle:
a rounded-square case on the left, with a round window showing the coiled reel and a small round lock button
on top, and the flat tape pulled out to the right in a straight line, with short and long tick marks along
its edge (no numbers) and a small hook at its end. Case white with grey on its shadow side and on the
reel, tape white with its upper edge grey, hook grey. The case and the tape take the whole width of the canvas.
```

## Personas y avisos: siluetas naranjas (dic. 2026)

Las personas son **siluetas de maniquí sin cara, rellenas de un solo naranja** (#EB6B47, el «ahora» de la
interfaz) con el contorno negro. Referencia de estilo para todas: `warn-wall-no` (la silueta que eligió
Jorge); adjuntarla siempre ("Match the style of the attached image exactly"). `scripts/flat-images.py`
lleva cualquier relleno plano al naranja exacto.

### Base de personas (posturas de la animación)

```
Flat vector pictogram for a furniture assembly guide, NOT a photo, NOT a 3D render. Match the style of
the attached image exactly.
- One smooth faceless mannequin silhouette: the whole body is ONE solid flat fill of exactly this orange:
  #EB6B47 (bright coral orange, the same in every image). No clothes, no hair, no face, no ears, no shoes,
  no second tone, no gradient, no shading.
- Thick black outline (#1D1B18) of uniform weight around the body; inner outline only where a limb passes
  in front of the body. Rounded head, simple hands with the fingers suggested, natural human proportions.
- Side view (profile) facing right, full body, feet at the bottom of the canvas.
- Plain pure white background, no floor line, no shadow, no text, no logos.
- Draw only the person: the object they hold is NOT drawn, their hands are placed exactly where it would be.
- Square canvas, the figure centred and filling about 85% of the height.
```

- `person-lift.png`: Pose: bending the knees with a straight back, lifting a large box with both hands at
  waist height in front of the body, body leaning slightly forward.
- `person-carry.png`: Pose: walking one step forward upright, carrying a wide heavy object at chest height
  with both hands, elbows bent, forearms forward, palms up.
- `person-tilt.png`: Pose: one foot forward and the back leg stretched, both arms raised and extended
  forward, palms pushing at head height against the top edge of an (invisible) tall bookcase.
- `person-wall.png`: Pose: standing close to a wall on the right, holding a shelf unit against it with both
  arms raised above the shoulders, palms forward, looking up slightly.

### Base de avisos «sí / no» (pantalla de avisos al empezar)

```
Flat vector pictogram for a furniture assembly guide, like the do / don't vignettes of an instruction
booklet. NOT a photo, NOT a 3D render. Match the style of the attached image exactly.
- Furniture: simple white boxes (#FFFFFF) with a thick black outline (#1D1B18), shelves visible, light warm
  grey (#D9D4CA) only for inner and shadow faces.
- People: smooth faceless mannequin silhouettes, ONE solid flat fill of exactly #EB6B47 (bright warm
  orange), no clothes, no hair, no face, no second tone, same black outline.
- Only what the scene needs: the furniture, the people and a simple floor line or wall corner drawn with
  thin black lines. Plain pure white background, no shadow.
- No tick, no cross, no warning sign, no text, no logos: the do / don't mark is added later.
- Square canvas. Each pair (ok / no) shares the same framing, camera angle and scale.
```

- `warn-wall-ok.png`: Scene: a tall narrow bookcase standing upright against a wall corner, attached to the
  wall at the top with a small bracket clearly visible at its top edge. A mannequin stands next to it, relaxed.
- `warn-wall-no.png`: Scene: the same tall bookcase not attached to the wall, tipping forward away from the
  wall at about 20 degrees, two short curved motion lines showing it falling. A mannequin next to it raises
  both hands in alarm.
- `warn-two-ok.png`: Scene: two mannequins on each side of a few long flat boards lying on the floor, ready
  to assemble together, relaxed and confident.
- `warn-two-no.png`: Scene: one mannequin alone next to the same boards on the floor, one hand on the head,
  unsure and overwhelmed.
- `warn-floor-ok.png`: Scene: a mannequin kneeling on a soft rug (a grey rectangle with a fringe),
  assembling a furniture frame that lies on its back on the rug.
- `warn-floor-no.png`: Scene: the same mannequin and frame on a bare hard floor, no rug: the corner of the
  frame touching the floor is chipped, with two or three tiny fragments next to it.

## Estado

Hechas (en `public/flat/`): destornilladores de estrella y plano, martillo, nivel, lápiz, llaves L y Z; las personas
`lift`, `carry`, `tilt` y `wall` (siluetas naranjas, dic. 2026) y los avisos `warn-two`, `warn-floor` y `warn-wall`
(`-ok` / `-no`). `warn-floor-no` salió como «apoyado en una esquina, canto roto» en vez de «suelo sin alfombra»: se usa
así y el texto cubre las dos cosas. La cinta métrica (`tool-tape`, prompt 8): de momento hay una imagen provisional dibujada con código; se sustituye por la de Gemini (guardarla como `tool-tape.png` y ejecutar `scripts/flat-images.py`). La persona de rodillas, solo si hace falta.

Para añadir o rehacer una: guardar los PNG con su nombre en una carpeta y ejecutar
`python3 scripts/flat-images.py <carpeta>` (quita el fondo, recorta y guarda el WebP; las personas y los avisos se llevan al naranja exacto).

## Entrega a Claude

- PNG cuadrado (2048 × 2048), fondo blanco, sin recortes de la figura.
- Si una pose sale con el objeto dibujado o con suelo, pedir a Gemini: "Remove the object and the floor,
  keep the person exactly the same".
- Claude las vectoriza (contorno negro, blanco y el gris), las espeja cuando hace falta (la persona del otro
  lado) y sustituye las ilustraciones actuales de `src/engine/flat.ts` y los iconos de herramientas de la ficha.
