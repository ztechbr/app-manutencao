# Registro de implementação por tarefa — MVP sintético (2026-12-03)

Execução do roteiro [create.md](../../create.md). Estados: **Implementado/validado** (código + teste automatizado
executado), **Parcial** (código entregue, critério de aceite depende de item externo), **Bloqueado/pendente**
(depende de hardware, aprovação, modelo ou ambiente da fábrica). Nenhuma tarefa autoriza implantação industrial.
Evidência **real** = executada nesta máquina; **simulada** = emulador, contêiner ou dados sintéticos.
Decisões e pendências: [registro de decisões](../decisoes.md). Comandos: [operacao.md](operacao.md).

## Ambiente efetivamente usado

Windows 11 (notebook de desenvolvimento, sem MDM), Python 3.14.3 (`.venv`), SQLite (banco único desde o ADR-025; SQL Server 2022 em
Docker usado até a 0.2.0), JBR 21 do Android Studio, Gradle 9.6.0 (wrapper), AGP 9.4.0, Kotlin 2.4.21,
compileSdk 37, AVD `test_api34` (x86_64, Android 14). Nenhum aparelho físico, MDM, PKI corporativa ou rede da fábrica.

## Tarefas

| Tarefa | Estado | Arquivos principais | Evidência |
|---|---|---|---|
| T001 Constituição e pendências | Implementado | `docs/decisoes.md` | Leitura integral dos 38 documentos; divergências registradas (hoje DI-01…DI-09 e ADR-022/023) |
| T002 Modelos e regras por tipo | Parcial | `backend/maximolock/domain/cards.py`, `mobile/domain/.../CardRules.kt` | ELETRICO-v1 homologado no código; MECANICO/FORCE como `-prototipo` (aprovação pendente) — `test_domain_contracts.py` |
| T003 Fixtures sintéticas | Implementado | `contracts/fixtures/*.json`, `backend/maximolock/seed.py` | Mesmos vetores validados em Python (34 testes) e Kotlin (5 suítes) |
| T038 Gates de qualidade | Implementado | `pyproject.toml`, `tools/check_source_lines.py` | `ruff check .` OK; `mypy` strict OK (56 arquivos); guard de linhas OK com limite 3000/alerta 2500 (ADR-014) |
| T004 PoC câmera/SQLite/build Android | Parcial (simulado) | `mobile/app/...` | APK debug compilado; CameraX capturou no emulador; Room+SQLCipher abriu com chave do Keystore. Aparelho real e release assinado pendentes |
| T005 PoC OCR/HTR embarcado | **Bloqueado** | `mobile/app/.../recognition/Recognizer.kt` | Sem modelo PP-OCRv5 convertido, licença e hash aprovados; app informa "Modelo de leitura não provisionado" e segue manual (verificado no emulador) |
| T006 Domínio, estados, migrations | Implementado/validado | `backend/maximolock/domain/`, `backend/migrations/versions/` | 34 testes de domínio/contrato; `test_migrations_store.py` (sem drift; reexecução preserva dados) |
| T007 Autenticação, provisionamento, RBAC | Implementado/validado | `services/auth.py`, `api/deps.py` | `test_security_admin.py` (bloqueio por tentativas, dispositivo, canal, perfil, unidade) |
| T008 Cadastros, importação, propostas | Implementado/validado | `services/catalog.py`, `services/imports.py` | Importação com erro por linha; proposta → CRIAR_OFICIAL/MAPEAR/REJEITAR (`test_security_admin.py`, `test_web.py`) |
| T009 Câmera e área privada | Parcial (simulado) | `EvidenceVault.kt`, `KeyManager.kt`, `infra/evidence_store.py` | Foto cifrada AES-GCM no `noBackupFilesDir`; servidor MLE1 com AAD e adulteração detectada (`test_migrations_store.py`) |
| T010 Fluxo Foto → Conferir → Salvar | Implementado (simulado) | `ui/screens/*.kt`, `RecordViewModel.kt` | Fluxo completo no emulador ([evidência](evidencia-emulador-2026-12-03.md)); sem teste de usabilidade com luvas/campo |
| T011 Abertura + outbox durável | Implementado (simulado) | `CardRepository.kt` (transação Room única), `SyncEngine.kt` | Registro offline sobreviveu a `am force-stop` e foi drenado ao voltar a rede |
| T012 DESBLOQUEIO, foto final, OS não verificada | Implementado/validado | `card_apply.py`, `CardRepository.saveUnlock` | Emulador: "Desbloqueio confirmado" após foto final; `test_flow_integrated.py` |
| T013 Ambiente Windows + SQLite (ADR-025) | Parcial (simulado) | `backend/maximolock/infra/db.py`, `DockerFile_controle` | Banco SQLite com WAL, `synchronous=FULL` e `BEGIN IMMEDIATE`; suíte completa e contêiner validados. Windows Server 2019 da fábrica pendente |
| T014 API, inbox, deduplicação | Implementado/validado | `services/sync.py`, `api/routes_core.py` | Reuso de eventId, hash divergente, versão base, conflito preservado (`test_flow_integrated.py`) |
| T015 Upload de fotos com hash e ACK | Implementado/validado | `services/evidence.py` | Hash divergente/imagem falsa rejeitados; ACK independente do evento |
| T016 Sincronização cliente | Implementado (simulado) | `SyncEngine.kt`, `SyncWorker.kt`, `CatalogRepository.kt` | Delta de catálogo e cursor de cartões aplicados no emulador; retry exponencial do WorkManager |
| T017 Conflitos, auditoria, correções | Implementado/validado | `services/admin.py`, `card_apply.py` | Web+mobile concorrentes → um aceito, outro conflito com decisão auditada |
| T018 Dashboard Streamlit | Implementado/validado | `dashboard/maximolock_dash/`, `services/dashboard.py` | Janela civil AT22/31–34 nos vetores; render escapado e aviso de desatualização (`dashboard/tests`) |
| T019 Admin web e acesso a evidências | Implementado/validado | `web/routes_admin_web.py`, `web/routes_cards_web.py` | Foto só OPERADOR/ADMIN com auditoria; CONSULTA bloqueado (`test_security_admin.py`, `test_web.py`) |
| T020 HTR embarcado integrado | **Bloqueado** por T005 | `Recognizer.kt`, `RecordViewModel.read` | Porta, timeout 5 s, cancelamento e "não sobrescrever edição humana" implementados; inferência real ausente |
| T026 Ranking/matrícula/candidatos | Implementado/validado | `contracts/ranking.md`, `domain/ranking.py`, `Ranking.kt` | Vetores idênticos Python/Kotlin; emulador: N3MO3 → N3M03/N3M08/N3M09, 0047 → João Silva. Métricas top-1/top-3 reais pendentes (sem corpus) |
| T027 Catálogo hierárquico | Implementado/validado | `domain/tags.py`, `TagRules.kt` | Níveis área/equipamento/dispositivo; filtro direto/relacionado no painel |
| T028 PoC web/OCR servidor | Parcial | `web/routes_record_web.py`, `ocr_worker/` | Upload, fila, polling e cancelamento validados; OCR real sem modelo aprovado |
| T029 Web operacional | Implementado/validado | `backend/maximolock/web/` | 9 testes: login, CSRF, abertura/DESBLOQUEIO, idempotência, provisório, perfis, OCR, XSS, CSS local |
| T030 Worker OCR isolado | Parcial | `ocr_worker/maximolock_ocr/` | Reivindicação atômica, timeout por processo filho, descarte após cancelamento (5 testes). Carga/latência ADR-011 pendentes |
| T021 E2E | Parcial | `test_flow_integrated.py`, evidência do emulador | Automatizados: API/web/painel. Mobile e2e manual via adb (não automatizado em CI) |
| T022 Backup/restore conjunto | Implementado/validado | `backend/maximolock/backup.py`, [operacao.md](operacao.md) | `test_backup.py`: manifesto SHA-256, destino vazio, adulteração detectada, referências × arquivos, `integrity_check` na cópia e antes de restaurar |
| T039 Lockfiles e versões | Parcial | `pyproject.toml`, `requirements.lock.txt`, `mobile/gradle/libs.versions.toml`, `tools/build_css.py` | Versões exatas; Tailwind v4.3.5 com SHA-256 oficial. SBOM/SCA e verificação de dependências Gradle pendentes |
| T040 Contratos e migrations | Implementado | `contracts/`, `backend/migrations/`, `mobile/app/schemas/` | Alembic roll-forward; Room schema v1 exportado. Migração Room v1→v2 ainda inexistente |
| T043 / ADR-024 Contêiner/Easypanel | Implementado (simulado) | `DockerFile_controle`, `DockerFile_dashboard` (desde 09/12/2026; antes `Dockerfile` único, removido), `docker/`, `.dockerignore`, `executar.bat` | Build local; `api` + `dashboard` healthy; migrations, seed, worker; volume preservado no reinício; UID 10001. `executar.bat` subiu API, worker e painel. Em 09/12/2026 o `controle` foi publicado no Easypanel (`/api/v1/health` OK); build local das duas imagens novas e decisão de exposição externa (P23) pendentes |
| ADR-025 SQLite no servidor | Implementado/validado | `infra/db.py`, `backup.py`, `tests/test_sqlite_server.py` | Só SQLite aceito; pragmas; 8 threads × 25 leitura→escrita = 200 exatos (a configuração anterior perdia 144). Carga real e queda de energia no host pendentes |
| T044 / ADR-024 Servidor no Android | Implementado (simulado) | `ServerUrl.kt`, `ServerConfig.kt`, `AppViewModel.kt`, `SessionScreens.kt` | 3 testes `ServerUrlTest`; emulador trocou para um 2º servidor, fez login nele e voltou ao padrão ([evidência](evidencia-emulador-2026-12-03.md)). Bloqueio com pendências não exercitado |
| T045 / ADR-026 Senha da TI | Implementado | `AdminPassword.kt`, `ServerConfig.kt`, `AppViewModel.kt`, `SessionScreens.kt`, `app/build.gradle.kts` | 4 testes `AdminPasswordTest`; APK debug compilado. Desbloqueio no emulador pendente |
| T046 Consolidação documental | Implementado | `docs/adr/`, `docs/decisoes.md`, `docs/esclarecimentos.md`, `specs/001-mvp/` | Série única ADR-001–ADR-026, registro DI/P único, RF24/RNF18/AT107–109 na spec (09/12/2026) |
| T047 / ADR-027 Exportação e importação de cadastros | Implementado/validado | `services/imports.py`, `web/routes_admin_web.py`, `api/routes_admin.py`, `templates/admin.html` | 3 testes em `test_security_admin.py` (exportar → editar → reimportar sem duplicar; *upsert* por chave natural; download web) — 10/12/2026 |
| T048 / ADR-020 PoC da ficha modelo | Parcial | `contracts/ficha-layout.json`, `tools/render_ficha.py`, `docs/poc-ficha/` | Contrato de 13 campos, ficha `ML-ELE-L1` e 3 testes (`test_ficha_layout.py`, AT111). Marcadores, recortes, reconhecimento e corpus pendentes (P17, P24) |
| T049 / ADR-028 Usuários e senhas | Implementado/validado | `services/users.py`, `web/routes_admin_web.py`, `templates/usuarios.html`, `tests/test_users_admin.py` | Criar, editar, desativar e redefinir senha; política de senha, encerramento de sessões, proteção contra autobloqueio e auditoria; 3 testes (AT113–AT115) |
| T023, T031–T037, T041, T042 | Pendente | — | Dependem de threat model, MDM, pentest, aprovações P14–P21 e piloto |
| T024, T025, T037 | Futuro (não executar) | — | Maximo real, AD e TV fora do MVP |

