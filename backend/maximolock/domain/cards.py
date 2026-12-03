"""Regras de cartão: abertura, desbloqueio e correção (RF07, RF08, RF12, RF13, RF14, RN01-RN08)."""

from dataclasses import dataclass, field
from datetime import datetime
from typing import Any

from maximolock.domain.enums import CardType, DocState, OsMode, Role
from maximolock.domain.errors import Forbidden, ValidationFailed

HOMOLOGATED_MODELS = {"ELETRICO-v1"}
PROTOTYPE_MODELS = {"MECANICO-prototipo", "FORCE-prototipo"}
PERSON_FIELDS = ("solicitante", "operador", "executor")
CORRECTABLE = {"lacre", "descricaoServico", "localServico", "procedimentoRef", "serial", "departamento",
               "tag", "solicitante", "operador", "executor", "instanteAbertura", "instanteDesbloqueio",
               "unlockSolicitante", "unlockExecutor", "observacao"}


@dataclass(frozen=True)
class Ref:
    """Valor catalogado confirmado: entidade oficial ou proposta provisória, com leitura bruta preservada."""

    value: str
    entity_id: str | None = None
    proposal_id: str | None = None
    raw: str | None = None
    origin: str = "MANUAL"
    catalog_version: int | None = None
    level: str | None = None

    @property
    def provisional(self) -> bool:
        return self.entity_id is None and self.proposal_id is not None


@dataclass(frozen=True)
class Opening:
    serial: str
    card_type: CardType
    model: str
    site_id: str
    serie: str
    tag: Ref
    solicitante: Ref
    occurred_at: datetime
    departamento: Ref | None = None
    operador: Ref | None = None
    executor: Ref | None = None
    lacre: str | None = None
    descricao_servico: str | None = None
    local_servico: str | None = None
    procedimento_ref: str | None = None
    os_mode: OsMode = OsMode.NAO_INTEGRADA
    os_numero: str | None = None
    evidence_ids: tuple[str, ...] = ()
    force_fields: dict[str, str] = field(default_factory=dict)

    @property
    def prototype(self) -> bool:
        return self.model not in HOMOLOGATED_MODELS

    def missing_fields(self) -> list[str]:
        """Lacunas viram pendência documental (RN05), nunca autorização."""
        missing = [n for n in ("departamento", "operador", "executor") if getattr(self, n) is None]
        if not self.evidence_ids:
            missing.append("evidenciaInicial")
        return missing


@dataclass(frozen=True)
class Unlock:
    occurred_at: datetime
    solicitante: Ref | None
    executor: Ref | None
    evidence_ids: tuple[str, ...]
    observacao: str | None = None


def _text(payload: dict[str, Any], key: str, required: bool = False, max_len: int = 200) -> str | None:
    value = payload.get(key)
    if value is None or (isinstance(value, str) and not value.strip()):
        if required:
            raise ValidationFailed("CAMPO_OBRIGATORIO", f"campo obrigatório: {key}", [key])
        return None
    if not isinstance(value, str) or len(value) > max_len:
        raise ValidationFailed("CAMPO_INVALIDO", f"campo inválido: {key}", [key])
    return value.strip()


def parse_ref(payload: dict[str, Any], key: str, required: bool = False) -> Ref | None:
    data = payload.get(key)
    if data is None:
        if required:
            raise ValidationFailed("CAMPO_OBRIGATORIO", f"campo obrigatório: {key}", [key])
        return None
    if not isinstance(data, dict):
        raise ValidationFailed("CAMPO_INVALIDO", f"campo inválido: {key}", [key])
    value = _text(data, "value", required=True)
    entity_id, proposal_id = data.get("entityId"), data.get("proposalId")
    if not entity_id and not proposal_id:
        raise ValidationFailed("REFERENCIA_AUSENTE", f"{key}: selecione cadastro ou proposta", [key])
    version = data.get("catalogVersion")
    return Ref(value=value or "", entity_id=entity_id, proposal_id=proposal_id, raw=_text(data, "raw"),
               origin=_text(data, "origin") or "MANUAL",
               catalog_version=version if isinstance(version, int) else None, level=_text(data, "level"))


def _require_confirmed_date(payload: dict[str, Any]) -> None:
    if payload.get("dateConfirmed") is not True:
        raise ValidationFailed("DATA_NAO_CONFIRMADA", "data e hora exigem confirmação explícita",
                               ["occurredAt"])


