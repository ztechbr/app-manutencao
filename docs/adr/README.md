# Decisões de arquitetura

Série única e cronológica, da baseline da especificação (rc1) até a implementação atual. A referência inicial é a [constituição](../../.specify/memory/constitution.md) ([ADR-001](ADR-001.md)). Decisões menores e pendências ficam no [registro de decisões](../decisoes.md); as respostas do solicitante, nos [esclarecimentos](../esclarecimentos.md).

Ratificação operacional e evidências de piloto continuam pendentes. Um ADR novo deve indicar o ADR que substitui ou emenda, o responsável e o impacto no backlog. Não se apaga ADR: os substituídos ficam como histórico.

## Linha do tempo

| Fase | ADR | Título | Situação |
|---|---|---|---|
| rc1 · baseline | [ADR-001](ADR-001.md) | Constituição e desenvolvimento dirigido por especificação | Vigente; constituição a ratificar |
| rc1 | [ADR-002](ADR-002.md) | Sistema documental no perímetro corporativo, Maximo futuro | Vigente; emendada na rc7 |
| rc1 | [ADR-003](ADR-003.md) | Identidade do cartão, serial e vínculo exclusivo com OS | Proposta |
| rc1–rc2 | [ADR-004](ADR-004.md) | Fuso corporativo e janela civil do dashboard | Proposta |
| rc1 | [ADR-005](ADR-005.md) | Evidências fotográficas e revisão humana obrigatórias | Proposta |
| rc1 | [ADR-006](ADR-006.md) | Identidade offline provisionada e acesso por perfil | Proposta |
| rc1 | [ADR-007](ADR-007.md) | Servidor central original: Windows Server, FastAPI, SQL Server Express, Streamlit | Banco substituído pelo ADR-025; restante detalhado pelos ADR-018/019 |
| rc3 | [ADR-008](ADR-008.md) | Reconhecimento exclusivamente embarcado no mobile e metas de adoção | Vigente; leitura ainda não entregue (emenda de 15/12/2026) |
| rc4 | [ADR-009](ADR-009.md) | Reconhecimento assistido por catálogos locais e matrícula | Vigente |
| rc5 | [ADR-010](ADR-010.md) | Hierarquia de TAGs informativa | Vigente |
| rc6 | [ADR-011](ADR-011.md) | Web operacional no PC com OCR no servidor interno | Vigente; emendada pelo ADR-022 |
| rc7 | [ADR-012](ADR-012.md) | Defesa em profundidade, segregação e cadeia de suprimentos | Proposta para aprovação |
| rc7 | [ADR-013](ADR-013.md) | Cliente móvel React Native e modelo OCR candidato | Framework substituído pelo ADR-015 |
| rc8 | [ADR-014](ADR-014.md) | Código limpo, limite de linhas e evolução segura | Vigente; limite emendado em 03/12/2026 |
| rc10 | [ADR-015](ADR-015.md) | Cliente Android nativo | Vigente |
| rc10 | [ADR-016](ADR-016.md) | Persistência local e evidências | Vigente |
| rc10 | [ADR-017](ADR-017.md) | Protocolo offline e concorrência | Vigente; emendada pelo ADR-023 |
| rc10 | [ADR-018](ADR-018.md) | API transacional Python | Vigente; banco substituído pelo ADR-025 |
| rc10–rc11 | [ADR-019](ADR-019.md) | Web operacional e dashboard | Vigente |
| rc10 | [ADR-020](ADR-020.md) | Inferência embarcada e worker do PC | Vigente; modelo pendente (P17); emendada em 10/12/2026 com a PoC da ficha modelo |
| rc13 | [ADR-021](ADR-021.md) | Tailwind CSS nas interfaces fora do Android | Vigente; larguras emendadas em 09/12/2026 |
| 0.1.0 · 03/12/2026 | [ADR-022](ADR-022.md) | Ranking de sugestões do web executado no servidor | Vigente |
| 0.1.0 · 03/12/2026 | [ADR-023](ADR-023.md) | Instante de registro no aparelho no envelope de eventos | Vigente |
| 0.2.0 · 03/12/2026 | [ADR-024](ADR-024.md) | Implantação em contêiner (Easypanel) | Demonstração; um Dockerfile por serviço desde 09/12/2026 |
| 0.3.0 · 03/12/2026 | [ADR-025](ADR-025.md) | SQLite como banco central do servidor | Vigente |
| 0.4.0 · 08/12/2026 | [ADR-026](ADR-026.md) | Configuração do servidor no app protegida por senha da TI | Vigente |
| 0.6.0 · 10/12/2026 | [ADR-027](ADR-027.md) | Exportação e importação de cadastros com atualização pela chave | Vigente |
| 0.7.0 · 10/12/2026 | [ADR-028](ADR-028.md) | Gestão de usuários e senhas na administração web | Vigente |
| Teste em campo · 15/12/2026 | [ADR-029](ADR-029.md) | Lista de cartões aguardando desbloqueio | Proposta |
| Teste em campo · 15/12/2026 | [ADR-030](ADR-030.md) | Campo Eletricista (executor) no app | Proposta |
| Teste em campo · 15/12/2026 | [ADR-031](ADR-031.md) | Desbloqueio sem foto com segunda confirmação | Proposta |
| Teste em campo · 15/12/2026 | [ADR-032](ADR-032.md) | Voltar e Cancelar na conferência | Proposta |
| Teste em campo · 15/12/2026 | [ADR-033](ADR-033.md) | Busca de TAG com catálogo grande | Proposta |
| Teste em campo · 15/12/2026 | [ADR-034](ADR-034.md) | Foto final depois do desbloqueio | Proposta |
| Teste em campo · 15/12/2026 | [ADR-035](ADR-035.md) | Sincronização completa dos cadastros | Proposta |

