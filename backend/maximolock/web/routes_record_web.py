"""W03/W04/W07/W08 — abertura e DESBLOQUEIO pelo PC com OCR opcional e conferência humana obrigatória."""

import hashlib
import uuid
from datetime import datetime
from typing import Any

from fastapi import APIRouter, Depends, Request
from fastapi.responses import Response
from sqlalchemy.orm import Session
from starlette.datastructures import UploadFile

from maximolock.api.deps import AppContext, ctx, db_session
from maximolock.domain.enums import EventType, JobStatus, Role
from maximolock.domain.errors import DomainError, NotFound
from maximolock.infra.models_cards import Card
from maximolock.services import catalog, evidence, recognition, sync
from maximolock.services.common import Actor
from maximolock.web.common import FIELD_LABEL, check_csrf, ref_from_choice, render, suggestions, tag_level, web_actor

router = APIRouter(prefix="/web")
WRITERS = (Role.OPERADOR, Role.ADMIN)
OPEN_FIELDS = ("tag", "departamento", "solicitante", "operador")
UNLOCK_FIELDS = ("solicitante", "executor")
REQUIRED = {"tag", "solicitante"}
TEXT_KEYS = ("serial", "lacre", "os", "quando", "tipo", "site", "job", "modo", "card", "tag", "departamento",
             "solicitante", "operador", "executor")


def _form_values(form: Any) -> dict[str, str]:
    return {k: str(form.get(k) or "").strip()[:200] for k in TEXT_KEYS}


def _local_now(c: AppContext) -> str:
    return datetime.now(c.settings.timezone).strftime("%Y-%m-%dT%H:%M")


def _instant(c: AppContext, raw: str) -> str | None:
    try:
        return datetime.fromisoformat(raw).replace(tzinfo=c.settings.timezone).isoformat()
    except ValueError:
        return None


@router.get("/registro")
def new_record(request: Request, tipo: str = "ELETRICO", c: AppContext = Depends(ctx),
               session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, WRITERS)
    values = {"tipo": tipo, "site": sorted(actor.site_ids)[0], "quando": _local_now(c), "modo": "abertura"}
    return render(request, "registro.html", actor, values=values, key=str(uuid.uuid4()))


@router.post("/registro/ocr")
async def start_ocr(request: Request, c: AppContext = Depends(ctx), session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, WRITERS)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    values = _form_values(form)
    upload = form.get("arquivo")
    if not isinstance(upload, UploadFile) or not upload.filename:
        return render(request, "registro.html", actor, 422, values=values, key=str(uuid.uuid4()),
                      error="Selecione a imagem da ficha ou preencha manualmente.")
    data = await upload.read(c.settings.max_upload_bytes + 1)
    try:
        job = recognition.create_job(session, c.settings, c.uploads, actor, str(form.get("key"))[:64], data)
    except recognition.QueueFull:
        return render(request, "registro.html", actor, 503, values=values, key=str(uuid.uuid4()),
                      error="Reconhecimento ocupado. Preencha manualmente ou tente novamente.")
    except DomainError as exc:
        return render(request, "registro.html", actor, 422, values=values, key=str(uuid.uuid4()), error=exc.message)
    values["job"] = job["id"]
    return render(request, "ocr_aguarde.html", actor, values=values, job=job)


@router.post("/registro/ocr/status")
async def ocr_status(request: Request, session: Session = Depends(db_session)) -> Response:
    """Polling por formulário (sem JavaScript); ao concluir, valores brutos preenchem o formulário editável."""
    actor = web_actor(request, session, WRITERS)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    values = _form_values(form)
    if form.get("cancelar"):
        recognition.cancel_job(session, actor, values["job"])
        return render(request, "registro.html", actor, values=values, key=str(uuid.uuid4()),
                      note="Leitura cancelada. Preencha manualmente; a imagem ainda pode ser anexada.")
    job = recognition.get_job(session, actor, values["job"])
    if job["status"] in (JobStatus.QUEUED.value, JobStatus.RUNNING.value):
        return render(request, "ocr_aguarde.html", actor, values=values, job=job)
    note = {"DONE": "Leitura concluída: confira cada campo.",
            "EXPIRED": "Tempo esgotado. Preencha manualmente."}.get(
        job["status"], "Não foi possível ler a ficha (" + str(job.get("error") or "falha") + "). Preencha manualmente.")
    fields = (job.get("result") or {}).get("fields", {}) if job["status"] == "DONE" else {}
    for key, raw in fields.items():
        if key in values and not values[key]:
            values[key] = str(raw)[:200]
    return render(request, "registro.html", actor, values=values, key=str(uuid.uuid4()), note=note)


def _review_context(session: Session, actor: Actor, values: dict[str, str]) -> dict[str, Any]:
    fields = OPEN_FIELDS if values["modo"] == "abertura" else UNLOCK_FIELDS
    options = {f: suggestions(session, actor, values["site"], f, values[f]) for f in fields}
    return {"fields": fields, "options": options, "required": REQUIRED if values["modo"] == "abertura" else set()}


