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
8. `tool-tape.png` (por si hace falta medir)
```
A compact tape measure with the tape slightly pulled out and a small hook at the end. Case white with grey
shadow side, tape grey.
```

## Personas

Mismo bloque de estilo y además (pegarlo detrás del bloque). Son pictogramas de persona, como los del manual,
no dibujos realistas:

```
People in this set: pictogram figures like the people in a furniture instruction booklet,
simplified but with natural human proportions (not a stick figure). Adults of neutral build and neutral gender, simple faceless heads (no eyes, no mouth,
short neat hair shape only), casual clothes drawn as simple shapes (t-shirt, trousers, shoes), white fill
with the grey tone for the far-side arm and leg, so the figure reads as one continuous silhouette with depth.
Side view (profile) facing right, full body, feet on an invisible floor at the bottom of the canvas.
Natural, believable pose and weight. Draw only the person: the object they hold is NOT drawn, their hands
are placed exactly where it would be.
```

1. `person-lift.png`
```
Bending the knees with a straight back, lifting a large box with both hands at waist height in front of the
body, body leaning slightly forward.
```
2. `person-carry.png`
```
Standing upright and walking one step forward, carrying a wide heavy object at chest height with both hands,
elbows bent, arms close to the body.
```
3. `person-tilt.png`
```
Tilting a tall bookcase upright: standing with one foot forward, both arms raised and extended forward,
hands at head height pushing the top edge of the (invisible) bookcase.
```
4. `person-wall.png`
```
Standing close to a wall on the right, holding a shelf unit against it with both arms raised above the
shoulders, palms forward, looking up slightly.
```
5. `person-kneel.png`
```
Kneeling on one knee on the floor, both hands forward at knee height, holding a board steady.
```

## Avisos «sí / no» (pantalla de avisos al empezar)

Tres parejas: lo correcto y lo incorrecto. **Sin aspa ni tick**: la marca la pone la web, igual que en los
círculos de detalle. Mismo bloque de estilo + bloque de personas + este bloque, y adjuntar `person-lift`
como referencia ("Match the style of the attached image exactly").

```
Warning scene for the same assembly guide: a small square vignette, like the do / don't pictograms of a
furniture instruction booklet. Same line style, same two fills, same faceless people as the attached image.
Show only what the scene needs: the furniture, the people, a simple floor line or wall corner. No tick, no
cross, no warning sign, no text: the "do" or "don't" mark is added later. Furniture drawn as simple white
boxes with the outline, shelves visible. Each pair of scenes ("ok" and "no") must share the same framing,
camera angle and scale, so they read side by side.
```

1. `warn-wall-ok.png`
```
A tall narrow bookcase standing against a wall corner, upright and stable, attached to the wall at the top
with a small bracket clearly visible at its top edge.
```
2. `warn-wall-no.png`
```
The same tall bookcase not attached to the wall, tipping forward away from the wall, leaning at about 20
degrees, with two short curved motion lines showing it falling.
```
3. `warn-two-ok.png`
```
Two people standing on each side of a few long flat boards lying on the floor, ready to assemble together,
one holding a screwdriver, relaxed and confident.
```
4. `warn-two-no.png`
```
One person alone next to the same boards on the floor, scratching their head, unsure and overwhelmed.
```
5. `warn-floor-ok.png`
```
A person kneeling on a soft rug or blanket (draw the rug as a grey rectangle with a fringe), assembling a
furniture frame that lies on its back on the rug.
```
6. `warn-floor-no.png`
```
The same person and frame on a bare hard floor, no rug: the corner of the frame that touches the floor is
chipped, with two or three tiny fragments next to it.
```

## Estado

Hechas (en `public/flat/`): destornilladores de estrella y plano, martillo, nivel, lápiz, llaves L y Z, y las personas
`lift`, `carry`, `tilt` y `wall`. El metro y la persona de rodillas, solo si hacen falta.

Para añadir o rehacer una: guardar los PNG con su nombre en una carpeta y ejecutar
`python3 scripts/flat-images.py <carpeta>` (quita el fondo, recorta y guarda el WebP).

## Entrega a Claude

- PNG cuadrado (2048 × 2048), fondo blanco, sin recortes de la figura.
- Si una pose sale con el objeto dibujado o con suelo, pedir a Gemini: "Remove the object and the floor,
  keep the person exactly the same".
- Claude las vectoriza (contorno negro, blanco y el gris), las espeja cuando hace falta (la persona del otro
  lado) y sustituye las ilustraciones actuales de `src/engine/flat.ts` y los iconos de herramientas de la ficha.
