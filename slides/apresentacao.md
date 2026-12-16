---
marp: true
title: Maximo Lock — um sistema construído com IA e SDD
paginate: true
style: |
  section { font-size: 26px; }
  section.dense { font-size: 21px; }
  section.dense table { font-size: 19px; }
  section.dense pre { font-size: 17px; }
---

<!--
Como usar este arquivo
- Cada slide é separado por uma linha com três hífens (---).
- Funciona com Marp (VS Code ou marp-cli), Slidev, Gamma, Google Slides via importação de Markdown e similares.
- Os comentários HTML como este são notas do apresentador; não aparecem nos slides.
- Exportar com Marp: npx @marp-team/marp-cli slides/apresentacao.md --pptx  (ou --pdf)
- O arquivo slides/apresentacao.pptx já foi gerado assim; refaça o comando após editar este Markdown.
-->

![w:520](img/maximo-lock-horizontal.png)

## Do problema da fábrica ao sistema funcionando, com IA em todas as etapas

Desenvolvimento Dirigido por Especificação (SDD) · GitHub Spec Kit · Google Stitch (MCP) · Claude Code

<!-- Nota: apresentar o objetivo duplo — o produto e o método de usar IA para construí-lo. -->

---

# Roteiro

1. O problema
2. O produto
3. A arquitetura
4. O método: SDD com IA
5. As fases, do levantamento às atualizações
6. Evidências e limites da IA
7. Resultados e lições

---

# 1. O problema

- Na fábrica, bloqueios **elétricos**, **mecânicos** e **cartões FORCE** são registrados em fichas de papel.
- Difícil saber **o que está bloqueado agora**, quem abriu, quem desbloqueou e quando.
- As fichas são preenchidas **à mão**, muitas vezes em áreas **sem rede**.
- No futuro, os registros precisarão conversar com o **IBM Maximo** (ordens de serviço).

> O app **documenta** o bloqueio. Ele não substitui o procedimento físico de segurança.

---

# 2. O produto: o que o Maximo Lock faz

- **Registrar** abertura e desbloqueio de cartões, com fotos inicial e final.
- **Ler a ficha manuscrita** por foto, com revisão humana obrigatória de cada campo.
- **Sugerir** TAGs, pessoas e departamentos a partir de cadastros locais.
- **Funcionar offline** no celular e sincronizar depois.
- **Mostrar no painel** todos os bloqueios ativos, em destaque, até a baixa confirmada.
- **Auditar** tudo: correções só por administrador, com justificativa.
- **Manter cadastros pelo Excel**: exportar, ajustar e reimportar, atualizando sem duplicar.

---

<!-- _class: dense -->

# 2. O produto: três canais

| Canal | Quem usa | O que faz |
|---|---|---|
| **App Android** | Eletricistas e operadores em campo | Foto da ficha, leitura no próprio aparelho, offline |
| **Web operacional** | PCs da intranet | Anexa imagens, OCR no servidor interno, registro e consulta |
| **Dashboard** | Todos os usuários autorizados | Leitura: ativos em destaque, desbloqueados por 3 dias civis |

Nenhuma IA externa no produto: o reconhecimento roda **no aparelho** ou **no servidor da empresa**.

---

<!-- _class: dense -->

# 3. Arquitetura

```
 App Android (Kotlin/Compose)          PC da intranet (navegador)
  Room + SQLCipher, offline             Web Jinja2      Painel Streamlit
  reconhecimento embarcado                  │                 │ (somente leitura)
          │  sincronização                  │                 │
          └────────────── API FastAPI ──────┴─────────────────┘
                              │
                 SQLite (WAL) + evidências cifradas
                              │
                     Worker OCR interno
```

- Contratos compartilhados Python ⇄ Kotlin, com os **mesmos vetores de teste**.
- Publicação em contêineres: `DockerFile_controle` (API, web, OCR) e `DockerFile_dashboard`.

---

<!-- _class: dense -->

# 3. Decisões técnicas principais

