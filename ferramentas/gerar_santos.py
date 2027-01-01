"""Gera as páginas dos santos, a lista santos.html e santos.js do site Ide, anunciai!

Uso: python3 ferramentas/gerar_santos.py [raiz_do_site]

Fonte: santos/fontes/santos.json (um registro por santo; "data" é o dia em que ele entra no site).
Imagem de cada santo: assets/santos/<slug>.jpg
A lista santos.html traz todos, mas só mostra os que têm data até hoje. O quadro da página
inicial lê santos.js e mostra o santo cuja data é a de hoje; "foco" (opcional) é o ponto da
pintura que aparece no quadro, como "center 30%".
"""
import html, json, os, re, sys

RAIZ = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://ideanunciai.com.br"
e = html.escape
santos = json.load(open(os.path.join(RAIZ, "santos", "fontes", "santos.json"), encoding="utf-8"))
# O cabeçalho, o menu e o rodapé vêm de artigos.html, para as páginas ficarem iguais.
modelo = open(os.path.join(RAIZ, "artigos.html"), encoding="utf-8").read()
modelo = modelo.replace(' class="ativo">Artigos', ">Artigos")
modelo = modelo.replace('<a href="/santos.html">Santo do dia', '<a href="/santos.html" class="ativo">Santo do dia', 1)
topo, resto = modelo.split("<title>", 1)
estilo = resto[resto.index('<link rel="preconnect"'):resto.index("  <main ")]
rodape = resto[resto.index("</main>") + len("</main>"):]
estilo = estilo.replace("</style>", """.oracao{margin:2.2em 0 0;padding:26px 28px;background:#f3f6fb;border-radius:18px}
.texto .oracao h2{margin:0 0 .6em}.oracao p{font-style:italic;text-align:left}.oracao p:last-child{margin:0}
.cartao[hidden]{display:none}
</style>""", 1)
S3 = "font-family:'Source Sans 3',sans-serif"


def cabeca(titulo, desc, url, imagem, tipo, extra=""):
    return topo + f"""<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="{tipo}">
<meta property="og:site_name" content="Ide, anunciai!">
<meta property="og:title" content="{e(titulo)}">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/{imagem}">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:url" content="{url}">
<link rel="canonical" href="{url}">
<meta name="twitter:card" content="summary_large_image">
{extra}""" + estilo


def pagina(s):
    url, img = f"{SITE}/santos/{s['slug']}.html", f"assets/santos/{s['slug']}.jpg"
    ld = {"@context": "https://schema.org", "@type": "Article", "headline": s["nome"], "description": s["desc"],
          "image": f"{SITE}/{img}", "datePublished": s["data"] + "T00:00:00-03:00", "inLanguage": "pt-BR",
          "publisher": {"@type": "Organization", "name": "Ide, anunciai!", "url": SITE + "/"}, "mainEntityOfPage": url}
    ld = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    paragrafos = "\n".join(f"<p>{p}</p>" for p in s["texto"])
    oracao = "\n".join(f"<p>{p}</p>" for p in s["oracao"])
    return cabeca(s["titulo"], s["desc"], url, img, "article", f'<script type="application/ld+json">{ld}</script>\n') + f"""  <section style="background:linear-gradient(180deg,#14213d,#0e1830);color:#f3efe8">
    <div style="max-width:1120px;min-height:260px;margin:0 auto;padding:34px 20px 40px;display:flex;flex-direction:column;justify-content:flex-end;gap:12px">
      <div style="display:flex;gap:8px;{S3};font-size:11px;color:#a7b0c4;flex-wrap:wrap">
        <a href="/index.html" style="color:#a7b0c4">Início</a><span>/</span><a href="/santos.html" style="color:#a7b0c4">Santo do dia</a>
      </div>
      <div style="display:flex;gap:8px;flex-wrap:wrap;{S3};font-size:11px;font-weight:600;letter-spacing:0.08em">
        <span style="background:#8a2f2a;color:#fff;padding:5px 12px;border-radius:999px;white-space:nowrap">{e(s["dia"])}</span>
        <span style="background:rgba(255,255,255,0.14);color:#fff;padding:5px 12px;border-radius:999px">{e(s["tipo"])}</span>
      </div>
      <h1 style="margin:0;font-weight:500;font-size:clamp(32px,5vw,50px);line-height:1.05;letter-spacing:-0.01em;max-width:760px;text-wrap:balance;color:#f3efe8">{e(s["nome"])}</h1>
      <p style="margin:0;font-size:19px;line-height:1.45;font-style:italic;color:#c8cfdd;max-width:620px">{e(s["frase"])}</p>
    </div>
  </section>

  <main style="flex:1;max-width:760px;width:100%;margin:0 auto;padding:44px 20px 60px">
    <figure style="margin:0 0 36px"><img src="/{img}" alt="{e(s["legenda"])}" style="display:block;width:100%;max-width:560px;margin:0 auto;border-radius:16px"><figcaption style="max-width:560px;margin:10px auto 0;{S3};font-size:13px;line-height:1.45;color:#5a6478;text-align:center">{e(s["legenda"])}</figcaption></figure>
    <article class="texto">
{paragrafos}
<div class="oracao"><h2>Oração {s["preposicao"]} {e(s["nome"])}</h2>
{oracao}</div>
    </article>
    <a href="/santos.html" style="display:inline-block;margin-top:28px;{S3};font-size:13px;font-weight:600;color:#14213d;border:1.5px solid #14213d;padding:11px 22px;border-radius:999px">← Todos os santos</a>
  </main>""" + rodape