@router.post("/registro/conferir")
async def review(request: Request, session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, WRITERS)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    values = _form_values(form)
    actor.require_site(values["site"])
    if values["modo"] == "desbloqueio":
        card = session.get(Card, values["card"])
        if card is None or card.site_id not in actor.site_ids:
            raise NotFound("NAO_ENCONTRADO", "cartão não encontrado")
        values["base"] = str(card.version)
    else:
        values["card"] = str(uuid.uuid4())
        values["base"] = "0"
    return render(request, "conferir.html", actor, values=values, event_id=str(uuid.uuid4()),
                  **_review_context(session, actor, values))


def _ref(session: Session, actor: Actor, values: dict[str, str], form: Any, field: str,
         options: list[dict[str, Any]]) -> dict[str, Any] | None:
    choice = str(form.get(f"escolha_{field}") or "")
    raw = values[field]
    if choice == "novo" and raw:
        pid = str(uuid.uuid5(uuid.NAMESPACE_URL, f"web-proposal:{form.get('event_id')}:{field}"))
        kind = {"tag": "TAG", "departamento": "DEPARTAMENTO"}.get(field, "PESSOA")
        details = {"matricula": str(form.get(f"matricula_{field}") or "").strip()} if kind == "PESSOA" else {}
        prop = catalog.create_proposal(session, actor, pid, values["site"], kind, raw,
                                       {k: v for k, v in details.items() if v})
        return {"value": prop["value"], "entityId": None, "proposalId": pid, "raw": raw, "origin": "MANUAL",
                "catalogVersion": None, "level": tag_level(raw) if field == "tag" else None}
    return ref_from_choice(choice, raw, options)


@router.post("/registro/salvar")
async def save(request: Request, c: AppContext = Depends(ctx), session: Session = Depends(db_session)) -> Response:
    actor = web_actor(request, session, WRITERS)
    form = await request.form()
    check_csrf(actor, str(form.get("csrf")))
    values = _form_values(form)
    values["base"] = str(form.get("base") or "0")
    event_id = str(form.get("event_id") or "")
    review_ctx = _review_context(session, actor, values)
    errors: list[str] = []
    refs = {f: _ref(session, actor, values, form, f, review_ctx["options"][f]) for f in review_ctx["fields"]}
    errors += [f"Escolha ou proponha {FIELD_LABEL[f]}." for f in review_ctx["required"] if refs.get(f) is None]
    occurred = _instant(c, values["quando"])
    if occurred is None or form.get("data_confirmada") != "on":
        errors.append("Confirme data e hora.")
    opening = values["modo"] == "abertura"
    if opening and not values["serial"]:
        errors.append("Informe o número do cartão.")
    if errors or occurred is None:
        session.rollback()  # propostas só persistem com o registro válido
        return render(request, "conferir.html", actor, 422, values=values, event_id=event_id, errors=errors,
                      **review_ctx)
    image = await _image(request, form, session, c, actor, values)
    evidence_id = str(uuid.uuid5(uuid.NAMESPACE_URL, f"web-evidence:{event_id}")) if image else None
    if opening:
        os_data = ({"mode": "REFERENCIA_NAO_VERIFICADA", "numero": values["os"]} if values["os"]
                   else {"mode": "NAO_INTEGRADA", "numero": None})
        payload: dict[str, Any] = {
            "serial": values["serial"], "cardType": values["tipo"], "siteId": values["site"],
            "model": "ELETRICO-v1" if values["tipo"] == "ELETRICO" else f"{values['tipo']}-prototipo",
            "dateConfirmed": True, **refs, "executor": None, "lacre": values["lacre"] or None, "os": os_data,
            "evidenceIds": [evidence_id] if evidence_id else []}
    else:
        payload = {"dateConfirmed": True, **refs, "evidenceIds": [evidence_id] if evidence_id else []}
    env = sync.Envelope(event_id=event_id, card_id=values["card"], base_version=int(values["base"]),
                        type=EventType.OPENING_RECORDED if opening else EventType.UNLOCK_RECORDED,
                        occurred_at=occurred, payload=payload)
    result = sync.safe_process(session, c.settings, actor, env)
    photo: dict[str, Any] | None = None
    if image and evidence_id and result["result"] in ("accepted", "duplicate"):
        photo = evidence.upload(session, c.evidence, c.settings, actor, evidence_id=evidence_id,
                                card_id=values["card"], phase="INICIAL" if opening else "FINAL",
                                sha256=hashlib.sha256(image).hexdigest(), data=image)
    return render(request, "resultado.html", actor, 200 if result["result"] in ("accepted", "duplicate") else 409,
                  result=result, photo=photo, values=values)


async def _image(request: Request, form: Any, session: Session, c: AppContext, actor: Actor,
                 values: dict[str, str]) -> bytes | None:
    """Arquivo anexado na conferência ou imagem do job OCR promovida sem novo upload."""
    upload = form.get("arquivo")
    if isinstance(upload, UploadFile) and upload.filename:
        data = await upload.read(c.settings.max_upload_bytes + 1)
        evidence.inspect_image(data, c.settings)
        return data
    if values["job"]:
        return recognition.read_upload(session, c.uploads, actor, values["job"])
    return None
