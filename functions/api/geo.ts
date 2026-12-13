/**
 * GET /api/geo — país aproximado de la visita (cabecera CF-IPCountry de Cloudflare) para proponer la tienda de IKEA
 * correcta. No guarda nada: ni la IP ni el país.
 */
export const onRequestGet = ({ request }: { request: Request }) => {
  const country = (request.headers.get('cf-ipcountry') ?? '').toUpperCase();
  return new Response(JSON.stringify({ country: /^[A-Z]{2}$/.test(country) ? country : null }), {
    headers: { 'content-type': 'application/json', 'cache-control': 'private, no-store' },
  });
};
