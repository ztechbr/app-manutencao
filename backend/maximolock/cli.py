"""CLI operacional: chaves de desenvolvimento, migrations, seed sintético e verificação de órfãos."""

import argparse
import base64
import os
import secrets
import sys
from pathlib import Path

from sqlalchemy import select


def gen_keys(path: Path) -> None:
    """Gera segredos de DESENVOLVIMENTO fora do repositório. Produção usa cofre aprovado pela TI."""
    if path.exists():
        print(f"{path} já existe; nada alterado")
        return
    path.parent.mkdir(parents=True, exist_ok=True)
    lines = [f"MAXIMOLOCK_{name}={base64.b64encode(secrets.token_bytes(32)).decode()}"
             for name in ("EVIDENCE_KEY", "UPLOAD_KEY", "GRANT_KEY")]
    lines.append("MAXIMOLOCK_COOKIE_SECURE=false")
    path.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(f"segredos de desenvolvimento gravados em {path}")


def print_keys() -> None:
    """Imprime chaves novas para o cofre/variáveis do orquestrador (ADR-008); nada é gravado em disco."""
    for name in ("EVIDENCE_KEY", "UPLOAD_KEY", "GRANT_KEY"):
        print(f"MAXIMOLOCK_{name}={base64.b64encode(secrets.token_bytes(32)).decode()}")


def load_env(path: Path) -> None:
    if path.exists():
        for line in path.read_text(encoding="utf-8").splitlines():
            if "=" in line and not line.startswith("#"):
                key, value = line.split("=", 1)
                os.environ.setdefault(key.strip(), value.strip())


def main(argv: list[str] | None = None) -> int:
    parser = argparse.ArgumentParser(prog="maximolock")
    parser.add_argument("--env-file", default="var/secrets.env")
    sub = parser.add_subparsers(dest="cmd", required=True)
    g = sub.add_parser("gen-keys")
    g.add_argument("--print", dest="print_only", action="store_true", help="só imprimir (produção/contêiner)")
    sub.add_parser("migrate")
    sub.add_parser("seed")
    sub.add_parser("orphans")
    b = sub.add_parser("backup")
    b.add_argument("--out", type=Path, required=True)
    b.add_argument("--mssql-server-path", default=None)
    r = sub.add_parser("restore")
    r.add_argument("--from", dest="source", type=Path, required=True)
    v = sub.add_parser("verify-backup")
    v.add_argument("--from", dest="source", type=Path, required=True)
    args = parser.parse_args(argv)
    env_file = Path(args.env_file)
    if args.cmd == "gen-keys":
        print_keys() if args.print_only else gen_keys(env_file)
        return 0
    load_env(env_file)
    from maximolock.config import load_settings
    from maximolock.infra.db import Database

    settings = load_settings()
    if args.cmd == "migrate":
        from maximolock.infra.migrate import upgrade

        upgrade(settings.database_url)
        print("migrations aplicadas")
    elif args.cmd == "seed":
        from maximolock.seed import seed

        with Database(settings.database_url).unit_of_work() as session:
            print(seed(session))
    elif args.cmd in ("backup", "restore", "verify-backup"):
        from maximolock import backup

        if args.cmd == "backup":
            manifest = backup.create(settings, args.out, args.mssql_server_path)
            print(f"backup criado: {len(manifest['files'])} arquivo(s)")
        elif args.cmd == "restore":
            print(backup.restore(args.source, settings))
        else:
            print(f"manifesto íntegro: {len(backup.verify(args.source)['files'])} arquivo(s)")
    elif args.cmd == "orphans":
        from maximolock.infra.evidence_store import EvidenceStore
        from maximolock.infra.models_cards import Evidence

        store = EvidenceStore(settings.evidence_dir, settings.evidence_key)
        with Database(settings.database_url).unit_of_work() as session:
            known = set(session.execute(select(Evidence.storage_key)).scalars())
        orphans = store.orphans(known)
        print("\n".join(orphans) if orphans else "nenhum arquivo órfão")
    return 0


if __name__ == "__main__":
    sys.exit(main())
