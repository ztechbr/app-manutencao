"""Hierarquia de TAGs (RF21/RN10, docs/tag-hierarchy.md). Classificação sintática; não prova existência."""

import re
from dataclasses import dataclass

from maximolock.domain.enums import TagLevel

_AREA = re.compile(r"[A-Z][0-9]")
_EQUIP = re.compile(r"[A-Z][0-9][A-Z][0-9]{2}")
_DEVICE = re.compile(r"[A-Z][0-9][A-Z][0-9]{2}[A-Z][A-Z0-9]*")


@dataclass(frozen=True)
class TagShape:
    key: str
    level: TagLevel | None
    parent: str | None
    area: str | None


def search_key(raw: str) -> str:
    """Chave de busca: apara e maiúsculas. Não remove separadores internos."""
    return raw.strip().upper()


def classify(raw: str) -> TagShape:
    key = search_key(raw)
    if _AREA.fullmatch(key):
        return TagShape(key, TagLevel.AREA, None, key)
    if _EQUIP.fullmatch(key):
        return TagShape(key, TagLevel.EQUIPAMENTO, key[:2], key[:2])
    if _DEVICE.fullmatch(key):
        return TagShape(key, TagLevel.DISPOSITIVO, key[:5], key[:2])
    return TagShape(key, None, None, None)


def is_related(candidate: str, selected: str) -> bool:
    """Filtro opcional do painel: alvo direto ou descendente sintático do selecionado.

    Uso apenas informativo para busca; nunca implica isolamento físico nem propagação de baixa.
    """
    return search_key(candidate).startswith(search_key(selected))
