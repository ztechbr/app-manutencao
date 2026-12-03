"""Porta do motor OCR. Sem modelo homologado, o motor informa a situação e o formulário manual segue."""

import json
import multiprocessing as mp
from dataclasses import dataclass, field
from pathlib import Path
from typing import Protocol


class EngineUnavailable(Exception):
    """Modelo, dicionário ou runtime não provisionado/aprovado (erro recuperável)."""


@dataclass(frozen=True)
class Reading:
    """Texto bruto por campo; nunca valor confirmado (princípio III)."""

    fields: dict[str, str] = field(default_factory=dict)
    model_version: str = "desconhecido"


class Engine(Protocol):
    model_version: str

    def read(self, image: bytes) -> Reading: ...


class UnprovisionedEngine:
    """Usado enquanto o PoC T006 não aprova modelo PP-OCRv5 ONNX com hash e licença registrados."""

    model_version = "nao-provisionado"

    def read(self, image: bytes) -> Reading:
        raise EngineUnavailable("MODELO_NAO_PROVISIONADO")


def load_engine(model_dir: Path | None) -> Engine:
    """Carrega o motor somente a partir de manifesto local aprovado; nunca baixa modelos."""
    if model_dir is None or not (model_dir / "manifest.json").is_file():
        return UnprovisionedEngine()
    manifest = json.loads((model_dir / "manifest.json").read_text(encoding="utf-8"))
    if manifest.get("status") != "APROVADO":
        return UnprovisionedEngine()
    raise EngineUnavailable("PIPELINE_ONNX_PENDENTE_POC")  # integração após aprovação do PoC T006


def _child(engine: Engine, image: bytes, queue: mp.Queue[object]) -> None:
    try:
        queue.put(engine.read(image))
    except Exception as exc:
        queue.put(exc)


def read_with_timeout(engine: Engine, image: bytes, timeout_s: float) -> Reading:
    """Executa em processo filho e encerra ao exceder o tempo (decodificação isolada)."""
    ctx = mp.get_context("spawn")
    queue: mp.Queue[object] = ctx.Queue()
    proc = ctx.Process(target=_child, args=(engine, image, queue), daemon=True)
    proc.start()
    proc.join(timeout_s)
    if proc.is_alive():
        proc.kill()
        proc.join()
        raise TimeoutError("TEMPO_ESGOTADO")
    out = queue.get(timeout=1) if not queue.empty() else EngineUnavailable("FALHA_MOTOR")
    if isinstance(out, Exception):
        raise out
    assert isinstance(out, Reading)
    return out
