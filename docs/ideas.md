# Ideas para más adelante

Lo que se ha pensado y descartado por ahora, con su porqué, para no perderlo. Lo pendiente con prioridad está en `CLAUDE.md` (Estado actual y «Pendiente, sin fecha»).

## Tienda por país

- **Encontrar un producto con el código de otro país.** La referencia del artículo cambia de un país a otro (RAGGBERG: `206.111.27` en España, `506.111.59` en México). Tuvimos esto funcionando (`storeUrls` en el producto: de cada enlace de ficha salía el código y el buscador de la portada lo entendía) y se quitó al decidir que el botón de tienda solo busca el nombre. Recuperarlo exigiría que Jorge aporte, por producto, los códigos de los países que interesen.
- **Mostrar en la ficha la referencia del país elegido.** Hoy se ve siempre la de España encima del nombre y quien tiene la caja en México lee otra. Depende de la idea anterior (necesita los códigos por país).
- **Enlace a la ficha exacta** cuando se conozca. Descartado: la referencia y el nombre cambian por país, puede no haber stock y nada de eso depende de nosotros. La búsqueda por nombre funciona igual en todas las webs.
- **Lista de países de IKEA:** ya es la oficial (selector de ikea.com/global/en/international-sales/, pegada por Jorge). Volver a contrastarla de vez en cuando (IKEA abre mercados) y pasar `npm run check:store`.

## Idiomas de la web

- Hechos: español, inglés, francés, alemán, italiano y portugués de Portugal (los cuatro últimos pendientes de revisión por un nativo). IKEA solo tiene web en Portugal, no en Brasil: alcance de compra pequeño aunque la audiencia lusófona sea grande; si IKEA abre Brasil habría que valorar un pt-BR aparte.
- Siguientes candidatos, por tamaño de mercado de IKEA: polaco y neerlandés; después turco; árabe (9 webs de IKEA, pero se escribe de derecha a izquierda y hay que adaptar el diseño); japonés, chino y coreano (otra escritura y mucha competencia local). Nórdicas (sueco, danés, noruego, finés): poco que ganar, allí se lee bien en inglés. Decidir con las visitas por país de Search Console, no a ojo.
- Con muchos productos, cada idioma nuevo obliga a traducir todo el catálogo: ahí compensa montar la traducción automática (memoria de traducción + glosario + API, con lo nuevo marcado «sin revisar») y, más adelante, generar las frases de los pasos repetitivos a partir de datos.
- Nombres de producto en cada idioma tal y como figuran en la tienda del país (hoy los subtítulos del francés, alemán e italiano los traducimos nosotros): Jorge puede copiarlos de ikea.fr, ikea.de, ikea.it…

## Peticiones de productos («¿No encuentras tu producto?»)

Hoy las peticiones se guardan en la base D1 `houssembly-requests` (función `functions/api/request.ts`) y **no avisan solas**: se leen pidiéndoselo a Claude («qué piden») o desde el panel de Cloudflare (D1 → Explore data). Para hacer más adelante:

- **Resend (recomendado por Jorge, a hacer más adelante).** Servicio de correo con plan gratuito (3.000 correos al mes). Sirve para dos cosas:
  1. **Avisarte** de cada petición nueva por email, desde la propia función (un `fetch` a la API de Resend).
  2. **Avisar a cada persona cuando su guía esté lista**, desde `avisos@houssembly.com`, sin usar el Gmail personal y con enlace para borrarse. Al enviarlo, marcar `status = 'notified'` y `notified_at` en la tabla.
  Pasos: cuenta de Resend, verificar el dominio `houssembly.com` en el DNS (SPF y DKIM; lo hace Claude con el conector de Cloudflare), crear una clave API y guardarla **como secreto del proyecto de Pages** (no en el chat ni en el repositorio). Mantener el correo de entrada actual (`contacto@`, Cloudflare Email Routing): Resend solo envía.
- **Alternativas más sencillas** (por si se quiere algo rápido): bot de Telegram (aviso instantáneo al móvil; solo hace falta un token de bot guardado como secreto) o ntfy (notificación al móvil sin cuenta). No sirven para escribir a los usuarios.
- **Privacidad al activarlo:** la política ya cubre el aviso al usuario (consentimiento y 12 meses como máximo). Si se añade Resend, nombrarlo como destinatario (encargado del tratamiento) en la política de privacidad de los seis idiomas.
- **Posibles mejoras:** un resumen semanal de las peticiones, agrupar por producto o por enlace repetido para priorizar qué guía hacer primero, y borrar automáticamente las peticiones de más de 12 meses.

## Orden de la portada

Hoy: las 12 últimas añadidas (`added`). Aparcado por Jorge: ordenar por popularidad. Ideas para cuando haya datos: visitas de los últimos 30 días por guía (Cloudflare Web Analytics, que cuenta a todos; Google Analytics solo cuenta a quien acepta las cookies), peticiones del formulario y consultas de Search Console; lista fijada a mano (`featured`) con máximo 3 o 4 por familia para no llenar la portada de KALLAX. Advertencia: un orden por visitas se alimenta a sí mismo (lo que sale en portada recibe más visitas).

## Complementos con enlaces de afiliado («Para completarlo»)

Idea de Jorge (dic. 2026): en las fichas, productos que no son guías (cajas para la KALLAX, cestas…) con enlaces de afiliado.

- **Bloque propio al final de la ficha**, separado de «Se monta con» (guías de la web que encajan con esta) y de «Otras medidas» (guías de la misma serie): es otro tipo de enlace y otro tipo de dato.
- Enlaces con `rel="sponsored nofollow"`, rótulo claro de que son de afiliado, y política de privacidad/cookies actualizadas si la red usa cookies.
- Datos aparte de `products/` (nombre, foto, enlace y guías a las que acompaña): no entran en el catálogo, el buscador ni `llms.txt`. Si no hay complementos, el bloque no sale.
