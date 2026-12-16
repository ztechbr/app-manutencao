# Alterações e achados para o Zaroni

Branch local `teste-local-ricardo`, a partir do commit acf1106 (0.7.0).

## Alterações no código

### RM-01 · Lista de cartões pendentes de desbloqueio · 14/12/2026
- **O que e por quê:** no teste em campo, a tela "Localizar cartão" abria vazia e exigia digitar o número. Agora, com a busca vazia, ela lista os cartões em `ABERTURA_REGISTRADA` que estão no aparelho, do mais recente para o mais antigo. Funciona offline; servidor sem mudança.
- **Arquivos** (em `mobile/app/src/main/kotlin/br/maximolock/app/`): `data/db/Daos.kt` (consulta `openCards`), `data/repo/CardRepository.kt` (`openCards()`), `MainActivity.kt` (busca vazia chama `openCards()`), `ui/screens/CardScreens.kt` (carrega ao abrir; avisos ajustados).
- **Como testar:** com um ou mais cartões abertos, tocar em "Registrar DESBLOQUEIO" na tela inicial: eles aparecem sem digitar nada. Sem cartões abertos, aparece "Nenhum cartão aguardando desbloqueio neste aparelho."
- **Documento a atualizar:** spec/tarefas do MVP (tela M13, localizar cartão).
- **Situação:** compila, testes do módulo `domain` passam, instalado no Galaxy A32; testado na tela (lista de pendentes apareceu).

Combinado na reunião de 10/12: cada alteração entra como requerimento de mudança, neste modelo:

- **RM-NN · título · data**
- O que precisa mudar e por quê
- Arquivos afetados
- Como testar (resultado esperado)
- Documento a atualizar (ADR, spec, tarefas)

### RM-02 · Campo Executor na abertura pelo celular · 14/12/2026
- **O que e por quê:** o servidor marca `executor` como pendência na abertura (`Opening.missing_fields`), mas a tela de abertura do app não tinha o campo. O app já enviava `executor` no payload; faltava só a escolha na tela.
- **Arquivo:** `mobile/app/src/main/kotlin/br/maximolock/app/ui/screens/RecordScreens.kt` (um `FieldRow("Executor", …)` abaixo de "Operador").
- **Como testar:** novo bloqueio pelo celular → em "Conferir abertura", escolher o Executor → no site, o cartão não mostra `executor` nas pendências.
- **Documento a atualizar:** spec/tarefas do MVP (tela de conferência da abertura).
- **Situação:** compila, testes do módulo `domain` passam, instalado no Galaxy A32; testado na tela (cartão 75009: campo chegou ao servidor).

### RM-03 · Desbloqueio sem foto com segunda confirmação · 14/12/2026
- **O que e por quê:** no teste, o desbloqueio sem foto era salvo sem deixar claro que a baixa ficaria pendente. Agora, sem foto final, o botão é "Finalizar sem foto" e pede nova confirmação.
- **Arquivo:** `mobile/app/src/main/kotlin/br/maximolock/app/ui/screens/RecordScreens.kt` (`ReviewScreen`: `AlertDialog` de confirmação).
- **Como testar:** desbloquear sem foto → tocar "Finalizar sem foto" → "Voltar" não salva; "Sim, finalizar sem foto" salva e o site mostra "baixa pendente". Com foto, o botão continua "Salvar DESBLOQUEIO".
- **Regra inalterada:** o servidor segue exigindo foto final para confirmar a baixa (`refresh_baixa`, ADR-005).
- **Documento a atualizar:** spec/tarefas do MVP (tela de desbloqueio).
- **Situação:** compila, testes do módulo `domain` passam, instalado no Galaxy A32; testado na tela em 15/12/2026 (finalizou sem foto, baixa pendente).

### RM-04 · Voltar e Cancelar na conferência · 15/12/2026
- **O que e por quê:** depois da foto, "Voltar" caía em "Lendo ficha" e devolvia à mesma tela. Agora volta à foto, e há um botão "Cancelar" que leva ao início.
- **Arquivos** (em `mobile/app/src/main/kotlin/br/maximolock/app/`): `ui/AppViewModel.kt`, `MainActivity.kt`, `ui/screens/RecordScreens.kt`.
- **Como testar:** abertura com foto → "Voltar" mostra a foto; "Cancelar abertura" vai ao início.
- **Situação:** compila, testes do módulo `domain` passam, instalado no Galaxy A32; "Voltar" e "Cancelar" testados em 15/12/2026.

### RM-05 · Busca de TAG mais rápida e rótulo "Eletricista" · 15/12/2026
- **O que e por quê:** com ~8.700 TAGs a sugestão demorava. O rótulo "Executor" passa a "Eletricista", como no cartão de papel.
- **Arquivos** (em `mobile/`): `app/.../ui/RecordViewModel.kt`, `domain/.../Ranking.kt`, `app/.../ui/screens/RecordScreens.kt`.
- **Como testar:** digitar `a0j01` em "Escolher TAG" e ver o tempo; na abertura, o campo se chama "Eletricista".
- **Situação:** compila, testes do módulo `domain` passam, instalado no Galaxy A32; testado na tela em 15/12/2026.

