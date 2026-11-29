// Short link: /go/<offer id>. Looks up the offer, applies the store's affiliate template if one is set,
// logs the click (D1 binding DB, optional) and redirects. Counts never include IP or user agent.
export async function onRequestGet({ params, request, env, waitUntil }) {
  const base = new URL(request.url).origin;
  const [offers, links] = await Promise.all([
    env.ASSETS.fetch(base + '/offers.json').then(r => r.json()),
    env.ASSETS.fetch(base + '/links.json').then(r => r.json()).catch(() => ({ stores: {} })),
  ]);
  const o = offers.find(x => x.id === params.id);
  if (!o) return Response.redirect(base + '/', 302);
  const tpl = links.stores?.[o.s]?.template;
  const dest = tpl ? tpl.replace('{url}', encodeURIComponent(o.src)).replace('{id}', o.id) : o.src;
  if (env.DB) {
    const day = new Date().toISOString().slice(0, 10);
    const p = env.DB.prepare(
      'INSERT INTO clicks(day,offer_id,store,n) VALUES(?,?,?,1) ON CONFLICT(day,offer_id) DO UPDATE SET n=n+1'
    ).bind(day, o.id, o.s).run().catch(() => {});
    waitUntil(p);
  }
  return new Response(null, { status: 302, headers: { Location: dest, 'Cache-Control': 'no-store', 'Referrer-Policy': 'no-referrer' } });
}
