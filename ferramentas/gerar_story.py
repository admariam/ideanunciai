"""Gera a arte de Stories/Status (assets/AAAA-MM-DD-story.jpg, 1080x1920) de cada dia.

Uso: python3 ferramentas/gerar_story.py AAAA-MM-DD[=deslocamento] ... [--imagens PASTA]

Os textos vêm de reflexoes.js. Quando o dia tem festa, solenidade, memória ou comemoração
(campo "memoria"), ela aparece abaixo da data; quando não tem, ou quando a celebração é
omitida ("Hoje, omite-se..."), a arte sai sem essa linha.

A imagem é assets/AAAA-MM-DD.jpg, ou o arquivo AAAA-MM-DD.* da pasta dada em --imagens (o
original, com mais definição). O deslocamento, em pixels, move o enquadramento quando o
centro corta alguém: 2026-12-10=200 mostra mais o lado esquerdo; valores negativos, o direito.

Precisa de Pillow, playwright e do Google Chrome (ou do Chromium do playwright).
"""
import argparse
import base64
import glob
import html
import io
import json
import os

from PIL import Image
from playwright.sync_api import sync_playwright

AQUI = os.path.dirname(os.path.abspath(__file__))
RAIZ = os.path.dirname(AQUI)
ALTURA = 1250  # altura da pintura no topo da arte


def ler_reflexoes():
    s = open(os.path.join(RAIZ, "reflexoes.js"), encoding="utf-8").read()
    i = s.index("window.REFLEXOES = [") + len("window.REFLEXOES = ")
    j = s.index("\n];", i) + 2
    return {r["data"]: r for r in json.loads(s[i:j])}


def festa(r):
    m = (r.get("memoria") or "").strip()
    return "" if "omite-se" in m.lower() else m


def b64(dados):
    return base64.b64encode(dados).decode()


def fonte(nome):
    with open(os.path.join(AQUI, "fontes", nome), "rb") as f:
        return f"url(data:font/woff2;base64,{b64(f.read())})"


def pagina(r, caminho, desloc):
    a = html.escape
    im = Image.open(caminho).convert("RGB")
    im = im.resize((round(im.width * ALTURA / im.height), ALTURA), Image.LANCZOS)
    folga = max(0, (im.width - 1080) / 2)
    x = round(-(im.width - 1080) / 2 + max(-folga, min(folga, desloc)))
    buf = io.BytesIO()
    im.save(buf, "JPEG", quality=95)
    ano, mes, dia = r["data"].split("-")
    linha_festa = f'<div class="fe">{a(festa(r))}</div>' if festa(r) else ""
    return f"""<!DOCTYPE html><html lang="pt-BR"><head><meta charset="utf-8"><style>
@font-face{{font-family:G;src:{fonte('gelasio-latin-400-normal.woff2')}}}
@font-face{{font-family:G;font-style:italic;src:{fonte('gelasio-latin-400-italic.woff2')}}}
@font-face{{font-family:A;font-weight:700;src:{fonte('arimo-latin-700-normal.woff2')}}}
*{{margin:0;padding:0}} body{{width:1080px;height:1920px;background:#13213c;position:relative;overflow:hidden}}
.img{{position:absolute;top:0;left:0;width:1080px;height:{ALTURA}px;background:url(data:image/jpeg;base64,{b64(buf.getvalue())}) {x}px top no-repeat}}
.fade{{position:absolute;top:0;left:0;width:1080px;height:1260px;background:linear-gradient(to bottom,rgba(19,33,60,.55) 0,rgba(19,33,60,0) 22%,rgba(19,33,60,0) 62%,rgba(19,33,60,.85) 88%,#13213c 100%)}}
.top{{position:absolute;top:108px;width:100%;text-align:center;font:44px G;color:#f7f2ea;text-shadow:0 2px 12px rgba(0,0,0,.5)}}
.box{{position:absolute;top:1222px;left:90px;right:90px;text-align:center}}
.lab{{font:700 30px A;letter-spacing:.2em;color:#e8b5b0;margin-right:-.2em}}
.dt{{font:700 32px A;color:#d5def0;margin-top:30px}}
.fe{{font:40px/1.25 G;color:#e8b5b0;margin-top:24px;text-wrap:balance}}
.ti{{font:92px/1.08 G;color:#f7f2ea;margin-top:42px}}
.fr{{font:italic 38px/1.35 G;color:#d5def2;margin-top:70px}}
.fe~.ti{{margin-top:32px}} .fe~.fr{{margin-top:48px}}
</style></head><body><div class="img"></div><div class="fade"></div>
<div class="top">Ide, anunciai!</div>
<div class="box"><div class="lab">MEDITAÇÃO DIÁRIA DO EVANGELHO</div>
<div class="dt">{dia}/{mes}/{ano} &nbsp;·&nbsp; {a(r['evangelho']['ref'])}</div>{linha_festa}
<div class="ti">{a(r['titulo'])}</div><div class="fr">{a(r['frase'])}</div></div></body></html>"""


# Texto comprido: diminui só o título, aos poucos, até sobrar margem embaixo.
AJUSTE = """() => { const b = document.querySelector('.box'), t = document.querySelector('.ti'); let n = 92;
  while (b.getBoundingClientRect().bottom > 1850 && n > 60) t.style.fontSize = (n -= 2) + 'px';
  return [n, Math.round(b.getBoundingClientRect().bottom)]; }"""


def main():
    p = argparse.ArgumentParser()
    p.add_argument("dias", nargs="+")
    p.add_argument("--imagens")
    p.add_argument("--saida", default=os.path.join(RAIZ, "assets"))
    o = p.parse_args()
    dados = ler_reflexoes()
    with sync_playwright() as pw:
        chrome = "/usr/bin/google-chrome"
        nav = pw.chromium.launch(**({"executable_path": chrome} if os.path.exists(chrome) else {}))
        pg = nav.new_page(viewport={"width": 1080, "height": 1920})
        for item in o.dias:
            d, _, desloc = item.partition("=")
            achadas = sorted(glob.glob(os.path.join(o.imagens, d + ".*"))) if o.imagens else []
            origem = achadas[0] if achadas else os.path.join(RAIZ, "assets", d + ".jpg")
            pg.set_content(pagina(dados[d], origem, float(desloc or 0)))
            pg.evaluate("document.fonts.ready")
            corpo, fim = pg.evaluate(AJUSTE)
            foto = Image.open(io.BytesIO(pg.screenshot())).convert("RGB")
            foto.save(os.path.join(o.saida, d + "-story.jpg"), "JPEG", quality=85, optimize=True)
            print(f"{d}: festa={festa(dados[d]) or 'não tem'}; título {corpo}px; texto termina em {fim}px"
                  + ("  ATENÇÃO: passou da margem" if fim > 1850 else ""))
        nav.close()


main()
