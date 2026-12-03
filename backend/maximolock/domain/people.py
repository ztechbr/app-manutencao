"""Matrícula de quatro dígitos ASCII, sempre texto (RN09). Não é credencial nem autorização."""

_ASCII_DIGITS = frozenset("0123456789")


def normalize_matricula(raw: str | None) -> str | None:
    """Retorna a matrícula normalizada ou None quando inválida. Nunca completa zeros."""
    if raw is None:
        return None
    value = raw.strip()
    if len(value) == 4 and all(ch in _ASCII_DIGITS for ch in value):
        return value
    return None


def is_ascii_digits(value: str) -> bool:
    return bool(value) and all(ch in _ASCII_DIGITS for ch in value)
