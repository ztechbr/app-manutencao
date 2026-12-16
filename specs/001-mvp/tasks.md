# Tarefas — 001-mvp

Proposta de backlog, nenhuma tarefa concluída. T001–T023 são MVP; T024–T025 são registro de backlog futuro, não executar nesta feature. T020 e T030 obrigatórias, com escolha de modelo condicionada ao gate PoC; eventual mudança de escopo exige aprovação. Pendências operacionais bloqueiam implantação real, não protótipo sintético. O agente deve detalhar caminhos de código após ADR e manter IDs de requisito.

| ID | Fase | Tarefa | Dependências | Requisitos |
|---|---|---|---|---|
| T001 | 0 | Revisar constituição, decisões e matriz de pendências | — | RNF08 |
| T002 | 0 | Validar modelos e regras por tipo; registrar pendências e gates | T001 | RF07 RF08 RF14 RF15 |
| T003 | 1 | Inventariar dispositivos e preparar fixtures sintéticas | T001 | RNF01 RNF06 |
| T004 | 1 | PoC câmera, seletor, SQLite e build Android; registrar ADR | T003 T038 | RF04 RF09 RNF05 RNF06 |
| T005 | 1 | PoC OCR/HTR/modelo visual exclusivamente no dispositivo Android; métricas ADR-008 e decisão | T003 T038 | RF05 RNF01 RNF05 RNF06 |
| T006 | 2 | Criar domínio, estados, validação, migrations e testes | T004 | RF07 RF08 RF09 RF13 RF14 RNF03 |
| T007 | 2 | Implementar autenticação, provisionamento e RBAC | T006 | RF01 RF17 RNF02 |
| T008 | 2 | Implementar cadastros, importação, proposta e validação | T006 T007 | RF02 RF03 RF16 |
| T009 | 3 | Implementar câmera/seleção e área privada de evidências | T004 T006 | RF04 RNF04 RNF01 |
| T010 | 3 | Implementar fluxo simples, formulários, listas, edição e validação manual | T008 T009 | RF06 RF07 RF14 RNF05 |
| T011 | 3 | Implementar registro de abertura e outbox local durável | T010 | RF07 RF09 RF15 RNF03 |
| T012 | 3 | Implementar desbloqueio, evidência final, referência OS não verificada | T011 | RF08 RF13 RF15 |
| T013 | 4 | Provisionar ambiente de homologação Windows com SQLite (ADR-025) | T001 | RNF02 RNF06 RNF07 |
| T014 | 4 | API, persistência, versionamento, inbox e deduplicação | T006 T007 T013 | RF10 RNF03 |
| T015 | 4 | Upload protegido de fotos, hash, ACK e recuperação | T009 T014 | RF04 RF10 RNF04 |
| T016 | 4 | Sincronização cliente, retry, cursor e cache | T011 T014 T015 | RF02 RF09 RF10 RNF03 |
| T017 | 4 | Conflitos, auditoria e correções administrativas | T014 T016 | RF12 RF16 RNF04 |
| T018 | 5 | Dashboard Streamlit: destaque sem limite até baixa confirmada, neutro por três datas civis, histórico, filtros e atualização | T014 T016 | RF11 RF17 RNF05 |
| T019 | 5 | Área administrativa web e acesso a evidências por perfil | T008 T017 | RF16 RF17 RNF02 |
| T020 | 6 | Integrar HTR embarcado, cancelamento, timeout, revisão humana e fallback manual | T005 T010 | RF05 RF06 RNF01 |
| T021 | 6 | Testes e2e de offline, segurança, concorrência e tipos | T012 T017 T018 T019 T020 T026 T027 T030 | RF01–17 RF20 RF21 RF22 RF23 RNF01–06 |
| T022 | 6 | Backup/restore conjunto SQL e arquivos; runbook de operação | T013 T015 | RNF07 |
| T023 | 6 | Revisar rastreabilidade, gates, evidências e entrega acadêmica | T021 T022 | RNF08 |
| T026 | 6 (PoC em T005) | Implementar e testar matching SQLite, matrícula textual, botões de candidatos, busca manual e proposta; medir top-1/top-3 e latência | T005 T008 T010 | RF02 RF03 RF05 RF06 RF20 RNF05 RNF06 |
| T027 | 6 (preparação nas fases 1–5) | Catálogo hierárquico, parser, ranking, migração, filtros e testes de não propagação | T005 T008 T010 T014 T016 T018 T026 | RF21 RF11 RF20 |
| T024 | Futuro | Especificar e homologar integração real Maximo | T023 | RF18 |
| T025 | Futuro | Especificar e homologar AD; avaliar TV separadamente | T023 | RF19 |

