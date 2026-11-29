// Wrong-price reports. Stores offer id, a short note and the day only. No IP, no contact details.
export async function onRequestPost({ request, env }) {
  let b; try { b = await request.json(); } catch { return new Response('bad', { status: 400 }); }
  const id = String(b.id || '').slice(0, 20).replace(/[^\w-]/g, ''), note = String(b.note || '').slice(0, 300);
  if (!id || !env.DB) return new Response('bad', { status: 400 });
  const base = new URL(request.url).origin;
  const offers = await env.ASSETS.fetch(base + '/offers.json').then(r => r.json());
  if (!offers.some(x => x.id === id)) return new Response('bad', { status: 400 });
  await env.DB.exec('CREATE TABLE IF NOT EXISTS reports(day TEXT, offer_id TEXT, note TEXT)');
  const day = new Date().toISOString().slice(0, 10);
  const n = await env.DB.prepare('SELECT count(*) c FROM reports WHERE day=?').bind(day).first();
  if (n && n.c > 500) return new Response('full', { status: 429 });
  await env.DB.prepare('INSERT INTO reports(day,offer_id,note) VALUES(?,?,?)').bind(day, id, note).run();
  return Response.json({ ok: true });
}
