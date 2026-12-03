"""Importação CSV/XLSX com prévia, erros por linha e aplicação atômica (RF02, AT02, AT41)."""

import csv
import io
from typing import Any

from openpyxl import load_workbook
from sqlalchemy import select
from sqlalchemy.orm import Session

from maximolock.domain import ranking
from maximolock.domain import tags as tag_rules
from maximolock.domain.enums import CatalogStatus, Role
from maximolock.domain.errors import ValidationFailed
from maximolock.domain.people import normalize_matricula
from maximolock.infra.models_catalog import Department, Person, Site, TagTarget
from maximolock.services.common import Actor, audit, new_id, next_seq

COLUMNS = {"pessoas": ["site", "codigo_externo", "matricula", "nome", "departamento_codigo"],
           "tags": ["site", "tag", "descricao", "pai"],
           "departamentos": ["site", "codigo", "nome"]}
MAX_ROWS = 20000


def read_rows(filename: str, data: bytes) -> list[dict[str, Any]]:
    """Lê sem executar fórmulas ou macros; células numéricas não são convertidas para texto."""
    if filename.lower().endswith(".xlsx"):
        wb = load_workbook(io.BytesIO(data), read_only=True, data_only=False)
        sheet = wb.worksheets[0]
        values = list(sheet.iter_rows(values_only=True))
        header = [str(h or "").strip().lower() for h in values[0]] if values else []
        return [{"__line": i + 2, **dict(zip(header, row, strict=False))} for i, row in enumerate(values[1:])]
    if filename.lower().endswith(".csv"):
        text = data.decode("utf-8-sig")
        dialect = csv.Sniffer().sniff(text.splitlines()[0] if text else ",", delimiters=";,")
        reader = csv.DictReader(io.StringIO(text), dialect=dialect)
        return [{"__line": i + 2, **{(k or "").strip().lower(): v for k, v in row.items()}}
                for i, row in enumerate(reader)]
    raise ValidationFailed("FORMATO", "use .csv ou .xlsx", ["file"])


def _cell(row: dict[str, Any], key: str, errors: list[dict[str, Any]], required: bool = True) -> str | None:
    value = row.get(key)
    if isinstance(value, str) and value.startswith("="):
        errors.append({"line": row["__line"], "field": key, "message": "fórmula não permitida"})
        return None
    if value is None or str(value).strip() == "":
        if required:
            errors.append({"line": row["__line"], "field": key, "message": "obrigatório"})
        return None
    if not isinstance(value, str):
        errors.append({"line": row["__line"], "field": key,
                       "message": "célula não textual; formate a coluna como texto"})
        return None
    return value.strip()


def import_file(session: Session, admin: Actor, kind: str, filename: str, data: bytes, apply: bool
                ) -> dict[str, Any]:
    admin.require_role(Role.ADMIN)
    admin.require_write_channel()
    if kind not in COLUMNS:
        raise ValidationFailed("TIPO", "tipo de importação inválido", ["kind"])
    rows = read_rows(filename, data)
    if len(rows) > MAX_ROWS:
        raise ValidationFailed("LIMITE", "arquivo excede o limite de linhas", ["file"])
    errors: list[dict[str, Any]] = []
    sites = {s.code: s.id for s in session.execute(select(Site)).scalars()}
    staged = [_stage(session, kind, row, sites, admin, errors) for row in rows]
    report = {"kind": kind, "rows": len(rows), "errors": errors, "applied": False}
    if errors or not apply:
        return report
    for item in staged:
        if item is not None:
            item.seq = next_seq(session)
            session.add(item)
            session.flush()
    audit(session, kind, "IMPORTACAO_APLICADA", admin, after={"rows": len(rows), "file": filename[:80]})
    report["applied"] = True
    return report


def _stage(session: Session, kind: str, row: dict[str, Any], sites: dict[str, str], admin: Actor,
           errors: list[dict[str, Any]]) -> Any:
    site_code = _cell(row, "site", errors)
    site_id = sites.get(site_code or "")
    if site_code and site_id is None:
        errors.append({"line": row["__line"], "field": "site", "message": "site desconhecido"})
    if site_id and site_id not in admin.site_ids:
        errors.append({"line": row["__line"], "field": "site", "message": "site fora do escopo"})
    if kind == "pessoas":
        return _person(session, row, site_id, errors)
    if kind == "tags":
        return _tag(session, row, site_id, errors)
    code, name = _cell(row, "codigo", errors), _cell(row, "nome", errors)
    if site_id and code and name:
        return Department(id=new_id(), site_id=site_id, code=code, name=name,
                          status=CatalogStatus.OFICIAL.value, seq=0)
    return None


def _person(session: Session, row: dict[str, Any], site_id: str | None, errors: list[dict[str, Any]]) -> Any:
    name = _cell(row, "nome", errors)
    ext = _cell(row, "codigo_externo", errors, required=False)
    raw_mat = _cell(row, "matricula", errors, required=False)
    matricula = normalize_matricula(raw_mat)
    if raw_mat is not None and matricula is None:
        errors.append({"line": row["__line"], "field": "matricula", "message": "exatamente 4 dígitos (texto)"})
    dept_code = _cell(row, "departamento_codigo", errors, required=False)
    dept_id = None
    if dept_code and site_id:
        dept_id = session.execute(select(Department.id).where(
            Department.site_id == site_id, Department.code == dept_code)).scalar()
        if dept_id is None:
            errors.append({"line": row["__line"], "field": "departamento_codigo", "message": "inexistente"})
    if not (site_id and name):
        return None
    return Person(id=new_id(), site_id=site_id, external_code=ext, matricula=matricula, name=name,
                  name_search=ranking.norm_text(name), department_id=dept_id,
                  status=CatalogStatus.OFICIAL.value, seq=0)


def _tag(session: Session, row: dict[str, Any], site_id: str | None, errors: list[dict[str, Any]]) -> Any:
    code = _cell(row, "tag", errors)
    desc = _cell(row, "descricao", errors)
    parent_code = _cell(row, "pai", errors, required=False)
    if not (site_id and code and desc):
        return None
    shape = tag_rules.classify(code)
    if shape.level is None:
        errors.append({"line": row["__line"], "field": "tag", "message": "fora do padrão; homologar exceção (P12)"})
        return None
    exists = session.execute(select(TagTarget.id).where(
        TagTarget.site_id == site_id, TagTarget.tag_search == shape.key)).scalar()
    if exists:
        errors.append({"line": row["__line"], "field": "tag", "message": "TAG já cadastrada"})
        return None
    parent_id = None
    if parent_code:
        parent = session.execute(select(TagTarget).where(
            TagTarget.site_id == site_id, TagTarget.tag_search == tag_rules.search_key(parent_code))).scalar()
        if parent is None or parent.tag_search == shape.key:
            errors.append({"line": row["__line"], "field": "pai", "message": "pai inexistente ou inválido"})
            return None
        parent_id = parent.id
    return TagTarget(id=new_id(), site_id=site_id, tag=code, tag_search=shape.key, level=shape.level.value,
                     parent_id=parent_id, description=desc, status=CatalogStatus.OFICIAL.value, seq=0)
