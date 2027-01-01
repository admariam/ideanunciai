"""Gera as páginas de cada reflexão (AAAA-MM-DD.html) do site Ide, anunciai!

Uso: python3 ferramentas/gerar_paginas_dia.py [raiz_do_site] [AAAA-MM-DD ...]

Sem datas, gera uma página para cada entrada de reflexoes.js. Com datas, só para elas.
Cada página é uma cópia de reflexao.html com:
- no cabeçalho: título, descrição, imagem e link do WhatsApp (og:), endereço oficial
  (canonical), dados estruturados (JSON-LD) e window.DIA_FIXO, que diz ao script da
  página qual dia mostrar;
- o título do dia também no modelo da página, no lugar de "Evangelho do dia";
- o texto completo do dia (leituras, Evangelho, reflexão e oração) escrito no próprio
  arquivo, para o Google ler sem precisar rodar o JavaScript. Quando a página abre no
  navegador, esse bloco sai e fica a página normal; se o script falhar, ele volta.
"""
import datetime
import html
import json
import os
import sys

RAIZ = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SO_DATAS = set(sys.argv[2:])
SITE = "https://ideanunciai.com.br"
MESES = ["janeiro", "fevereiro", "março", "abril", "maio", "junho", "julho",
         "agosto", "setembro", "outubro", "novembro", "dezembro"]
DIAS = ["Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado", "Domingo"]
TITULO_MODELO = "<title>Evangelho do dia — Ide, anunciai!</title>"


def ler_reflexoes():
    s = open(os.path.join(RAIZ, "reflexoes.js"), encoding="utf-8").read()
    i = s.index("window.REFLEXOES = [") + len("window.REFLEXOES = ")
    j = s.index("\n];", i) + 2
    return json.loads(s[i:j])


def data_longa(d):
    return f"{DIAS[d.weekday()]}, {d.day} de {MESES[d.month - 1]} de {d.year}"


def titulo_busca(r):
    """Título lido pelo Google e mostrado na aba. O script de reflexao.html (document.title) usa o mesmo modelo."""
    d = datetime.date.fromisoformat(r["data"])
    dia = "1º" if d.day == 1 else d.day
    ref = (r.get("evangelho") or {}).get("ref", "")
    return f'Evangelho do dia {dia} de {MESES[d.month - 1]} de {d.year}' + (f" ({ref})" if ref else "") + f': {r["titulo"]}'


def descricao_busca(r):
    """Descrição lida pelo Google: passagem, festa ou santo do dia (ou o tempo litúrgico) e a frase-síntese."""
    ref = (r.get("evangelho") or {}).get("ref", "")
    memoria = r.get("memoria") or ""
    if "omite-se" in memoria:
        memoria = ""
    dia = memoria or r.get("tempo", "")
    return (f"Evangelho {ref}, com reflexão e oração. " if ref else "") + (f"{dia}. " if dia else "") + r["frase"]


def cabecalho(r):
    a = html.escape
    d = r["data"]
    ano, mes, dia = d.split("-")
    url = f"{SITE}/{d}.html"
    imagem = f'{SITE}/{r.get("imagem") or f"assets/{d}.jpg"}'
    thumb = f"{SITE}/assets/{d}-thumb.jpg"
    ld = {
        "@context": "https://schema.org",
        "@type": "Article",
        "headline": r["titulo"],
        "description": r["frase"],
        "datePublished": f"{d}T00:00:00-03:00",
        "inLanguage": "pt-BR",
        "image": [imagem, thumb],
        "author": {"@type": "Organization", "name": "Ide, anunciai!", "url": f"{SITE}/"},
        "publisher": {"@type": "Organization", "name": "Ide, anunciai!", "url": f"{SITE}/"},
        "mainEntityOfPage": url,
    }
    ld_txt = json.dumps(ld, ensure_ascii=False).replace("</", "<\\/")
    return [
        f'<title>{a(titulo_busca(r))}</title>',
        f'<meta name="description" content="{a(descricao_busca(r))}">',
        f'<link rel="canonical" href="{url}">',
        '<meta property="og:type" content="article">',
        '<meta property="og:site_name" content="Ide, anunciai!">',
        f'<meta property="og:title" content="Meditação Diária do Evangelho · {dia}/{mes}/{ano} · {a(r["titulo"])}">',
        f'<meta property="og:description" content="{a(r["frase"])}">',
        f'<meta property="og:image" content="{thumb}">',
        '<meta property="og:image:width" content="1200">',
        '<meta property="og:image:height" content="675">',
        f'<meta property="og:url" content="{url}">',
        '<meta name="twitter:card" content="summary_large_image">',
        f'<script type="application/ld+json">{ld_txt}</script>',
        # o modelo cru da página ({{ ... }}) nunca aparece; o script da página faz o mesmo ao abrir
        "<style>x-dc{display:none!important}</style>",
        f'<script>window.DIA_FIXO="{d}";</script>',
    ]


