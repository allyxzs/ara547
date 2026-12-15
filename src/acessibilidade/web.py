"""Interface-objeto do ARA 547: uma lupa sobre uma página impressa.

A página de exemplo fica sobre a mesa; a lupa (arrastável, segue o mouse)
amplia o trecho sob a lente. Ao lado, os controles de contraste ajustável
mudam as cores da própria página e o medidor WCAG responde na hora,
chamando a API local. Abaixo, a prancheta de auditoria cola HTML e lista
os achados. Sem CDN, sem fonte externa.
"""

PAGINA = """<!DOCTYPE html>
<html lang="pt-BR"><head><meta charset="utf-8">
<meta name="viewport" content="width=device-width,initial-scale=1">
<title>ARA 547 — Acessibilidade</title>
<style>
*{box-sizing:border-box}body{margin:0;font-family:Georgia,serif;color:#222;
background:repeating-linear-gradient(90deg,#8a6b4a 0 90px,#7d6040 90px 92px);
background-color:#84664a;padding:26px 16px 44px}
.mesa{max-width:1080px;margin:auto}
h1{color:#fff8ec;font-size:30px;margin:0 0 2px;text-shadow:0 2px 3px #0008}
.sub{color:#f3e3c8;margin:0 0 18px;font-style:italic}
.palco{display:grid;grid-template-columns:1.55fr 1fr;gap:22px}
@media(max-width:820px){.palco{grid-template-columns:1fr}}
.folha{position:relative;background:#fffdf4;border-radius:3px;
box-shadow:0 14px 30px #0009,0 2px 6px #0006;padding:34px 40px 40px;
min-height:430px;overflow:hidden;cursor:none}
.folha .fita{position:absolute;top:-8px;left:50%;width:150px;height:30px;
transform:translateX(-50%) rotate(-2deg);background:#f5e6b8cc;
box-shadow:0 1px 3px #0003}
.amostra h2{margin:6px 0 4px;font-size:34px}
.amostra .linha-fina{font-size:15px;line-height:1.55}
.amostra .grande{font-size:26px;font-weight:bold}
.amostra .botao{display:inline-block;padding:10px 22px;border-radius:6px;
font-family:Helvetica,Arial,sans-serif;font-size:16px;margin-top:10px}
.amostra .rodape{font-size:13px;margin-top:22px;border-top:1px solid #ccc;padding-top:8px}
.lupa{position:absolute;width:210px;height:210px;border-radius:50%;
border:13px solid #3a2c1c;outline:3px solid #c9a227;pointer-events:none;
box-shadow:0 16px 26px #000a,inset 0 0 24px #0002;overflow:hidden;
background:#fffdf4;transform:translate(-50%,-50%)}
.lupa .zoom{position:absolute;transform-origin:0 0;padding:34px 40px;width:640px}
.cabo{position:absolute;width:26px;height:150px;background:linear-gradient(90deg,#5a4128,#7a5a38,#5a4128);
border-radius:12px;pointer-events:none;transform-origin:top center;
box-shadow:0 10px 16px #0007}
.painel{background:#f7efdb;border-radius:4px;box-shadow:0 12px 26px #0008;
padding:20px 22px;font-family:Helvetica,Arial,sans-serif}
.painel h3{margin:0 0 12px;font-family:Georgia,serif;font-size:19px}
label{display:block;font-size:13px;margin:12px 0 4px;color:#444}
input[type=color]{width:64px;height:36px;border:1px solid #999;padding:2px;background:#fff;vertical-align:middle}
.hex{font-family:monospace;font-size:15px;margin-left:8px}
input[type=range]{width:100%}
.medidor{margin-top:16px;background:#fff;border:2px solid #3a2c1c;border-radius:8px;
padding:14px;text-align:center}
.medidor .razao{font-size:44px;font-weight:bold;line-height:1}
.selos{display:flex;gap:6px;justify-content:center;flex-wrap:wrap;margin-top:10px}
.selo{font-size:12px;padding:3px 9px;border-radius:20px;border:1.5px solid #999;color:#777}
.selo.ok{background:#2e7d32;border-color:#2e7d32;color:#fff}
.correcao{font-size:13px;margin-top:10px;color:#444}
.correcao button{font:inherit;background:#3a2c1c;color:#fff8ec;border:0;
border-radius:5px;padding:5px 12px;cursor:pointer}
.sim{display:flex;gap:8px;margin-top:12px}
.sim figure{margin:0;flex:1;text-align:center;font-size:10.5px;color:#555}
.sim .cx{height:38px;border:1px solid #999;border-radius:4px;display:flex;
align-items:center;justify-content:center;font-weight:bold;font-size:15px}
.prancheta{margin-top:22px;background:#e9dcc0;border-radius:6px;
box-shadow:0 12px 26px #0008;padding:18px 22px 22px;
font-family:Helvetica,Arial,sans-serif}
.prancheta h3{font-family:Georgia,serif;margin:2px 0 10px}
textarea{width:100%;height:110px;font-family:monospace;font-size:12.5px;
border:1px solid #b3a37e;border-radius:4px;padding:10px;background:#fffdf4}
.prancheta button{background:#b00020;color:#fff;border:0;border-radius:5px;
padding:9px 20px;font-size:15px;cursor:pointer;margin-top:10px}
#achados{margin-top:12px;font-size:14px}
#achados li{margin:5px 0}.erro{color:#b00020}.aviso{color:#b26a00}
.nota{font-size:22px;font-weight:bold}
.rodape-mesa{color:#f3e3c8;font-size:13px;margin-top:18px;font-style:italic}
</style></head><body><div class="mesa">
<h1>🔍 ARA 547 — Acessibilidade</h1>
<p class="sub">Uma lupa sobre a página: mova o mouse sobre a folha e ajuste o contraste até passar no WCAG. Tudo local, nada sai da máquina.</p>
<div class="palco">
 <div class="folha" id="folha"><div class="fita"></div>
  <div class="amostra" id="amostra"></div>
  <div class="cabo" id="cabo"></div><div class="lupa" id="lupa"><div class="zoom" id="zoom"></div></div>
 </div>
 <div class="painel">
  <h3>Contraste ajustável</h3>
  <label>Cor do texto <input type="color" id="frente" value="#9aa0a6"><span class="hex" id="frenteHex"></span></label>
  <label>Cor do fundo <input type="color" id="fundo" value="#ffffff"><span class="hex" id="fundoHex"></span></label>
  <label>Escurecer ↔ clarear o texto</label>
  <input type="range" id="brilho" min="-100" max="100" value="0">
  <div class="medidor"><div class="razao" id="razao">—</div>
   <div id="notaTexto"></div><div class="selos" id="selos"></div>
   <div class="correcao" id="correcao"></div></div>
  <label>Como fica para quem tem daltonismo (simulação)</label>
  <div class="sim" id="sim"></div>
 </div>
</div>
<div class="prancheta"><h3>Prancheta de auditoria — cole o HTML da sua página</h3>
<textarea id="html" aria-label="HTML para auditar"></textarea>
<button id="auditar">Auditar nesta máquina</button>
<div id="achados"></div></div>
<p class="rodape-mesa">Bancada de conferência local: ajuda a achar problemas, mas não certifica conformidade legal nem substitui teste com pessoas e leitores de tela reais.</p>
</div>
<script>
const $=id=>document.getElementById(id);
let baseFrente='#9aa0a6';
function conteudo(f,b){return `<h2 style="color:${f}">Padaria do Bairro</h2>
<p class="linha-fina" style="color:${f}">O pão sai do forno às seis da manhã. Texto corrido de 15px precisa de 4.5:1 para passar no nível AA do WCAG.</p>
<p class="grande" style="color:${f}">Texto grande pede 3:1</p>
<span class="botao" style="background:${f};color:${b}">Fazer pedido</span>
<p class="rodape" style="color:${f}">Rodapé pequeno é onde o contraste costuma reprovar.</p>`}
function pintar(f,b){
 $('amostra').innerHTML=conteudo(f,b);
 $('zoom').innerHTML=conteudo(f,b);
 $('folha').style.background=b;$('lupa').style.background=b;
 $('frenteHex').textContent=f;$('fundoHex').textContent=b;
}
function ajustar(hex,amt){const n=parseInt(hex.slice(1),16);
 let r=n>>16,g=n>>8&255,bl=n&255;const t=amt<0?0:255,p=Math.abs(amt)/100;
 const f=c=>Math.round(c+(t-c)*p);
 return '#'+[f(r),f(g),f(bl)].map(c=>c.toString(16).padStart(2,'0')).join('')}
async function medir(){
 const f=$('frente').value,b=$('fundo').value;
 pintar(f,b);
 const r=await fetch('/api/contraste',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({frente:f,fundo:b})}).then(x=>x.json());
 $('razao').textContent=r.razao.toFixed(2)+':1';
 $('notaTexto').textContent='Nota: '+r.nota;
 const selos=[['AA normal',r.aa_normal],['AA grande',r.aa_grande],['AAA normal',r.aaa_normal],['AAA grande',r.aaa_grande]];
 $('selos').innerHTML=selos.map(([t,ok])=>`<span class="selo ${ok?'ok':''}">${ok?'✓':'✗'} ${t}</span>`).join('');
 const c=r.correcao_aa;
 $('correcao').innerHTML=c.ajuste.startsWith('nenhum')
  ?'✓ Já passa no AA sem ajuste.'
  :`Correção mínima p/ AA: <b>${c.cor}</b> (${c.razao.toFixed(2)}:1, ${c.ajuste}) <button id="aplicar">aplicar</button>`;
 const btn=$('aplicar');if(btn)btn.onclick=()=>{baseFrente=c.cor;$('frente').value=c.cor;$('brilho').value=0;medir()};
 $('sim').innerHTML=Object.entries(r.simulacoes).map(([tipo,s])=>
  `<figure><div class="cx" style="background:${s.fundo};color:${s.frente}">Aa</div>${tipo}<br>${s.razao.toFixed(2)}:1</figure>`).join('');
}
$('frente').oninput=e=>{baseFrente=e.target.value;$('brilho').value=0;medir()};
$('fundo').oninput=medir;
$('brilho').oninput=e=>{$('frente').value=ajustar(baseFrente,+e.target.value);medir()};
const folha=$('folha'),lupa=$('lupa'),zoom=$('zoom'),cabo=$('cabo'),Z=1.9;
function mover(e){const r=folha.getBoundingClientRect();
 const x=e.clientX-r.left,y=e.clientY-r.top;
 lupa.style.left=x+'px';lupa.style.top=y+'px';
 cabo.style.left=(x+62)+'px';cabo.style.top=(y+78)+'px';
 cabo.style.transform='rotate(-38deg)';
 zoom.style.width=r.width+'px';
 zoom.style.transform=`translate(${105-x*Z}px,${105-y*Z}px) scale(${Z})`;}
folha.addEventListener('mousemove',mover);
folha.addEventListener('touchmove',e=>mover(e.touches[0]),{passive:true});
$('html').value=`<html>\\n<head><title></title></head>\\n<body>\\n<h1>Padaria</h1>\\n<h3>Cardápio</h3>\\n<img src="pao.jpg">\\n<a href="/pedidos">clique aqui</a>\\n<input type="email" id="email">\\n</body></html>`;
$('auditar').onclick=async()=>{
 const r=await fetch('/api/auditar',{method:'POST',headers:{'Content-Type':'application/json'},
  body:JSON.stringify({html:$('html').value})}).then(x=>x.json());
 $('achados').innerHTML=`<p class="nota">Nota ${r.nota}/100</p><p>${r.erros} erro(s), ${r.avisos} aviso(s) · legibilidade ${r.legibilidade.indice} (${r.legibilidade.faixa})</p><ul>`+
  (r.achados.length?r.achados.map(a=>`<li class="${a.nivel}"><b>${a.regra}</b> — ${a.detalhe}</li>`).join(''):'<li>Nenhum problema encontrado nesta conferência.</li>')+'</ul>';
};
medir().then(()=>{const r=folha.getBoundingClientRect();
 mover({clientX:r.left+r.width*0.42,clientY:r.top+170})});
</script></body></html>
"""
