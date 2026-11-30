// Сайт modul-plata: роздає статичні файли і приймає запити з форми.
// Запит пересилається майстру в Telegram через бота.
// Потрібні змінні в Cloudflare (Settings → Variables and Secrets):
//   BOT_TOKEN (Secret) — токен бота @modul_plata_bot
//   OWNER_ID  (Text)   — Telegram ID майстра

const clip = (v, n) => String(v ?? '').replace(/[\u0000-\u0008\u000B-\u001F]/g, '').trim().slice(0, n);

async function zapyt(request, env) {
  const json = (o, s = 200) => new Response(JSON.stringify(o), { status: s, headers: { 'content-type': 'application/json; charset=utf-8' } });
  if (!env.BOT_TOKEN || !env.OWNER_ID) return json({ ok: false, error: 'not_configured' }, 503);
  let d;
  try { d = await request.json(); } catch { return json({ ok: false, error: 'bad_json' }, 400); }
  if (d.hp) return json({ ok: true }); // пастка для ботів
  const phone = clip(d.phone, 40);
  const why = clip(d.why, 1500);
  const items = (Array.isArray(d.items) ? d.items : []).slice(0, 30).map(x => clip(x, 120)).filter(Boolean);
  if (phone.replace(/\D/g, '').length < 10) return json({ ok: false, error: 'phone' }, 400);
  if (!items.length) return json({ ok: false, error: 'items' }, 400);
  const order = d.kind === 'order';
  const total = Number(d.total) > 0 ? Math.round(Number(d.total)) : 0;
  const text = [
    order ? '🛒 Нове замовлення з сайту (кошик)' : '🔧 Новий запит запчастини з сайту',
    '',
    order ? 'Товари:' : 'Плати:',
    ...items.map(x => '• ' + x),
    ...(order && total ? ['Разом: ' + total.toLocaleString('uk-UA') + ' грн'] : []),
    '',
    'Машина: ' + (clip(d.model, 200) || '—'),
    'Що сталося: ' + (why || '—'),
    '',
    'Телефон: ' + phone,
  ].join('\n');
  const r = await fetch(`https://api.telegram.org/bot${env.BOT_TOKEN}/sendMessage`, {
    method: 'POST',
    headers: { 'content-type': 'application/json' },
    body: JSON.stringify({ chat_id: env.OWNER_ID, text, disable_web_page_preview: true }),
  });
  return r.ok ? json({ ok: true }) : json({ ok: false, error: 'telegram' }, 502);
}

export default {
  async fetch(request, env) {
    const url = new URL(request.url);
    if (url.pathname === '/api/zapyt') {
      if (request.method !== 'POST') return new Response('Method Not Allowed', { status: 405 });
      return zapyt(request, env);
    }
    return env.ASSETS.fetch(request);
  },
};
