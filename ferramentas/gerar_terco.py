"""Gera a página "Reze o Terço" (terco.html) e terco.js do site Ide, anunciai!

Uso: python3 ferramentas/gerar_terco.py [raiz_do_site]

- terco.html traz os quatro terços escritos no HTML; o script da página mostra o do dia e lê
  as orações em voz alta. Na tela as orações repetidas aparecem abreviadas ("10 Ave-Marias.")
  e, no áudio, por extenso, como na Coroinha das meditações.
- terco.js é o resumo usado pelo quadro "Terço do dia" da página inicial.

O cabeçalho, o menu e o rodapé vêm de artigos.html: rode artigos/gerar_artigos.py antes, se o
menu mudar. Mistérios, passagens e dias da semana: vatican.va/special/rosary (edição em português).
"""
import html
import json
import os
import sys

RAIZ = sys.argv[1] if len(sys.argv) > 1 else os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
SITE = "https://ideanunciai.com.br"
e = html.escape
S3 = "font-family:'Source Sans 3',sans-serif"

# (mistério, versículo, referência do versículo, passagem inteira); a passagem inteira e a página do
# Vaticano ficam só aqui, como registro da fonte: não aparecem no site
TERCOS = {
    "gozosos": ("Mistérios Gozosos", "Mistério Gozoso", "misteri_gaudiosi_po.html", [
        ("Anunciação a Maria", "No sexto mês, o anjo Gabriel foi enviado por Deus a uma cidade da Galileia, chamada Nazaré.", "Lc 1,26", "Lc 1,26-27"),
        ("Visitação de Nossa Senhora a sua prima Isabel", "Bendita és tu entre as mulheres e bendito é o fruto do teu ventre.", "Lc 1,42", "Lc 1,39-42"),
        ("Nascimento de Jesus", "E deu à luz seu filho primogênito, e, envolvendo-o em faixas, reclinou-o num presépio.", "Lc 2,7", "Lc 2,1-7"),
        ("Apresentação do Menino Jesus no Templo", "Todo primogênito do sexo masculino será consagrado ao Senhor.", "Lc 2,23", "Lc 2,21-24"),
        ("Perda e encontro do Menino Jesus no Templo", "Três dias depois o acharam no templo, sentado no meio dos doutores, ouvindo-os e interrogando-os.", "Lc 2,46", "Lc 2,41-47"),
    ]),
    "luminosos": ("Mistérios Luminosos", "Mistério Luminoso", "misteri_luminosi_po.html", [
        ("Batismo de Jesus no rio Jordão", "Depois que Jesus foi batizado, saiu logo da água.", "Mt 3,16", "Mt 3,16-17"),
        ("Autorrevelação de Jesus nas Bodas de Caná", "Fazei o que ele vos disser.", "Jo 2,5", "Jo 2,1-5"),
        ("Anúncio do Reino de Deus", "Completou-se o tempo e o Reino de Deus está próximo; fazei penitência e crede no Evangelho.", "Mc 1,15", "Mc 1,15"),
        ("Transfiguração de Jesus", "Seu rosto brilhou como o sol, suas vestes tornaram-se resplandecentes de brancura.", "Mt 17,2", "Mt 17,1-2"),
        ("Instituição da Eucaristia", "Tomai e comei, isto é meu corpo.", "Mt 26,26", "Mt 26,26"),
    ]),
    "dolorosos": ("Mistérios Dolorosos", "Mistério Doloroso", "misteri_dolorosi_po.html", [
        ("Agonia de Jesus no Horto", "Minha alma está triste até a morte.", "Mt 26,38", "Mt 26,36-39"),
        ("Flagelação de Jesus", "Então lhes soltou Barrabás; mas a Jesus mandou açoitar, e o entregou para ser crucificado.", "Mt 27,26", "Mt 27,26"),
        ("Coroação de Espinhos", "Salve, rei dos judeus!", "Mt 27,29", "Mt 27,27-29"),
        ("Jesus carregando a cruz no caminho do Calvário", "Obrigaram-no a que lhe levasse a cruz.", "Mc 15,21, sobre Simão de Cirene", "Mc 15,21-22"),
        ("Crucifixão e morte de Jesus", "Pai, nas tuas mãos entrego o meu espírito.", "Lc 23,46", "Lc 23,33-46"),
    ]),
    "gloriosos": ("Mistérios Gloriosos", "Mistério Glorioso", "misteri_gloriosi_po.html", [
        ("Ressurreição de Jesus", "Por que buscais entre os mortos aquele que está vivo? Não está aqui, mas ressuscitou.", "Lc 24,5-6", "Lc 24,1-6"),
        ("Ascensão de Jesus ao Céu", "Depois que o Senhor Jesus lhes falou, foi levado ao céu e está sentado à direita de Deus.", "Mc 16,19", "Mc 16,19"),
        ("Vinda do Espírito Santo sobre os Apóstolos", "Ficaram todos cheios do Espírito Santo.", "At 2,4", "At 2,1-4"),
        ("Assunção de Maria", "Por isto, desde agora, me proclamarão bem-aventurada todas as gerações.", "Lc 1,48", "Lc 1,48-49"),
        ("Coroação de Maria no Céu", "Apareceu em seguida um grande sinal no céu: uma Mulher revestida do sol.", "Ap 12,1", "Ap 12,1"),
    ]),
}
# domingo = 0, como no Date.getDay() do JavaScript
DIAS = [("Domingo", "domingo", "gloriosos"), ("Segunda", "segunda", "gozosos"), ("Terça", "terca", "dolorosos"),
        ("Quarta", "quarta", "gloriosos"), ("Quinta", "quinta", "luminosos"), ("Sexta", "sexta", "dolorosos"),
        ("Sábado", "sabado", "gozosos")]