Sem ADR, por não serem decisões de arquitetura:
- rc9: terminologia **DESBLOQUEIO** (constituição);
- rc11: guard de linhas em Python e ausência de Node, cobertas pelos ADR-014 e ADR-021;
- rc12: protótipos Stitch e layout ([layout.md](../layout.md)).

## Referências e impacto

| ADR | Documentos de aplicação |
|---|---|
| [ADR-001](ADR-001.md) | [constituição](../../.specify/memory/constitution.md), [speckit-prompts](../speckit-prompts.md), [rastreabilidade](../rastreabilidade.md) |
| [ADR-002](ADR-002.md) | [maximo-integration](../maximo-integration.md), [nr10-compliance](../nr10-compliance.md), [architecture](../architecture.md) |
| [ADR-003](ADR-003.md) | [data-model](../data-model.md), [spec](../../specs/001-mvp/spec.md) |
| [ADR-004](ADR-004.md) | [architecture](../architecture.md), [acceptance-tests](../acceptance-tests.md) |
| [ADR-005](ADR-005.md) | [security](../security.md), [data-model](../data-model.md) |
| [ADR-006](ADR-006.md) | [security](../security.md), [sync](../sync.md) |
| [ADR-007](ADR-007.md) | [architecture](../architecture.md), [technology-stack](../technology-stack.md) |
| [ADR-008](ADR-008.md) | [mobile-ux-ai](../mobile-ux-ai.md), [ai-embedded-limits](../ai-embedded-limits.md), [spec](../../specs/001-mvp/spec.md) (RF05) |
| [ADR-009](ADR-009.md) | [mobile-ux-ai](../mobile-ux-ai.md), [ranking](../../contracts/ranking.md) |
| [ADR-010](ADR-010.md) | [tag-hierarchy](../tag-hierarchy.md) |
| [ADR-011](ADR-011.md) | [web-app](../web-app.md) |
| [ADR-012](ADR-012.md) | [cybersecurity-baseline](../cybersecurity-baseline.md), [security](../security.md) |
| [ADR-013](ADR-013.md) | [technology-stack](../technology-stack.md), [ai-embedded-limits](../ai-embedded-limits.md) |
| [ADR-014](ADR-014.md) | [engineering-standards](../engineering-standards.md), [update-lifecycle](../update-lifecycle.md) |
| [ADR-015](ADR-015.md) | [mobile-ux-ai](../mobile-ux-ai.md), [technology-stack](../technology-stack.md) |
| [ADR-016](ADR-016.md) | [data-model](../data-model.md), [security](../security.md) |
| [ADR-017](ADR-017.md) | [sync](../sync.md), [api-contracts](../api-contracts.md) |
| [ADR-018](ADR-018.md) | [architecture](../architecture.md), [api-contracts](../api-contracts.md) |
| [ADR-019](ADR-019.md) | [web-app](../web-app.md), [layout](../layout.md) |
| [ADR-020](ADR-020.md) | [ai-embedded-limits](../ai-embedded-limits.md), [mobile-ux-ai](../mobile-ux-ai.md), [poc-ficha](../poc-ficha/README.md), [data-model](../data-model.md) |
| [ADR-021](ADR-021.md) | [layout](../layout.md), [engineering-standards](../engineering-standards.md), [update-lifecycle](../update-lifecycle.md) |
| [ADR-022](ADR-022.md) | [web-app](../web-app.md), [ranking](../../contracts/ranking.md), [security](../security.md) |
| [ADR-023](ADR-023.md) | [api-contracts](../api-contracts.md), [sync](../sync.md) |
| [ADR-024](ADR-024.md) | [architecture](../architecture.md), [cybersecurity-baseline](../cybersecurity-baseline.md), [operacao](../implementacao/operacao.md) |
| [ADR-025](ADR-025.md) | [architecture](../architecture.md), [data-model](../data-model.md), [technology-stack](../technology-stack.md), [cybersecurity-baseline](../cybersecurity-baseline.md) |
| [ADR-026](ADR-026.md) | [mobile-ux-ai](../mobile-ux-ai.md), [cybersecurity-baseline](../cybersecurity-baseline.md), [operacao](../implementacao/operacao.md) |
| [ADR-027](ADR-027.md) | [api-contracts](../api-contracts.md), [data-model](../data-model.md), [operacao](../implementacao/operacao.md) |
| [ADR-028](ADR-028.md) | [security](../security.md), [operacao](../implementacao/operacao.md) |
| [ADR-029](ADR-029.md) | [mobile-ux-ai](../mobile-ux-ai.md), [testes-ricardo](../testes-ricardo/ALTERACOES.md), [spec](../../specs/001-mvp/spec.md) (RF28) |
| [ADR-030](ADR-030.md) | [data-model](../data-model.md), [mobile-ux-ai](../mobile-ux-ai.md), [spec](../../specs/001-mvp/spec.md) (RNF19) |
| [ADR-031](ADR-031.md) | [security](../security.md), [mobile-ux-ai](../mobile-ux-ai.md), [spec](../../specs/001-mvp/spec.md) (RF29) |
| [ADR-032](ADR-032.md) | [mobile-ux-ai](../mobile-ux-ai.md), [spec](../../specs/001-mvp/spec.md) (RNF19) |
| [ADR-033](ADR-033.md) | [ranking](../../contracts/ranking.md), [mobile-ux-ai](../mobile-ux-ai.md), [spec](../../specs/001-mvp/spec.md) (RF30) |
| [ADR-034](ADR-034.md) | [sync](../sync.md), [mobile-ux-ai](../mobile-ux-ai.md), [spec](../../specs/001-mvp/spec.md) (RF29) |
| [ADR-035](ADR-035.md) | [sync](../sync.md), [api-contracts](../api-contracts.md), [spec](../../specs/001-mvp/spec.md) (RF30) |

