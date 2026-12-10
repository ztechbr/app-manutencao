"""Healthcheck do contêiner (ADR-024): consulta apenas o próprio serviço em loopback, sem rede externa."""

import os
import sys
import urllib.request

PATHS = {"api": ("8000", "/api/v1/health"), "dashboard": ("8501", "/_stcore/health")}


def main() -> int:
    service = os.environ.get("MAXIMOLOCK_SERVICE", "api")
    if service not in PATHS:
        return 0  # worker OCR não expõe porta; o orquestrador acompanha o processo
    default_port, path = PATHS[service]
    url = f"http://127.0.0.1:{os.environ.get('PORT', default_port)}{path}"
    try:
        with urllib.request.urlopen(url, timeout=4) as response:  # URL fixa em loopback
            return 0 if response.status == 200 else 1
    except OSError:
        return 1


if __name__ == "__main__":
    sys.exit(main())
