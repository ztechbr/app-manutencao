# ADR-008: imagem única dos serviços Python (API + web, painel Streamlit e worker OCR) para Easypanel/Docker.
# O papel do contêiner é escolhido por MAXIMOLOCK_SERVICE=api|dashboard|ocr. Sem Node: o CSS Tailwind já vem
# compilado no repositório (ADR-007). Segredos só por variáveis de ambiente/arquivo montado, nunca na imagem.
ARG PYTHON_IMAGE=python:3.14.3-slim-bookworm
FROM ${PYTHON_IMAGE}

# WITH_MSSQL=1 instala o driver ODBC 18 da Microsoft (SQL Server). WITH_OCR=1 instala o motor ONNX do worker,
# que só deve ser usado com modelo aprovado (P-01).
ARG WITH_MSSQL=0
ARG WITH_OCR=0

ENV PYTHONDONTWRITEBYTECODE=1 \
    PYTHONUNBUFFERED=1 \
    PIP_NO_CACHE_DIR=1 \
    PIP_DISABLE_PIP_VERSION_CHECK=1 \
    PYTHONPATH=/app/backend:/app/ocr_worker:/app/dashboard \
    MAXIMOLOCK_DATA_DIR=/data \
    MAXIMOLOCK_ENV_FILE=/run/secrets/maximolock.env \
    STREAMLIT_BROWSER_GATHER_USAGE_STATS=false \
    TZ=America/Sao_Paulo

RUN set -eux; \
    apt-get update; \
    apt-get install -y --no-install-recommends tini tzdata unixodbc; \
    if [ "$WITH_MSSQL" = "1" ]; then \
      apt-get install -y --no-install-recommends curl gnupg ca-certificates; \
      curl -fsSL https://packages.microsoft.com/keys/microsoft.asc | gpg --dearmor -o /usr/share/keyrings/microsoft-prod.gpg; \
      curl -fsSL https://packages.microsoft.com/config/debian/12/prod.list -o /etc/apt/sources.list.d/mssql-release.list; \
      apt-get update; \
      ACCEPT_EULA=Y apt-get install -y --no-install-recommends msodbcsql18; \
      apt-get purge -y curl gnupg; apt-get autoremove -y; \
    fi; \
    rm -rf /var/lib/apt/lists/*

WORKDIR /app

# Dependências diretas exatas do pyproject, transitivas restritas pelo lock validado.
COPY pyproject.toml requirements.lock.txt ./
RUN set -eux; \
    python -c "import os, tomllib; p = tomllib.load(open('pyproject.toml', 'rb'))['project']; o = p['optional-dependencies']; r = p['dependencies'] + o['dashboard'] + (o['ocr'] if os.environ.get('WITH_OCR') == '1' else []); print('\n'.join(r))" > /tmp/requirements.txt; \
    pip install -r /tmp/requirements.txt -c requirements.lock.txt; \
    rm /tmp/requirements.txt

COPY backend ./backend
COPY ocr_worker ./ocr_worker
COPY dashboard ./dashboard
COPY docker/entrypoint.sh docker/healthcheck.py ./docker/

# Usuário sem privilégios. /data pertence a ele: um volume nomeado vazio herda essa permissão na 1ª montagem.
RUN set -eux; \
    useradd --system --uid 10001 --home-dir /app --shell /usr/sbin/nologin maximolock; \
    mkdir -p /data; chown maximolock:maximolock /data; chmod 0750 /data; \
    chmod 0755 docker/entrypoint.sh
USER maximolock
VOLUME ["/data"]
EXPOSE 8000 8501

HEALTHCHECK --interval=30s --timeout=5s --start-period=40s --retries=3 CMD ["python", "/app/docker/healthcheck.py"]
ENTRYPOINT ["tini", "--", "/app/docker/entrypoint.sh"]