| Decisão | Por quê | ADR |
|---|---|---|
| Android nativo (Kotlin), não React Native | Câmera, IA embarcada e segurança no aparelho | ADR-013 → ADR-015 |
| Offline-first com fila e concessão offline | Áreas da fábrica sem rede | ADR-006, ADR-017, ADR-023 |
| SQLite no servidor, não SQL Server Express | Implantação simples em um nó | ADR-007 → ADR-025 |
| Tailwind local, sem CDN e sem Node.js | Intranet sem internet | ADR-021 |
| Servidor configurável no app, com senha da TI | Trocar o ambiente sem recompilar | ADR-024, ADR-026 |
| Cadastros pelo Excel com atualização pela chave | Ajustar sem duplicar nem apagar | ADR-027 |
| Usuários e senhas na administração web | Manter acessos sem mexer no banco | ADR-028 |
| Ficha modelo para OCR, campos fixos e layout versionado | Ler manuscrito com mais precisão | ADR-020 (emenda) |

---

# 4. O método: SDD — especificar antes de programar

- A **especificação é a fonte da verdade**; o código é consequência e é verificado contra ela.
- A IA atua nos dois lados:
  - **escreve e revisa** a especificação;
  - **implementa** o código a partir dela.
- Quem decide é a pessoa:

> "A constituição prevalece sobre plano, tarefas e sugestões de agentes."

---

<!-- _class: dense -->

# 4. O kit de desenvolvimento

| Ferramenta | Papel no projeto |
|---|---|
| **GitHub Spec Kit** | Fluxo do SDD: constituição → especificação → esclarecimentos → plano → checklist → tarefas → análise → implementação → convergência |
| **Assistente de IA (chat)** | Redigir e revisar os documentos, de rc1 a rc13 |
| **Google Stitch (via MCP)** | Sistema visual e 28 protótipos de telas, usado junto ao agente por MCP |
| **Claude Code** | Ler a especificação, implementar, testar, documentar e evoluir |
| **Git + GitHub** | Histórico, revisão por diff e rastreio do que a IA fez |

---

<!-- _class: dense -->

# 4. A constituição: as regras do jogo

1. Segurança industrial acima da automação
2. Confidencialidade e perímetro corporativo
3. Revisão humana obrigatória
4. Offline-first e integridade distribuída
5. Rastreabilidade e responsabilidades
6. Arquitetura modular e integração controlada
7. Qualidade verificável e SDD
8. Usabilidade, rapidez e adoção no campo
9. Defesa em profundidade *(rc7)*
10. Código limpo e modular *(rc8)*
11. Evolução e atualização seguras *(rc8)*

---

# 5. Linha do tempo

```
Problema + fotos da ficha
  → Fase 1  Levantamento: 23 perguntas e respostas
  → Fase 2  Constituição, especificação, testes de aceitação
  → Fase 3  Iterações do documento: rc1 → rc13
  → Fase 4  Protótipos de tela com IA (Stitch)
  → Fase 5  Implementação com agente (create.md) → MVP 0.1.0
  → Fase 6  Atualizações: cada pedido vira ADR + código + testes
```

---

# Fase 1 — Levantamento

- Entrada: o problema da fábrica, o briefing do solicitante e **4 fotos da ficha física**.
- A IA transformou as necessidades em **perguntas objetivas**; o solicitante respondeu **23**.
- Regra para a IA: **não inventar**. O que ficou sem resposta virou **pendência** (P01–P24).
- Privacidade desde o início: fotos reais e nomes **não** foram entregues a agentes; o desenvolvimento usa **dados sintéticos**; o teste em campo usou **nomes abreviados**.

---

# Fase 2 — Especificação

- **Constituição**: 11 princípios.
- **Especificação**: requisitos numerados (RF01–RF27, RNF01–RNF18, regras de negócio).
- **Plano** e **tarefas** (T001–T049).
- **Testes de aceitação escritos antes do código** (AT01–AT115).
- **Matriz de rastreabilidade**: requisito → tarefa → teste.
- **ADRs**: o *porquê* de cada decisão, numa série única (ADR-001 a ADR-028).

---

<!-- _class: dense -->

# Fase 3 — Iterar no documento (rc1 → rc13)