## Implementação sintética

| ADR | Código | Situação |
|---|---|---|
| [ADR-003](ADR-003.md), [ADR-004](ADR-004.md) | `backend/maximolock/domain/`, `mobile/domain/`, `contracts/fixtures/` | Regras de cartão, serial e janela civil com os mesmos vetores em Python e Kotlin |
| [ADR-005](ADR-005.md), [ADR-006](ADR-006.md) | `services/auth.py`, `cards_query.py`, `SessionStore.kt` | Fotos inicial e final; concessão offline de 12 h; restrição de foto por perfil |
| [ADR-009](ADR-009.md), [ADR-010](ADR-010.md) | `domain/ranking.py`, `Ranking.kt`, `contracts/ranking.md` | Ranking e TAG hierárquica com vetores idênticos; métricas reais pendentes (sem corpus) |
| [ADR-014](ADR-014.md) | `tools/check_source_lines.py`, `pyproject.toml` | Guard de 3000 linhas, ruff e mypy strict ativos |
| [ADR-015](ADR-015.md) | `mobile/app`, `mobile/domain` | Kotlin/Compose MVVM; validado em emulador |
| [ADR-016](ADR-016.md) | `mobile/app/.../data/db`, `EvidenceVault.kt`, `backend/maximolock/infra/evidence_store.py` | Room + SQLCipher com chave no Keystore; fotos AES-GCM |
| [ADR-017](ADR-017.md) | `SyncEngine.kt`, `SyncWorker.kt`, `backend/maximolock/services/sync.py` | Outbox, inbox idempotente, cursor; `recordedAt` ([ADR-023](ADR-023.md)) |
| [ADR-018](ADR-018.md) | `backend/maximolock/api`, `backend/migrations` | FastAPI + SQLAlchemy/Alembic; banco SQLite desde o ADR-025 (SQL Server 2022 testado até a 0.2.0 e removido) |
| [ADR-019](ADR-019.md) | `backend/maximolock/web`, `dashboard/maximolock_dash` | Jinja2 sem JavaScript próprio (DI-07); Streamlit via API; ranking web no servidor ([ADR-022](ADR-022.md)) |
| [ADR-020](ADR-020.md) | `Recognizer.kt`, `ocr_worker/maximolock_ocr`, `contracts/ficha-layout.json`, `tools/render_ficha.py` | Portas, timeout e cancelamento; modelo pendente (P17). Ficha modelo `ML-ELE-L1` e contrato de campos com teste (`test_ficha_layout.py`); reconhecimento por campo ainda não implementado (T048) |
| [ADR-021](ADR-021.md) | `assets/*.css`, `tools/build_css.py` | Tailwind v4.3.5 standalone, SHA-256 fixado; prevalece sobre o ADR-019 quanto à compilação (DI-01) |
| [ADR-024](ADR-024.md) | `DockerFile_controle`, `DockerFile_dashboard`, `docker/`, `executar.bat`, `ServerConfig.kt`, `ServerUrl.kt` | `controle` publicado no Easypanel; troca de servidor validada no emulador; exposição externa só com dados fictícios (P23) |
| [ADR-025](ADR-025.md) | `backend/maximolock/infra/db.py`, `backup.py`, `tests/test_sqlite_server.py` | SQLite exclusivo; WAL, `synchronous=FULL`, `BEGIN IMMEDIATE`; concorrência e backup com `integrity_check` testados |
| [ADR-026](ADR-026.md) | `AdminPassword.kt`, `ServerConfig.kt`, `AppViewModel.kt`, `SessionScreens.kt` | Senha da TI (SHA-256 no build, padrão `TICONFIG$`) antes da tela Servidor; 4 testes unitários; emulador pendente |
| [ADR-027](ADR-027.md) | `services/imports.py`, `web/routes_admin_web.py`, `api/routes_admin.py`, `templates/admin.html` | Exportação XLSX e importação com *upsert* pela chave; 3 testes automatizados |
| [ADR-028](ADR-028.md) | `services/users.py`, `web/routes_admin_web.py`, `templates/usuarios.html` | Criar, editar, desativar e redefinir senha; sessões encerradas ao mudar o acesso; 3 testes automatizados |
| [ADR-029](ADR-029.md) | `Daos.kt`, `CardRepository.kt`, `MainActivity.kt`, `CardScreens.kt` | Lista de cartões abertos; testado na tela |
| [ADR-030](ADR-030.md) | `RecordScreens.kt` | Campo Eletricista na abertura e no desbloqueio; testado na tela |
| [ADR-031](ADR-031.md) | `RecordScreens.kt` | "Finalizar sem foto" com confirmação; testado na tela |
| [ADR-032](ADR-032.md) | `AppViewModel.kt`, `MainActivity.kt`, `RecordScreens.kt` | Voltar e Cancelar; testado na tela |
| [ADR-033](ADR-033.md) | `RecordViewModel.kt`, `CatalogRepository.kt`, `Ranking.kt` | Busca cancelável, TAGs em memória e poda de comparações; testado na tela, inclusive em modo avião |
| [ADR-034](ADR-034.md) | `CardScreens.kt`, `CameraScreen.kt`, `CardRepository.kt`, `MainActivity.kt` | "Tirar foto final"; testado na tela |
| [ADR-035](ADR-035.md) | `CatalogRepository.kt` | Cursor em vez de `hasMore`; falha do servidor ainda por corrigir; testado na tela |

