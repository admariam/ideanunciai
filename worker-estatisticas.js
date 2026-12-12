// Cole este código no Worker da Cloudflare (Workers & Pages → Create → Worker → Edit code).
// Depois, em Settings → Variables and Secrets, crie a variável secreta CF_TOKEN com o seu token.
//
// A Cloudflare passa a usar amostragem quando a consulta cobre um período longo: os números vêm
// arredondados de 10 em 10 e somem origens, países e dias com pouca visita. Em 30 dias isso já
// acontecia sempre, e em 12/12/2026 começou a acontecer também no total dos 7 dias.
// Por isso o período é dividido em janelas de 1 dia (a de 24h nunca veio amostrada),
// consultadas juntas e somadas aqui. São até 31 consultas, dentro do limite do plano gratuito.
const ACCOUNT_ID = 'c60477c6fbbd29f65c2e8f2abae469b5';
const HOST = 'ideanunciai.com.br';
const JANELA_DIAS = 1;
const LIMITES = { pagina: 40, origem: 15, pais: 10, aparelho: 5 };

const f = `{datetime_geq: $inicio, datetime_leq: $fim, requestHost: "${HOST}"}`;
const QUERY = `query($conta: String!, $inicio: Time!, $fim: Time!) { viewer { accounts(filter: {accountTag: $conta}) {
  total: rumPageloadEventsAdaptiveGroups(limit: 1, filter: ${f}) { count sum { visits } }
  dia: rumPageloadEventsAdaptiveGroups(limit: 100, filter: ${f}, orderBy: [date_ASC]) { count sum { visits } dimensions { date } }
  pagina: rumPageloadEventsAdaptiveGroups(limit: 200, filter: ${f}, orderBy: [count_DESC]) { count dimensions { requestPath } }
  origem: rumPageloadEventsAdaptiveGroups(limit: 50, filter: ${f}, orderBy: [count_DESC]) { count dimensions { refererHost } }
  pais: rumPageloadEventsAdaptiveGroups(limit: 50, filter: ${f}, orderBy: [count_DESC]) { count dimensions { countryName } }
  aparelho: rumPageloadEventsAdaptiveGroups(limit: 10, filter: ${f}, orderBy: [count_DESC]) { count dimensions { deviceType } }
} } }`;

// Junta as listas das várias janelas, somando count (e visits, quando houver) pela dimensão.
function juntar(listas, chave) {
  const m = new Map();
  for (const lista of listas) for (const x of lista || []) {
    const k = x.dimensions ? x.dimensions[chave] : '';
    const a = m.get(k) || { count: 0, sum: { visits: 0 }, dimensions: x.dimensions };
    a.count += x.count || 0;
    a.sum.visits += (x.sum && x.sum.visits) || 0;
    m.set(k, a);
  }
  return [...m.values()];
}

export default {
  async fetch(req, env, ctx) {
    const head = { 'Access-Control-Allow-Origin': '*', 'Content-Type': 'application/json; charset=utf-8', 'Cache-Control': 'max-age=300' };
    if (req.method === 'OPTIONS') return new Response(null, { headers: head });
    const url = new URL(req.url);
    const dias = Math.min(31, Math.max(1, parseInt(url.searchParams.get('dias') || '7', 10) || 7));
    const cache = caches.default, chave = new Request(url.origin + '/?dias=' + dias + '&v=3');
    const salvo = await cache.match(chave);
    if (salvo) return salvo;

    const tk = String(env.CF_TOKEN || '').replace(/[^A-Za-z0-9_\-]/g, '');
    if (!tk) return new Response(JSON.stringify({ erro: 'CF_TOKEN não encontrado nas variáveis do Worker.' }), { headers: { ...head, 'Cache-Control': 'no-store' } });

    const fim = new Date(), inicio = new Date(fim.getTime() - dias * 86400000);
    const janelas = [];
    for (let a = inicio.getTime(); a < fim.getTime(); a += JANELA_DIAS * 86400000) {
      const b = Math.min(fim.getTime(), a + JANELA_DIAS * 86400000);
      janelas.push([new Date(a).toISOString(), new Date(b - (b < fim.getTime() ? 1000 : 0)).toISOString()]);
    }

    let corpo;
    try {
      const partes = await Promise.all(janelas.map(async ([i, e]) => {
        const r = await fetch('https://api.cloudflare.com/client/v4/graphql', {
          method: 'POST',
          headers: { 'Authorization': 'Bearer ' + tk, 'Content-Type': 'application/json' },
          body: JSON.stringify({ query: QUERY, variables: { conta: ACCOUNT_ID, inicio: i, fim: e } })
        });
        const j = await r.json();
        if (j.errors && j.errors.length) throw new Error(j.errors.map(x => x.message).join(' · '));
        return (j.data && j.data.viewer.accounts[0]) || {};
      }));

      const total = partes.reduce((t, p) => {
        const x = (p.total && p.total[0]) || {};
        t.count += x.count || 0; t.sum.visits += (x.sum && x.sum.visits) || 0; return t;
      }, { count: 0, sum: { visits: 0 } });
      const porCount = (lista, n) => lista.sort((a, b) => b.count - a.count).slice(0, n).map(({ count, dimensions }) => ({ count, dimensions }));

      corpo = {
        dias, atualizado: fim.toISOString(), janelas: janelas.length,
        total: [total],
        dia: juntar(partes.map(p => p.dia), 'date').sort((a, b) => a.dimensions.date < b.dimensions.date ? -1 : 1),
        pagina: porCount(juntar(partes.map(p => p.pagina), 'requestPath'), LIMITES.pagina),
        origem: porCount(juntar(partes.map(p => p.origem), 'refererHost'), LIMITES.origem),
        pais: porCount(juntar(partes.map(p => p.pais), 'countryName'), LIMITES.pais),
        aparelho: porCount(juntar(partes.map(p => p.aparelho), 'deviceType'), LIMITES.aparelho)
      };
    } catch (e) {
      corpo = { erro: String(e && e.message || e) };
    }
    const resp = new Response(JSON.stringify(corpo), { headers: corpo.erro ? { ...head, 'Cache-Control': 'no-store' } : head });
    if (!corpo.erro) ctx.waitUntil(cache.put(chave, resp.clone()));
    return resp;
  }
};
