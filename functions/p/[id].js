// Share page: /p/<offer id>. Gives link previews (Open Graph) for one offer, then sends people to the site.
const esc = s => String(s).replace(/[&<>"]/g, c => ({ '&': '&amp;', '<': '&lt;', '>': '&gt;', '"': '&quot;' }[c]));
export async function onRequestGet({ params, request, env }) {
  const base = new URL(request.url).origin;
  const offers = await env.ASSETS.fetch(base + '/offers.json').then(r => r.json());
  const o = offers.find(x => x.id === params.id);
  if (!o) return Response.redirect(base + '/', 302);
  const price = `${o.p} ج.م` + (o.o ? ` (كان ${o.o} ج.م، خصم ${Math.round((o.o - o.p) / o.o * 100)}%)` : '');
  const title = `${o.n} | فصال`;
  const desc = `${price} · ${o.s}. السعر من الموقع الرسمي، متأكد منه.`;
  const html = `<!doctype html><html lang="ar" dir="rtl"><head><meta charset="utf-8"><title>${esc(title)}</title>
<meta property="og:type" content="website"><meta property="og:site_name" content="فصال"><meta property="og:title" content="${esc(title)}"><meta property="og:description" content="${esc(desc)}">
<meta property="og:url" content="${base}/p/${esc(o.id)}">${o.i ? `<meta property="og:image" content="${esc(o.i)}">` : ''}<meta name="twitter:card" content="summary">
<meta name="robots" content="noindex"><meta http-equiv="refresh" content="0;url=/#o=${esc(o.id)}"></head><body><a href="/#o=${esc(o.id)}">${esc(o.n)}</a></body></html>`;
  return new Response(html, { headers: { 'Content-Type': 'text/html; charset=utf-8', 'Cache-Control': 'public, max-age=300' } });
}
