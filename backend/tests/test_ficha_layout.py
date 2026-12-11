"""Contrato da ficha da PoC de OCR (ADR-020): campos fixos, layouts versionados e geometria coerente."""

import json
import subprocess
import sys
from pathlib import Path

ROOT = Path(__file__).resolve().parents[2]
CONTRACT = json.loads((ROOT / "contracts" / "ficha-layout.json").read_text(encoding="utf-8"))

REQUIRED = ["numero_bloqueio", "departamento", "nome_pessoa", "tag", "operador", "eletricista", "data", "hora",
            "nr_lacre", "desbloqueio_solicitante", "desbloqueio_eletricista", "desbloqueio_data",
            "desbloqueio_hora"]


def test_field_set_is_the_agreed_one() -> None:
    assert [f["id"] for f in CONTRACT["fieldSet"]] == REQUIRED
    sections = {f["section"] for f in CONTRACT["fieldSet"]}
    assert sections == {"BLOQUEIO", "SOLICITANDO O DESBLOQUEIO"}
    assert [f["id"] for f in CONTRACT["fieldSet"] if not f["required"]] == ["nr_lacre"]


def test_every_layout_has_exactly_the_same_fields_inside_markers_without_overlap() -> None:
    codes = [lay["code"] for lay in CONTRACT["layouts"]]
    assert len(codes) == len(set(codes))
    for lay in CONTRACT["layouts"]:
        ids = [f["id"] for f in lay["fields"]]
        assert sorted(ids) == sorted(REQUIRED), lay["code"]
        (x0, y0), *_, (x1, y1) = lay["markers"]["centers"]
        half = lay["markers"]["sizeMm"] / 2
        boxes = []
        for fld in lay["fields"]:
            x, y, w, h = fld["bbox"]
            assert x0 + half <= x and x + w <= x1 - half and y0 + half <= y and y + h <= y1 - half, fld["id"]
            if fld["input"] == "comb":
                end = max(gx + gw for gx, gw, _ in fld["cellGroups"])
                assert fld["cellGroups"][0][0] == x and end == x + w, fld["id"]
            boxes.append((fld["id"], x, y, w, h))
        for i, (a, ax, ay, aw, ah) in enumerate(boxes):
            for b, bx, by, bw, bh in boxes[i + 1:]:
                overlap = ax < bx + bw and bx < ax + aw and ay < by + bh and by < ay + ah
                assert not overlap, (a, b)


def test_printable_forms_are_up_to_date() -> None:
    result = subprocess.run([sys.executable, str(ROOT / "tools" / "render_ficha.py"), "--check"],  # noqa: S603
                            capture_output=True, text=True, check=False)
    assert result.returncode == 0, result.stderr
