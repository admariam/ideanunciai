"""Gera sitemap.xml do site Ide, anunciai!

Uso: python3 ferramentas/gerar_sitemap.py [raiz_do_site]

Entram no sitemap:
- as páginas fixas que devem ser indexadas (início, todas as reflexões, terço, artigos);
- as páginas das reflexões (AAAA-MM-DD.html) com data até hoje, no horário de Brasília;
- as páginas dos santos (santos/fontes/santos.json) com data até hoje;
- os artigos de artigos/fontes/*.md com data até hoje.

As reflexões de dias futuros ficam de fora até chegar o dia. A tarefa automática
.github/workflows/sitemap.yml roda este script toda madrugada.
"""
import datetime
import json
import os
import re
import sys
from zoneinfo import ZoneInfo

RAIZ = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://ideanunciai.com.br"
HOJE = datetime.datetime.now(ZoneInfo("America/Sao_Paulo")).date()

urls = []  # (endereço, última modificação ou None)

for pagina in ("", "todas.html", "terco.html", "artigos.html"):
    urls.append((f"{SITE}/{pagina}", HOJE.isoformat()))

for nome in sorted(os.listdir(RAIZ)):
    m = re.fullmatch(r"(\d{4}-\d{2}-\d{2})\.html", nome)
    if m and datetime.date.fromisoformat(m.group(1)) <= HOJE:
        urls.append((f"{SITE}/{nome}", m.group(1)))

santos = json.load(open(os.path.join(RAIZ, "santos", "fontes", "santos.json"), encoding="utf-8"))
if any(datetime.date.fromisoformat(s["data"]) <= HOJE for s in santos):
    urls.append((f"{SITE}/santos.html", HOJE.isoformat()))
for s in santos:
    if datetime.date.fromisoformat(s["data"]) <= HOJE:
        urls.append((f"{SITE}/santos/{s['slug']}.html", s["data"]))

fontes = os.path.join(RAIZ, "artigos", "fontes")
for nome in sorted(os.listdir(fontes)):
    if not nome.endswith(".md"):
        continue
    slug = nome[:-3]
    if not os.path.exists(os.path.join(RAIZ, "artigos", slug + ".html")):
        continue
    texto = open(os.path.join(fontes, nome), encoding="utf-8").read()
    m = re.search(r"^data:\s*(\d{4}-\d{2}-\d{2})", texto, re.M)
    data = m.group(1) if m else None
    if data and datetime.date.fromisoformat(data) > HOJE:
        continue
    urls.append((f"{SITE}/artigos/{slug}.html", data))

linhas = ['<?xml version="1.0" encoding="UTF-8"?>',
          '<urlset xmlns="http://www.sitemaps.org/schemas/sitemap/0.9">']
for loc, lastmod in urls:
    linhas.append("  <url>")
    linhas.append(f"    <loc>{loc}</loc>")
    if lastmod:
        linhas.append(f"    <lastmod>{lastmod}</lastmod>")
    linhas.append("  </url>")
linhas.append("</urlset>")

novo = "\n".join(linhas) + "\n"
caminho = os.path.join(RAIZ, "sitemap.xml")
antigo = open(caminho, encoding="utf-8").read() if os.path.exists(caminho) else ""
if novo != antigo:
    open(caminho, "w", encoding="utf-8").write(novo)
print(f"{len(urls)} endereço(s) no sitemap ({HOJE.isoformat()})" + ("" if novo != antigo else ", sem mudança"))
