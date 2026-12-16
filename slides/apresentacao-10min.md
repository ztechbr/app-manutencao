---
marp: true
title: Maximo Lock — apresentação de 10 minutos
paginate: true
html: true
style: |
  section { font-family: "Helvetica Neue", Arial, sans-serif; background: #F4F7F5; color: #172D24; font-size: 23px; padding: 50px 60px 44px; }
  section::after { color: #52665B; font-size: 16px; }
  h1 { color: #164C37; font-size: 38px; margin: 0 0 18px; padding-left: 16px; border-left: 10px solid #237A50; line-height: 1.15; }
  h1 small { display: block; font-size: 20px; font-weight: 500; color: #52665B; margin-top: 4px; }
  b, strong { color: #164C37; }
  section.capa, section.fim { background: linear-gradient(135deg, #123D2C 0%, #237A50 100%); color: #fff; }
  section.capa h1, section.fim h1 { color: #fff; border-left-color: #F2B84B; }
  section.capa b, section.fim b, section.capa strong, section.fim strong { color: #fff; }
  section.capa::after, section.fim::after { color: #DCEEE3; }
  section.anexo { background: #fff; padding-top: 30px; } section.anexo h1 { font-size: 30px; margin-bottom: 10px; }
  .grid { display: grid; gap: 14px; }
  .c2 { grid-template-columns: 1fr 1fr; } .c3 { grid-template-columns: 1fr 1fr 1fr; } .c4 { grid-template-columns: repeat(4, 1fr); } .c5 { grid-template-columns: repeat(5, 1fr); }
  .card { background: #fff; border: 1px solid #CBD8D0; border-radius: 14px; padding: 12px 16px; line-height: 1.3; }
  .card h3 { margin: 0 0 6px; font-size: 22px; color: #164C37; }
  .card.red { background: #FDE9E7; border-color: #F3B8B2; border-left: 8px solid #B42318; }
  .card.green { background: #DCEEE3; border-color: #A9D1B8; border-left: 8px solid #237A50; }
  .card.amber { background: #FFF1D6; border-color: #EBCB8B; border-left: 8px solid #995600; }
  .card.dark { background: #164C37; border-color: #164C37; color: #fff; } .card.dark h3, .card.dark b { color: #fff; }
  .row { display: grid; grid-template-columns: 1fr 36px 1fr; gap: 8px; align-items: center; margin-bottom: 9px; }
  .arrow { text-align: center; font-size: 28px; color: #237A50; font-weight: 700; }
  .flow { display: grid; grid-template-columns: repeat(5, 1fr); gap: 8px; margin-bottom: 16px; }
  .step { background: #237A50; color: #fff; padding: 12px 8px 12px 20px; font-weight: 600; font-size: 20px; line-height: 1.2; clip-path: polygon(0 0, 88% 0, 100% 50%, 88% 100%, 0 100%, 8% 50%); text-align: center; }
  .step:first-child { clip-path: polygon(0 0, 88% 0, 100% 50%, 88% 100%, 0 100%); }
  .step.last { background: #164C37; }
  .chip { display: inline-block; border-radius: 999px; padding: 2px 12px; font-size: 17px; font-weight: 700; margin: 0 4px 4px 0; }
  .chip.red { background: #FDE9E7; color: #B42318; } .chip.amber { background: #FFF1D6; color: #995600; } .chip.grey { background: #EDF0F2; color: #52616B; } .chip.green { background: #DCEEE3; color: #164C37; }
  .chip.tool { background: #164C37; color: #fff; }
  .chip.mcp { background: #F2B84B; color: #3B2A00; }
  .kpi { background: #fff; border: 1px solid #CBD8D0; border-radius: 14px; padding: 12px 10px; text-align: center; }
  .kpi .n { font-size: 46px; font-weight: 800; color: #237A50; line-height: 1.05; }
  .kpi .t { font-size: 17px; color: #52665B; line-height: 1.25; margin-top: 2px; }
  .banner { margin-top: 14px; background: #164C37; color: #fff; border-radius: 12px; padding: 11px 18px; font-size: 20px; } .banner b { color: #F2B84B; }
  .note { font-size: 17px; color: #52665B; }
  table { display: table; font-size: 20px; border-collapse: collapse; width: 100%; background: #fff; } th { background: #164C37; color: #fff; padding: 7px 10px; } td { padding: 6px 10px; border-bottom: 1px solid #DCE5DF; }
  ul { margin: 6px 0; padding-left: 22px; } li { margin: 4px 0; }
---

<!--
Versão de 10 minutos, 13 slides. Foco da avaliação: (1) uso de IA, (2) dor real e solução, (3) NR-10, (4) gestão visual.
Exportar: npx @marp-team/marp-cli slides/apresentacao-10min.md --pptx --allow-local-files --html --no-stdin
Tempo sugerido (total cerca de 10 min) em cada nota.
-->

<!-- _class: capa -->

<img src="img/maximo-lock-horizontal.png" style="width:480px; background:#fff; border-radius:16px; padding:10px 20px;">

# Gestão visual dos bloqueios da fábrica, feita com IA de ponta a ponta

<span class="chip mcp">Google Stitch via MCP</span> <span class="chip" style="background:#fff;color:#164C37">Claude Code</span> <span class="chip" style="background:#fff;color:#164C37">GitHub Spec Kit</span> <span class="chip" style="background:#fff;color:#164C37">SDD</span>

Primeiro, **como a IA foi usada** (slides 2 a 4). Depois, **o objetivo, a solução e o aplicativo rodando** (slides 5 a 8) e, no fim, **o quanto de IA foi usado** (slide 11).

<!-- (0:30) Avisar: a solução de negócio será explicada mais adiante. -->

---
# IA em todas as etapas<small>Do levantamento ao teste no celular, com a pessoa decidindo</small>

<div class="grid c5" style="font-size:19px">
<div class="card"><h3>1 · Levantar</h3><span class="chip tool">Claude Code · plugin no VS Code</span><br>Levantou os <b>requisitos iniciais</b> a partir das <b>fotos da ficha de bloqueio</b> e das especificações da solução.</div>
<div class="card"><h3>2 · Especificar</h3><span class="chip tool">Spec Kit + Claude Code</span><br><b>30 requisitos</b>, <b>121 testes de aceitação</b>, 13 versões (rc1 a rc13).</div>
<div class="card amber"><h3>3 · Desenhar</h3><span class="chip mcp">Stitch via MCP</span><br><b>28 protótipos</b> e o sistema visual (cores, estados).</div>
<div class="card"><h3>4 · Construir</h3><span class="chip tool">Claude Code</span><br>API, web, painel, OCR, app Android, testes e ADRs.</div>
<div class="card"><h3>5 · Evoluir</h3><span class="chip tool">Claude Code</span><br><b>7 ajustes</b> do teste em campo, build, instalação e documentação.</div>
</div>

<div class="banner" style="margin-top:18px"><b>Pessoas:</b> aprovam cada etapa, testam no celular real e decidem o rumo. A IA acelera; <b>a pessoa decide</b>.</div>
<p class="note" style="margin-top:10px">A solução de negócio (a dor e a aplicação final) é explicada <b>mais adiante</b>, a partir do slide 5.</p>

<!-- (1:00) A IA entrou do primeiro ao último passo. O levantamento inicial foi feito com o Claude Code no VS Code. -->

---
# Spec Kit, Claude Code e Stitch<small>Como as ferramentas se encaixam</small>

<div style="display:grid;grid-template-columns:repeat(6,1fr);gap:8px;margin-bottom:14px">
<div class="step" style="font-size:17px">Constituição</div><div class="step" style="font-size:17px">Especificar</div><div class="step" style="font-size:17px">Esclarecer</div><div class="step" style="font-size:17px">Planejar</div><div class="step" style="font-size:17px">Tarefas</div><div class="step last" style="font-size:17px">Implementar</div>
</div>

<div class="grid c3" style="font-size:19px">
<div class="card"><h3>GitHub Spec Kit</h3>Kit aberto do GitHub para o <b>SDD</b> (desenvolvimento dirigido por especificação). Dá o <b>roteiro</b> acima e comandos <code>/speckit-…</code>. A especificação vira a <b>fonte da verdade</b>; o código é consequência.</div>
<div class="card green"><h3>Ligação com o Claude Code</h3>Os comandos do kit são entregues ao agente: aqui, o <b>Claude Code no VS Code</b>. Ele lê <code>.specify/</code> e <code>specs/</code>, escreve spec, plano, tarefas e código, e cada passo termina com <b>revisão humana</b> do diff.</div>
<div class="card amber"><h3>Stitch via MCP</h3><b>MCP</b> liga a IA a ferramentas externas. O <b>Stitch</b> entrou nesse conjunto: gerou o sistema visual e <b>28 telas</b> (19 app, 8 web, 1 dashboard). O Claude Code usou as mesmas cores e estados no app e na web.</div>
</div>

<div class="card dark" style="margin-top:12px;font-size:20px"><h3>O que é um ADR?</h3><b>Architecture Decision Record</b>: um registro curto e datado de <b>cada decisão importante</b> (contexto, decisão, alternativas e consequências), guardado junto do código. Assim, qualquer pessoa ou IA entende <b>por que</b> o sistema é como é. O projeto tem <b>35 ADRs</b>.</div>

<!-- (1:10) Explicar o que é o Spec Kit, como se liga ao Claude Code e onde o Stitch (MCP) entra. -->

---
# Construção e evolução<small>De uma especificação a um app testado em celular real</small>

<div style="display:grid;grid-template-columns:repeat(4,1fr);gap:10px">
<div class="card"><span class="chip green">até 02/12</span><h3>Especificar</h3>13 versões (rc1 a rc13): constituição, requisitos e testes antes do código. Protótipos no Stitch.</div>
<div class="card"><span class="chip green">03/12</span><h3>MVP 0.1.0</h3>API, web, painel e app Android, com dados sintéticos e testes automatizados.</div>
<div class="card"><span class="chip green">03 a 10/12</span><h3>Versões 0.2 a 0.7</h3>Publicação no Easypanel, SQLite, senha da TI no app, importação e exportação, ficha para OCR e usuários.</div>
<div class="card amber"><span class="chip amber">14 e 15/12</span><h3>Teste em campo</h3>Celular real: <b>7 ajustes</b> (ADR-029 a 035) e <b>SDD realinhado</b> (requisitos RF28 a RF30).</div>
</div>

<div class="banner" style="margin-top:16px"><b>Cada ciclo:</b> a pessoa pede, a IA implementa, <b>a pessoa testa e aprova</b>, e a decisão é registrada em ADR. Segredos ficam fora do Git, e <b>não há IA em nuvem</b> no produto.</div>

<!-- (1:00) Mostrar a evolução. Datas conforme CHANGELOG. -->

---
# Objetivo do projeto<small style="font-size:21px;color:#164C37;font-weight:600">Criar um sistema para controle de Bloqueios Elétricos em área Industrial, em conformidade com a NR-10</small>

<div style="display:grid;grid-template-columns:1fr 36px 1fr;gap:8px;margin-bottom:6px;font-weight:700;font-size:20px"><div style="color:#B42318">Hoje, no papel</div><div></div><div style="color:#164C37">Com o Maximo Lock</div></div>
<div class="row"><div class="card red">Fichas preenchidas <b style="color:#B42318">à mão</b></div><div class="arrow">→</div><div class="card green">Registro no celular, com foto e <b>conferência humana</b></div></div>
<div class="row"><div class="card red">Difícil saber <b style="color:#B42318">o que está bloqueado agora</b></div><div class="arrow">→</div><div class="card green"><b>Dashboard</b> com todos os bloqueios ativos</div></div>
<div class="row"><div class="card red">Áreas da fábrica <b style="color:#B42318">sem rede</b></div><div class="arrow">→</div><div class="card green">Funciona <b>offline</b> e sincroniza depois</div></div>
<div class="row"><div class="card red">Quem abriu, quem desbloqueou e quando: <b style="color:#B42318">espalhado</b></div><div class="arrow">→</div><div class="card green">Responsáveis, data e hora, <b>fotos inicial e final</b></div></div>
<div class="row"><div class="card red">Baixa <b style="color:#B42318">sem comprovação</b></div><div class="arrow">→</div><div class="card green">Baixa só confirmada com <b>foto final validada</b></div></div>
<div class="banner" style="margin-top:6px;font-size:18px;padding:8px 16px"><b>NR-10:</b> o sistema <b>apoia</b> (rastreabilidade, baixa com foto, auditoria). Não substitui análise de risco, bloqueio físico nem autorização de trabalho.</div>

<!-- (1:00) Contar a dor primeiro. Bloqueios elétricos, mecânicos e cartões FORCE. O sistema documenta; não substitui o procedimento físico. -->

---
# A aplicação final, construída por IA<small>Do cartão de papel ao painel, em cinco passos</small>

<div class="flow"><div class="step">Foto da ficha</div><div class="step">Conferência humana</div><div class="step">Salva no aparelho, mesmo offline</div><div class="step">Sincroniza com o servidor</div><div class="step last">Dashboard da fábrica</div></div>

<div class="grid c3">
<div class="card"><h3>App Android</h3>Eletricistas e operadores em campo: foto, leitura no aparelho, <b>offline</b>.</div>
<div class="card"><h3>Web operacional</h3>PCs da intranet: registro, imagens e OCR no servidor interno.</div>
<div class="card green"><h3>Dashboard</h3><b>Visão geral</b> de tudo que está bloqueado, para todos os autorizados.</div>
</div>

<p class="note" style="margin-top:14px">Por baixo: API FastAPI e SQLite, com contratos compartilhados Python ⇄ Kotlin. <b>Nenhuma IA externa no produto</b>: o reconhecimento roda no aparelho ou no servidor da empresa.</p>

<!-- (0:50) -->

---
# Gestão visual<small>Tudo que está bloqueado, num olhar</small>

<div style="display:grid;grid-template-columns:42% 58%;gap:20px;align-items:center">
<div>
<ul style="margin-top:0">
<li><b>Todos</b> os bloqueios elétricos, mecânicos e FORCE ativos, em <b>cor de destaque</b>, <b>sem limite de idade</b>, até o desbloqueio e a baixa.</li>
<li>Depois da baixa: cor neutra por 3 dias civis; depois, só histórico, <b>sem exclusão</b>.</li>
<li><b>Baixa pendente</b> e envio pendente ficam destacados.</li>
</ul>
<span class="chip red">Bloqueio ativo</span><span class="chip amber">FORCE ativo</span><span class="chip grey">Desbloqueio confirmado</span>
<p class="note">Aviso honesto: aparelhos offline podem ter pendências ainda não visíveis.</p>
</div>
<div><img src="img/stitch-dashboard.png" style="width:100%;border-radius:12px;border:1px solid #CBD8D0;box-shadow:0 6px 18px rgba(0,0,0,.15)"><p class="note" style="text-align:center;margin:4px 0 0">Protótipo gerado no Google Stitch, dados fictícios</p></div>
</div>

<!-- (1:00) Exibição em TV: a definir (P08). -->

---
# O aplicativo Android rodando<small>Galaxy A32, no celular real: tela inicial do operador</small>

<div style="display:grid;grid-template-columns:400px 1fr;gap:34px;align-items:center">
<div style="text-align:center"><img src="img/app-inicio.png" style="height:470px;border-radius:16px;border:3px solid #164C37;box-shadow:0 6px 18px rgba(0,0,0,.2)"><div class="note" style="margin-top:6px">Tela inicial · dados fictícios de demonstração</div></div>
<div class="grid" style="gap:12px">
<div class="card green"><h3>Registrar abertura</h3>Foto da ficha, conferência e salvar no aparelho.</div>
<div class="card green"><h3>Registrar DESBLOQUEIO</h3>Lista os cartões aguardando e aceita a <b>foto final</b>.</div>
<div class="card"><h3>Meus cartões e Pendências</h3>Situação de cada cartão e o que ainda não foi enviado.</div>
<div class="card"><h3>Funciona offline</h3>Mostra até quando a autorização offline vale; <b>Sincronizar</b> envia ao servidor.</div>
</div>
</div>

<!-- (0:50) Captura real do app no celular. -->

---
# Teste em campo<small>O celular real achou o que os testes automáticos não acharam</small>

<table>
<tr><th>Problema visto no celular</th><th>Ajuste feito com a IA</th><th style="width:70px">ADR</th></tr>
<tr><td>Sem lista de cartões pendentes</td><td>Lista em "Localizar cartão"</td><td>029</td></tr>
<tr><td>Faltava o eletricista</td><td>Campo <b>Eletricista</b></td><td>030</td></tr>
<tr><td>Não finalizava sem foto</td><td>Segunda confirmação; a baixa segue pendente</td><td>031</td></tr>
<tr><td>"Voltar" caía numa tela transitória</td><td>Voltar corrigido e botões Cancelar</td><td>032</td></tr>
<tr><td>Busca lenta com 8.700 TAGs</td><td>Busca cancelável e TAGs em memória</td><td>033</td></tr>
<tr><td>Baixa pendente sem como fotografar depois</td><td><b>Tirar foto final</b></td><td>034</td></tr>
<tr><td>Cadastros chegavam 500 por vez</td><td>Sincronização completa</td><td>035</td></tr>
</table>

<div style="margin-top:12px"><span class="chip green">Galaxy A32, 14 e 15/12/2026</span><span class="chip green">Funcionou offline em modo avião</span><span class="chip green">Regra da baixa mantida</span></div>

<!-- (1:00) Cada achado virou ajuste e ADR. Inclui uma falha de contagem do servidor, que o Zaroni vai corrigir. -->

---
<!-- _class: fim -->

# Resultado e próximos passos

<div class="grid c3" style="margin-top:8px">
<div class="card dark" style="background:rgba(255,255,255,.12);border-color:rgba(255,255,255,.3)"><h3>Pronto</h3>API, web, painel, worker OCR e app Android, <b>testado em celular real</b> e offline.</div>
<div class="card dark" style="background:rgba(255,255,255,.12);border-color:rgba(255,255,255,.3)"><h3>Falta para o piloto</h3>Modelo de OCR (P17), ficha em campo (P24), frota e MDM (P14), fichas mecânica e FORCE.</div>
<div class="card dark" style="background:rgba(255,255,255,.12);border-color:rgba(255,255,255,.3)"><h3>Futuro</h3>IBM Maximo (OS prévia), Active Directory, exibição em TV e <b>migração do SQLite para PostgreSQL ou SQL Server</b>.</div>
</div>

<p style="margin-top:26px;font-size:26px"><b>A IA acelera; a pessoa decide.</b> Especifique primeiro, registre cada decisão e exija evidência.</p>



<!-- (0:30) -->

---
# O quanto de IA foi usado<small>Números contados no repositório</small>

<div class="grid c4">
<div class="kpi"><div class="n">17/17</div><div class="t">commits com coautoria do Claude Code</div></div>
<div class="kpi"><div class="n">9,4 mil</div><div class="t">linhas de código e testes (Python e Kotlin)</div></div>
<div class="kpi"><div class="n">13</div><div class="t">versões da especificação (rc1 a rc13)</div></div>
<div class="kpi"><div class="n">35</div><div class="t">decisões de arquitetura (ADRs)</div></div>
<div class="kpi"><div class="n">30</div><div class="t">requisitos funcionais</div></div>
<div class="kpi"><div class="n">121</div><div class="t">testes de aceitação documentados (a maioria antes do código)</div></div>
<div class="kpi"><div class="n">102</div><div class="t">testes automatizados (90 Python e 12 Kotlin)</div></div>
<div class="kpi"><div class="n">28</div><div class="t">protótipos de tela gerados no Stitch</div></div>
</div>

<p class="note" style="margin-top:14px">Código e documentos escritos com IA <b>e revisados por pessoas</b>. O que a IA não validou ficou escrito (modelo de OCR, MDM, ambiente real).</p>

<!-- (0:50) Contagem: 6.400 linhas Python + 2.900 Kotlin; 17 commits de 03 a 15/12/2026, todos com Co-Authored-By Claude. -->

---
<!-- _class: fim -->

<img src="img/maximo-lock-horizontal.png" style="width:380px; background:#fff; border-radius:16px; padding:8px 18px;">

# Obrigado<small style="color:#DCEEE3">Perguntas?</small>

<div class="grid c2" style="margin-top:20px;font-size:23px">
<div class="card dark" style="background:rgba(255,255,255,.12);border-color:rgba(255,255,255,.3)"><h3>Ricardo Fujihara</h3>https://github.com/ricardo-fujihara/app-manutencao</div>
<div class="card dark" style="background:rgba(255,255,255,.12);border-color:rgba(255,255,255,.3)"><h3>Rodrigo Zaroni</h3>https://github.com/ztechbr/app-manutencao</div>
</div>

<!-- (0:20) -->

---
<!-- _class: anexo -->

# Anexo · Modelo entidade-relacionamento (MER)<small>Banco central do servidor, conforme os modelos do código</small>

<svg viewBox="0 0 1160 420" width="100%" xmlns="http://www.w3.org/2000/svg" font-family="Helvetica Neue, Arial, sans-serif"><g><rect x="0" y="0" width="210" height="81" rx="8" fill="#fff" stroke="#995600" stroke-width="2"/><path d="M0 8 a8 8 0 0 1 8 -8 h194 a8 8 0 0 1 8 8 v16 h-210 z" fill="#995600"/><text x="105.0" y="17" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">devices</text><text x="8" y="38" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="34" y="38" font-size="13" fill="#172D24">id</text><text x="8" y="55" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="34" y="55" font-size="13" fill="#172D24">user_id</text><text x="34" y="72" font-size="13" fill="#172D24">plataforma, revogado</text></g><g><rect x="237" y="0" width="210" height="81" rx="8" fill="#fff" stroke="#995600" stroke-width="2"/><path d="M237 8 a8 8 0 0 1 8 -8 h194 a8 8 0 0 1 8 8 v16 h-210 z" fill="#995600"/><text x="342.0" y="17" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">users</text><text x="245" y="38" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="271" y="38" font-size="13" fill="#172D24">id</text><text x="271" y="55" font-size="13" fill="#172D24">login, nome, perfil</text><text x="271" y="72" font-size="13" fill="#172D24">ativo</text></g><g><rect x="474" y="0" width="210" height="64" rx="8" fill="#fff" stroke="#237A50" stroke-width="2"/><path d="M474 8 a8 8 0 0 1 8 -8 h194 a8 8 0 0 1 8 8 v16 h-210 z" fill="#237A50"/><text x="579.0" y="17" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">sites</text><text x="482" y="38" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="508" y="38" font-size="13" fill="#172D24">id</text><text x="508" y="55" font-size="13" fill="#172D24">code, nome</text></g><g><rect x="0" y="105" width="210" height="81" rx="8" fill="#fff" stroke="#237A50" stroke-width="2"/><path d="M0 113 a8 8 0 0 1 8 -8 h194 a8 8 0 0 1 8 8 v16 h-210 z" fill="#237A50"/><text x="105.0" y="122" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">cost_centers</text><text x="8" y="143" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="34" y="143" font-size="13" fill="#172D24">id</text><text x="8" y="160" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="34" y="160" font-size="13" fill="#172D24">site_id</text><text x="34" y="177" font-size="13" fill="#172D24">code, descrição</text></g><g><rect x="237" y="105" width="210" height="98" rx="8" fill="#fff" stroke="#237A50" stroke-width="2"/><path d="M237 113 a8 8 0 0 1 8 -8 h194 a8 8 0 0 1 8 8 v16 h-210 z" fill="#237A50"/><text x="342.0" y="122" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">departments</text><text x="245" y="143" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="271" y="143" font-size="13" fill="#172D24">id</text><text x="245" y="160" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="271" y="160" font-size="13" fill="#172D24">site_id</text><text x="245" y="177" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="271" y="177" font-size="13" fill="#172D24">cost_center_id</text><text x="271" y="194" font-size="13" fill="#172D24">code, nome</text></g><g><rect x="474" y="105" width="210" height="98" rx="8" fill="#fff" stroke="#237A50" stroke-width="2"/><path d="M474 113 a8 8 0 0 1 8 -8 h194 a8 8 0 0 1 8 8 v16 h-210 z" fill="#237A50"/><text x="579.0" y="122" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">people</text><text x="482" y="143" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="508" y="143" font-size="13" fill="#172D24">id</text><text x="482" y="160" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="508" y="160" font-size="13" fill="#172D24">site_id</text><text x="482" y="177" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="508" y="177" font-size="13" fill="#172D24">department_id</text><text x="508" y="194" font-size="13" fill="#172D24">nome, matrícula</text></g><g><rect x="711" y="105" width="210" height="98" rx="8" fill="#fff" stroke="#237A50" stroke-width="2"/><path d="M711 113 a8 8 0 0 1 8 -8 h194 a8 8 0 0 1 8 8 v16 h-210 z" fill="#237A50"/><text x="816.0" y="122" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">tag_targets</text><text x="719" y="143" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="745" y="143" font-size="13" fill="#172D24">id</text><text x="719" y="160" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="745" y="160" font-size="13" fill="#172D24">site_id</text><text x="719" y="177" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="745" y="177" font-size="13" fill="#172D24">parent_id (hierarquia)</text><text x="745" y="194" font-size="13" fill="#172D24">tag, nível</text></g><g><rect x="948" y="105" width="210" height="132" rx="8" fill="#fff" stroke="#164C37" stroke-width="2"/><path d="M948 113 a8 8 0 0 1 8 -8 h194 a8 8 0 0 1 8 8 v16 h-210 z" fill="#164C37"/><text x="1053.0" y="122" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">cards</text><text x="956" y="143" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="982" y="143" font-size="13" fill="#172D24">id</text><text x="956" y="160" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="982" y="160" font-size="13" fill="#172D24">site_id</text><text x="956" y="177" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="982" y="177" font-size="13" fill="#172D24">created_by → users</text><text x="982" y="194" font-size="13" fill="#172D24">tipo, serial, TAG (texto)</text><text x="982" y="211" font-size="13" fill="#172D24">estado_doc, versão</text><text x="982" y="228" font-size="13" fill="#172D24">baixa_confirmada_em</text></g><g><rect x="596" y="300" width="130" height="81" rx="8" fill="#fff" stroke="#164C37" stroke-width="2"/><path d="M596 308 a8 8 0 0 1 8 -8 h114 a8 8 0 0 1 8 8 v16 h-130 z" fill="#164C37"/><text x="661.0" y="317" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">unlocks</text><text x="604" y="338" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="630" y="338" font-size="13" fill="#172D24">card_id (FK)</text><text x="630" y="355" font-size="13" fill="#172D24">occurred_at</text><text x="630" y="372" font-size="13" fill="#172D24">recorded_by</text></g><g><rect x="738" y="300" width="130" height="98" rx="8" fill="#fff" stroke="#164C37" stroke-width="2"/><path d="M738 308 a8 8 0 0 1 8 -8 h114 a8 8 0 0 1 8 8 v16 h-130 z" fill="#164C37"/><text x="803.0" y="317" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">evidences</text><text x="746" y="338" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="772" y="338" font-size="13" fill="#172D24">id</text><text x="746" y="355" font-size="11" font-weight="700" fill="#237A50">FK</text><text x="772" y="355" font-size="13" fill="#172D24">card_id</text><text x="772" y="372" font-size="13" fill="#172D24">fase, sha256</text><text x="772" y="389" font-size="13" fill="#172D24">estado</text></g><g><rect x="880" y="300" width="130" height="64" rx="8" fill="#fff" stroke="#164C37" stroke-width="2"/><path d="M880 308 a8 8 0 0 1 8 -8 h114 a8 8 0 0 1 8 8 v16 h-130 z" fill="#164C37"/><text x="945.0" y="317" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">os_references</text><text x="888" y="338" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="914" y="338" font-size="13" fill="#172D24">card_id (FK)</text><text x="914" y="355" font-size="13" fill="#172D24">numero, modo</text></g><g><rect x="1022" y="300" width="130" height="81" rx="8" fill="#fff" stroke="#164C37" stroke-width="2"/><path d="M1022 308 a8 8 0 0 1 8 -8 h114 a8 8 0 0 1 8 8 v16 h-130 z" fill="#164C37"/><text x="1087.0" y="317" text-anchor="middle" font-size="14" font-weight="700" fill="#fff">card_events</text><text x="1030" y="338" font-size="11" font-weight="700" fill="#B8860B">PK</text><text x="1056" y="338" font-size="13" fill="#172D24">id</text><text x="1056" y="355" font-size="13" fill="#172D24">card_id, tipo</text><text x="1056" y="372" font-size="13" fill="#172D24">versão, payload</text></g><path d="M579 62 V92 M105 92 H1053 M105 92 V105 M342 92 V105 M579 92 V105 M816 92 V105 M1053 92 V105" stroke="#52665B" stroke-width="1.6" fill="none"/><text x="590" y="78" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">1</text><text x="113" y="103" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">N</text><text x="350" y="103" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">N</text><text x="587" y="103" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">N</text><text x="824" y="103" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">N</text><text x="1061" y="103" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">N</text><text x="1012" y="90" text-anchor="end" font-size="12" font-weight="700" fill="#237A50">site_id</text><path d="M447 30 H474" stroke="#52665B" stroke-width="1.6" fill="none"/><text x="460" y="24" text-anchor="middle" font-size="12" font-weight="700" fill="#237A50">N:N</text><path d="M210 30 H237" stroke="#52665B" stroke-width="1.6" fill="none"/><text x="223" y="24" text-anchor="middle" font-size="12" font-weight="700" fill="#237A50">1:N</text><path d="M210 140 H237 M447 140 H474" stroke="#52665B" stroke-width="1.6" fill="none"/><text x="223" y="134" text-anchor="middle" font-size="12" font-weight="700" fill="#237A50">1:N</text><text x="460" y="134" text-anchor="middle" font-size="12" font-weight="700" fill="#237A50">1:N</text><path d="M1053 255 V282 M661 282 H1087 M661 282 V300 M803 282 V300 M945 282 V300" stroke="#52665B" stroke-width="1.6" fill="none"/><path d="M1087 282 V300" stroke="#52665B" stroke-width="1.6" fill="none" stroke-dasharray="5 4"/><text x="1063" y="272" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">1</text><text x="669.0" y="296" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">1</text><text x="811.0" y="296" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">N</text><text x="953.0" y="296" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">1</text><text x="1095.0" y="296" text-anchor="start" font-size="12" font-weight="700" fill="#237A50">N</text><rect x="0" y="262" width="565" height="150" rx="10" fill="#FFF1D6" stroke="#EBCB8B"/><text x="14" y="286" font-size="14" font-weight="700" fill="#995600">Como ler</text><text x="14" y="308" font-size="13" fill="#172D24">Linha cheia: chave estrangeira (FK); tracejada: ligação lógica sem FK.</text><text x="14" y="328" font-size="13" fill="#172D24">1 = um, N = muitos. Cartão guarda pessoa, departamento e TAG como</text><text x="14" y="348" font-size="13" fill="#172D24">texto e cópia do momento (snapshot), sem FK: histórico não muda.</text><text x="14" y="368" font-size="13" fill="#172D24">users ↔ sites pela tabela user_sites. Também: audit_events, proposals,</text><text x="14" y="388" font-size="13" fill="#172D24">inbox, conflicts, quarantine, recognition_jobs, auth_sessions, offline_grants.</text><text x="14" y="406" font-size="11" fill="#52665B">PK = chave primária · FK = chave estrangeira · fonte: backend/maximolock/infra/models_*.py</text></svg>

<!-- Anexo, fora do tempo da apresentação. -->