## Resultado dos gates (última execução)

| Gate | Comando | Resultado |
|---|---|---|
| Lint Python | `.venv/Scripts/python -m ruff check .` | OK |
| Tipos | `.venv/Scripts/python -m mypy -p maximolock -p maximolock_ocr -p maximolock_dash` | OK, 57 arquivos |
| Testes Python (SQLite) | `.venv/Scripts/python -m pytest` | 90 passed (10/12/2026) |
| Domínio Kotlin | `mobile/gradlew :domain:test` | 12 testes (5 contrato + 3 `ServerUrlTest` + 4 `AdminPasswordTest`), 0 falhas (08/12/2026) |
| Build Android | `mobile/gradlew :app:assembleDebug` | APK debug gerado |
| Imagem Docker | `docker build -f DockerFile_controle .` e `-f DockerFile_dashboard .` | Imagem única anterior OK em 03/12/2026 (`api` e `dashboard` healthy); `controle` construído pelo Easypanel em 09/12/2026 |
| CSS | `python tools/build_css.py --offline` | `web.css` 13,7 kB; `dashboard.css` 4,4 kB |
| Linhas | `python tools/check_source_lines.py` | OK, nenhum arquivo acima de 3000 linhas nem alerta (limite ajustado — ADR-014) |

## Teste em campo (15/12/2026, propostos)

