"""Bootstrap reprodutível do Tailwind CSS standalone (ADR-021): versão e hash fixos, sem Node/npm/CDN.

Uso: python tools/build_css.py            (baixa a CLI se ausente, confere SHA-256 e compila)
     python tools/build_css.py --offline  (exige a CLI já provisionada em tools/bin)
"""

import argparse
import hashlib
import platform
import subprocess
import sys
import urllib.request
from pathlib import Path

VERSION = "v4.3.5"
SHA256 = {  # https://github.com/tailwindlabs/tailwindcss/releases/download/v4.3.5/sha256sums.txt
    "tailwindcss-windows-x64.exe": "2803583268c53f4713e89943e211081fddb186c0a4a7d07b5c342c6ae853ec95",
    "tailwindcss-linux-x64": "e47695cee3f0d90623a91f3939b08bdee610eb5ad99340adff9d4145b284d6cc",
    "tailwindcss-linux-arm64": "ffcd0d21dbd7c605dc12743ff0c0b47debc963c86b399674084c1c8f2c96ecad",
    "tailwindcss-macos-arm64": "f3f4f5d1727e2b693b8f1c9a1492b5dd87008c86ea286bee1589cb458e6235fc",
    "tailwindcss-macos-x64": "a63702686a3ed048b3135d84a73be49ea9d47f880c9b20e54b3ef60934ad8cdf",
}
ROOT = Path(__file__).resolve().parent.parent
BIN = ROOT / "tools" / "bin"
TARGETS = [("assets/web.css", "backend/maximolock/web/static/web.css"),
           ("assets/dashboard.css", "dashboard/static/dashboard.css")]


def asset_name() -> str:
    system, machine = platform.system().lower(), platform.machine().lower()
    arch = "arm64" if machine in ("arm64", "aarch64") else "x64"
    if system == "windows":
        return "tailwindcss-windows-x64.exe"
    return f"tailwindcss-{'macos' if system == 'darwin' else 'linux'}-{arch}"


def digest(path: Path) -> str:
    return hashlib.sha256(path.read_bytes()).hexdigest()


def ensure_cli(offline: bool) -> Path:
    name = asset_name()
    path = BIN / name
    if not path.exists():
        if offline:
            sys.exit(f"CLI ausente: {path} (provisione o binário homologado)")
        BIN.mkdir(parents=True, exist_ok=True)
        url = f"https://github.com/tailwindlabs/tailwindcss/releases/download/{VERSION}/{name}"
        urllib.request.urlretrieve(url, path)
    if digest(path) != SHA256[name]:
        path.unlink()
        sys.exit(f"hash divergente para {name}; arquivo removido")
    path.chmod(0o755)
    return path


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--offline", action="store_true")
    args = parser.parse_args()
    cli = ensure_cli(args.offline)
    for source, output in TARGETS:
        (ROOT / output).parent.mkdir(parents=True, exist_ok=True)
        subprocess.run([str(cli), "-i", source, "-o", output, "--minify"], cwd=ROOT, check=True)  # noqa: S603
        print(f"{output}: {(ROOT / output).stat().st_size} bytes")


if __name__ == "__main__":
    main()