| Versão | Mudança |
|---|---|
| rc2 | Regras do painel: ativos em destaque; desbloqueados por 3 dias civis |
| rc3 | Leitura da ficha obrigatória **no próprio aparelho** |
| rc4–rc5 | Catálogo de TAGs e matrículas; hierarquia de TAGs |
| rc6 | Web operacional no PC |
| rc7–rc8 | Segurança, LGPD, código limpo, atualização segura |
| rc10 | **React Native → Android nativo** |
| rc11–rc13 | Sem Node.js, protótipos Stitch, roteiro `create.md` |

> **Mudar de ideia no documento é barato.** A troca de framework custou uma revisão de texto, não uma reescrita de código.

---

<!-- _class: dense -->

# Fase 4 — Design de telas com IA

- O Google Stitch gerou o **design system** e **28 protótipos**:
  - **19 telas mobile** (M01–M19): login, tipo de registro, câmera, leitura, conferência, pendências, conflito...
  - **8 telas web** (W01–W08): login, novo registro, reconhecimento e revisão, busca, desbloqueio...
  - **1 dashboard**.
- Os protótipos são **referência**, não código final: fontes e ícones ficam locais, sem CDN.
- O agente implementou as telas com os **mesmos tokens visuais** (cores, hierarquia, estados).

---

<!-- _class: dense -->

# Fase 5 — Implementação com agente: `create.md`

- O `create.md` é o **prompt de projeto**: documentos em ordem de leitura + 6 passos de construção.
- Um único comando ao Claude Code:

> "Leia create.md e execute a implementação descrita nele. Trabalhe nesta pasta e valide cada entrega."

- Regras do roteiro:
  - em conflito, **registrar a divergência** e pedir decisão só do ponto bloqueado;
  - separar **evidência real** de **evidência simulada**;
  - **não marcar como concluído** o que não foi executado.

---

# Fase 5 — O que saiu (MVP 0.1.0, 03/12/2026)

- **API FastAPI** com contrato versionado, sincronização e quarentena de eventos.
- **Web Jinja2** para operação no PC, com OCR no servidor e revisão.
- **Painel Streamlit** somente leitura.
- **Worker OCR** interno.
- **App Android** Kotlin/Compose: offline, fotos cifradas, fila de envio.
- **Contratos compartilhados** (TAG, matrícula, janela civil, ranking, hash canônico).

---

# Como a IA provou o que fez

- **90 testes Python** e **12 testes Kotlin** de domínio, com os **mesmos vetores** dos dois lados.
- **Gates**: lint (`ruff`), tipos (`mypy --strict`), limite de linhas por arquivo, build do APK, imagem Docker.
- **Ponta a ponta no emulador**: abertura, foto, modo avião, sincronização, desbloqueio.
- **Registro por tarefa** com estado honesto: implementado, parcial ou bloqueado.
- O que **não** foi validado ficou escrito: modelo de OCR, aparelho físico, MDM, ambiente da fábrica.

---

<!-- _class: dense -->

<style scoped>section { font-size: 17px; } table { font-size: 15px; }</style>

# Fase 6 — Atualizações por pedidos curtos

| Pedido ao agente | Resultado |
|---|---|
| "300 linhas por arquivo está apertado" | Limite 3000 (alerta 2500) na constituição, spec, testes e guard — ADR-014 |
| "Publicar no Easypanel" | Dois Dockerfiles, `executar.bat`, servidor configurável — ADR-024 |
| "Trocar SQL Server Express por SQLite" | SQLite com WAL; o agente achou e corrigiu perda de atualizações concorrentes — ADR-025 |
| "Proteger a configuração do servidor" | Senha da TI; o agente confirmou o que existia e acrescentou só o que faltava — ADR-026 |
| "Login web espremido" | Causa: colisão de nomes no Tailwind; correção e emenda no ADR-021 |
| "Unificar a documentação" | Série única de ADRs, registro único de decisões e pendências |
| "Exportar as tabelas e reimportar pelo Excel sem duplicar" | Exportação XLSX e *upsert* pela chave — ADR-027 |
| "PoC de OCR com ficha modelo de campos fixos" | Ficha `ML-ELE-L1`, contrato de campos e layout versionado — emenda do ADR-020 |
| "Criar e editar usuários e senhas na administração" | Tela Usuários e senhas, com política de senha e sessões encerradas — ADR-028 |

