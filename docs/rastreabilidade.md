# Matriz de rastreabilidade

Cobertura documental planejada, não execução. Tarefas e testes futuros identificados. O comando analyze ainda não foi executado.

| Requisito | Tarefas relacionadas | Teste principal | Fase |
|---|---|---|---|
| RF01 | T007, T021 | AT01 | MVP |
| RF02 | T008, T016, T021, T026 | AT02, AT41, AT46 | MVP |
| RF03 | T008, T021, T026 | AT03, AT44 | MVP |
| RF04 | T004, T009, T015, T021 | AT04 | MVP |
| RF05 | T005, T020, T021, T026 | AT05, AT36–39, AT42, AT47 | MVP |
| RF06 | T010, T020, T021, T026 | AT06, AT37–39, AT41–45, AT47–48 | MVP |
| RF07 | T002, T006, T010, T011, T021 | AT07 | MVP |
| RF08 | T002, T006, T012, T021 | AT08 | MVP |
| RF09 | T004, T006, T011, T016, T021 | AT09 | MVP |
| RF10 | T014, T015, T016, T021 | AT10 | MVP |
| RF11 | T018, T021 | AT11, AT22, AT31–35 | MVP |
| RF12 | T017, T021 | AT12 | MVP |
| RF13 | T006, T012, T021 | AT13 | MVP |
| RF14 | T002, T006, T010, T021 | AT14 | MVP |
| RF15 | T002, T011, T012, T021 | AT15 | MVP |
| RF16 | T008, T017, T019, T021 | AT16 | MVP |
| RF17 | T007, T018, T019, T021 | AT17 | MVP |
| RF18 | T024 | AT18 | Futuro |
| RF19 | T025 | AT19 | Futuro |
| RF20 | T005, T008, T010, T020, T021, T026 | AT41–48 | MVP |
| RF21 | T005, T008, T010, T018, T021, T027 | AT49–56 | MVP |
| RNF01 | T003, T005, T009, T020 | AT20 | MVP |
| RNF02 | T007, T013, T019 | AT20 | MVP |
| RNF03 | T006, T011, T014, T016 | AT21/23 | MVP |
| RNF04 | T009, T015, T017 | AT21/30 | MVP |
| RNF05 | T004, T010, T018, T020, T021 | AT25, AT37–38 | MVP |
| RNF06 | T003, T004, T005, T013, T020, T021 | AT25, AT36–40 | MVP |
| RNF07 | T013, T022 | AT24 | MVP |
| RNF08 | T001, T023 | AT26 | MVP |

## Princípios → evidência prevista
I (segurança): RF13–15, AT29, validação NR-10; II (privacidade): RNF01/02, AT20; III (revisão humana): RF05/06, AT05/06; IV (offline e integridade): RF09/10, AT21/23/28; V (auditoria): RF12, AT30; VI (modularidade): plano e ADR PoC, RF18 futuro; VII (qualidade): RNF08, AT26. Revisar após cada execução do Spec Kit.

VIII (adoção e rapidez): RF05/06/09/10, RNF05/06, ADR-008, AT36–40. AT40 também cobre RF09/10 e RNF03; AT36 cobre RNF01; AT38 cobre RF04/09.

RF20/RN09/ADR-009: princípios III e VIII; testes AT41–48; T026 integrada a T005/T008/T010/T020 e gate T021/T023. A avaliação compara OCR bruto, sugestões e valor confirmado sem confundir precisão de OCR com precisão assistida.

RF21/RN10/P12: princípios I, III, IV, VIII; T027 e AT49–56; validação de escopo e dashboard sem cascata. Ver docs/tag-hierarchy.md.

## Cobertura rc6
| Requisito | Tarefas | Testes | Fase |
|---|---|---|---|
| RF22 | T028 T029 T030 T021 T023 | AT57 AT60 AT61 AT62 AT63 AT64 | MVP |
| RF23 | T028 T030 T021 T023 | AT58 AT59 AT61 AT63 AT64 | MVP |
RN11: princípios I–VIII aplicáveis, T029/T030 e AT57–64. AT60 complementa RF10; AT62 complementa RF11; AT63 complementa RF05/RNF01; AT64 complementa RNF06. Evidências de execução pendentes.

