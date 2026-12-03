"""Erros de domínio com código estável, sem payload pessoal."""

from dataclasses import dataclass, field


@dataclass
class DomainError(Exception):
    code: str
    message: str
    fields: list[str] = field(default_factory=list)

    def __str__(self) -> str:
        return f"{self.code}: {self.message}"


class ValidationFailed(DomainError):
    """Dados inválidos (422)."""


class Forbidden(DomainError):
    """Sem permissão para o recurso (403)."""


class ConflictDetected(DomainError):
    """Versão divergente, duplicidade de escopo ou transição concorrente (409)."""


class NotFound(DomainError):
    """Recurso inexistente ou fora do escopo do usuário (404)."""
