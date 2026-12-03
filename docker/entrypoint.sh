#!/bin/sh
# ADR-008: escolhe o papel do contêiner. Sem argumentos usa MAXIMOLOCK_SERVICE (api|dashboard|ocr);
# com argumentos repassa ao CLI operacional (ex.: "gen-keys --print", "backup --out /data/backup-x").
set -eu

ENV_FILE="${MAXIMOLOCK_ENV_FILE:-/run/secrets/maximolock.env}"
SERVICE="${MAXIMOLOCK_SERVICE:-api}"

ocr_args() {
    if [ -n "${MAXIMOLOCK_OCR_MODEL_DIR:-}" ]; then
        printf -- '--env-file %s --model-dir %s' "$ENV_FILE" "$MAXIMOLOCK_OCR_MODEL_DIR"
    else
        printf -- '--env-file %s' "$ENV_FILE"
    fi
}

if [ "$#" -gt 0 ]; then
    exec python -m maximolock.cli --env-file "$ENV_FILE" "$@"
fi

case "$SERVICE" in
    api)
        python -m maximolock.cli --env-file "$ENV_FILE" migrate
        # Seed sintético somente quando a senha de demonstração for informada; idempotente.
        if [ -n "${MAXIMOLOCK_SEED_PASSWORD:-}" ]; then
            python -m maximolock.cli --env-file "$ENV_FILE" seed
        fi
        # Worker OCR no mesmo contêiner (mesmo volume/banco). Sem modelo aprovado, responde
        # MODELO_NAO_PROVISIONADO e o formulário manual segue (P-01).
        if [ "${MAXIMOLOCK_EMBED_OCR_WORKER:-true}" = "true" ]; then
            # shellcheck disable=SC2046
            python -m maximolock_ocr $(ocr_args) &
        fi
        exec uvicorn maximolock.asgi:app --host 0.0.0.0 --port "${PORT:-8000}" \
            --proxy-headers --forwarded-allow-ips "${MAXIMOLOCK_FORWARDED_ALLOW_IPS:-*}" --no-server-header
        ;;
    dashboard)
        cd /app/dashboard
        exec streamlit run maximolock_dash/app.py --server.address 0.0.0.0 --server.port "${PORT:-8501}"
        ;;
    ocr)
        # shellcheck disable=SC2046
        exec python -m maximolock_ocr $(ocr_args)
        ;;
    *)
        echo "MAXIMOLOCK_SERVICE inválido: $SERVICE (use api, dashboard ou ocr)" >&2
        exit 64
        ;;
esac
