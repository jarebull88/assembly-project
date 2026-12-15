# houssembly

> Guías de montaje de muebles en 3D, paso a paso. Cada guía es una animación 3D interactiva (se puede girar, pausar y repetir) con cada pieza y herraje identificado por su código, y cada paso en una frase. Empezamos por IKEA; más marcas más adelante. English: interactive 3D step-by-step assembly guides for flat-pack furniture, in six languages.

Proyecto independiente, sin relación con ninguna marca: no es una web oficial de IKEA ni está afiliada a ella, y no distribuye sus manuales. Los textos de interfaz y de cada guía existen en seis idiomas, con la misma estructura en todos.

Cómo está organizada la web:
- Una página por guía e idioma: `/<idioma>/<palabra de ruta>/<marca-nombre-tipo>-<referencia>/`. La palabra de ruta cambia con el idioma (montaje, assembly, montage, aufbau, montaggio, montagem).
- Una guía puede cubrir varios acabados (color) del mismo mueble: comparten montaje y cada acabado tiene su propia referencia y su propia dirección. Las referencias van con 8 dígitos (703.015.37 = 70301537) y cambian de un país a otro: la guía es la misma aunque la tienda use otra referencia.
- Una guía puede traer varios tutoriales (por ejemplo, de pie o en horizontal, o distintas formas de fijar a la pared), con una lista de pasos cada uno.
- Cada ficha muestra medidas, piezas y herrajes de la caja con su cantidad y código, herramientas necesarias, dificultad, número de personas y si hay que fijarlo a la pared, además de preguntas frecuentes. Los pasos están marcados en los datos estructurados de la página (HowTo).
- El reproductor 3D se abre desde la ficha; cada paso tiene su enlace (`#paso-3`).

## Idiomas
{{LANGS}}

## Guías
Ordenadas por marca y nombre. Medidas en ancho × alto × fondo.
{{GUIDES}}

## Información
{{INFO}}

## Optional
- [Mapa del sitio (sitemap.xml)]({{SITE}}/sitemap.xml): todas las páginas con sus versiones en cada idioma