## Checklist de execução (não confundir com checklist de qualidade dos requisitos)

- [ ] T001 Revisar constituição, decisões e matriz de pendências
- [ ] T002 Validar modelos e regras por tipo; registrar pendências e gates
- [ ] T003 Inventariar dispositivos e preparar fixtures sintéticas
- [ ] T004 PoC câmera, seletor, SQLite e build Android; registrar ADR
- [ ] T005 PoC OCR/HTR/modelo visual exclusivamente no dispositivo Android; métricas ADR-008 e decisão
- [ ] T006 Criar domínio, estados, validação, migrations e testes
- [ ] T007 Implementar autenticação, provisionamento e RBAC
- [ ] T008 Implementar cadastros, importação, proposta e validação
- [ ] T009 Implementar câmera/seleção e área privada de evidências
- [ ] T010 Implementar fluxo simples, formulários, listas, edição e validação manual
- [ ] T011 Implementar registro de abertura e outbox local durável
- [ ] T012 Implementar desbloqueio, evidência final, referência OS não verificada
- [ ] T013 Provisionar ambiente de homologação Windows com SQLite (ADR-025)
- [ ] T014 API, persistência, versionamento, inbox e deduplicação
- [ ] T015 Upload protegido de fotos, hash, ACK e recuperação
- [ ] T016 Sincronização cliente, retry, cursor e cache
- [ ] T017 Conflitos, auditoria e correções administrativas
- [ ] T018 Dashboard: destaque sem limite até baixa confirmada, neutro por três datas civis, histórico, filtros e atualização
- [ ] T019 Área administrativa web e acesso a evidências por perfil
- [ ] T020 Integrar HTR embarcado, cancelamento, timeout, revisão humana e fallback manual
- [ ] T021 Testes e2e de offline, segurança, concorrência e tipos
- [ ] T022 Backup/restore conjunto SQL e arquivos; runbook de operação
- [ ] T023 Revisar rastreabilidade, gates, evidências e entrega acadêmica

## Critério de pronto
Teste correspondente executado e evidenciado, revisão de código, requisito rastreado, documentação atualizada, sem violação da constituição. Para homologação industrial, aprovações P01–P13 aplicáveis. Não marcar tarefas ou qualidade como concluídas apenas porque o documento foi gerado.

## Gates adicionais rc3 (parte de T004, T005, T010, T020 e T021)
- [ ] Empacotar/provisionar modelo e testar primeira execução offline após instalação autorizada.
- [ ] Testar latência, UI responsiva, timeout, cancelamento, persistência e ausência de inferência remota.
- [ ] Conduzir avaliação com profissionais representativos e registrar métricas ADR-008 antes de homologar.

## Gate rc4 (T005/T026/T021)
- [ ] Provar busca por matrícula textual com zeros, ranking de TAG e nome, homônimos e conflitos, botões e alternativa manual em modo avião.
- [ ] Comparar OCR bruto e assistido em amostras reservadas e catálogo representativo; medir latência total, top-1/top-3, abstenção, correções e adoção.
- [ ] T026 implementada e AT41–48 executados antes da aprovação do MVP; dependências e revisão humana preservadas.

## Gate rc5
- [ ] T027 entregue e AT49–56 executados; confirmar níveis e exceções, sugestões offline, filtros e ausência de cascata. T027 integra trabalhos das fases 3–6 e deve anteceder T021; não é dependência de T018 para evitar ciclo.
- [ ] Validar P12 e métricas ADR-008 antes do piloto.