## rc7
| Requisito | Tarefas | Testes | Escopo |
|---|---|---|---|
| RNF09 | T032 T035 T036 | AT65–67 AT80–81 | MVP |
| RNF10 | T031 T034 T036 | AT68–70 AT84 | MVP |
| RNF11 | T033 T036 | AT71–74 | MVP |
| RNF12 | T033 T034 T036 | AT75–79 | MVP |
| RNF13 | T035 T036 | AT80–84 | MVP |
| RNF14 | T037 | AT85–88 | Futuro |
Princípio IX: RNF09–14. Evidências pendentes.

## rc8
| Requisito | Tarefas | Testes | Escopo |
|---|---|---|---|
| RNF15 | T038 T042 | AT89–91 | MVP |
| RNF16 | T039 T041 T042 | AT92–94 AT100 | MVP |
| RNF17 | T040 T041 T042 | AT95–99 | MVP |
Princípio X → RNF15 / guard e revisão. Princípio XI → RNF16–17 / matriz de versões, migrações e runbook com evidências.

## Decisões rc11

| ADR | Requisitos | Tarefas | Testes principais |
|---|---|---|---|
| 001 | RF04 RNF09 | T004 T032 | AT25 AT65–67 |
| 002 | RF09 RNF12 RNF17 | T006 T033 T040 | AT09 AT75 AT95–96 AT101 |
| 003 | RF08 RF10 RF11 | T016 T021 | AT10 AT60 AT101 |
| 004 | RF10 RF12 RNF11 | T014 T033 T035 | AT60 AT71 AT82 |
| 005 | RF11 RF17 RF22 | T018 T029 T036 | AT11 AT17 AT57 AT102 |
| 006 | RF05 RF23 RNF06 | T005 T028 T030 | AT36–38 AT63–67 |

Layout rc12: T010 e AT103 para o app, T018 e AT104 para o painel, T029 e AT105 para web e recursos locais.

ADR-021 → T018, T029, T038, T039 → AT103–106.

## Resultados da implementação sintética — 2026-12-03

Execução registrada em [registro-tarefas](implementacao/registro-tarefas.md). "Automatizado" = teste no repositório
executado com sucesso; "Emulador" = [evidência manual via adb](implementacao/evidencia-emulador-2026-12-03.md);
"Pendente" = depende de hardware, modelo, aprovação ou ambiente da fábrica. Nada aqui homologa piloto.

| Requisito | Caso AT | Resultado | Evidência |
|---|---|---|---|
| RF01 RNF11 | AT01, AT71, AT72, AT74 (parcial) | Automatizado | `test_security_admin.py` (perfil, unidade, dispositivo revogado, bloqueio por tentativas); emulador: login online e concessão 12 h. MDM/MFA pendentes |
| RF02 RF20 | AT02, AT41, AT46 | Automatizado + Emulador | Importação com erro por linha; matrícula `0047` texto; delta de catálogo aplicado offline |
| RF03 | AT03, AT28, AT44, AT52 | Automatizado + Emulador | Proposta provisória mobile offline e web; decisão administrativa auditada |
| RF04 RF22 | AT04, AT57 | Automatizado + Emulador | Fotos inicial/final com hash e fase; web por arquivo, sem câmera |
| RF05 RF23 | AT05, AT36–39, AT47, AT58, AT63, AT64 | **Pendente** | Sem modelo aprovado (P17); apenas porta, timeout, cancelamento e fallback manual validados |
| RF06 RF20 | AT06, AT42, AT43, AT45, AT48, AT59 | Automatizado + Emulador | Vetores de ranking idênticos Python/Kotlin; top-3 em botões; data exige confirmação; leitura tardia não sobrescreve edição |
| RF07 RF21 | AT07, AT49–51, AT53 | Automatizado | Dois cartões na mesma TAG; níveis área/equipamento/dispositivo |
| RF08 | AT08, AT29 | Automatizado + Emulador | DESBLOQUEIO antes da abertura rejeitado; protótipos MECÂNICO/FORCE sinalizados; sem comando a CLP |
| RF09 RF15 | AT09, AT15, AT28, AT40 | Emulador | Fila Room sobreviveu a `force-stop` em modo avião e drenou ao voltar a rede |
| RF10 RNF03 | AT10, AT21, AT23, AT60, AT101 (parcial) | Automatizado | Idempotência por eventId+hash, conflito preservado, foto com hash divergente rejeitada |
| RF11 | AT11, AT22, AT31–34, AT53, AT54, AT62 | Automatizado | Janela civil America/Sao_Paulo nos vetores; destaque até baixa; painel Streamlit renderizado ao vivo |
| RF12 RF16 | AT12, AT16, AT30 | Automatizado | Correção só ADMIN com motivo; conflito decidido com auditoria |
| RF13 | AT13 | Automatizado | "Integração futura"/"Referência não verificada"; nenhuma OS aprovada |
| RF14 | AT14, AT29 | Automatizado | Modelos versionados; FORCE documental |
| RF17 RNF02 | AT17, AT20 (parcial), AT61, AT102 (parcial) | Automatizado | Foto negada a CONSULTA/painel; painel somente leitura; CSP `self` |
| RF18 RF19 | AT18, AT19, AT27 | Futuro | Não executar no MVP |
| RNF04 RNF12 | AT75, AT77, AT78 | Automatizado (parcial) | Evidências AES-GCM com AAD; upload malformado rejeitado; CSRF e XSS bloqueados. Inspeção de dispositivo e TLS pendentes |
| RNF07 RNF13 | AT24, AT82 | Automatizado (SQLite) | `test_backup.py`; RPO/RTO não medidos (P05) |
| RNF15 | AT89–91 | Automatizado | ruff, mypy strict, guard de linhas (limite 3000, alerta 2500 — ADR-014) OK |
| RNF16 | AT92 | Parcial | Versões exatas e lock; Tailwind com hash; SBOM/SCA pendentes |
| RNF17 | AT95–99 | Parcial | Alembic sem drift e reexecução segura; migração Room v1→v2 ainda inexistente |
| Layout | AT103–105 | Parcial | Telas M01–M19 (sem M04 separada) e W01–W08 + admin implementadas com tokens Stitch; revisão visual em aparelho de campo e navegadores homologados pendente |