QUANDO = {"gozosos": "Segunda-feira e sábado", "luminosos": "Quinta-feira", "dolorosos": "Terça-feira e sexta-feira",
          "gloriosos": "Quarta-feira e domingo"}
# Texto do quadro "Terço do dia" da página inicial
CONTEMPLA = {
    "gozosos": "Hoje contemplamos a alegria de Maria, que acolheu o anúncio do anjo e trouxe ao mundo o Filho de Deus. Com ela visitamos a casa de Isabel, chegamos a Belém e seguimos Jesus até o Templo, onde Maria e José o reencontram depois de três dias.",
    "luminosos": "Hoje contemplamos a vida pública de Jesus, que o Pai apresenta como seu Filho no batismo do Jordão. Ele anuncia o Reino, mostra a sua glória em Caná e no monte da Transfiguração e, na última ceia, nos deixa a Eucaristia para permanecer conosco.",
    "dolorosos": "Hoje contemplamos a Paixão do Senhor, que no Horto aceitou a vontade do Pai e por nós suportou os açoites e a coroa de espinhos. Acompanhamos Jesus no caminho do Calvário e ficamos com Maria ao pé da cruz, onde Ele entrega a vida para nos salvar.",
    "gloriosos": "Hoje contemplamos a vitória de Jesus, que ressuscitou e subiu ao Céu, de onde enviou o Espírito Santo à sua Igreja. Em Maria, elevada ao Céu em corpo e alma e coroada Rainha, vemos a glória que Deus prepara para os que lhe são fiéis.",
}
# Pintura do quadro: assets/terco/<terço>.jpg (800x960); a legenda descreve a imagem para quem não a vê.
# Domínio público: Batismo (Juan Sánchez Cotán), Agonia no Horto (David Teniers, o Velho)
# e Aparição de Cristo a Maria Madalena (Alexander Ivanov); reproduções do Wikimedia Commons, via github.com/aldrinzigmundv/mariam
LEGENDA = {"gozosos": "O anjo Gabriel anuncia a Maria", "luminosos": "O Batismo de Jesus, de Juan Sánchez Cotán",
           "dolorosos": "Jesus em oração no Horto, de David Teniers", "gloriosos": "Jesus ressuscitado, de Alexander Ivanov"}