## Backlog adicional rc6
| ID | Fase | Tarefa | Dependências | Requisitos |
|---|---|---|---|---|
| T028 | 1 | PoC navegador, upload, OCR/HTR servidor interno e ranking web; medir concorrência, latência e compatibilidade | T003 T038 | RF22 RF23 RNF01 RNF06 |
| T029 | 5 | Aplicativo web operacional, perfis, formulários, sugestões, imagem inicial/final, eventos idempotentes e conflitos cross-channel | T008 T014 T015 T017 T028 | RF22 RF03 RF06 RF07 RF08 RF10 RF17 RF20 RF21 |
| T030 | 6 | Integrar worker OCR web isolado, timeout/cancelamento, fallback manual e testes de carga e privacidade | T028 T029 | RF23 RF22 RNF01 RNF02 RNF05 RNF06 |

- [ ] T028: PoC web e ADR; metas ADR-011 e capacidade P13 a aprovar.
- [ ] T029: web operacional e persistência central, sem câmera, mesma regra de domínio.
- [ ] T030: reconhecimento web interno; AT57–64 executados e mobile sem dependência do worker.
T021 deve ocorrer após T030 e T027; T023 revisa evidências de ambos canais. Nenhuma tarefa concluída.

## Backlog rc7
| ID | Tarefa | Depende | Requisitos |
|---|---|---|---|
| T031 | Threat model, classificação, matriz zonas/fluxos, políticas internas | T001 | RNF10–14 |
| T032 | PoC Android/ORT/SQLCipher, release assinado, manifesto modelo, limites ADR-013 | T003 T031 T038 | RNF09 RNF06 |
| T033 | MDM, sessão offline, RBAC, criptografia e rotação | T007 T032 | RNF11 RNF12 |
| T034 | Hardening do proxy/SQL/API/worker, segmentação e teste egress | T013 T031 T030 | RNF10 RNF12 |
| T035 | SBOM, SCA/SAST, auditoria SIEM, backup/restore e privacidade | T022 T033 T034 | RNF13 |
| T036 | Pentest autorizado, evidências AT65–84, gate segurança/UX | T021 T032 T033 T034 T035 | RNF09–13 |
| T037 | Futuro: conector Maximo cloud, homologação contrato e egress | T023 P16 | RNF14 RF18 |
T023 depende de T036. T037 fora MVP. Nenhuma tarefa marcada concluída.

## Backlog rc8 (MVP, não executado)
| ID | Fase | Tarefa | Dependências | Requisito |
|---|---|---|---|---|
| T038 | 0 | ADR modular, lint/strict/formatter, guard de linhas e CI | T001 | RNF15 |
| T039 | 1 | Matriz de versões, lockfiles, SBOM e build local reproduzível quanto a entradas | T038 T032 | RNF16 |
| T040 | 2–4 | Contratos versionados, migrations SQLite/SQL, testes de preservação e compatibilidade | T038 T006 T014 T016 | RNF17 |
| T041 | 6 | Ensaio atualização SDK/modelo/backend, piloto simulado e recuperação sem perda | T039 T040 T035 | RNF16 RNF17 |
| T042 | 6 | Gate de engenharia e segurança AT89–100, aprovação P20/P21 | T038 T039 T040 T041 T036 | RNF15 RNF16 RNF17 |
T023 depende também de T042. T038 precede criação de código próprio, inclusive PoC. Não marcar concluído sem evidências. A migração e atualização são funcionalidades de manutenção, não autorização de instalação industrial.

## Critérios rc11 por entrega

T004 inclui captura CameraX e recuperação da tela Compose. T006 inclui DAO Room e migrations sem perda. T014 entrega API FastAPI com contrato versionado e banco SQLite (ADR-025). T016 e T021 exercitam AT101. T018 entrega o painel Streamlit consumindo a API. T029 mantém formulários Jinja2 e conflitos entre canais. T036 inclui AT102. T038 verifica os ADRs antes do bootstrap.

