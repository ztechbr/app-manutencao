# Operação local — comandos efetivamente testados (2026-12-03)

Ambiente de **desenvolvimento com dados sintéticos**. Segredos ficam em `var/secrets.env` (ignorado pelo Git);
produção usa cofre aprovado pela TI. Comandos em Git Bash na raiz do repositório (no PowerShell troque `/` por `\`).

## 1. Python (API, web, worker OCR, painel)

```bash
python -m venv .venv
.venv/Scripts/python -m pip install -r requirements.lock.txt
export PYTHONPATH=backend:ocr_worker:dashboard          # PowerShell: $env:PYTHONPATH="backend;ocr_worker;dashboard"
.venv/Scripts/python -m maximolock.cli gen-keys         # cria var/secrets.env (chaves de DESENVOLVIMENTO)
.venv/Scripts/python -m maximolock.cli migrate          # Alembic, somente roll-forward
MAXIMOLOCK_SEED_PASSWORD='Senha-Demo-123' .venv/Scripts/python -m maximolock.cli seed
.venv/Scripts/python tools/build_css.py                 # baixa Tailwind v4.3.5 (hash conferido) e compila
.venv/Scripts/python -m uvicorn maximolock.asgi:app --host 127.0.0.1 --port 8000
```

- Web operacional: `http://127.0.0.1:8000/web` (usuários sintéticos `op.demo`, `consulta.demo`, `admin.demo`).
- Worker OCR (processo separado, sem rede externa): `.venv/Scripts/python -m maximolock_ocr --model-dir <dir aprovado>`.
  Sem manifesto `APROVADO`, cada job termina com `MODELO_NAO_PROVISIONADO` e o formulário manual segue.
- Painel: `MAXIMOLOCK_API_URL=http://127.0.0.1:8000 .venv/Scripts/python -m streamlit run dashboard/maximolock_dash/app.py`
  (executar a partir de `dashboard/` para usar `dashboard/.streamlit/config.toml`; em HTTPS informar `MAXIMOLOCK_CA_BUNDLE`).
- Banco: SQLite em `var/dev.db` por padrão; SQL Server via `MAXIMOLOCK_DATABASE_URL=mssql+pyodbc://...`.

## 2. Gates

```bash
.venv/Scripts/python -m ruff check .
.venv/Scripts/python -m mypy -p maximolock -p maximolock_ocr -p maximolock_dash
.venv/Scripts/python -m pytest                                  # 77 testes, SQLite
MAXIMOLOCK_TEST_MSSQL_URL='mssql+pyodbc://sa:<senha>@127.0.0.1:14333/master?driver=ODBC+Driver+18+for+SQL+Server&TrustServerCertificate=yes' \
  .venv/Scripts/python -m pytest backend/tests                  # cria um banco descartável por teste
.venv/Scripts/python tools/check_source_lines.py                # requer repositório Git
```

SQL Server de desenvolvimento (contêiner local, porta só em loopback):

```bash
docker run -d --name maximolock-sql -e ACCEPT_EULA=Y -e MSSQL_PID=Express -e MSSQL_SA_PASSWORD='<senha forte>' \
  -p 127.0.0.1:14333:1433 mcr.microsoft.com/mssql/server:2022-latest
```

## 3. Android

```bash
cd mobile
export JAVA_HOME="/c/Program Files/Android/Android Studio/jbr"   # JDK 21
echo "sdk.dir=C\:/Users/<usuario>/AppData/Local/Android/Sdk" > local.properties
./gradlew :domain:test          # vetores de contrato compartilhados com o Python
./gradlew :app:assembleDebug    # app/build/outputs/apk/debug/app-debug.apk
adb install -r -g app/build/outputs/apk/debug/app-debug.apk
```

O build debug aponta para `http://10.0.2.2:8000` (API local vista pelo emulador; cleartext só no debug). Release
usa HTTPS com PKI corporativa e só é assinado com `MAXIMOLOCK_KEYSTORE*` definidos fora do repositório.
Fluxo validado no emulador: [evidencia-emulador-2026-12-03.md](evidencia-emulador-2026-12-03.md).

## 4. Backup e restauração (T022)

```bash
.venv/Scripts/python -m maximolock.cli backup --out D:/backups/ml-AAAAMMDD     # destino deve estar vazio
.venv/Scripts/python -m maximolock.cli verify-backup --from D:/backups/ml-AAAAMMDD
# restauração em ambiente isolado: apontar MAXIMOLOCK_DATABASE_URL/MAXIMOLOCK_DATA_DIR para destino vazio
.venv/Scripts/python -m maximolock.cli restore --from D:/backups/ml-AAAAMMDD
.venv/Scripts/python -m maximolock.cli orphans
```

- O backup copia o banco (SQLite pela API de backup) e o volume de evidências **ainda cifrado**; as chaves
  (`EVIDENCE_KEY`, `GRANT_KEY`) são guardadas separadamente no cofre — sem elas as fotos não são legíveis.
- SQL Server: `backup --mssql-server-path <caminho no servidor>.bak` executa `BACKUP DATABASE ... WITH CHECKSUM,
  COPY_ONLY`; a restauração usa `RESTORE DATABASE` pela TI, seguida de `verify-backup` dos arquivos e
  `orphans`. Esse caminho não foi exercitado automaticamente (P-08).
- A restauração recusa destino não vazio, confere todos os SHA-256 do manifesto e falha se alguma evidência
  referenciada no banco não tiver arquivo.
