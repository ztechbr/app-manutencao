"""Verifica arquivos próprios do repositório Git. Executar com Python 3."""
import os
import subprocess
from pathlib import Path

EXTENSIONS = set(".ts .tsx .js .jsx .mjs .cjs .mts .cts .kt .kts .java .swift .m .mm .c .cc .cpp .cxx .h .hpp .cs .fs .vb .py .sql .sh .bash .bat .cmd .css .scss .sass .less .html .vue .gradle .dart .go .rs .rb .groovy .json .yaml .yml .xml .toml .csproj .props .targets .jinja .jinja2 .j2".split())


def main():
    root = Path(os.fsdecode(subprocess.check_output(
        ["git", "rev-parse", "--show-toplevel"]
    )).rstrip("\r\n"))
    paths = subprocess.check_output(
        ["git", "ls-files", "-z", "--cached", "--others", "--exclude-standard"],
        cwd=root,
    )
    failures = 0
    for name in sorted(set(os.fsdecode(paths).split("\0"))):
        path = root / name
        if path.suffix.lower() not in EXTENSIONS:
            continue
        if path.is_symlink() or (path.exists() and not path.is_file()):
            print(f"ERRO: arquivo não regular {name}")
            failures += 1
            continue
        if not path.exists():
            continue
        with path.open(encoding="utf-8") as source:
            count = sum(1 for _ in source)
        if count > 3000:
            print(f"ERRO {count}: {name}")
            failures += 1
        elif count >= 2500:
            print(f"ALERTA {count}: {name}")
    return int(bool(failures))


if __name__ == "__main__":
    raise SystemExit(main())