## Tarefas da implementação (0.2.0–0.6.0)

Implementadas com dados fictícios; evidências em [registro-tarefas](../../docs/implementacao/registro-tarefas.md). Não autorizam uso industrial.

| ID | Fase | Tarefa | Dependências | Requisitos |
|---|---|---|---|---|
| T043 | 6 | Imagens de contêiner por serviço (`controle`, `dashboard`), publicação no Easypanel e `executar.bat` para demonstração local | T013 T018 T039 | RNF18 |
| T044 | 4 | Tela "Servidor" no Android: validação da origem, teste de conexão, troca segura e endereço padrão do build | T016 T043 | RF24 |
| T045 | 4 | Senha da TI antes da tela "Servidor" (hash no build, limite de tentativas) | T044 | RF24 |
| T046 | 0 | Consolidação documental: série única de ADRs (ADR-001–ADR-026), registro DI/P único e spec atualizada | T001 | RNF08 |
| T047 | 2 | Exportação XLSX de cadastros e importação com *upsert* pela chave na administração web e na API ([ADR-027](../../docs/adr/ADR-027.md)) | T008 T019 | RF02 RF25 |
| T048 | 1 | PoC de OCR com ficha modelo: contrato de campos e layout, ficha imprimível, localização por marcadores, recorte por campo, reconhecimento com alfabeto restrito, uso de todos os campos na conferência (mobile e worker), corpus e métricas por campo ([ADR-020](../../docs/adr/ADR-020.md), [poc-ficha](../../docs/poc-ficha/README.md)) | T003 T005 T026 | RF05 RF06 RF23 RF26 |
| T049 | 2 | Gestão de usuários e senhas na administração web: criar, editar, desativar e redefinir senha, com política de senha, encerramento de sessões e auditoria ([ADR-028](../../docs/adr/ADR-028.md)) | T003 T019 | RF01 RF27 |

## Tarefas do teste em campo (15/12/2026, propostas)

Ajustes do app Android feitos a partir do teste num celular real; todos testados na tela. Requisitos RF28–RF30 e RNF19 acrescentados à spec. Detalhes em [ALTERACOES](../../docs/testes-ricardo/ALTERACOES.md).

| ID | Fase | Tarefa | Dependências | Requisitos |
|---|---|---|---|---|
| T050 | 4 | Lista de cartões aguardando desbloqueio em "Localizar cartão" ([ADR-029](../../docs/adr/ADR-029.md)) | T016 | RF28 |
| T051 | 4 | Campo Eletricista (`executor`) na abertura e no desbloqueio ([ADR-030](../../docs/adr/ADR-030.md)) | T004 | RF07 RNF19 |
| T052 | 4 | Desbloqueio sem foto com segunda confirmação; baixa pendente ([ADR-031](../../docs/adr/ADR-031.md)) | T004 | RF29 |
| T053 | 4 | Voltar sem tela transitória e botões Cancelar na conferência ([ADR-032](../../docs/adr/ADR-032.md)) | T004 | RNF19 |
| T054 | 4 | Busca de TAG rápida com catálogo grande ([ADR-033](../../docs/adr/ADR-033.md)) | T005 | RF20 RF30 |
| T055 | 4 | Foto final depois do desbloqueio ([ADR-034](../../docs/adr/ADR-034.md)) | T052 | RF29 |
| T056 | 4 | Sincronização completa dos cadastros; correção de `hasMore` no servidor pendente ([ADR-035](../../docs/adr/ADR-035.md)) | T016 | RF30 |

T048 começa pelo que não depende do modelo (contrato, ficha, marcadores e recortes). O reconhecimento e as métricas dependem de P17, e o uso da ficha em campo depende de P24. T005 e T020 passam a usar o contrato da ficha; T048 não substitui os gates do ADR-008.

**Situação do T048 em 15/12/2026:** o contrato de campos, a ficha `ML-ELE-L1` e o gerador existem. Localização por marcadores, recorte, reconhecimento e corpus ficam para implementação futura, e o ADR-020 não foi alterado. Testes dos T050–T056: AT116–AT122.
