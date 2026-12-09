# Decisões de arquitetura

Decisões adotadas para a especificação rc11. Ratificação operacional e evidências de piloto permanecem pendentes. Uma mudança futura deve identificar o ADR substituído, responsável e impacto no backlog.

- [ADR-001 · Cliente Android nativo](ADR-001.md)

- [ADR-002 · Persistência local e evidências](ADR-002.md)

- [ADR-003 · Protocolo offline e concorrência](ADR-003.md)

- [ADR-004 · API transacional Python](ADR-004.md)

- [ADR-005 · Web operacional e dashboard](ADR-005.md)

- [ADR-006 · Inferência embarcada e worker do PC](ADR-006.md)

- [ADR-007 · Tailwind CSS standalone para web e dashboard](ADR-007.md)

- [ADR-008 · Implantação dos serviços Python em contêiner (Dockerfile/Easypanel)](ADR-008.md) — proposta; complementa o ADR-004

- [ADR-009 · SQLite como banco central do servidor](ADR-009.md) — substitui o ADR-004 quanto ao banco

- [ADR-010 · Configuração do servidor no app Android protegida por senha da TI](ADR-010.md) — complementa o ADR-008

## Referências e impacto

| ADR | Documentos de aplicação |
|---|---|
| [ADR-001](ADR-001.md) | [mobile-ux-ai](../mobile-ux-ai.md), [technology-stack](../technology-stack.md) |
| [ADR-002](ADR-002.md) | [data-model](../data-model.md), [security](../security.md) |
| [ADR-003](ADR-003.md) | [sync](../sync.md), [api-contracts](../api-contracts.md) |
| [ADR-004](ADR-004.md) | [architecture](../architecture.md), [api-contracts](../api-contracts.md) |
| [ADR-005](ADR-005.md) | [web-app](../web-app.md), [layout](../layout.md) |
| [ADR-006](ADR-006.md) | [ai-embedded-limits](../ai-embedded-limits.md), [mobile-ux-ai](../mobile-ux-ai.md) |
| [ADR-007](ADR-007.md) | [layout](../layout.md), [engineering-standards](../engineering-standards.md), [update-lifecycle](../update-lifecycle.md) |
| [ADR-008](ADR-008.md) | [architecture](../architecture.md), [cybersecurity-baseline](../cybersecurity-baseline.md), [operacao](../implementacao/operacao.md) |
| [ADR-009](ADR-009.md) | [architecture](../architecture.md), [data-model](../data-model.md), [technology-stack](../technology-stack.md), [cybersecurity-baseline](../cybersecurity-baseline.md) |
| [ADR-010](ADR-010.md) | [mobile-ux-ai](../mobile-ux-ai.md), [cybersecurity-baseline](../cybersecurity-baseline.md), [operacao](../implementacao/operacao.md) |

## Implementação sintética (2026-12-03)

| ADR | Código | Situação |
|---|---|---|
| [ADR-001](ADR-001.md) | `mobile/app`, `mobile/domain` | Kotlin/Compose MVVM; validado em emulador |
| [ADR-002](ADR-002.md) | `mobile/app/.../data/db`, `EvidenceVault.kt`, `backend/maximolock/infra/evidence_store.py` | Room + SQLCipher com chave no Keystore; fotos AES-GCM |
| [ADR-003](ADR-003.md) | `SyncEngine.kt`, `SyncWorker.kt`, `backend/maximolock/services/sync.py` | Outbox, inbox idempotente, cursor; `recordedAt` acrescentado (D-07) |
| [ADR-004](ADR-004.md) | `backend/maximolock/api`, `backend/migrations` | FastAPI + SQLAlchemy/Alembic; banco SQLite desde o ADR-009 (SQL Server 2022 testado até 0.2.0 e removido) |
| [ADR-005](ADR-005.md) | `backend/maximolock/web`, `dashboard/maximolock_dash` | Jinja2 sem JavaScript próprio; Streamlit via API; ranking web no servidor (D-06) |
| [ADR-006](ADR-006.md) | `Recognizer.kt`, `ocr_worker/maximolock_ocr` | Portas, timeout e cancelamento; modelo pendente (P-01) |
| [ADR-007](ADR-007.md) | `assets/*.css`, `tools/build_css.py` | Tailwind v4.3.5 standalone, SHA-256 fixado; prevalece sobre ADR-005 quanto à compilação (D-01) |
| [ADR-008](ADR-008.md) | `Dockerfile`, `docker/`, `executar.bat`, `ServerConfig.kt`, `ServerUrl.kt` | Imagem validada em Docker Desktop; troca de servidor validada no emulador; Easypanel real e exposição externa pendentes (P-10) |
| [ADR-009](ADR-009.md) | `backend/maximolock/infra/db.py`, `backup.py`, `tests/test_sqlite_server.py` | SQLite exclusivo; WAL, `synchronous=FULL`, `BEGIN IMMEDIATE`; concorrência e backup com `integrity_check` testados |
| [ADR-010](ADR-010.md) | `AdminPassword.kt`, `ServerConfig.kt`, `AppViewModel.kt`, `SessionScreens.kt` | Senha da TI (SHA-256 no build, padrão `TICONFIG$`) antes da tela Servidor; 4 testes unitários; emulador pendente |

Divergências e pendências: [decisoes](../implementacao/decisoes.md).

Em cada mudança arquitetural atualizar estado, links, consequências e decisão substituída neste índice. Conservar entradas históricas.
