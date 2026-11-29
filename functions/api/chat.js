// Offer finder chat. Works with no AI at all (keyword match). If an AI binding exists, it only phrases a short
// reply from the matched offers, and the answer ids always come from our own data, never from the model.
const norm = s => s.replace(/[\u064B-\u0652\u0640]/g, '').replace(/[أإآ]/g, 'ا').replace(/ة/g, 'ه').replace(/ى/g, 'ي').toLowerCase();
export function rank(offers, q) {
  const w = norm(q).split(/\s+/).filter(x => x.length > 1);
  return offers.map(x => ({ x, s: w.filter(t => norm(x.n + ' ' + (x.a||'') + ' ' + x.s).includes(t)).length }))
    .filter(r => r.s).sort((a, b) => b.s - a.s || b.x.pc - a.x.pc).slice(0, 5).map(r => r.x);
}
export async function onRequestPost({ request, env }) {
  let q = '';
  try { q = String((await request.json()).q || '').slice(0, 200); } catch {}
  if (!q.trim()) return Response.json({ reply: 'اكتب اسم المنتج.', ids: [] });
  const base = new URL(request.url).origin;
  const offers = await env.ASSETS.fetch(base + '/offers.json').then(r => r.json());
  const hits = rank(offers, q);
  if (!hits.length) return Response.json({ reply: 'مالقتش عرض بالاسم ده دلوقتي. جرب كلمة تانية.', ids: [] });
  let reply = 'دي أقرب العروض اللي لقيتها:';
  if (env.AI) {
    try {
      const facts = hits.map(h => `- ${h.n}: ${h.p} جنيه${h.o ? ' بدل ' + h.o + ' (خصم ' + h.pc + '%)' : ' (سعر رسمي بدون خصم موثّق)'} من ${h.s}، التوثيق: ${h.g === 'A' ? 'موثّق من الموقع الرسمي' : 'متوسط من نشرة غير رسمية'}`).join('\n');
      const r = await env.AI.run(env.AI_MODEL || '@cf/meta/llama-3.1-8b-instruct', {
        messages: [
          { role: 'system', content: 'You answer in Egyptian Arabic, max 2 short sentences. Use ONLY the offers given. Never invent prices or stores. Mention the reliability grade of the best offer.' },
          { role: 'user', content: `سؤال الزائر: ${q}\nالعروض:\n${facts}` }],
        max_tokens: 120 });
      if (r?.response) reply = String(r.response).slice(0, 400);
    } catch {}
  }
  return Response.json({ reply, ids: hits.map(h => h.id) });
}
