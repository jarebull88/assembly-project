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