ORDINAL = ["Primeiro", "Segundo", "Terceiro", "Quarto", "Quinto"]

SINAL = "Pelo sinal da Santa Cruz, (†) livrai-nos, Deus, nosso Senhor, (†) dos nossos inimigos! (†)\nEm nome do Pai, e do Filho e do Espírito Santo. Amém."
OFERECIMENTO = ["Divino Jesus, eu vos ofereço este terço, que vou rezar, contemplando os mistérios de nossa redenção. "
                "Concedei-me, pela intercessão de Maria, vossa Mãe Santíssima, a quem me dirijo, as virtudes que me são necessárias "
                "para bem rezá-lo e a graça de ganhar as indulgências anexas a esta santa devoção."]
SALVE = ["Salve, Rainha, Mãe de misericórdia, vida, doçura e esperança nossa, salve!",
         "A vós bradamos, os degredados filhos de Eva; a vós suspiramos, gemendo e chorando neste vale de lágrimas.",
         "Eia, pois, advogada nossa, esses vossos olhos misericordiosos a nós volvei; e depois deste desterro mostrai-nos Jesus, bendito fruto do vosso ventre,",
         "ó clemente, ó piedosa, ó doce sempre Virgem Maria.",
         "V. Rogai por nós, Santa Mãe de Deus,", "R. para que sejamos dignos das promessas de Cristo. Amém."]
FIM = "Em nome do Pai, e do Filho e do Espírito Santo. Amém."

# Orações por extenso, lidas no áudio (mesmos textos da página das meditações)
EXTENSO = {
    "ave": ["Ave Maria, cheia de graça, o Senhor é convosco, bendita sois vós entre as mulheres e bendito é o fruto do vosso ventre, Jesus.",
            "Santa Maria, Mãe de Deus, rogai por nós pecadores, agora e na hora da nossa morte. Amém."],
    "pai": ["Pai nosso, que estais nos céus, santificado seja o vosso nome; venha a nós o vosso reino, seja feita a vossa vontade, assim na terra como no céu.",
            "O pão nosso de cada dia nos dai hoje; perdoai-nos as nossas ofensas, assim como nós perdoamos a quem nos tem ofendido; e não nos deixeis cair em tentação, mas livrai-nos do mal. Amém."],
    "creio": ["Creio em Deus Pai todo-poderoso, criador do céu e da terra;",
              "e em Jesus Cristo, seu único Filho, nosso Senhor; que foi concebido pelo poder do Espírito Santo; nasceu da Virgem Maria,",
              "padeceu sob Pôncio Pilatos, foi crucificado, morto e sepultado; desceu à mansão dos mortos; ressuscitou ao terceiro dia;",
              "subiu aos céus, está sentado à direita de Deus Pai todo-poderoso, donde há de vir a julgar os vivos e os mortos.",
              "Creio no Espírito Santo, na santa Igreja católica, na comunhão dos santos, na remissão dos pecados, na ressurreição da carne, na vida eterna. Amém."],
    "gloria": ["Glória ao Pai e ao Filho e ao Espírito Santo.", "Como era no princípio, agora e sempre. Amém."],
    "jesus": ["Ó meu Jesus, perdoai-nos, livrai-nos do fogo do inferno;", "levai as almas todas para o céu e socorrei principalmente as que mais precisarem."],
}


def verso(linhas):
    return '<p class="verso">' + "<br>".join(e(l) for l in linhas) + "</p>"


def rezar(*itens):
    """Orações abreviadas: (chave em EXTENSO, quantas vezes, texto na tela)."""
    return '<p class="abrev">' + "".join(f'<span data-oracao="{k}" data-vezes="{n}">{e(t)}</span>' for k, n, t in itens) + "</p>"


