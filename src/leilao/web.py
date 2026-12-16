"""Salão de leilão do ARA 934: madeira escura, veludo e placas numeradas.

Página única, sem rede externa nem CDN; os controles chamam POST /api/leiloar.
"""

from __future__ import annotations

import json

from .core import AGENTES_DEMO

_AGENTES_JSON = json.dumps(AGENTES_DEMO, ensure_ascii=False, indent=1)

PAGINA_HTML = """<!DOCTYPE html>
<html lang="pt-BR">
<head>
<meta charset="utf-8">
<meta name="viewport" content="width=device-width, initial-scale=1">
<title>ARA 934 — Leilões de Agentes (simulação)</title>
<style>
  * { box-sizing: border-box; }
  body { margin:0; font-family: Georgia, "Times New Roman", serif;
         background:#241408; color:#f3e5c8; }
  .cortina { height:54px; background:repeating-linear-gradient(90deg,
             #5d1220 0 34px, #7a1f2b 34px 58px, #4a0d18 58px 76px);
             border-bottom:6px solid #c9a227; }
  header { text-align:center; padding:18px 16px 4px; }
  h1 { margin:0; font-size:34px; letter-spacing:1px; color:#f3e5c8; }
  .slogan { color:#d8b96a; font-style:italic; margin:6px 0 0; }
  .selo { display:inline-block; margin-top:12px; padding:5px 16px;
          border:2px solid #c9a227; border-radius:999px; color:#ffe9a8;
          background:#7a1f2b; font-weight:bold; letter-spacing:1px; }
  main { max-width:1080px; margin:20px auto 40px; padding:0 16px;
         display:grid; grid-template-columns: 1fr 1fr; gap:20px; }
  @media (max-width:820px){ main{grid-template-columns:1fr;} }
  .quadro { background:#f3e5c8; color:#3a2110; border:10px solid #5a3a1a;
            outline:3px solid #c9a227; padding:18px 20px;
            box-shadow:0 14px 30px rgba(0,0,0,.55); }
  .quadro h2 { margin:0 0 4px; text-align:center; font-size:22px;
               border-bottom:2px solid #8a5a2b; padding-bottom:8px; }
  .quadro .sub { text-align:center; font-style:italic; color:#7a1f2b; margin:6px 0 12px; }
  table { width:100%; border-collapse:collapse; font-size:15px; }
  th, td { padding:6px 4px; border-bottom:1px dotted #8a5a2b; text-align:left; }
  th { color:#7a1f2b; }
  .placas { display:flex; gap:14px; justify-content:center; margin:16px 0 4px; flex-wrap:wrap; }
  .placa { text-align:center; width:86px; }
  .placa .disco { width:58px; height:58px; margin:0 auto; border-radius:50%;
                  background:#fdf6e0; color:#3a2110; border:4px solid #8a5a2b;
                  font-size:26px; font-weight:bold; line-height:50px;
                  transition:transform .35s ease, background .35s ease; }
  .placa .haste { width:6px; height:26px; background:#5a3a1a; margin:0 auto; }
  .placa small { display:block; color:#d8b96a; margin-top:2px; }
  .placa.vencedora .disco { transform:translateY(-16px) rotate(-6deg);
                            background:#c9a227; border-color:#7a1f2b; }
  .pupitre { background:linear-gradient(#6b4423,#4a2c12); border:4px solid #2b1a10;
             padding:18px 20px; box-shadow:0 14px 30px rgba(0,0,0,.55); }
  .pupitre h2 { margin:0 0 12px; color:#ffe9a8; font-size:20px; }
  label { display:block; margin:10px 0 4px; color:#d8b96a; font-size:14px; }
  select, input, textarea { width:100%; padding:8px; font:inherit; font-size:14px;
    background:#fdf6e0; color:#3a2110; border:2px solid #8a5a2b; border-radius:4px; }
  textarea { font-family:ui-monospace, monospace; font-size:12px; }
  button { margin-top:16px; width:100%; padding:13px; font:inherit; font-size:18px;
           font-weight:bold; letter-spacing:1px; cursor:pointer; color:#ffe9a8;
           background:#7a1f2b; border:3px solid #c9a227; border-radius:6px; }
  button:hover { background:#8f2735; }
  .martelo { display:block; margin:2px auto 0; transform-origin:82% 88%; }
  .martelo.bate { animation:bate .5s ease 3; }
  @keyframes bate { 0%{transform:rotate(0)} 45%{transform:rotate(-38deg)}
                    70%{transform:rotate(4deg)} 100%{transform:rotate(0)} }
  #resultado { white-space:pre-wrap; background:#2b1a10; border:2px solid #8a5a2b;
               padding:12px; min-height:120px; font-size:14px; line-height:1.55; }
  footer { text-align:center; color:#a98c5a; padding:0 16px 30px; font-size:14px; }
</style>
</head>
<body>
<div class="cortina"></div>
<header>
  <h1>Salão de Leilões de Agentes</h1>
  <p class="slogan">Tarefas disputadas e alocadas por leilão inteligente — ARA 934</p>
  <span class="selo">SIMULAÇÃO · MODELO DE BRINQUEDO</span>
  <svg class="martelo" id="martelo" width="150" height="96" viewBox="0 0 150 96"
       role="img" aria-label="Martelo do leiloeiro">
    <rect x="18" y="84" width="74" height="9" rx="4" fill="#5a3a1a"/>
    <rect x="30" y="76" width="50" height="8" rx="4" fill="#8a5a2b"/>
    <g transform="rotate(-32 108 78)">
      <rect x="102" y="30" width="11" height="52" rx="5" fill="#a9743a"/>
      <rect x="76" y="8" width="64" height="26" rx="7" fill="#6b4423"/>
      <rect x="76" y="8" width="12" height="26" rx="6" fill="#c9a227"/>
      <rect x="128" y="8" width="12" height="26" rx="6" fill="#c9a227"/>
    </g>
  </svg>
</header>

<div class="placas" id="placas" aria-label="Placas numeradas dos agentes"></div>

<main>
  <section class="quadro">
    <h2>Quadro de lotes</h2>
    <p class="sub">lotes fictícios da sessão — nenhum dinheiro de verdade</p>
    <table>
      <thead><tr><th>Lote</th><th>Tarefa</th><th>Formato</th><th>Teto</th></tr></thead>
      <tbody id="lotes"><tr><td colspan="4">carregando a demo…</td></tr></tbody>
    </table>
    <p id="resumo-demo"></p>
  </section>

  <section class="pupitre">
    <h2>Pupitre do leiloeiro</h2>
    <label for="preset">Preset de agentes</label>
    <select id="preset">
      <option value="demo">Placas da demo (4 agentes)</option>
      <option value="qualidade">Qualidade contra preço (2 agentes)</option>
      <option value="caro">Todo mundo caro (sem alocação)</option>
    </select>
    <label for="titulo">Tarefa fictícia</label>
    <input id="titulo" value="Organizar o arquivo imaginário">
    <label for="formato">Formato do leilão</label>
    <select id="formato">
      <option value="ingles">Inglês reverso (preço desce do teto)</option>
      <option value="holandes">Holandês (relógio sobe do piso)</option>
      <option value="segundo_preco" selected>Segundo preço (lances selados)</option>
    </select>
    <label for="teto">Teto / orçamento máximo (R$)</label>
    <input id="teto" type="number" min="1" step="10" value="1100">
    <label for="agentes">Agentes (JSON editável: custo_base, prazo_dias, qualidade, agressividade)</label>
    <textarea id="agentes" rows="9">__AGENTES_JSON__</textarea>
    <button id="bater" type="button">Bater o martelo</button>
    <label>Resultado da simulação</label>
    <div id="resultado">Escolha o formato e bata o martelo. Lances, vencedor e
preço final aparecem aqui — tudo fictício.</div>
  </section>
</main>
<footer>ARA 934 roda só em 127.0.0.1:9340, sem rede externa. Simulação/modelo de
brinquedo: não aloca tarefas reais nem movimenta dinheiro.</footer>

<script>
const PRESETS = {
  demo: __AGENTES_JSON__,
  qualidade: [
    {nome:"Barato e Lento", custo_base:500, prazo_dias:10, qualidade:50, agressividade:0.8},
    {nome:"Caro e Caprichoso", custo_base:640, prazo_dias:2, qualidade:97, agressividade:0.5}
  ],
  caro: [
    {nome:"Grife Um", custo_base:2000, prazo_dias:3, qualidade:95, agressividade:0.2},
    {nome:"Grife Dois", custo_base:2400, prazo_dias:2, qualidade:98, agressividade:0.1}
  ]
};
const $ = id => document.getElementById(id);
const reais = v => "R$ " + Number(v).toFixed(2).replace(".", ",");

function desenharPlacas(agentes, vencedor) {
  $("placas").innerHTML = agentes.map((a, i) =>
    `<div class="placa${a.nome === vencedor ? " vencedora" : ""}">
       <div class="disco">${i + 1}</div><div class="haste"></div>
       <small>${a.nome}</small></div>`).join("");
}
desenharPlacas(PRESETS.demo, null);

$("preset").addEventListener("change", e => {
  const agentes = PRESETS[e.target.value];
  $("agentes").value = JSON.stringify(agentes, null, 1);
  desenharPlacas(agentes, null);
});

fetch("/api/demo").then(r => r.json()).then(d => {
  $("lotes").innerHTML = d.lotes.map(l =>
    `<tr><td>${l.tarefa}</td><td>${l.titulo}</td><td>${l.formato}</td>
     <td>${reais(l.teto)}</td></tr>`).join("");
  $("resumo-demo").textContent = d.lotes.map(l => l.alocado
    ? `${l.tarefa}: ${l.vencedor} por ${reais(l.preco_final)}`
    : `${l.tarefa}: sem alocação`).join(" · ");
}).catch(() => { $("lotes").innerHTML = "<tr><td colspan=4>demo indisponível</td></tr>"; });

$("bater").addEventListener("click", async () => {
  const martelo = $("martelo");
  martelo.classList.remove("bate"); void martelo.getBoundingClientRect();
  martelo.classList.add("bate");
  let agentes;
  try { agentes = JSON.parse($("agentes").value); }
  catch (e) { $("resultado").textContent = "JSON de agentes inválido: " + e.message; return; }
  const corpo = { agentes, tarefas: [{
    id: "lote-web", titulo: $("titulo").value || "Tarefa fictícia",
    teto: Number($("teto").value), formato: $("formato").value }] };
  try {
    const r = await fetch("/api/leiloar", { method: "POST",
      headers: {"Content-Type": "application/json"}, body: JSON.stringify(corpo) });
    const d = await r.json();
    if (!r.ok) { $("resultado").textContent = "Erro: " + (d.erro || r.status); return; }
    const l = d.lotes[0];
    desenharPlacas(agentes, l.vencedor);
    const lances = l.lances.map(x =>
      `  placa de ${x.agente}: lance ${reais(x.lance)} · pontuação ${x.pontuacao} (${x.status})`
    ).join("\\n");
    $("resultado").textContent =
      "SIMULAÇÃO — " + l.formato + "\\n" + lances + "\\n" +
      (l.alocado
        ? `Vencedor: ${l.vencedor} · preço final ${reais(l.preco_final)} · ` +
          `economia vs teto ${reais(l.economia_vs_teto)}`
        : "Sem alocação. " + (l.motivo || ""));
  } catch (e) { $("resultado").textContent = "Falha ao chamar /api/leiloar: " + e.message; }
});
</script>
</body>
</html>
""".replace("__AGENTES_JSON__", _AGENTES_JSON)