| Tarefa | Situação | Evidência | Observação |
|---|---|---|---|
| T050 / ADR-029 | Testado na tela | `Daos.kt`, `CardRepository.kt`, `MainActivity.kt`, `CardScreens.kt` | Lista de cartões abertos (RF28, AT116) |
| T051 / ADR-030 | Testado na tela | `RecordScreens.kt` | Campo Eletricista (RNF19, AT121) |
| T052 / ADR-031 | Testado na tela | `RecordScreens.kt` | Finalizar sem foto com confirmação (RF29, AT117) |
| T053 / ADR-032 | Testado na tela | `AppViewModel.kt`, `MainActivity.kt`, `RecordScreens.kt` | Voltar e Cancelar (RNF19, AT121) |
| T054 / ADR-033 | Testado na tela | `RecordViewModel.kt`, `CatalogRepository.kt`, `Ranking.kt` | Busca rápida, inclusive em modo avião (RF30, AT120); sem cronômetro |
| T055 / ADR-034 | Testado na tela | `CardScreens.kt`, `CameraScreen.kt`, `CardRepository.kt`, `MainActivity.kt` | Foto final depois do desbloqueio (RF29, AT118) |
| T056 / ADR-035 | Parcial | `CatalogRepository.kt` | Contorno no app testado; `hasMore` no servidor pendente (AT122) |

Gates em 15/12/2026: `:app:assembleDebug` e `:domain:test` sem erros. Não foram criados testes automatizados novos nem executados os testes do backend.
