// Cole este código no Worker da Cloudflare (Workers & Pages → Create → Worker → Edit code).
// Depois, em Settings → Variables and Secrets, crie a variável secreta CF_TOKEN com o seu token.
const ACCOUNT_ID = 'c60477c6fbbd29f65c2e8f2abae469b5';
const HOST = 'ideanunciai.com.br';

export default {
  async fetch(req, env, ctx) {
    const head = { 'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'max-age=300' };
    if (req.method === 'OPTIONS') return new Response(null, { headers: head });
    const url = new URL(req.url);
    const dias = Math.min(31, Math.max(1, parseInt(url.searchParams.get('dias') || '7', 10) || 7));
    const cache = caches.default, chave = new Request(url.origin + '/?dias=' + dias);
    const salvo = await cache.match(chave);
    if (salvo) return salvo;

    const fim = new Date(), inicio = new Date(fim.getTime() - dias * 86400000);
    const f = `{datetime_geq: $inicio, datetime_leq: $fim, requestHost: "${HOST}"}`;
    const query = `query($conta: String!, $inicio: Time!, $fim: Time!) { viewer { accounts(filter: {accountTag: $conta}) {
      total: rumPageloadEventsAdaptiveGroups(limit: 1, filter: ${f}) { count sum { visits } }
      dia: rumPageloadEventsAdaptiveGroups(limit: 100, filter: ${f}, orderBy: [date_ASC]) { count sum { visits } dimensions { date } }
      pagina: rumPageloadEventsAdaptiveGroups(limit: 40, filter: ${f}, orderBy: [count_DESC]) { count dimensions { requestPath } }
      origem: rumPageloadEventsAdaptiveGroups(limit: 15, filter: ${f}, orderBy: [count_DESC]) { count dimensions { refererHost } }
      pais: rumPageloadEventsAdaptiveGroups(limit: 10, filter: ${f}, orderBy: [count_DESC]) { count dimensions { countryName } }
      aparelho: rumPageloadEventsAdaptiveGroups(limit: 5, filter: ${f}, orderBy: [count_DESC]) { count dimensions { deviceType } }
    } } }`;

    const tk = String(env.CF_TOKEN || '').replace(/[^A-Za-z0-9_\-]/g, '');
    if (!tk) return new Response(JSON.stringify({ erro: 'CF_TOKEN não encontrado nas variáveis do Worker.' }), { headers: { ...head, 'Cache-Control': 'no-store' } });
    let corpo;
    try {
      const r = await fetch('https://api.cloudflare.com/client/v4/graphql', {
        method: 'POST',
        headers: { 'Authorization': 'Bearer ' + tk, 'Content-Type': 'application/json' },
        body: JSON.stringify({ query, variables: { conta: ACCOUNT_ID, inicio: inicio.toISOString(), fim: fim.toISOString() } })
      });
      const j = await r.json();
      if (j.errors && j.errors.length) corpo = { erro: j.errors.map(e => e.message).join(' · ') };
      else corpo = { dias, atualizado: fim.toISOString(), ...(j.data.viewer.accounts[0] || {}) };
    } catch (e) {
      corpo = { erro: String(e) };
    }
    const resp = new Response(JSON.stringify(corpo), { headers: corpo.erro ? { ...head, 'Cache-Control': 'no-store' } : head });
    if (!corpo.erro) ctx.waitUntil(cache.put(chave, resp.clone()));
    return resp;
  }
};
