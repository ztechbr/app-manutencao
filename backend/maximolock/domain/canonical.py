"""Hash canônico do conteúdo de um evento (ADR-003). Mesma regra em Kotlin (CanonicalJson.kt)."""

import hashlib
import json
from typing import Any


def canonical_json(value: Any) -> str:
    """Chaves ordenadas, sem espaços, UTF-8 literal. Somente strings, inteiros, booleanos, null, listas e objetos."""
    _reject_floats(value)
    return json.dumps(value, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def _reject_floats(value: Any) -> None:
    if isinstance(value, float):
        raise ValueError("números de ponto flutuante não são permitidos no contrato canônico")
    if isinstance(value, dict):
        for item in value.values():
            _reject_floats(item)
    elif isinstance(value, list):
        for item in value:
            _reject_floats(item)


def content_hash(card_id: str, base_version: int, event_type: str, occurred_at: str,
                 payload: dict[str, Any]) -> str:
    content = {"baseVersion": base_version, "cardId": card_id, "occurredAt": occurred_at,
               "payload": payload, "type": event_type}
    return hashlib.sha256(canonical_json(content).encode("utf-8")).hexdigest()