def _ids(payload: dict[str, Any], key: str) -> tuple[str, ...]:
    raw = payload.get(key) or []
    if not isinstance(raw, list) or not all(isinstance(x, str) for x in raw):
        raise ValidationFailed("CAMPO_INVALIDO", f"campo inválido: {key}", [key])
    return tuple(raw)


def parse_opening(payload: dict[str, Any], occurred_at: datetime) -> Opening:
    _require_confirmed_date(payload)
    try:
        card_type = CardType(str(payload.get("cardType")))
    except ValueError as exc:
        raise ValidationFailed("TIPO_INVALIDO", "tipo de cartão inválido", ["cardType"]) from exc
    model = _text(payload, "model") or f"{card_type.value}-v1"
    if model not in HOMOLOGATED_MODELS | PROTOTYPE_MODELS:
        raise ValidationFailed("MODELO_DESCONHECIDO", "modelo de ficha desconhecido", ["model"])
    os_data = payload.get("os") or {}
    try:
        os_mode = OsMode(os_data.get("mode", OsMode.NAO_INTEGRADA))
    except ValueError as exc:
        raise ValidationFailed("OS_INVALIDA", "modo de OS inválido", ["os"]) from exc
    os_numero = _text(os_data, "numero", max_len=40)
    if os_mode == OsMode.REFERENCIA_NAO_VERIFICADA and not os_numero:
        raise ValidationFailed("OS_SEM_NUMERO", "referência de OS exige número", ["os"])
    force_fields = payload.get("forceFields") or {}
    if card_type != CardType.FORCE and force_fields:
        raise ValidationFailed("CAMPO_INVALIDO", "campos FORCE só se aplicam ao tipo FORCE", ["forceFields"])
    return Opening(
        serial=_text(payload, "serial", required=True, max_len=40) or "",
        card_type=card_type, model=model,
        site_id=_text(payload, "siteId", required=True, max_len=40) or "",
        serie=_text(payload, "serie", max_len=20) or "",
        tag=parse_ref(payload, "tag", required=True),  # type: ignore[arg-type]
        solicitante=parse_ref(payload, "solicitante", required=True),  # type: ignore[arg-type]
        occurred_at=occurred_at,
        departamento=parse_ref(payload, "departamento"), operador=parse_ref(payload, "operador"),
        executor=parse_ref(payload, "executor"), lacre=_text(payload, "lacre", max_len=40),
        descricao_servico=_text(payload, "descricaoServico", max_len=500),
        local_servico=_text(payload, "localServico"), procedimento_ref=_text(payload, "procedimentoRef"),
        os_mode=os_mode, os_numero=os_numero, evidence_ids=_ids(payload, "evidenceIds"),
        force_fields={str(k): str(v)[:200] for k, v in force_fields.items()},
    )


def parse_unlock(payload: dict[str, Any], occurred_at: datetime, opened_at: datetime) -> Unlock:
    _require_confirmed_date(payload)
    if occurred_at < opened_at:
        raise ValidationFailed("DESBLOQUEIO_ANTES_ABERTURA",
                               "data do desbloqueio anterior à abertura", ["occurredAt"])
    return Unlock(occurred_at=occurred_at, solicitante=parse_ref(payload, "solicitante"),
                  executor=parse_ref(payload, "executor"), evidence_ids=_ids(payload, "evidenceIds"),
                  observacao=_text(payload, "observacao", max_len=500))


def check_can_record(role: Role) -> None:
    if role not in (Role.OPERADOR, Role.ADMIN):
        raise Forbidden("SEM_PERMISSAO", "perfil sem permissão para registrar")


def check_can_correct(role: Role, state: DocState, payload: dict[str, Any]) -> dict[str, Any]:
    """Após desbloqueio, somente administrador, sempre com motivo (RF12/RN07)."""
    motivo = payload.get("motivo")
    if not isinstance(motivo, str) or len(motivo.strip()) < 5:
        raise ValidationFailed("MOTIVO_OBRIGATORIO", "correção exige justificativa", ["motivo"])
    if state == DocState.DESBLOQUEIO_REGISTRADO and role != Role.ADMIN:
        raise Forbidden("SOMENTE_ADMIN", "após o desbloqueio apenas administrador corrige")
    check_can_record(role)
    changes = payload.get("changes")
    if not isinstance(changes, dict) or not changes:
        raise ValidationFailed("SEM_ALTERACOES", "nenhuma alteração informada", ["changes"])
    unknown = sorted(set(changes) - CORRECTABLE)
    if unknown:
        raise ValidationFailed("CAMPO_NAO_CORRIGIVEL", "campo não corrigível", unknown)
    return changes