def misterios(chave):
    nome, singular, _, lista = TERCOS[chave]
    partes = [f'<section class="terco" id="t-{chave}" data-terco="{chave}">',
              f'<div class="cab"><span class="quando">{QUANDO[chave]}</span><h2>{nome}</h2></div>']
    for i, (titulo, texto, ref, passagem) in enumerate(lista):
        partes.append(f'<div class="bloco" data-rotulo="{i + 1}º mistério"><div class="kicker" data-voz="{ORDINAL[i]} {singular}.">{i + 1}º {singular}</div>'
                      f'<h3 data-voz="{e(titulo)}.">{e(titulo)}</h3>'
                      f'<blockquote><span data-voz="{e(texto)}">“{e(texto)}”</span><cite>{e(ref)}</cite></blockquote>'
                      + rezar(("pai", 1, "Pai-nosso."), ("ave", 10, "10 Ave-Marias."), ("gloria", 1, "Glória ao Pai."), ("jesus", 1, "Ó meu Jesus.")) + "</div>")
    partes.append('</section>')
    return "\n".join(partes)


CSS = """
.dias{display:grid;grid-template-columns:repeat(7,1fr);gap:8px;font-family:'Source Sans 3',sans-serif}
.dias button{font:inherit;display:flex;flex-direction:column;gap:2px;align-items:center;padding:10px 4px;border:1px solid #c9d3e3;border-radius:14px;background:#fff;color:#14213d;cursor:pointer;min-width:0}
.dias b{font-size:13px;font-weight:600}.dias span{font-size:11px;color:#5a6478}
.dias button:hover{border-color:#14213d}.dias button[aria-pressed=true]{background:#14213d;border-color:#14213d;color:#fff}.dias button[aria-pressed=true] span{color:#c8cfdd}
.bt{font-family:'Source Sans 3',sans-serif;font-size:13px;font-weight:600;padding:11px 18px;border-radius:999px;cursor:pointer;border:1px solid #14213d;background:#14213d;color:#fff}
.bt:hover{background:#23325a}.bt.claro{background:#fff;color:#14213d;border-color:#c9d3e3}
.faixa{width:100%;accent-color:#14213d;cursor:pointer;margin:0}
.onde{font-family:'Source Sans 3',sans-serif;font-size:13px;color:#5a6478;min-height:1.4em}
.reza{display:flex;flex-direction:column;gap:30px;text-align:center}
.reza h2{margin:0;font-weight:500;font-size:clamp(28px,4.6vw,38px);line-height:1.1}
.reza h3{margin:0;font-weight:500;font-size:25px;line-height:1.2;text-wrap:balance;color:#14213d}
.reza h4{margin:0 0 10px;font-size:20px;font-weight:600;color:#14213d}
.terco{display:flex;flex-direction:column;gap:22px}.js .terco:not(.ativo){display:none}
.cab{display:flex;flex-direction:column;gap:6px;padding-top:26px;border-top:1px solid #e3e8f0}
.quando,.kicker{font-family:'Source Sans 3',sans-serif;font-size:12px;font-weight:600;letter-spacing:.08em;color:#8a2f2a}
.bloco{padding:20px 18px;border-radius:18px;transition:background .3s;scroll-margin:20px}.bloco.lendo{background:#f3f6fb}
.bloco .kicker{margin-bottom:6px}
.centro{margin:0;white-space:pre-line;font-size:19px;line-height:1.5;font-weight:600;color:#14213d}
.verso{margin:0;font-size:19px;line-height:1.55;font-style:italic;color:#23325a;text-wrap:pretty}.verso+.verso{margin-top:10px}
.reza blockquote{margin:12px auto 14px;max-width:560px;font-size:19px;line-height:1.5;font-style:italic;color:#23325a;text-wrap:pretty}
.reza cite{display:block;margin-top:4px;font-family:'Source Sans 3',sans-serif;font-style:normal;font-size:13px;color:#5a6478}
.abrev{margin:0;display:flex;flex-direction:column;gap:3px;font-size:19px;line-height:1.45;font-style:italic;font-weight:600;color:#14213d}
.abrev .agora{color:#8a2f2a}
@media (max-width:640px){.dias{grid-template-columns:repeat(4,1fr)}}
"""

