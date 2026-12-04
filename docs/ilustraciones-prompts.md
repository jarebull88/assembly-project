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

```
Illustration style for a furniture assembly guide. Hand-drawn editorial line illustration, friendly and
precise, like a premium instruction booklet. Rules for every image in this set:
- One single subject, centred, filling about 80% of a square canvas, plain pure white background.
- Confident black ink outline (#1D1B18), uniform weight (about 6 px on a 2048 px canvas), round line caps
  and joins, slightly organic hand-drawn line, no sketchy double lines, no hatching, no cross-hatching.
- Flat fills only: white (#FFFFFF) as the main fill and one warm light grey (#D9D4CA) for the shadow side and
  for parts that are further away. No other colours, no gradients, no textures, no drop shadow, no ground line.
- Simple, readable shapes with realistic proportions and a few well-chosen details. Three-quarter view
  slightly from above unless stated otherwise.
- No text, no numbers, no logos, no brand names, no hands unless stated, no background objects.
```

## Herramientas

Todas en la misma orientación: en diagonal, la punta abajo a la izquierda, el mango arriba a la derecha (unos 40°).

1. `tool-screwdriver-cross.png`
```
A Phillips (cross-head) screwdriver: rounded ergonomic handle with soft grooves and a small hanging hole at
the end, short metal ferrule, long round steel shaft, cross-shaped tip clearly visible. Handle in white with
the grey tone on its shadow side; shaft in white with a thin grey reflection band.
```
2. `tool-screwdriver-flat.png`
```
A flat-head (slotted) screwdriver, identical in size, handle and pose to the Phillips screwdriver of this
set; only the tip changes: a flat blade tip, slightly wider than the shaft.
```
3. `tool-hammer.png`
```
A claw hammer: steel head with a round striking face and a curved split claw, wooden handle with a rubber
grip and a hanging hole at the end. Head white with grey shadow side, grip in the grey tone.
```
4. `tool-level.png`
```
A small torpedo spirit level, about 25 cm long, lying diagonally: rectangular body with bevelled ends, three
vials (one in the centre, one at each end), the bubble in the centre vial visible. Body white, vials in grey.
```
5. `tool-pencil.png`
```
A carpenter's pencil, flat rectangular section, sharpened with a knife: visible wood cone and graphite tip.
Body white with grey shadow face, wood cone white, graphite tip in black.
```
6. `tool-allen-l.png`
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
A compact tape measure with the tape slightly pulled out and its metal hook at the end. Case white with grey
shadow side, tape in grey.
```

## Personas

Mismo bloque de estilo y además (pegarlo detrás del bloque):

```
People in this set: adults of neutral build and neutral gender, simple faceless heads (no eyes, no mouth,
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

## Entrega a Claude

- PNG cuadrado (2048 × 2048), fondo blanco, sin recortes de la figura.
- Si una pose sale con el objeto dibujado o con suelo, pedir a Gemini: "Remove the object and the floor,
  keep the person exactly the same".
- Claude las vectoriza (contorno negro, blanco y el gris), las espeja cuando hace falta (la persona del otro
  lado) y sustituye las ilustraciones actuales de `src/engine/flat.ts` y los iconos de herramientas de la ficha.
