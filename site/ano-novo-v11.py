#!/usr/bin/env python3
"""Site da Clínica RSM Saúde, V11: a faixa de Natal vira "Feliz Ano Novo" de 26/12 a 06/01.
Baixa a versão no ar (V10), troca só o script e o estilo da faixa e grava em ~/clinica-v11.
Uso no Cloud Shell:  python3 ano-novo-v11.py && cd ~ && npx --yes @azure/static-web-apps-cli deploy ./clinica-v11 --app-name rsm-clinica --resource-group rsm-clinica_group --env production"""
import os, sys, urllib.request
BASE = "https://clinica.rsmsaude.com.br"
OUT = os.path.expanduser("~/clinica-v11")
FILES = ["index.html", "links/index.html", "privacidade.html", "robots.txt", "sitemap.xml", "site.css", "site.js",
         "assets/favicon.ico", "assets/riso-natal.webp", "assets/clinica-rsm-saude-cristal-v3-claro.svg",
         "assets/rsm-cristal-simbolo.svg", "assets/riso-apontando.webp", "assets/clinica-rsm-saude-cristal-v3-escuro.svg",
         "assets/riso-chat.webp", "assets/riso-chat-natal.webp", "assets/riso-acenando.webp"]

def baixar(p):
    url = BASE + "/" + (p[:-10] if p.endswith("index.html") else p)
    with urllib.request.urlopen(urllib.request.Request(url, headers={"Cache-Control": "no-cache"})) as r:
        return r.read()

TROCAS = [
 ("""  if(!((m===11)||(m===0&&d<=6))) return;
  document.documentElement.classList.add('natal');""",
  """  if(!((m===11)||(m===0&&d<=6))) return;
  document.documentElement.classList.add('natal');
  var ano=(m===11&&d>=26)||m===0, prox=m===11?h.getFullYear()+1:h.getFullYear();
  if(ano){ // de 26/12 a 06/01: Feliz Ano Novo
    document.documentElement.classList.add('ano-novo');
    var fx=document.getElementById('natalFaixa');
    if(fx){ fx.setAttribute('aria-label','Feliz Ano Novo');
      var im=fx.querySelector('img'); if(im){ im.src='assets/riso-acenando.webp'; im.alt='Riso, mascote da clínica, acenando'; }
      var tx=fx.querySelector('span'); if(tx) tx.textContent='Feliz Ano Novo! ✨ O Riso e toda a equipe da Clínica RSM Saúde desejam um '+prox+' com muita saúde.';
      var fb=document.getElementById('natalX'); if(fb) fb.setAttribute('aria-label','Fechar aviso de Ano Novo'); }
  }"""),
 ("""  var bt=document.getElementById('risoBt'); if(bt) bt.style.backgroundImage='url(assets/riso-chat-natal.webp)';
  var top=document.querySelector('.riso-top img'); if(top) top.src='assets/riso-chat-natal.webp';
  var b=document.getElementById('risoBalao'); if(b) b.textContent='Boas festas! Fale com o Riso 🎄';""",
  """  var bt=document.getElementById('risoBt'), top=document.querySelector('.riso-top img'), b=document.getElementById('risoBalao');
  if(!ano){ if(bt) bt.style.backgroundImage='url(assets/riso-chat-natal.webp)'; if(top) top.src='assets/riso-chat-natal.webp'; }
  if(b) b.textContent= ano ? 'Feliz '+prox+'! Fale com o Riso ✨' : 'Boas festas! Fale com o Riso 🎄';"""),
 ("""var e=document.createElement('i'); e.textContent='❄';""",
  """var e=document.createElement('i'); e.textContent= ano ? (i%3 ? '✦' : '✧') : '❄';"""),
 ("""  try{ if(sessionStorage.getItem('natalFechado')) f.style.display='none'; }catch(e){}
  if(x) x.onclick=function(){ f.style.display='none'; try{sessionStorage.setItem('natalFechado','1');}catch(e){} };""",
  """  var chave= ano ? 'anoNovoFechado' : 'natalFechado';
  try{ if(sessionStorage.getItem(chave)) f.style.display='none'; }catch(e){}
  if(x) x.onclick=function(){ f.style.display='none'; try{sessionStorage.setItem(chave,'1');}catch(e){} };"""),
 (""".natal .natal-faixa{display:flex}""",
  """.natal .natal-faixa{display:flex}
.ano-novo .natal-faixa{background:linear-gradient(90deg,#0A2853,#0E4C96 50%,#0A2853)}
.ano-novo .natal-neve i{color:#F5C542;opacity:.9}"""),
]

def main():
    for p in FILES:
        dest = os.path.join(OUT, p); os.makedirs(os.path.dirname(dest), exist_ok=True)
        open(dest, "wb").write(baixar(p))
    idx = os.path.join(OUT, "index.html"); s = open(idx, encoding="utf-8").read()
    if "ano-novo" in s:
        print("O site no ar já tem o Ano Novo. Nada a fazer."); return
    for velho, novo in TROCAS:
        if s.count(velho) != 1:
            sys.exit("Trecho não encontrado (o site mudou?): " + velho[:60])
        s = s.replace(velho, novo)
    open(idx, "w", encoding="utf-8").write(s)
    print("Pronto:", OUT, "-", len(FILES), "arquivos. Agora rode o deploy.")

if __name__ == "__main__":
    main()
