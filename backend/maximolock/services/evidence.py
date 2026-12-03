"""Upload e leitura de evidências com hash, ACK independente e autorização por recurso (RF04, RF17, AT21)."""

import hashlib
import io
from dataclasses import dataclass
from typing import Any

from PIL import Image, UnidentifiedImageError
from sqlalchemy.orm import Session

from maximolock.config import Settings
from maximolock.domain.enums import Channel, EvidencePhase, EvidenceState, Role
from maximolock.domain.errors import ConflictDetected, Forbidden, NotFound, ValidationFailed
from maximolock.infra.db import utcnow
from maximolock.infra.evidence_store import EvidenceStore
from maximolock.infra.models_cards import Card, Evidence
from maximolock.services import card_apply
from maximolock.services.common import Actor, audit

ALLOWED = {"JPEG": "image/jpeg", "PNG": "image/png"}


@dataclass(frozen=True)
class ImageInfo:
    mime: str
    width: int
    height: int


def inspect_image(data: bytes, settings: Settings) -> ImageInfo:
    """Valida bytes reais, tipo, tamanho e pixels; não confia em extensão, cabeçalho ou EXIF."""
    if not data:
        raise ValidationFailed("ARQUIVO_VAZIO", "arquivo vazio", ["file"])
    if len(data) > settings.max_upload_bytes:
        raise ValidationFailed("ARQUIVO_GRANDE", "arquivo excede o limite", ["file"])
    Image.MAX_IMAGE_PIXELS = settings.max_image_pixels
    try:
        with Image.open(io.BytesIO(data)) as img:
            fmt, (width, height) = img.format or "", img.size
            img.verify()
    except (UnidentifiedImageError, Image.DecompressionBombError, OSError, SyntaxError) as exc:
        raise ValidationFailed("IMAGEM_INVALIDA", "conteúdo não é imagem suportada", ["file"]) from exc
    if fmt not in ALLOWED:
        raise ValidationFailed("TIPO_NAO_PERMITIDO", "use JPEG ou PNG", ["file"])
    if width * height > settings.max_image_pixels:
        raise ValidationFailed("IMAGEM_GRANDE", "imagem excede o limite de pixels", ["file"])
    return ImageInfo(ALLOWED[fmt], width, height)


def upload(session: Session, store: EvidenceStore, settings: Settings, actor: Actor, *, evidence_id: str,
           card_id: str, phase: str, sha256: str, data: bytes) -> dict[str, Any]:
    actor.require_write_channel()
    actor.require_role(Role.OPERADOR, Role.ADMIN)
    try:
        phase_enum = EvidencePhase(phase)
    except ValueError as exc:
        raise ValidationFailed("FASE_INVALIDA", "fase deve ser INICIAL ou FINAL", ["phase"]) from exc
    card = session.get(Card, card_id)
    if card is None:
        raise ConflictDetected("CARTAO_PENDENTE", "envie o evento do cartão antes da evidência")
    actor.require_site(card.site_id)
    if hashlib.sha256(data).hexdigest() != sha256.lower():
        raise ValidationFailed("HASH_DIVERGENTE", "hash do arquivo não confere", ["sha256"])
    existing = session.get(Evidence, evidence_id)
    if existing is not None:
        if existing.sha256 == sha256.lower() and existing.card_id == card_id:
            return {"evidenceId": evidence_id, "result": "duplicate", "state": existing.state,
                    "baixaConfirmada": card.baixa_confirmada_em is not None}
        raise ConflictDetected("EVIDENCIA_DIVERGENTE", "ID de evidência já usado com outro conteúdo")
    info = inspect_image(data, settings)
    key = store.put(evidence_id, sha256.lower(), data)
    session.add(Evidence(id=evidence_id, card_id=card_id, phase=phase_enum.value, mime=info.mime,
                         size=len(data), sha256=sha256.lower(), storage_key=key, key_version=store.key_version,
                         origin="CAMERA" if actor.channel == Channel.MOBILE else "ARQUIVO",
                         state=EvidenceState.VALIDADA_SERVIDOR.value, uploaded_by=actor.user_id,
                         received_at=utcnow()))
    if phase_enum == EvidencePhase.INICIAL and "evidenciaInicial" in (card.pending_fields or []):
        card.pending_fields = [f for f in card.pending_fields if f != "evidenciaInicial"]
    session.flush()
    audit(session, card_id, f"EVIDENCIA_{phase_enum.value}_VALIDADA", actor, after={"evidenceId": evidence_id})
    card_apply.refresh_baixa(session, card, actor)
    return {"evidenceId": evidence_id, "result": "accepted", "state": EvidenceState.VALIDADA_SERVIDOR.value,
            "baixaConfirmada": card.baixa_confirmada_em is not None}


def can_view_photos(actor: Actor) -> bool:
    return actor.channel != Channel.DASHBOARD and actor.role in (Role.OPERADOR, Role.ADMIN)


def read(session: Session, store: EvidenceStore, actor: Actor, evidence_id: str) -> tuple[bytes, str]:
    evidence = session.get(Evidence, evidence_id)
    card = session.get(Card, evidence.card_id) if evidence else None
    if evidence is None or card is None or card.site_id not in actor.site_ids:
        raise NotFound("NAO_ENCONTRADO", "evidência não encontrada")
    if not can_view_photos(actor):
        audit(session, evidence_id, "LEITURA_FOTO_NEGADA", actor)
        session.commit()  # tentativa negada fica auditada
        raise Forbidden("SEM_PERMISSAO_FOTO", "perfil sem acesso a fotografias")
    audit(session, evidence_id, "LEITURA_FOTO", actor)
    return store.get(evidence.storage_key, evidence.id, evidence.sha256), evidence.mime