JS = r"""
(function(){
  var D=window.TERCO, X=__EXTENSO__, raiz=document.getElementById('terco'), S=window.speechSynthesis;
  var $=function(s,p){return (p||document).querySelector(s)}, $$=function(s,p){return [].slice.call((p||document).querySelectorAll(s))};
  raiz.classList.add('js');
  var hoje=new Date().getDay(), dia=D.dias.findIndex(function(d){return '#'+d.id===location.hash}); if(dia<0) dia=hoje;
  var fila=[], idx=0, estado='parado', vez=0, trava=null, tempo;
  var NOMES={pai:'Pai-nosso',ave:'Ave-Maria',creio:'Creio',gloria:'Glória',jesus:'Ó meu Jesus'};

  // Uma parte da fila é uma frase curta: textos longos travam a voz em alguns celulares.
  function montar(){
    fila=[];
    $$('.bloco').forEach(function(b){
      var t=b.closest('.terco'); if(t&&!t.classList.contains('ativo')) return;
      $$('[data-voz],[data-oracao]',b).forEach(function(n){
        if(n.dataset.voz!==undefined){ (n.dataset.voz||n.innerText).split('\n').forEach(function(l){
          l=l.replace(/\([^)]*\)/g,'').replace(/^[VR]\. /,'').replace(/\s+/g,' ').replace(/ ([,!.])/g,'$1').trim(); (l.length>200?l.split(/(?<=\.) /):[l]).forEach(function(q){ if(q) fila.push({t:q,b:b,r:b.dataset.rotulo}); }); }); return; }
        var k=n.dataset.oracao, v=+n.dataset.vezes;
        for(var i=1;i<=v;i++) X[k].forEach(function(l){ fila.push({t:l,b:b,n:n,r:b.dataset.rotulo+' · '+NOMES[k]+(v>1?' '+i+' de '+v:'')}); });
      });
    });
    $('#faixa').max=Math.max(0,fila.length-1);
  }
  function pintar(rolar){
    var p=fila[idx], on=estado!=='parado';
    $('#ouvir').textContent=estado==='lendo'?'❚❚ Pausar':estado==='pausado'?'▶ Continuar':'▶ Rezar com o áudio';
    $('#parar').hidden=!on; $('#faixa').value=idx;
    $('#onde').textContent=(on||idx>0)&&p?p.r:'';
    $$('.lendo').forEach(function(x){ if(!on||x!==p.b) x.classList.remove('lendo'); });
    $$('.agora').forEach(function(x){ if(!on||x!==p.n) x.classList.remove('agora'); });
    if(on&&p){ if(p.n) p.n.classList.add('agora');
      if(!p.b.classList.contains('lendo')){ p.b.classList.add('lendo'); if(rolar) p.b.scrollIntoView({behavior:'smooth',block:'center'}); } }
  }
  function voz(){
    var lg=function(v){return (v.lang||'').replace('_','-').toLowerCase()}, vs=S.getVoices(), pt=vs.filter(function(v){return lg(v)==='pt-br'});
    if(!pt.length) pt=vs.filter(function(v){return lg(v).indexOf('pt')===0});
    return pt.find(function(v){return /Google|Natural|Online/i.test(v.name)})||pt[0]||null;
  }
  // A tela acesa evita que o celular interrompa a voz no meio do terço.
  function acender(){ try{ if(navigator.wakeLock&&!trava) navigator.wakeLock.request('screen').then(function(w){ if(estado!=='lendo'){ w.release(); return; } trava=w; w.addEventListener('release',function(){trava=null}); }).catch(function(){}); }catch(_){} }
  function apagar(){ if(trava){ try{trava.release()}catch(_){} trava=null; } }
  function falar(minha){
    if(minha!==vez) return;
    if(idx>=fila.length){ idx=0; estado='parado'; apagar(); pintar(); return; }
    pintar(true);
    var u=new SpeechSynthesisUtterance(fila[idx].t), v=voz(); u.lang='pt-BR'; u.rate=.95; if(v) u.voice=v;
    u.onend=u.onerror=function(){ if(minha!==vez) return; idx++; falar(minha); };
    window._fala=u; S.speak(u);
  }
  function calar(novo){ vez++; clearTimeout(tempo); if(S) S.cancel(); estado=novo; if(novo!=='lendo') apagar(); }
  function tocar(){ calar('lendo'); acender(); var m=vez; pintar(); tempo=setTimeout(function(){falar(m)},80); }
  function escolher(i){
    calar('parado'); idx=0; dia=i; var d=D.dias[i];
    $$('#dias button').forEach(function(b,k){ b.setAttribute('aria-pressed',k===i); });
    $$('.terco').forEach(function(t){ t.classList.toggle('ativo',t.dataset.terco===d.terco); });
    $('#dodia').textContent=(i===hoje?'Hoje, ':'')+(i===hoje?d.longo.toLowerCase():d.longo)+' · '+D.tercos[d.terco].nome;
    montar(); pintar();
  }
  $$('#dias button').forEach(function(b,i){ b.onclick=function(){ escolher(i); try{history.replaceState(null,'',i===hoje?location.pathname:'#'+D.dias[i].id)}catch(_){} }; });
  if(S){
    S.getVoices(); $('#audio').hidden=false;
    $('#ouvir').onclick=function(){ if(estado==='lendo'){ calar('pausado'); pintar(); } else tocar(); };
    $('#parar').onclick=function(){ calar('parado'); idx=0; pintar(); };
    $('#faixa').oninput=function(){ var lia=estado==='lendo'; calar(lia?'lendo':estado); idx=+this.value; pintar(); if(lia){ var m=vez; tempo=setTimeout(function(){falar(m)},350); } };
    window.addEventListener('pagehide',function(){ calar('parado'); });
    document.addEventListener('visibilitychange',function(){ if(!document.hidden&&estado==='lendo') acender(); });
  }
  escolher(dia);
})();
"""


