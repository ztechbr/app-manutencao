"""API JSON administrativa e de reconhecimento web (somente canal WEB)."""

from typing import Any

from fastapi import APIRouter, Depends, File, Form, HTTPException, Request, UploadFile
from fastapi.responses import Response
from sqlalchemy.orm import Session

from maximolock.api.deps import WEB_ONLY, AppContext, ctx, db_session
from maximolock.api.schemas import ConflictDecisionIn, DeviceIn, ProposalDecisionIn, RevokeIn
from maximolock.domain.enums import Role
from maximolock.infra.models_catalog import Device, User
from maximolock.services import admin, auth, catalog, imports, recognition
from maximolock.services.common import Actor, audit, new_id

router = APIRouter(prefix="/api/v1")


@router.post("/admin/catalog-decisions")
def catalog_decision(body: ProposalDecisionIn, actor: Actor = Depends(WEB_ONLY),
                     session: Session = Depends(db_session)) -> dict[str, Any]:
    return catalog.decide_proposal(session, actor, body.proposalId, body.decision, body.officialId, body.reason)


@router.get("/admin/conflicts")
def conflicts(actor: Actor = Depends(WEB_ONLY), session: Session = Depends(db_session)) -> list[dict[str, Any]]:
    return admin.list_conflicts(session, actor)


@router.post("/admin/conflict-decisions")
def conflict_decision(body: ConflictDecisionIn, c: AppContext = Depends(ctx), actor: Actor = Depends(WEB_ONLY),
                      session: Session = Depends(db_session)) -> dict[str, Any]:
    return admin.decide_conflict(session, c.settings, actor, body.conflictId, body.decision, body.reason)


@router.get("/admin/quarantine")
def quarantine(actor: Actor = Depends(WEB_ONLY), session: Session = Depends(db_session)) -> list[dict[str, Any]]:
    return admin.list_quarantine(session, actor)


@router.post("/admin/imports")
async def run_import(kind: str = Form(...), apply: bool = Form(False), file: UploadFile = File(...),
                     actor: Actor = Depends(WEB_ONLY), session: Session = Depends(db_session)) -> dict[str, Any]:
    data = await file.read(5 * 1024 * 1024 + 1)
    if len(data) > 5 * 1024 * 1024:
        raise HTTPException(413, detail={"errorCode": "ARQUIVO_GRANDE", "message": "limite 5 MB"})
    return imports.import_file(session, actor, kind, file.filename or "", data, apply)


@router.get("/admin/exports/{kind}")
def run_export(kind: str, actor: Actor = Depends(WEB_ONLY), session: Session = Depends(db_session)) -> Response:
    return Response(imports.export_xlsx(session, actor, kind),
                    media_type="application/vnd.openxmlformats-officedocument.spreadsheetml.sheet",
                    headers={"Content-Disposition": f'attachment; filename="{kind}.xlsx"', "Cache-Control": "no-store"})


@router.post("/admin/devices")
def provision_device(body: DeviceIn, actor: Actor = Depends(WEB_ONLY),
                     session: Session = Depends(db_session)) -> dict[str, Any]:
    actor.require_role(Role.ADMIN)
    if session.get(User, body.userId) is None:
        raise HTTPException(404, detail={"errorCode": "NAO_ENCONTRADO", "message": "usuário inexistente"})
    device = Device(id=new_id(), user_id=body.userId, platform=body.platform)
    session.add(device)
    audit(session, device.id, "DISPOSITIVO_PROVISIONADO", actor, after={"userId": body.userId})
    return {"deviceId": device.id, "userId": body.userId}


@router.post("/admin/devices/{device_id}/revoke")
def revoke(device_id: str, body: RevokeIn, actor: Actor = Depends(WEB_ONLY),
           session: Session = Depends(db_session)) -> dict[str, str]:
    auth.revoke_device(session, actor, device_id, body.reason)
    return {"deviceId": device_id, "status": "REVOGADO"}


@router.post("/web/recognitions")
async def create_recognition(request: Request, idempotencyKey: str = Form(...),  # noqa: N803
                             file: UploadFile = File(...), c: AppContext = Depends(ctx),
                             actor: Actor = Depends(WEB_ONLY), session: Session = Depends(db_session)
                             ) -> dict[str, Any]:
    data = await file.read(c.settings.max_upload_bytes + 1)
    try:
        return recognition.create_job(session, c.settings, c.uploads, actor, idempotencyKey, data)
    except recognition.QueueFull as exc:
        raise HTTPException(503, detail={"errorCode": "FILA_CHEIA", "message": "Reconhecimento ocupado. "
                                         "Preencha manualmente ou tente novamente."}) from exc


@router.get("/web/recognitions/{job_id}")
def get_recognition(job_id: str, actor: Actor = Depends(WEB_ONLY),
                    session: Session = Depends(db_session)) -> dict[str, Any]:
    return recognition.get_job(session, actor, job_id)


@router.post("/web/recognitions/{job_id}/cancel")
def cancel_recognition(job_id: str, actor: Actor = Depends(WEB_ONLY),
                       session: Session = Depends(db_session)) -> dict[str, Any]:
    return recognition.cancel_job(session, actor, job_id)
