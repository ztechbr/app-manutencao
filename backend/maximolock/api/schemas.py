"""DTOs da fronteira HTTP (allowlist: campos extras rejeitados)."""

from typing import Any, Literal

from pydantic import BaseModel, ConfigDict, Field

from maximolock.domain.enums import EventType


class Strict(BaseModel):
    model_config = ConfigDict(extra="forbid")


class LoginIn(Strict):
    login: str = Field(min_length=1, max_length=60)
    password: str = Field(min_length=1, max_length=200)
    channel: Literal["MOBILE", "WEB", "DASHBOARD"]
    deviceId: str | None = Field(default=None, max_length=36)
    appVersion: str | None = Field(default=None, max_length=40)


class EventIn(Strict):
    eventId: str = Field(min_length=36, max_length=36)
    cardId: str = Field(min_length=36, max_length=36)
    baseVersion: int = Field(ge=0)
    type: EventType
    occurredAt: str = Field(min_length=16, max_length=40)
    payload: dict[str, Any]
    grantId: str | None = Field(default=None, max_length=36)
    recordedAt: str | None = Field(default=None, max_length=40)


class EventBatchIn(Strict):
    events: list[EventIn] = Field(min_length=1, max_length=100)


class ProposalIn(Strict):
    id: str = Field(min_length=36, max_length=36)
    siteId: str = Field(max_length=36)
    kind: Literal["PESSOA", "TAG", "DEPARTAMENTO"]
    value: str = Field(min_length=1, max_length=200)
    details: dict[str, Any] | None = None


class ProposalDecisionIn(Strict):
    proposalId: str
    decision: Literal["CRIAR_OFICIAL", "MAPEAR", "REJEITAR"]
    officialId: str | None = None
    reason: str = Field(min_length=3, max_length=500)


class ConflictDecisionIn(Strict):
    conflictId: str
    decision: Literal["MANTER_SERVIDOR", "APLICAR_COMO_CORRECAO"]
    reason: str = Field(min_length=5, max_length=500)


class DeviceIn(Strict):
    userId: str
    platform: Literal["ANDROID"] = "ANDROID"


class RevokeIn(Strict):
    reason: str = Field(min_length=5, max_length=500)