## Implementação 0.2.0–0.6.0

| Requisito | Tarefas | Testes | Decisão | Situação |
|---|---|---|---|---|
| RF24 | T044 T045 | AT107 AT108 | ADR-024, ADR-026 | `AdminPasswordTest` (4) e `ServerUrlTest` (3) automatizados; troca de servidor exercitada no emulador; desbloqueio por senha no emulador pendente |
| RNF18 | T043 | AT109 | ADR-024, ADR-025 | Imagem única validada em Docker Desktop (03/12/2026); `controle` publicado no Easypanel a partir do `DockerFile_controle`; build local das duas imagens novas pendente |
| RNF08 | T046 | AT26 | ADR-001 | Série única ADR-001–ADR-026, registro [decisoes](decisoes.md) e spec consolidados em 09/12/2026 |
| RF25 | T047 | AT110 | ADR-027 | Exportação XLSX e importação com *upsert* automatizadas (3 testes); exercício na instância publicada pendente |
| RF26 | T048 | AT111, AT112 | ADR-020 (emenda) | Contrato de campos, ficha `ML-ELE-L1` e gerador com teste (AT111); PoC em aparelho (AT112) planejada, depende de P17 e P24 |
| RF27 | T049 | AT113, AT114, AT115 | ADR-028 | Criação, edição, desativação e redefinição de senha automatizadas (3 testes); exercício na instância publicada pendente |

## Teste em campo (15/12/2026, propostos)

| Requisito | Tarefas | Testes | Decisão | Situação |
|---|---|---|---|---|
| RF05 | T005 T048 | AT36–40, AT112 | ADR-008 (emenda), ADR-020 | **Pendente**: sem modelo (P17); em campo vale a entrada manual assistida. PoC da ficha para implementação futura |
| RF28 | T050 | AT116 | ADR-029 | Testado na tela (14/12/2026); sem teste automatizado |
| RF29 | T052 T055 | AT117, AT118 | ADR-031, ADR-034, ADR-005 | Testado na tela (15/12/2026); sem teste automatizado |
| RF30 | T054 T056 | AT119, AT120, AT122 | ADR-033, ADR-035 | Testado na tela, inclusive em modo avião; correção de `hasMore` no servidor e teste AT122 pendentes |
| RNF19 | T051 T053 | AT121 | ADR-030, ADR-032 | Testado na tela (14 e 15/12/2026) |
