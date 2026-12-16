#!/usr/bin/env bash
# Maximo Lock - execucao local no macOS/Linux para DEMONSTRACAO (dados ficticios). ADR-024.
# Sobe API + web (http://127.0.0.1:8000/web), worker OCR e painel (http://127.0.0.1:8501) em segundo plano.
# Uso: ./executar.sh           sobe tudo
#      ./executar.sh api       sobe so API/web e worker OCR
#      ./executar.sh parar     encerra o que este script iniciou
# Logs em var/logs/. Servidor/Easypanel: use DockerFile_controle e DockerFile_dashboard
# (docs/implementacao/operacao.md, secao 5). Equivalente ao executar.bat do Windows.
set -u
cd "$(dirname "$0")" || exit 1
ROOT="$(pwd)"
PY="$ROOT/.venv/bin/python"
export PYTHONPATH="$ROOT/backend:$ROOT/ocr_worker:$ROOT/dashboard"
export PYTHONUTF8=1
export MAXIMOLOCK_API_URL="http://127.0.0.1:8000"
MODE="${1:-tudo}"
PIDS="$ROOT/var/pids"
LOGS="$ROOT/var/logs"
mkdir -p "$PIDS" "$LOGS"

falha() {
    echo
    echo "Falha na preparacao. Veja a mensagem acima e docs/implementacao/operacao.md."
    exit 1
}

parar() {
    local achou=0 f pid
    for f in "$PIDS"/*.pid; do
        [ -e "$f" ] || continue
        pid="$(cat "$f")"
        if kill -0 "$pid" 2>/dev/null; then
            kill "$pid" 2>/dev/null && echo "Encerrado: $(basename "$f" .pid) (PID $pid)"
            achou=1
        fi
        rm -f "$f"
    done
    [ "$achou" = 1 ] || echo "Nada em execucao iniciado por este script."
}

if [ "$MODE" = "parar" ]; then
    parar
    exit 0
fi

if [ ! -x "$PY" ]; then
    echo "[1/4] Criando ambiente Python em .venv ..."
    BASEPY=""
    for c in python3.14 python3 python; do
        if command -v "$c" >/dev/null 2>&1 && "$c" -c 'import sys; sys.exit(0 if sys.version_info >= (3, 14) else 1)' 2>/dev/null; then
            BASEPY="$c"
            break
        fi
    done
    if [ -z "$BASEPY" ]; then
        echo "ERRO: e necessario Python 3.14 ou superior. Instale e execute novamente."
        falha
    fi
    "$BASEPY" -m venv .venv || falha
fi

if ! "$PY" -c "import fastapi, uvicorn, streamlit" >/dev/null 2>&1; then
    echo "[1/4] Instalando dependencias travadas de requirements.lock.txt ..."
    "$PY" -m pip install --disable-pip-version-check -q -r requirements.lock.txt || falha
fi

echo "[2/4] Preparando segredos locais e banco de demonstracao ..."
if [ ! -f "var/secrets.env" ]; then
    "$PY" -m maximolock.cli gen-keys || falha
fi
FIRST=0
[ -f "var/dev.db" ] || FIRST=1
"$PY" -m maximolock.cli migrate || falha
if [ "$FIRST" = 1 ]; then
    if [ -z "${MAXIMOLOCK_SEED_PASSWORD:-}" ]; then
        echo "Primeira execucao: escolha a senha dos usuarios ficticios op.demo, consulta.demo e admin.demo."
        read -r -s -p "Senha com pelo menos 10 caracteres: " MAXIMOLOCK_SEED_PASSWORD
        echo
        export MAXIMOLOCK_SEED_PASSWORD
    fi
    "$PY" -m maximolock.cli seed || falha
fi

echo "[3/4] Iniciando servicos ..."
parar >/dev/null 2>&1
"$PY" -m uvicorn maximolock.asgi:app --host 127.0.0.1 --port 8000 >"$LOGS/api.log" 2>&1 &
echo $! >"$PIDS/api.pid"
"$PY" -m maximolock_ocr >"$LOGS/worker-ocr.log" 2>&1 &
echo $! >"$PIDS/worker-ocr.pid"
if [ "$MODE" != "api" ]; then
    (cd "$ROOT/dashboard" && exec "$PY" -m streamlit run maximolock_dash/app.py --server.port 8501 --server.headless true >"$LOGS/painel.log" 2>&1) &
    echo $! >"$PIDS/painel.pid"
fi

echo "[4/4] Aguardando a API e abrindo o navegador ..."
OK=0
for _ in $(seq 1 40); do
    if "$PY" "$ROOT/docker/healthcheck.py" >/dev/null 2>&1; then OK=1; break; fi
    sleep 1
done
[ "$OK" = 1 ] || echo "AVISO: a API nao respondeu em 40 s; veja var/logs/api.log."

if command -v open >/dev/null 2>&1; then ABRIR=open; elif command -v xdg-open >/dev/null 2>&1; then ABRIR=xdg-open; else ABRIR=""; fi
if [ -n "$ABRIR" ]; then
    "$ABRIR" "http://127.0.0.1:8000/web" >/dev/null 2>&1
    [ "$MODE" = "api" ] || "$ABRIR" "http://127.0.0.1:8501" >/dev/null 2>&1
fi
echo
if [ "$MODE" = "api" ]; then
    echo "Pronto. Web: http://127.0.0.1:8000/web"
else
    echo "Pronto. Web: http://127.0.0.1:8000/web    Painel: http://127.0.0.1:8501"
fi
echo "Demonstracao com dados ficticios. Para encerrar: ./executar.sh parar"
