// Click totals per offer. Requires header "x-token" equal to the STATS_TOKEN secret.
export async function onRequestGet({ request, env }) {
  if (!env.STATS_TOKEN || request.headers.get('x-token') !== env.STATS_TOKEN) return new Response('no', { status: 401 });
  const { results } = await env.DB.prepare('SELECT day, store, offer_id, n FROM clicks ORDER BY day DESC, n DESC LIMIT 500').all();
  return Response.json(results);
}
