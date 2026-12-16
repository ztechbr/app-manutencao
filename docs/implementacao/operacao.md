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

**Atalho no Windows:** dê duplo clique em `executar.bat`, na raiz. Na primeira vez ele:
- cria o `.venv` e instala o lock;
- gera `var/secrets.env`;
- aplica as migrations;
- pede a senha dos usuários fictícios.

Depois abre API/web, worker OCR e painel em janelas próprias, e o navegador. `executar.bat api` sobe só a API/web e o worker. Para encerrar, feche as janelas "Maximo Lock".

**Atalho no macOS e no Linux:** `./executar.sh`, na raiz (precisa de Python 3.14). Faz os mesmos passos, mas sobe os serviços em segundo plano, com logs em `var/logs/`. `./executar.sh api` sobe só a API/web e o worker, e `./executar.sh parar` encerra o que o script iniciou. Conferido em 15/12/2026 no macOS: criou o `.venv`, aplicou as migrations, subiu a API e encerrou com `parar`; o painel Streamlit não foi exercitado nesse teste.

- Web operacional: `http://127.0.0.1:8000/web` (usuários sintéticos `op.demo`, `consulta.demo`, `admin.demo`).
- Worker OCR (processo separado, sem rede externa): `.venv/Scripts/python -m maximolock_ocr --model-dir <dir aprovado>`.
  Sem manifesto `APROVADO`, cada job termina com `MODELO_NAO_PROVISIONADO` e o formulário manual segue.
- Painel: `MAXIMOLOCK_API_URL=http://127.0.0.1:8000 .venv/Scripts/python -m streamlit run dashboard/maximolock_dash/app.py`
  (executar a partir de `dashboard/` para usar `dashboard/.streamlit/config.toml`; em HTTPS informar `MAXIMOLOCK_CA_BUNDLE`).
- Banco (ADR-025): somente SQLite, em `var/dev.db` por padrão ou `MAXIMOLOCK_DATABASE_URL=sqlite:///<arquivo>`.
  O arquivo fica em disco local (nunca em compartilhamento de rede) e só uma instância da API grava nele.
- Cadastros pelo Excel (ADR-027): em `/web/admin` (perfil ADMIN), "Exportar pessoas/TAGs/departamentos" baixa um XLSX;
  ajuste e importe o mesmo arquivo. Sem marcar "Aplicar" é só prévia. Chave existente é atualizada, não duplicada.
- Usuários e senhas (ADR-028): em `/web/admin/usuarios` (menu "Usuários", perfil ADMIN), criar usuário, editar
  nome/perfil/unidades/ativo e redefinir senha. Mudar acesso ou senha encerra as sessões do usuário. Sem exclusão.
- Ficha modelo da PoC de OCR (ADR-020): `python tools/render_ficha.py` gera `docs/poc-ficha/ML-ELE-L1.html`;
  imprimir em A5, escala 100%.

## 2. Gates

```bash
.venv/Scripts/python -m ruff check .
.venv/Scripts/python -m mypy -p maximolock -p maximolock_ocr -p maximolock_dash
.venv/Scripts/python -m pytest                                  # 90 testes, SQLite (inclui concorrência, ADR-025)
.venv/Scripts/python tools/render_ficha.py --check              # ficha modelo da PoC igual ao contrato (ADR-020)
.venv/Scripts/python tools/check_source_lines.py                # requer repositório Git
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

Debug e release apontam por padrão para `https://utfpr-api.jd0rwz.easypanel.host` (API publicada no Easypanel, dados fictícios).
Para o emulador com API local: `./gradlew :app:assembleDebug -Pmaximolock.apiBaseUrl=http://10.0.2.2:8000`. Release usa HTTPS com PKI corporativa e só é assinado com `MAXIMOLOCK_KEYSTORE*` definidos fora do repositório.
Fluxo validado no emulador: [evidencia-emulador-2026-12-03.md](evidencia-emulador-2026-12-03.md).

**Servidor remoto no app.** Na tela de login, toque em "Configurar servidor", digite a senha da TI (padrão `TICONFIG$`, [ADR-026](../adr/ADR-026.md)) e informe só a origem (`https://seu-dominio`).
- O app testa `/api/v1/health` antes de salvar.
- A troca exige estar sem sessão e sem pendências de envio, e apaga do aparelho os dados do servidor anterior.
- "Voltar ao padrão" restaura o endereço do build.
- HTTP só é aceito no build de depuração (emulador ou rede local); release exige HTTPS.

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
- O backup é online (a API pode continuar no ar) e roda `PRAGMA integrity_check` na cópia; a restauração repete a
  verificação. Agende o `backup` no Agendador de Tarefas do Windows ou no orquestrador e copie o resultado para
  fora do host (metas de RPO/RTO: P05).