def pagina():
    modelo = open(os.path.join(RAIZ, "artigos.html"), encoding="utf-8").read().replace(' class="ativo">Artigos', ">Artigos")
    modelo = modelo.replace('<a href="/terco.html">', '<a href="/terco.html" class="ativo">', 1)
    assert 'class="ativo">Reze o Terço' in modelo, "o menu de artigos.html não tem Reze o Terço"
    topo, resto = modelo.split("<title>", 1)
    estilo = resto[resto.index('<link rel="preconnect"'):resto.index("  <main ")].replace("</style>", CSS + "</style>", 1)
    rodape = resto[resto.index("</main>") + len("</main>"):]
    titulo = "Reze o Terço: mistérios de cada dia, com áudio | Ide, anunciai!"
    desc = "O Santo Terço do dia, com os mistérios gozosos, luminosos, dolorosos e gloriosos, o oferecimento, as orações e o áudio para rezar junto."
    url = SITE + "/terco.html"
    dias = "\n".join(f'        <button type="button" aria-pressed="false"><b>{n}</b><span>{t.capitalize()}</span></button>' for n, _, t in DIAS)
    js = JS.replace("__EXTENSO__", json.dumps(EXTENSO, ensure_ascii=False))
    oferec = "".join(f'<p class="verso" data-voz>{e(p)}</p>' for p in OFERECIMENTO)
    return topo + f"""<title>{e(titulo)}</title>
<meta name="description" content="{e(desc)}">
<meta property="og:type" content="website">
<meta property="og:site_name" content="Ide, anunciai!">
<meta property="og:title" content="Reze o Terço | Ide, anunciai!">
<meta property="og:description" content="{e(desc)}">
<meta property="og:image" content="{SITE}/assets/ideanunciai-og.jpg">
<meta property="og:image:type" content="image/jpeg">
<meta property="og:url" content="{url}">
<link rel="canonical" href="{url}">
<meta name="twitter:card" content="summary_large_image">
{estilo}  <main id="terco" style="flex:1;max-width:760px;width:100%;margin:0 auto;padding:40px 20px 60px;display:flex;flex-direction:column;gap:26px">
    <div style="display:flex;flex-direction:column;gap:6px">
      <div style="display:flex;gap:8px;{S3};font-size:11px;color:#5a6478"><a href="/index.html" style="color:#5a6478">Início</a><span>/</span><span>Reze o Terço</span></div>
      <h1 style="margin:0;font-weight:500;font-size:clamp(30px,4.5vw,40px);line-height:1.1">Reze o Terço</h1>
      <p id="dodia" style="margin:0;font-size:19px;font-style:italic;color:#5a6478"></p>
    </div>
    <div class="dias" id="dias" role="group" aria-label="Escolha o dia">
{dias}
    </div>
    <div id="audio" hidden style="display:flex;flex-direction:column;gap:10px">
      <div style="display:flex;gap:8px;flex-wrap:wrap"><button type="button" class="bt" id="ouvir">▶ Rezar com o áudio</button><button type="button" class="bt claro" id="parar" hidden>■ Parar</button></div>
      <input type="range" class="faixa" id="faixa" min="0" max="0" step="1" value="0" aria-label="Posição da leitura">
      <div class="onde" id="onde"></div>
    </div>
    <div class="reza">
      <div class="bloco" data-rotulo="Início"><p class="centro" data-voz>{e(SINAL)}</p></div>
      <div class="bloco" data-rotulo="Oferecimento"><h4 data-voz="Oferecimento do Santo Terço.">Oferecimento do Santo Terço</h4>{oferec}</div>
      <div class="bloco" data-rotulo="Orações iniciais">{rezar(("creio", 1, "Creio em Deus."), ("pai", 1, "Pai-nosso."), ("ave", 3, "3 Ave-Marias."), ("gloria", 1, "Glória ao Pai."))}</div>
{chr(10).join(misterios(k) for k in TERCOS)}
      <div class="bloco" data-rotulo="Salve Rainha"><h4>Salve Rainha</h4>{verso(SALVE).replace('class="verso"', 'class="verso" data-voz')}</div>
      <div class="bloco" data-rotulo="Final"><p class="centro" data-voz>{e(FIM)}</p></div>
    </div>
  </main>
  <style>#audio[hidden]{{display:none!important}}</style>
  <script src="/terco.js"></script>
  <script>{js}</script>""" + rodape


LONGOS = ["Domingo", "Segunda-feira", "Terça-feira", "Quarta-feira", "Quinta-feira", "Sexta-feira", "Sábado"]
resumo = {"dias": [{"id": i, "longo": LONGOS[k], "terco": t} for k, (_, i, t) in enumerate(DIAS)],
          "tercos": {k: {"nome": v[0], "texto": CONTEMPLA[k], "legenda": LEGENDA[k]} for k, v in TERCOS.items()}}
open(os.path.join(RAIZ, "terco.html"), "w", encoding="utf-8").write(pagina())
open(os.path.join(RAIZ, "terco.js"), "w", encoding="utf-8").write(
    "// Gerado por ferramentas/gerar_terco.py. Não edite à mão.\nwindow.TERCO = " + json.dumps(resumo, ensure_ascii=False, indent=1) + ";\n")
print("terco.html e terco.js gerados")
