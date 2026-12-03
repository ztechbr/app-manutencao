"""Estados e tipos do domínio (docs/data-model.md). Estados documentais, de sync e de evidência são independentes."""

from enum import StrEnum


class CardType(StrEnum):
    ELETRICO = "ELETRICO"
    MECANICO = "MECANICO"
    FORCE = "FORCE"


class DocState(StrEnum):
    RASCUNHO = "RASCUNHO"
    ABERTURA_REGISTRADA = "ABERTURA_REGISTRADA"
    DESBLOQUEIO_REGISTRADO = "DESBLOQUEIO_REGISTRADO"


class EvidencePhase(StrEnum):
    INICIAL = "INICIAL"
    FINAL = "FINAL"


class EvidenceState(StrEnum):
    LOCAL = "LOCAL"
    PENDENTE = "PENDENTE"
    VALIDADA_SERVIDOR = "VALIDADA_SERVIDOR"
    ERRO = "ERRO"
    AUSENTE = "AUSENTE"


class OsMode(StrEnum):
    NAO_INTEGRADA = "NAO_INTEGRADA"
    REFERENCIA_NAO_VERIFICADA = "REFERENCIA_NAO_VERIFICADA"
    INTENCAO = "INTENCAO"


class Role(StrEnum):
    OPERADOR = "OPERADOR"
    CONSULTA = "CONSULTA"
    ADMIN = "ADMIN"


class Channel(StrEnum):
    MOBILE = "MOBILE"
    WEB = "WEB"
    DASHBOARD = "DASHBOARD"


class TagLevel(StrEnum):
    AREA = "AREA"
    EQUIPAMENTO = "EQUIPAMENTO"
    DISPOSITIVO = "DISPOSITIVO"


class EventType(StrEnum):
    OPENING_RECORDED = "OPENING_RECORDED"
    UNLOCK_RECORDED = "UNLOCK_RECORDED"
    CORRECTION_RECORDED = "CORRECTION_RECORDED"


class EventResult(StrEnum):
    ACCEPTED = "accepted"
    DUPLICATE = "duplicate"
    CONFLICT = "conflict"
    REJECTED = "rejected"
    QUARANTINED = "quarantined"


class CatalogStatus(StrEnum):
    OFICIAL = "OFICIAL"
    PROVISORIO = "PROVISORIO"
    INATIVO = "INATIVO"


class ProposalStatus(StrEnum):
    PENDENTE = "PENDENTE"
    APROVADA = "APROVADA"
    REJEITADA = "REJEITADA"


class Presentation(StrEnum):
    DESTAQUE = "DESTAQUE"
    NEUTRO = "NEUTRO"
    HISTORICO = "HISTORICO"


class JobStatus(StrEnum):
    QUEUED = "QUEUED"
    RUNNING = "RUNNING"
    DONE = "DONE"
    FAILED = "FAILED"
    CANCELLED = "CANCELLED"
    EXPIRED = "EXPIRED"