### RM-06 · Foto final depois do desbloqueio · 15/12/2026
- **O que e por quê:** quem finalizava sem foto não tinha como mandá-la depois; a baixa ficava pendente para sempre no app. Agora "Detalhe do cartão" tem o botão "Tirar foto final".
- **Arquivos** (em `mobile/app/.../`): `MainActivity.kt`, `ui/AppViewModel.kt`, `ui/screens/CardScreens.kt`, `ui/screens/CameraScreen.kt`, `data/repo/CardRepository.kt`.
- **Como testar:** Meus cartões → Ver detalhes no cartão com baixa pendente → Tirar foto final → Usar foto; a situação passa a "Desbloqueio confirmado" após o envio.
- **Situação:** compila, testes do módulo `domain` passam, instalado no Galaxy A32; testado na tela em 15/12/2026 (baixa confirmada).

### RM-07 · Sincronização completa dos cadastros · 15/12/2026
- **O que e por quê:** em cargas grandes de um só tipo, o servidor avisa que "não tem mais" após 500 registros e o app parava. Agora o app continua enquanto chegarem registros.
- **Arquivo:** `mobile/app/.../data/repo/CatalogRepository.kt`.
- **Para o Zaroni:** corrigir também o cálculo de `hasMore` em `backend/maximolock/services/catalog.py`.
- **Como testar:** sincronizar e buscar TAGs do fim da planilha.
- **Situação:** compila, testes do módulo `domain` passam, instalado no Galaxy A32; testado na tela em 15/12/2026 (TAGs e nomes apareceram; busca mais lenta).

### RM-08 · Busca de TAG com o catálogo completo · 15/12/2026
- **O que e por quê:** com todas as TAGs no aparelho, a busca ficou lenta. O app guarda as TAGs em memória e pula comparações sem resultado.
- **Arquivos** (em `mobile/`): `app/.../data/repo/CatalogRepository.kt`, `app/.../ui/AppViewModel.kt`, `domain/.../Ranking.kt`.
- **Como testar:** digitar `a0j01` duas vezes em "Escolher TAG"; repetir em modo avião.
- **Situação:** compila, testes do módulo `domain` passam, instalado no Galaxy A32; testado na tela em 15/12/2026 (busca mais rápida e funcionando em modo avião).

### RM-09 · Logo e ícone do app · 15/12/2026
- **O que e por quê:** o app não tinha ícone próprio. Logo: cadeado com furo de chave, em verde (cor do app).
- **Arquivos:** `assets/logo/` (SVG, ícone PNG e versão horizontal); `mobile/app/src/main/res/` (`drawable/ic_launcher_foreground.xml`, `mipmap-anydpi-v26/`, `values/ic_launcher_background.xml`); `mobile/app/src/main/AndroidManifest.xml` (`icon` e `roundIcon`).
- **Como testar:** instalar o APK e ver o ícone na tela inicial do celular.
- **Situação:** compila; falta instalar e ver no celular. Sem ADR (não é decisão de arquitetura).

### Documentação do SDD · 15/12/2026
- **O que e por quê:** ADRs, spec, tarefas e testes não refletiam o app depois do teste em campo. Entraram RF28–RF30, RNF19, AT116–AT122, emenda do ADR-008, notas nos ADR-005, 009, 013 e 024, e a situação de P17, P24 e P23. O ADR-020 não foi alterado (PoC da ficha para implementação futura).
- **Arquivos:** `docs/adr/` (005, 008, 009, 013, 024, README), `docs/decisoes.md`, `specs/001-mvp/` (spec, tasks, plan), `docs/acceptance-tests.md`, `docs/rastreabilidade.md`, `docs/implementacao/registro-tarefas.md`, `docs/mobile-ux-ai.md`, `docs/speckit-prompts.md`, `CHANGELOG.md`.
- **Cópias antigas:** `docsbkp/` (mesmos caminhos). Não vai para o pull request.

### ADRs para o pull request
RM-01 → [ADR-029](../adr/ADR-029.md) · RM-02 → [ADR-030](../adr/ADR-030.md) · RM-03 → [ADR-031](../adr/ADR-031.md) · RM-04 → [ADR-032](../adr/ADR-032.md) · RM-05 → [ADR-033](../adr/ADR-033.md) (busca) e [ADR-030](../adr/ADR-030.md) (rótulo) · RM-06 → [ADR-034](../adr/ADR-034.md) · RM-07 → [ADR-035](../adr/ADR-035.md) · RM-08 → [ADR-033](../adr/ADR-033.md)

## Achados
| Data | Achado | Sugestão |
|---|---|---|
| 13/12/2026 | `mobile/gradlew` está no Git sem permissão de execução; no Mac `./gradlew` falha com "permission denied" | `git update-index --chmod=+x mobile/gradlew` (contorno: `sh gradlew`) |
| 13/12/2026 | Reconhecimento não lê a foto: modelo não provisionado (P17) | Ver fase 3 do PLANO.md |
| 13/12/2026 | `RecordViewModel.read` usa só o campo `serial` | Estender aos campos de `contracts/ficha-layout.json` |
| 13/12/2026 | Zaroni citou leitura que tenta localizar os campos; o GitHub (acf1106) ainda não tem isso | Confirmar se falta enviar o código |