Cada pedido = **código + testes + documentação no mesmo commit**.

---

<!-- _class: dense -->

<style scoped>section { font-size: 18px; }</style>

# Atualização 0.6.0 — PoC de OCR com ficha modelo

![bg right:38% contain](img/ficha-ML-ELE-L1.png)

- Ficha **desenhada para o OCR** (layout `ML-ELE-L1`, A5):
  - 4 marcadores nos cantos → o app acha a ficha e corrige a perspectiva;
  - **um quadrado por caractere** no número, na TAG, na data e na hora;
  - `/` e `:` já impressos; instrução "LETRA DE FORMA".
- **Campos fixos**, à mão e em português:
  - **BLOQUEIO**: NÚMERO DO BLOQUEIO, DEPTO, NOME DA PESSOA, TAG, OPERADOR, ELETRICISTA, DATA (DD/MM/AA), HORA (HH:MM), NR LACRE;
  - **SOLICITANDO O DESBLOQUEIO**: SOLICITANTE, ELETRICISTA, DATA, HORA.
- **O layout pode mudar; os campos, não**: novo layout = nova entrada em `contracts/ficha-layout.json`, sem mudar o reconhecimento.
- Revisão humana de todos os campos continua obrigatória.

<!-- Nota: o reconhecimento ainda depende do modelo aprovado (P17); a ficha em campo depende da P24. -->

---

<!-- _class: dense -->

# Atualização 0.6.0 — cadastros pelo Excel

```
Exportar (XLSX) → ajustar no Excel → importar em prévia → aplicar
```

- **Exportar** pessoas, TAGs e departamentos no mesmo layout da importação, com coluna `id` e células de texto (`0099` continua `0099`).
- **Importar atualizando**: se a chave já existe, o registro é **atualizado, não duplicado**.

| Cadastro | Chave (sem `id`) |
|---|---|
| Departamento | site + código |
| TAG | site + TAG |
| Pessoa | site + código externo (ou matrícula) |

- Nova versão por registro alterado, sincronizada aos celulares; auditoria do antes e depois.
- Apagar a linha **não** apaga o registro: use `status = INATIVO`.

---

<!-- _class: dense -->

# Atualização 0.7.0 — usuários e senhas

![bg right:42% contain](img/usuarios.png)

- Menu **Usuários** (`/web/admin/usuarios`), somente perfil ADMIN.
- **Criar**: login, nome, perfil, unidades e senha (duas vezes).
- **Editar**: nome, perfil, unidades e ativo.
- **Redefinir senha**: também desbloqueia a conta.
- Senha: 10 a 128 caracteres, letras e números, sem o login; só o hash Argon2id é gravado.
- Mudar acesso ou senha **encerra as sessões** do usuário.
- Ninguém se rebaixa sozinho; sempre resta um ADMIN ativo.
- **Sem exclusão**: desativar preserva a auditoria.

---

<!-- _class: dense -->

# Teste em campo — o que mudou (15/12/2026)

Testado num Galaxy A32, contra o servidor publicado. Só o app e a documentação mudaram.

| Problema visto no celular | Ajuste | ADR |
|---|---|---|
| Sem lista de cartões pendentes de desbloqueio | Lista em "Localizar cartão" | 029 |
| Faltava o campo do eletricista | Campo **Eletricista** (`executor`) | 030 |
| Não dava para finalizar sem foto | "Finalizar sem foto" com 2ª confirmação | 031 |
| "Voltar" caía numa tela transitória | Voltar corrigido e botões Cancelar | 032 |
| Busca de TAG lenta (8.700 TAGs) | Busca cancelável, TAGs em memória | 033 |
| Baixa pendente sem como fotografar depois | Botão **Tirar foto final** | 034 |
| Cadastros chegavam só 500 por vez | Sincronização completa | 035 |