- A restauração recusa destino não vazio, confere todos os SHA-256 do manifesto e falha se alguma evidência
  referenciada no banco não tiver arquivo.

## 5. Docker e Easypanel (ADR-024)

Um Dockerfile por serviço, com o papel fixado na imagem: `DockerFile_controle` contém API, web e worker OCR, sem Streamlit; `DockerFile_dashboard` contém só Streamlit e httpx, sem backend, volume ou chaves. Teste local:

```bash
docker build -f DockerFile_controle -t maximolock-controle .      # banco SQLite no volume /data (ADR-025)
docker build -f DockerFile_dashboard -t maximolock-dashboard .
docker run --rm maximolock-controle gen-keys --print > ml.env     # 3 chaves novas; guarde no cofre, fora do Git
docker network create ml-net
docker run -d --name ml-controle --network ml-net -p 8000:8000 --env-file ml.env \
  -e MAXIMOLOCK_COOKIE_SECURE=false -e MAXIMOLOCK_SEED_PASSWORD='Senha-Demo-123' -v ml-data:/data maximolock-controle
docker run -d --name ml-dash --network ml-net -p 8501:8501 \
  -e MAXIMOLOCK_API_URL=http://ml-controle:8000 maximolock-dashboard
```

A mesma sequência foi validada em 03/12/2026 com a imagem única anterior (`Dockerfile`, removido em 09/12/2026). As duas imagens novas ainda não foram construídas nesta máquina porque o Docker Desktop estava sem resposta; o `controle` foi construído e publicado pelo Easypanel. Com `-p 8000:8000`, a API fica acessível na rede local (`http://<IP do PC>:8000`); para restringir ao próprio PC, use `-p 127.0.0.1:8000:8000`.

`MAXIMOLOCK_COOKIE_SECURE=false` só serve para teste local em HTTP. No Easypanel o TLS é do proxy e o padrão (`true`) deve ser mantido.

**Easypanel** (o `controle` foi publicado em 09/12/2026 em `https://utfpr-api.jd0rwz.easypanel.host`):

1. Crie um projeto e um serviço do tipo *App* chamado `controle`.
   - Fonte: repositório GitHub, branch `main`, Build Path `/`.
   - Build: *Dockerfile*, arquivo `DockerFile_controle`.
2. Configure o *Environment* do `controle`:
   - as 3 linhas geradas por `gen-keys --print`;
   - `MAXIMOLOCK_SEED_PASSWORD=<senha>`, só para criar os usuários fictícios; remova depois do primeiro início.
     Depois, troque as senhas e crie os usuários reais em `/web/admin/usuarios` (ADR-028).
3. Em *Mounts*, crie um volume montado em `/data`. Use *volume* (nomeado), não *bind mount*, para herdar a permissão do usuário 10001.
4. Em *Domains*, aponte o domínio HTTPS para a porta `8000`. Mantenha **uma réplica**: o banco SQLite aceita uma única instância gravando (ADR-025).
5. Crie o serviço `dashboard` com o mesmo repositório e Build Path `/`, arquivo `DockerFile_dashboard`.
   - `MAXIMOLOCK_API_URL=http://<nome interno do serviço controle>:8000`. O Easypanel mostra esse nome; normalmente é `<projeto>_controle`.
   - Domínio HTTPS na porta `8501`.
   - Sem volume e sem chaves.
6. No celular: login → "Configurar servidor" → senha da TI (`TICONFIG$`) → `https://<domínio do controle>`.
7. Backup: `docker exec <contêiner controle> /app/docker/entrypoint.sh backup --out /data/backup-AAAAMMDD`, depois copie para fora do host.
   - As chaves ficam só nas variáveis do Easypanel ou no cofre; sem elas as fotos do backup não abrem.

Restrição: publicar fora da rede corporativa contraria a baseline de cibersegurança. Até a decisão P23 ([decisões](../decisoes.md)), use o Easypanel externo apenas com dados fictícios.

