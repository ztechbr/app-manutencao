"""API JSON v1: autenticação, sincronização, evidências, cartões, catálogo e painel."""

from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, Query, Response, UploadFile
from sqlalchemy.orm import Session

from maximolock.api.deps import ANY_READER, DEVICE_OR_WEB, AppContext, ctx, db_session
from maximolock.api.schemas import EventBatchIn, LoginIn, ProposalIn
from maximolock.domain.enums import Channel
from maximolock.services import auth, cards_query, catalog, dashboard, evidence, sync
from maximolock.services.common import Actor

router = APIRouter(prefix="/api/v1")


@router.get("/health")
def health() -> dict[str, str]:
    return {"status": "ok"}


@router.post("/auth/login")
def login(body: LoginIn, c: AppContext = Depends(ctx), session: Session = Depends(db_session)
          ) -> dict[str, Any]:
    try:
        result = auth.login(session, c.settings, c.signer, body.login, body.password, Channel(body.channel),
                            body.deviceId, body.appVersion)
    except auth.AuthFailed as exc:
        raise HTTPException(401, detail={"errorCode": "NAO_AUTENTICADO", "message": str(exc)}) from exc
    a = result.actor
    return {"token": result.token, "expiresAt": result.expires_at, "offlineGrant": result.offline_grant,
            "grantExpiresAt": result.grant_expires_at, "grantPublicKey": c.signer.public_key_b64(),
            "user": {"id": a.user_id, "name": a.display_name, "role": a.role.value, "sites": sorted(a.site_ids)}}


@router.post("/auth/logout", status_code=204)
def logout(actor: Actor = Depends(ANY_READER), session: Session = Depends(db_session)) -> Response:
    auth.logout(session, actor)
    return Response(status_code=204)


@router.get("/catalogs")
def catalogs(cursor: int = Query(0, ge=0), limit: int = Query(500, ge=1, le=2000),
             actor: Actor = Depends(DEVICE_OR_WEB), session: Session = Depends(db_session)) -> dict[str, Any]:
    return catalog.delta(session, actor, cursor, limit)


@router.post("/catalog-proposals")
def proposals(body: ProposalIn, actor: Actor = Depends(DEVICE_OR_WEB),
              session: Session = Depends(db_session)) -> dict[str, Any]:
    return catalog.create_proposal(session, actor, body.id, body.siteId, body.kind, body.value, body.details)


@router.post("/sync/events")
def sync_events(body: EventBatchIn, c: AppContext = Depends(ctx), actor: Actor = Depends(DEVICE_OR_WEB),
                session: Session = Depends(db_session)) -> dict[str, Any]:
    results = []
    for e in body.events:
        env = sync.Envelope(e.eventId, e.cardId, e.baseVersion, e.type, e.occurredAt, e.payload, e.grantId,
                            e.recordedAt)
        results.append(sync.safe_process(session, c.settings, actor, env))
    return {"results": results}


@router.get("/sync/changes")
def sync_changes(cursor: int = Query(0, ge=0), actor: Actor = Depends(DEVICE_OR_WEB),
                 session: Session = Depends(db_session)) -> dict[str, Any]:
    return catalog.card_changes(session, actor, cursor)


@router.post("/evidence")
async def upload_evidence(evidenceId: str = Form(..., min_length=36, max_length=36),  # noqa: N803
                          cardId: str = Form(..., min_length=36, max_length=36),  # noqa: N803
                          phase: str = Form(...), sha256: str = Form(..., min_length=64, max_length=64),
                          file: UploadFile = File(...), c: AppContext = Depends(ctx),
                          actor: Actor = Depends(DEVICE_OR_WEB), session: Session = Depends(db_session)
                          ) -> dict[str, Any]:
    data = await file.read(c.settings.max_upload_bytes + 1)
    return evidence.upload(session, c.evidence, c.settings, actor, evidence_id=evidenceId, card_id=cardId,
                           phase=phase, sha256=sha256, data=data)


@router.get("/evidence/{evidence_id}")
def read_evidence(evidence_id: str, c: AppContext = Depends(ctx), actor: Actor = Depends(DEVICE_OR_WEB),
                  session: Session = Depends(db_session)) -> Response:
    data, mime = evidence.read(session, c.evidence, actor, evidence_id)
    return Response(content=data, media_type=mime,
                    headers={"Cache-Control": "no-store", "Content-Disposition": "inline"})


@router.get("/cards")
def list_cards(q: str | None = Query(None, max_length=60), state: str | None = None,
               limit: int = Query(50, ge=1, le=200), offset: int = Query(0, ge=0),
               actor: Actor = Depends(DEVICE_OR_WEB), session: Session = Depends(db_session)) -> dict[str, Any]:
    return cards_query.search(session, actor, q, state, limit, offset)


@router.get("/cards/{card_id}")
def card_detail(card_id: str, c: AppContext = Depends(ctx), actor: Actor = Depends(DEVICE_OR_WEB),
                session: Session = Depends(db_session)) -> dict[str, Any]:
    return cards_query.detail(session, c.settings, actor, card_id)


@router.get("/dashboard")
def get_dashboard(card_type: str | None = Query(None, alias="type"), tag: str | None = None,
                  tag_scope: str = Query("direto", alias="tagScope"), level: str | None = None,
                  serial: str | None = None, department: str | None = None,
                  os_numero: str | None = Query(None, alias="os"), site: str | None = None,
                  c: AppContext = Depends(ctx), actor: Actor = Depends(ANY_READER),
                  session: Session = Depends(db_session)) -> dict[str, Any]:
    filters = dashboard.Filters(card_type, tag, tag_scope, level, serial, department, os_numero, site)
    return dashboard.build(session, c.settings, actor, filters)