## Renumeração de 09/12/2026

A série foi renumerada para começar na baseline da especificação. Os números antigos continuam nos commits e nas versões anteriores do changelog.

| Número até 08/12/2026 | Número atual | Título |
|---|---|---|
| ADR-001 | [ADR-015](ADR-015.md) | Cliente Android nativo |
| ADR-002 | [ADR-016](ADR-016.md) | Persistência local e evidências |
| ADR-003 | [ADR-017](ADR-017.md) | Protocolo offline e concorrência |
| ADR-004 | [ADR-018](ADR-018.md) | API transacional Python |
| ADR-005 | [ADR-019](ADR-019.md) | Web operacional e dashboard |
| ADR-006 | [ADR-020](ADR-020.md) | Inferência embarcada e worker do PC |
| ADR-007 | [ADR-021](ADR-021.md) | Tailwind CSS |
| ADR-008 | [ADR-024](ADR-024.md) | Contêiner e Easypanel |
| ADR-009 | [ADR-025](ADR-025.md) | SQLite no servidor |
| ADR-010 | [ADR-026](ADR-026.md) | Senha da TI no app |
| — (D01–D16 da spec) | ADR-002 a ADR-014 | Ver o [registro de decisões](../decisoes.md#correspondência-de-identificadores-antigos) |
| — (D-06, D-07 da implementação) | ADR-022, ADR-023 | Novos ADRs |

Em cada mudança de arquitetura, atualizar neste índice o estado, os links, as consequências e a decisão substituída.
