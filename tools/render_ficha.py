"""Gera a ficha imprimível (HTML, sem recursos externos) a partir de contracts/ficha-layout.json (ADR-020).

O layout é dado; o conjunto de campos é fixo. Para alterar o layout, edite ou acrescente um layout no JSON
(mesmos campos do fieldSet) e gere novamente a ficha. Imprimir em escala 100%, sem ajustar à página.

Uso: python tools/render_ficha.py                 (todos os layouts, em docs/poc-ficha/)
     python tools/render_ficha.py --check         (falha se algum HTML estiver desatualizado)
"""

import argparse
import html
import json
import sys
from pathlib import Path
from typing import Any

ROOT = Path(__file__).resolve().parents[1]
CONTRACT = ROOT / "contracts" / "ficha-layout.json"
OUT_DIR = ROOT / "docs" / "poc-ficha"
LABEL_GAP_MM = 4.2


def _box(x: float, y: float, w: float, h: float, cls: str, text: str = "") -> str:
    return (f'<div class="{cls}" style="left:{x}mm;top:{y}mm;width:{w}mm;height:{h}mm">'
            f"{html.escape(text)}</div>")


def render(layout: dict[str, Any], field_set: list[dict[str, Any]], version: int) -> str:
    labels = {f["id"]: f for f in field_set}
    page = layout["page"]
    parts: list[str] = []
    size = layout["markers"]["sizeMm"]
    for cx, cy in layout["markers"]["centers"]:
        parts.append(_box(cx - size / 2, cy - size / 2, size, size, "marker"))
    parts.append(_box(16, 15, 116, 8, "title", layout["title"]))
    parts.append(_box(16, 23, 116, 5, "code", f"Modelo {layout['code']} · campos v{version} · LETRA DE FORMA"))
    for sec in layout["sections"]:
        x, y, w, h = sec["bbox"]
        parts.append(_box(x, y, w, h, "section", sec["title"]))
    for fld in layout["fields"]:
        x, y, w, h = fld["bbox"]
        spec = labels[fld["id"]]
        suffix = "" if spec["required"] else " (opcional)"
        parts.append(_box(x, y - LABEL_GAP_MM, w, LABEL_GAP_MM, "label", spec["label"] + suffix))
        if fld["input"] == "comb":
            groups = fld["cellGroups"]
            for i, (gx, gw, n) in enumerate(groups):
                cell = gw / n
                for k in range(n):
                    parts.append(_box(gx + k * cell, y, cell, h, "cell"))
                if fld.get("separator") and i < len(groups) - 1:
                    nx = groups[i + 1][0]
                    parts.append(_box(gx + gw, y, nx - gx - gw, h, "sep", fld["separator"]))
        else:
            parts.append(_box(x, y, w, h, "field"))
    body = "\n".join(parts)
    return f"""<!DOCTYPE html>
<!-- Gerado por tools/render_ficha.py a partir de contracts/ficha-layout.json. Não editar à mão. -->
<html lang="pt-BR"><head><meta charset="utf-8"><title>{html.escape(layout['code'])} — ficha modelo (PoC)</title>
<style>
@page {{ size: {page['widthMm']}mm {page['heightMm']}mm; margin: 0; }}
* {{ box-sizing: border-box; }}
body {{ margin: 0; background: #ddd; font-family: Arial, Helvetica, sans-serif; color: #000; }}
.page {{ position: relative; width: {page['widthMm']}mm; height: {page['heightMm']}mm; margin: 8mm auto;
  background: #fff; overflow: hidden; }}
.page > div {{ position: absolute; }}
.marker {{ background: #000; }}
.title {{ font-size: 5mm; font-weight: bold; text-align: center; line-height: 8mm; }}
.code {{ font-size: 2.6mm; text-align: center; line-height: 5mm; }}
.section {{ background: #000; color: #fff; font-size: 3.4mm; font-weight: bold; padding-left: 2mm; line-height: 6mm; }}
.label {{ font-size: 2.8mm; font-weight: bold; line-height: {LABEL_GAP_MM}mm; white-space: nowrap; }}
.field, .cell {{ border: 0.35mm solid #000; }}
.cell + .cell {{ border-left-width: 0.2mm; }}
.sep {{ font-size: 6mm; text-align: center; line-height: 10mm; }}
@media print {{ body {{ background: #fff; }} .page {{ margin: 0; }} }}
</style></head>
<body><div class="page">
{body}
</div></body></html>
"""


def main() -> int:
    parser = argparse.ArgumentParser()
    parser.add_argument("--check", action="store_true")
    args = parser.parse_args()
    contract = json.loads(CONTRACT.read_text(encoding="utf-8"))
    stale = []
    for layout in contract["layouts"]:
        out = OUT_DIR / f"{layout['code']}.html"
        content = render(layout, contract["fieldSet"], contract["fieldSetVersion"])
        if args.check:
            if not out.is_file() or out.read_text(encoding="utf-8") != content:
                stale.append(out.name)
            continue
        OUT_DIR.mkdir(parents=True, exist_ok=True)
        out.write_text(content, encoding="utf-8", newline="\n")
        print(f"gerado {out.relative_to(ROOT)}")
    if stale:
        print("desatualizado: " + ", ".join(stale) + " (rode python tools/render_ficha.py)", file=sys.stderr)
        return 1
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
