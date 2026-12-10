# Ideas para más adelante

Lo que se ha pensado y descartado por ahora, con su porqué, para no perderlo. Lo pendiente con prioridad está en `CLAUDE.md` (Estado actual y «Pendiente, sin fecha»).

## Tienda por país

- **Encontrar un producto con el código de otro país.** La referencia del artículo cambia de un país a otro (RAGGBERG: `206.111.27` en España, `506.111.59` en México). Tuvimos esto funcionando (`storeUrls` en el producto: de cada enlace de ficha salía el código y el buscador de la portada lo entendía) y se quitó al decidir que el botón de tienda solo busca el nombre. Recuperarlo exigiría que Jorge aporte, por producto, los códigos de los países que interesen.
- **Mostrar en la ficha la referencia del país elegido.** Hoy se ve siempre la de España encima del nombre y quien tiene la caja en México lee otra. Depende de la idea anterior (necesita los códigos por país).
- **Enlace a la ficha exacta** cuando se conozca. Descartado: la referencia y el nombre cambian por país, puede no haber stock y nada de eso depende de nosotros. La búsqueda por nombre funciona igual en todas las webs.
- **Lista de países de IKEA:** ya es la oficial (selector de ikea.com/global/en/international-sales/, pegada por Jorge). Volver a contrastarla de vez en cuando (IKEA abre mercados) y pasar `npm run check:store`.
- **Buscador de los países con otra plataforma** (Bulgaria, Chipre, Grecia, Turquía: hoy el botón lleva a su portada): averiguar la dirección de su buscador y pasarlos a `site`.

## Idiomas de la web

- Francés hecho (pendiente de revisión por un nativo); faltan alemán y portugués, de uno en uno y publicando un idioma solo cuando todos los productos estén traducidos. Decidir el portugués (Portugal o Brasil: IKEA no tiene web en Brasil, así que lo lógico es pt-PT).
- Nombres de producto en cada idioma tal y como figuran en la tienda del país (hoy los subtítulos del francés los traducimos nosotros): Jorge puede copiarlos de ikea.fr, ikea.de…