def lista():
    cartoes = "\n".join(f"""      <a class="cartao" hidden data-dia="{s['data']}" href="/santos/{s['slug']}.html">
        <div class="img" role="img" style="width:110px;aspect-ratio:4/5;border-radius:12px;flex-shrink:0;background:#23325a url(/assets/santos/{s['slug']}.jpg) center 20%/cover no-repeat"></div>
        <span style="display:flex;flex-direction:column;gap:5px;min-width:0;flex:1">
          <span style="{S3};font-size:11px;color:#5a6478">{e(s['dia'])} · {e(s['tipo'])}</span>
          <span style="font-size:23px;font-weight:500;line-height:1.15">{e(s['nome'])}</span>
          <span style="font-size:16px;line-height:1.4;font-style:italic;color:#5a6478">{e(s['frase'])}</span>
        </span>
      </a>""" for s in sorted(santos, key=lambda s: s["data"], reverse=True))
    desc = "O santo de cada dia: vida, canonização e oração dos santos já publicados no Ide, anunciai!"
    return cabeca("Santo do dia: vidas dos santos e orações | Ide, anunciai!", desc, SITE + "/santos.html",
                  "assets/ideanunciai-og.jpg", "website") + f"""  <main style="flex:1;max-width:880px;width:100%;margin:0 auto;padding:40px 20px 56px;display:flex;flex-direction:column;gap:22px">
    <div style="display:flex;flex-direction:column;gap:6px">
      <div style="display:flex;gap:8px;{S3};font-size:11px;color:#5a6478"><a href="/index.html" style="color:#5a6478">Início</a><span>/</span><span>Santo do dia</span></div>
      <h1 style="margin:0;font-weight:500;font-size:clamp(30px,4.5vw,40px);line-height:1.1">Santo do dia</h1>
      <p style="margin:0;{S3};font-size:13px;color:#5a6478">Os santos já publicados, do mais recente ao mais antigo</p>
    </div>
    <div id="santos" style="display:flex;flex-direction:column;gap:12px">
{cartoes}
    </div>
    <p id="aviso" hidden style="margin:0;font-size:19px;font-style:italic;color:#5a6478">O Santo do dia começa em 1º de janeiro de 2027.</p>
    <script>
    (function(){{
      var d=new Date(), h=d.getFullYear()+'-'+String(d.getMonth()+1).padStart(2,'0')+'-'+String(d.getDate()).padStart(2,'0');
      document.querySelectorAll('#santos .cartao').forEach(function(c){{ c.hidden = c.dataset.dia > h; }});
      document.getElementById('aviso').hidden = !!document.querySelector('#santos .cartao:not([hidden])');
    }})();
    </script>
  </main>""" + rodape


def gravar(nome, texto):
    open(os.path.join(RAIZ, nome), "w", encoding="utf-8").write(texto)


for s in santos:
    gravar(f"santos/{s['slug']}.html", pagina(s))
gravar("santos.html", lista())
resumo = [{k: s[k] for k in ("data", "slug", "nome", "tipo", "frase", "foco") if k in s} for s in santos]
gravar("santos.js", "// Gerado por ferramentas/gerar_santos.py. Não edite à mão.\nwindow.SANTOS = " + json.dumps(resumo, ensure_ascii=False, indent=1) + ";\n")
print(f"{len(santos)} santo(s) gerado(s)")