def bloco_texto(r):
    a = html.escape
    d = datetime.date.fromisoformat(r["data"])
    ev = r.get("evangelho") or {}
    partes = ['<div id="texto-estatico" style="max-width:760px;margin:0 auto;padding:32px 20px 48px;'
              "font-family:'EB Garamond',Georgia,serif;color:#1b2436;font-size:19px;line-height:1.65\">",
              "<article>"]
    linha = data_longa(d) + " · " + r.get("tempo", "")
    if r.get("memoria"):
        linha += " · " + r["memoria"]
    partes.append(f"<p>{a(linha)}</p>")
    partes.append(f"<h1>{a(r['titulo'])}</h1>")
    partes.append(f"<p><em>{a(r['frase'])}</em></p>")
    if r.get("leituras"):
        partes.append("<h2>Leituras</h2><ul>")
        for l in r["leituras"]:
            partes.append(f"<li>{a(l.get('rotulo', ''))}: {a(l.get('ref', ''))}</li>")
        partes.append("</ul>")
    partes.append("<h2>Evangelho</h2>")
    if ev.get("titulo") or ev.get("ref"):
        partes.append(f"<p><strong>{a(ev.get('titulo', ''))} ({a(ev.get('ref', ''))})</strong></p>")
    for p in str(ev.get("texto", "")).split("\n\n"):
        if p.strip():
            partes.append(f"<p>{a(p.strip())}</p>")
    partes.append("<h2>Vamos refletir o Santo Evangelho</h2>")
    for p in r.get("reflexao", []):
        partes.append(f"<p>{a(p)}</p>")
    partes.append("<h2>Oremos</h2>")
    for p in r.get("oracao", []):
        partes.append(f"<p>{a(p)}</p>")
    partes.append("<p>Amém.</p>")
    partes.append("</article>")
    partes.append('<nav><a href="/">Início</a> · <a href="/todas.html">Todas as reflexões</a> · '
                  '<a href="/santos.html">Santo do dia</a> · <a href="/terco.html">Reze o Terço</a> · <a href="/artigos.html">Artigos</a></nav>')
    partes.append("</div>")
    # Esconde o bloco assim que o navegador o lê e o remove quando a página montada aparece.
    # Se em 6 segundos a página não montar (script bloqueado, por exemplo), o texto volta.
    partes.append("<script>(function(){var e=document.getElementById('texto-estatico');if(!e)return;e.hidden=true;"
                  "var t=setInterval(function(){if(document.getElementById('dc-root')){clearInterval(t);clearTimeout(f);e.remove();}},50);"
                  "var f=setTimeout(function(){clearInterval(t);if(!document.getElementById('dc-root'))e.hidden=false;},6000);})();</script>")
    return partes


def pagina(modelo, r):
    # Linhas marcadas com data-so-reflexao (o "não indexar" e o título da página Evangelho do dia)
    # valem só para reflexao.html e não vão para as páginas dos dias.
    linhas = [l for l in modelo.split("\n") if "data-so-reflexao" not in l]
    assert linhas[1] in ("<html>", '<html lang="pt-BR">') and linhas[2] == "<head>", "reflexao.html mudou de formato"
    fim_xdc = linhas.index("</x-dc>")
    corpo = linhas[3:fim_xdc + 1]
    inicio = [linhas[0], '<html lang="pt-BR">', linhas[2]]
    if corpo and corpo[0].startswith("<meta charset"):  # o charset tem de vir antes de tudo no cabeçalho
        inicio.append(corpo.pop(0))
    titulo_dia = f'<title>{html.escape(titulo_busca(r))}</title>'
    corpo = [titulo_dia if l == TITULO_MODELO else l for l in corpo]
    return "\n".join(inicio + cabecalho(r) + corpo + bloco_texto(r) + linhas[fim_xdc + 1:])


modelo = open(os.path.join(RAIZ, "reflexao.html"), encoding="utf-8").read()
assert TITULO_MODELO in modelo, "reflexao.html mudou de formato"
feitas = mudaram = 0
for r in ler_reflexoes():
    if SO_DATAS and r["data"] not in SO_DATAS:
        continue
    caminho = os.path.join(RAIZ, f'{r["data"]}.html')
    novo = pagina(modelo, r)
    antigo = open(caminho, encoding="utf-8").read() if os.path.exists(caminho) else ""
    feitas += 1
    if novo != antigo:
        open(caminho, "w", encoding="utf-8").write(novo)
        mudaram += 1
print(f"{feitas} página(s) de reflexão conferida(s), {mudaram} alterada(s)")
