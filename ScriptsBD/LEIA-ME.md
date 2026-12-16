# ScriptsBD · criação dos objetos do banco

Três versões do mesmo esquema do banco central do Maximo Lock (22 tabelas e seus índices), geradas em 15/12/2026 a partir dos modelos do servidor (`backend/maximolock/infra/models_catalog.py` e `models_cards.py`).

| Arquivo | Banco | Situação |
|---|---|---|
| `01_sqlite.sql` | SQLite | **Em uso** ([ADR-025](../docs/adr/ADR-025.md)). Conferido: o resultado é idêntico ao das migrations Alembic 0001 e 0002 (colunas, tipos, chaves estrangeiras e índices). Marca o `alembic_version` como `0002` |
| `02_postgresql.sql` | PostgreSQL | Versão para a migração futura. **Não executada** em um servidor |
| `03_sqlserver.sql` | SQL Server | Versão para a migração futura. **Não executada** em um servidor. Usa `GO` entre os comandos (SSMS, `sqlcmd`) |

Notas:
- Os scripts só criam objetos; não há dados. Usuários e cadastros entram pelo seed e pela importação na administração web.
- O código atual só fala SQLite. Para usar PostgreSQL ou SQL Server é preciso trocar o driver e o tratamento de conexão (`backend/maximolock/infra/db.py`), reavaliar o ADR-025 e testar.
- Datas ficam em UTC sem fuso; JSON em texto (`TEXT` no SQLite e PostgreSQL, `NVARCHAR(MAX)` no SQL Server).
- Se o modelo mudar, gere de novo: as migrations do Alembic continuam sendo a fonte da evolução do esquema.