<!-- Nota: cada linha nasceu de um teste real; todos foram testados na tela, inclusive em modo avião. -->

---

<!-- _class: dense -->

# Teste em campo — o que aprendemos

- **Ciclo completo funcionou no celular real**: abertura, foto, sincronização, desbloqueio, baixa e modo avião.
- **A regra da baixa se manteve**: sem foto final validada pelo servidor, a baixa fica pendente. O app só ganhou o caminho para enviar a foto depois.
- **O teste achou o que os testes automáticos não acharam**:
  - falha de contagem no servidor (`hasMore`) que truncava a carga de cadastros;
  - lentidão da busca só com o catálogo real completo;
  - cadastros carregados no site errado (SITE-B × SITE-DEMO).
- **A IA registrou o que não validou**: backend não alterado nem testado; sem testes automatizados novos.
- **Entrega**: 7 ADRs propostos, registro por ajuste e pull request pelo Zaroni.

---

<!-- _class: dense -->

# Documentação viva e unificada

- **ADRs** em ordem cronológica: ADR-001 (constituição) até ADR-035.
  - ADR-001 a 014: fase de especificação (rc1–rc8).
  - ADR-015 a 028: arquitetura e implementação.
  - ADR-029 a 035: ajustes do teste em campo (propostas, aguardam o pull request).
- Nenhum ADR é apagado: o novo indica qual substitui (ex.: React Native → Kotlin).
- **Registro único** de decisões menores (DI-01–DI-09) e pendências (P01–P24).
- **Spec atualizada** com o que surgiu na implementação (RF24–RF27, RNF18, AT107–AT115).

---

<!-- _class: dense -->

# Guardrails: os limites dados à IA

- **Dados**: sintéticos no desenvolvimento; no teste em campo, nomes abreviados e TAGs no padrão usado pelas cimenteiras. Fotos reais e nomes completos nunca vão para agentes.
- **Autoridade**: constituição > requisitos > ADRs > sugestões do agente.
- **Revisão humana**: cada etapa termina com revisão do diff; ações irreversíveis pedem confirmação.
- **Honestidade**: o agente registra o que não validou e não declara homologação industrial.
- **Segredos**: chaves só no ambiente do servidor, nunca no Git ou na imagem.
- **Produto**: sem IA em nuvem; reconhecimento no aparelho ou no servidor interno.

---

# O ciclo completo

```
Problema → Perguntas (IA) → Respostas (pessoa)
   → Constituição + Spec + Testes (IA + revisão humana)
   → Iterações rc1…rc13 → Protótipos (Stitch)
   → create.md → Implementação (Claude Code)
   → Testes e evidências
   → Pedido de mudança → ADR + código + testes + docs → …
```

---

<!-- _class: dense -->

# Estado atual

- **Pronto (dados fictícios)**: API, web, painel, worker OCR e app Android; publicação em contêiner no Easypanel.
- **Pendente para o piloto real**:
  - aprovação do modelo de reconhecimento (PoC com a ficha modelo, na empresa — P17);
  - aprovação da ficha modelo para uso em campo (P24);
  - frota Android e MDM confirmados pela TI (P14);
  - fichas oficiais de cartões mecânico e FORCE;
  - políticas de retenção e autorização.
- **Futuro**: integração com IBM Maximo e Active Directory.

---

<!-- _class: dense -->

# Lições para usar IA no desenvolvimento de sistemas

1. **Especifique primeiro**: requisitos numerados e testes dão um alvo verificável.
2. **Escreva as regras do jogo** (constituição).
3. **Peça perguntas, não suposições**.
4. **Itere no documento**, onde mudar é barato.
5. **Dê um roteiro de leitura**, não um prompt solto.
6. **Exija evidência**: testes, comandos, real × simulado.
7. **Registre decisões** (ADR) no mesmo commit do código.
8. **Proteja os dados**.
9. **Mantenha a pessoa no comando**.

---

# Obrigado

**Repositório**: `ztechbr/app-manutencao`

Para começar: `README.md` → `create.md` → `docs/adr/README.md` → `specs/001-mvp/spec.md`

Perguntas?
