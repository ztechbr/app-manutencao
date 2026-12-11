"""Importação/exportação CSV/XLSX de cadastros com prévia, erros por linha e aplicação atômica (RF02, AT02, AT41).

A importação faz *upsert*: se a chave do registro já existir no site, o registro é atualizado (nova versão e novo
``seq`` para o delta) em vez de duplicado. Chaves, em ordem de precedência:

* coluna ``id`` (opcional, vem da exportação) quando aponta para um registro existente do mesmo tipo;
* departamentos: ``site`` + ``codigo``;
* tags: ``site`` + ``tag`` (chave de busca, sem diferenciar maiúsculas);
* pessoas: ``site`` + ``codigo_externo``; sem código externo, ``site`` + ``matricula``.

A exportação gera um XLSX com as mesmas colunas (células como texto), pronto para ajuste no Excel e reimportação.
"""

import csv
import io
from dataclasses import dataclass, field
from typing import Any

from openpyxl import Workbook, load_workbook
from openpyxl.utils import get_column_letter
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
OPTIONAL = ["id", "status"]
EXPORT_COLUMNS = {kind: ["id", *cols, "status"] for kind, cols in COLUMNS.items()}
EDITABLE_STATUS = {CatalogStatus.OFICIAL.value, CatalogStatus.INATIVO.value}
MAX_ROWS = 20000


def read_rows(filename: str, data: bytes) -> list[dict[str, Any]]:
    """Lê sem executar fórmulas ou macros; células numéricas não são convertidas para texto."""
    if filename.lower().endswith(".xlsx"):
        wb = load_workbook(io.BytesIO(data), read_only=True, data_only=False)
        sheet = wb.worksheets[0]
        values = list(sheet.iter_rows(values_only=True))
        header = [str(h or "").strip().lower() for h in values[0]] if values else []
        rows = [{"__line": i + 2, **dict(zip(header, row, strict=False))} for i, row in enumerate(values[1:])]
    elif filename.lower().endswith(".csv"):
        text = data.decode("utf-8-sig")
        dialect = csv.Sniffer().sniff(text.splitlines()[0] if text else ",", delimiters=";,")
        reader = csv.DictReader(io.StringIO(text), dialect=dialect)
        rows = [{"__line": i + 2, **{(k or "").strip().lower(): v for k, v in row.items()}}
                for i, row in enumerate(reader)]
    else:
        raise ValidationFailed("FORMATO", "use .csv ou .xlsx", ["file"])
    # Linhas totalmente vazias (comuns ao editar no Excel) são ignoradas.
    return [r for r in rows if any(v not in (None, "") and str(v).strip() for k, v in r.items() if k != "__line")]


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


@dataclass
class _Ctx:
    """Estado da importação: registros já vistos no arquivo, para detectar duplicidade e resolver pais."""

    session: Session
    admin: Actor
    sites: dict[str, str]
    errors: list[dict[str, Any]]
    seen: dict[tuple[str, ...], int] = field(default_factory=dict)
    staged_tags: dict[tuple[str, str], TagTarget] = field(default_factory=dict)
    staged_parent: dict[str, str | None] = field(default_factory=dict)

    def error(self, row: dict[str, Any], fld: str, message: str) -> None:
        self.errors.append({"line": row["__line"], "field": fld, "message": message})

    def once(self, row: dict[str, Any], key: tuple[str, ...], fld: str) -> bool:
        first = self.seen.setdefault(key, row["__line"])
        if first != row["__line"]:
            self.error(row, fld, f"chave repetida no arquivo (linha {first})")
            return False
        return True


@dataclass
class _Op:
    """Operação preparada; objetos existentes só são alterados na aplicação (a prévia não grava nada)."""

    obj: Any
    new: bool
    changes: dict[str, tuple[Any, Any]]


def import_file(session: Session, admin: Actor, kind: str, filename: str, data: bytes, apply: bool
                ) -> dict[str, Any]:
    admin.require_role(Role.ADMIN)
    admin.require_write_channel()
    if kind not in COLUMNS:
        raise ValidationFailed("TIPO", "tipo de importação inválido", ["kind"])
    rows = read_rows(filename, data)
    if len(rows) > MAX_ROWS:
        raise ValidationFailed("LIMITE", "arquivo excede o limite de linhas", ["file"])
    if rows:
        missing = [c for c in COLUMNS[kind] if c not in rows[0]]
        if missing:
            raise ValidationFailed("COLUNAS", f"colunas ausentes: {', '.join(missing)}", ["file"])
    errors: list[dict[str, Any]] = []
    c = _Ctx(session, admin, {s.code: s.id for s in session.execute(select(Site)).scalars()}, errors)
    with session.no_autoflush:
        ops = [op for row in rows if (op := _stage(c, kind, row)) is not None]
    inserted = sum(1 for op in ops if op.new)
    updated = sum(1 for op in ops if not op.new and op.changes)
    report = {"kind": kind, "rows": len(rows), "errors": errors, "applied": False,
              "inserted": inserted, "updated": updated, "unchanged": len(ops) - inserted - updated}
    if errors or not apply:
        return report
    for op in ops:
        if not op.new and not op.changes:
            continue
        op.obj.seq = next_seq(session)
        if op.new:
            session.add(op.obj)
        else:
            for attr, (_, value) in op.changes.items():
                setattr(op.obj, attr, value)
            op.obj.version = (op.obj.version or 1) + 1
            audit(session, op.obj.id, "CADASTRO_ATUALIZADO_IMPORTACAO", admin,
                  before={k: v[0] for k, v in op.changes.items()}, after={k: v[1] for k, v in op.changes.items()})
        session.flush()
    audit(session, kind, "IMPORTACAO_APLICADA", admin,
          after={"rows": len(rows), "inserted": inserted, "updated": updated, "file": filename[:80]})
    report["applied"] = True
    return report


def _diff(obj: Any, values: dict[str, Any]) -> dict[str, tuple[Any, Any]]:
    """{campo: (antes, depois)} apenas do que mudou; não altera o objeto."""
    return {attr: (getattr(obj, attr), value) for attr, value in values.items() if getattr(obj, attr) != value}


def _stage(c: _Ctx, kind: str, row: dict[str, Any]) -> _Op | None:
    site_code = _cell(row, "site", c.errors)
    site_id = c.sites.get(site_code or "")
    if site_code and site_id is None:
        c.error(row, "site", "site desconhecido")
    if site_id and site_id not in c.admin.site_ids:
        c.error(row, "site", "site fora do escopo")
        site_id = None
    row_id = _cell(row, "id", c.errors, required=False)
    raw_status = _cell(row, "status", c.errors, required=False)
    status = raw_status.upper() if raw_status else None
    if status and status not in EDITABLE_STATUS:
        c.error(row, "status", "use OFICIAL ou INATIVO")
        return None
    if kind == "pessoas":
        return _person(c, row, site_id, row_id, status)
    if kind == "tags":
        return _tag(c, row, site_id, row_id, status)
    return _dept(c, row, site_id, row_id, status)


def _by_id(c: _Ctx, model: Any, row: dict[str, Any], row_id: str | None, site_id: str) -> Any:
    """Registro apontado pela coluna id; None se vazia ou desconhecida (vira inclusão pela chave natural)."""
    if not row_id:
        return None
    obj = c.session.get(model, row_id)
    if obj is not None and obj.site_id != site_id:
        c.error(row, "id", "registro pertence a outro site")
        return False
    return obj


def _finish(obj: Any, new: bool, values: dict[str, Any], status: str | None) -> _Op:
    if status:
        values["status"] = status
    elif new:
        values["status"] = CatalogStatus.OFICIAL.value
    if new:
        for attr, value in values.items():
            setattr(obj, attr, value)
        return _Op(obj, True, {})
    return _Op(obj, False, _diff(obj, values))


def _dept(c: _Ctx, row: dict[str, Any], site_id: str | None, row_id: str | None, status: str | None) -> _Op | None:
    code, name = _cell(row, "codigo", c.errors), _cell(row, "nome", c.errors)
    if not (site_id and code and name) or not c.once(row, ("dep", site_id, code), "codigo"):
        return None
    existing = _by_id(c, Department, row, row_id, site_id)
    if existing is False:
        return None
    by_key = c.session.execute(select(Department).where(
        Department.site_id == site_id, Department.code == code)).scalar()
    if existing is not None and by_key is not None and by_key.id != existing.id:
        c.error(row, "codigo", "código já usado por outro departamento")
        return None
    obj = existing or by_key
    new = obj is None
    obj = obj or Department(id=new_id(), site_id=site_id, version=1)
    return _finish(obj, new, {"code": code, "name": name}, status)


def _person(c: _Ctx, row: dict[str, Any], site_id: str | None, row_id: str | None,
            status: str | None) -> _Op | None:
    name = _cell(row, "nome", c.errors)
    ext = _cell(row, "codigo_externo", c.errors, required=False)
    raw_mat = _cell(row, "matricula", c.errors, required=False)
    matricula = normalize_matricula(raw_mat)
    if raw_mat is not None and matricula is None:
        c.error(row, "matricula", "exatamente 4 dígitos (texto)")
    dept_code = _cell(row, "departamento_codigo", c.errors, required=False)
    dept_id = None
    if dept_code and site_id:
        dept_id = c.session.execute(select(Department.id).where(
            Department.site_id == site_id, Department.code == dept_code)).scalar()
        if dept_id is None:
            c.error(row, "departamento_codigo", "inexistente")
    if not (site_id and name) or (raw_mat is not None and matricula is None):
        return None
    key_field, key = ("codigo_externo", ext) if ext else ("matricula", matricula)
    if key and not c.once(row, ("pes", site_id, key_field, key), key_field):
        return None
    if row_id and not c.once(row, ("pes-id", row_id), "id"):
        return None
    existing = _by_id(c, Person, row, row_id, site_id)
    if existing is False:
        return None
    if key:
        col = Person.external_code if ext else Person.matricula
        found = c.session.execute(select(Person).where(Person.site_id == site_id, col == key)).scalars().all()
        if existing is not None:
            if any(p.id != existing.id for p in found):
                c.error(row, key_field, "chave já usada por outra pessoa")
                return None
        elif len(found) > 1:
            c.error(row, key_field, "mais de uma pessoa com esta chave; informe a coluna id")
            return None
        else:
            existing = found[0] if found else None
    new = existing is None
    obj = existing or Person(id=new_id(), site_id=site_id, roles="", version=1)
    values = {"name": name, "name_search": ranking.norm_text(name), "external_code": ext,
              "matricula": matricula, "department_id": dept_id}
    return _finish(obj, new, values, status)


def _tag(c: _Ctx, row: dict[str, Any], site_id: str | None, row_id: str | None, status: str | None) -> _Op | None:
    code = _cell(row, "tag", c.errors)
    desc = _cell(row, "descricao", c.errors)
    parent_code = _cell(row, "pai", c.errors, required=False)
    if not (site_id and code and desc):
        return None
    shape = tag_rules.classify(code)
    if shape.level is None:
        c.error(row, "tag", "fora do padrão; homologar exceção (P12)")
        return None
    if not c.once(row, ("tag", site_id, shape.key), "tag"):
        return None
    existing = _by_id(c, TagTarget, row, row_id, site_id)
    if existing is False:
        return None
    by_key = c.session.execute(select(TagTarget).where(
        TagTarget.site_id == site_id, TagTarget.tag_search == shape.key)).scalar()
    if existing is not None and by_key is not None and by_key.id != existing.id:
        c.error(row, "tag", "TAG já usada por outro registro")
        return None
    obj = existing or by_key
    new = obj is None
    obj = obj or TagTarget(id=new_id(), site_id=site_id, version=1)
    parent_id = None
    if parent_code:
        parent_key = tag_rules.search_key(parent_code)
        # O pai pode estar no próprio arquivo (linha anterior) ou já cadastrado.
        parent = c.staged_tags.get((site_id, parent_key)) or c.session.execute(select(TagTarget).where(
            TagTarget.site_id == site_id, TagTarget.tag_search == parent_key)).scalar()
        if parent is None or parent_key == shape.key or _is_descendant(c, parent, obj.id):
            c.error(row, "pai", "pai inexistente ou inválido (cadastre o pai em linha anterior)")
            return None
        parent_id = parent.id
    c.staged_tags[(site_id, shape.key)] = obj
    c.staged_parent[obj.id] = parent_id
    values = {"tag": code, "tag_search": shape.key, "level": shape.level.value, "parent_id": parent_id,
              "description": desc}
    return _finish(obj, new, values, status)


def _is_descendant(c: _Ctx, candidate: TagTarget, ancestor_id: str) -> bool:
    """Evita ciclos: o novo pai não pode ser o próprio registro nem um descendente dele."""
    node: TagTarget | None = candidate
    for _ in range(64):
        if node is None:
            return False
        if node.id == ancestor_id:
            return True
        parent_id = c.staged_parent.get(node.id, node.parent_id)
        node = _tag_by_id(c, parent_id) if parent_id else None
    return True


def _tag_by_id(c: _Ctx, tag_id: str) -> TagTarget | None:
    staged = next((t for t in c.staged_tags.values() if t.id == tag_id), None)
    return staged or c.session.get(TagTarget, tag_id)


def export_rows(session: Session, admin: Actor, kind: str) -> list[list[str]]:
    """Linhas (com cabeçalho) dos sites do administrador, no layout aceito pela importação."""
    admin.require_role(Role.ADMIN)
    if kind not in COLUMNS:
        raise ValidationFailed("TIPO", "tipo de exportação inválido", ["kind"])
    sites = {s.id: s.code for s in session.execute(select(Site).where(Site.id.in_(sorted(admin.site_ids)))).scalars()}
    out: list[list[str]] = [EXPORT_COLUMNS[kind]]
    if kind == "departamentos":
        for d in session.execute(select(Department).where(Department.site_id.in_(sites))
                                 .order_by(Department.site_id, Department.code)).scalars():
            out.append([d.id, sites[d.site_id], d.code, d.name, d.status])
    elif kind == "pessoas":
        depts = {d.id: d.code for d in session.execute(select(Department).where(
            Department.site_id.in_(sites))).scalars()}
        for p in session.execute(select(Person).where(Person.site_id.in_(sites))
                                 .order_by(Person.site_id, Person.name_search)).scalars():
            out.append([p.id, sites[p.site_id], p.external_code or "", p.matricula or "", p.name,
                        depts.get(p.department_id or "", ""), p.status])
    else:
        tags = list(session.execute(select(TagTarget).where(TagTarget.site_id.in_(sites))).scalars())
        by_id = {t.id: t for t in tags}

        def depth(t: TagTarget) -> int:
            n, node = 0, t
            while node.parent_id and node.parent_id in by_id and n < 64:
                n, node = n + 1, by_id[node.parent_id]
            return n

        # Pais antes dos filhos, para a reimportação resolver a hierarquia.
        for t in sorted(tags, key=lambda t: (t.site_id, depth(t), t.tag_search)):
            parent = by_id.get(t.parent_id or "")
            out.append([t.id, sites[t.site_id], t.tag, t.description, parent.tag if parent else "", t.status])
    audit(session, kind, "EXPORTACAO_CADASTROS", admin, after={"rows": len(out) - 1})
    return out


def export_xlsx(session: Session, admin: Actor, kind: str) -> bytes:
    """XLSX com todas as células formatadas como texto (preserva zeros à esquerda da matrícula ao editar)."""
    rows = export_rows(session, admin, kind)
    wb = Workbook()
    ws = wb.active
    ws.title = kind
    for r in rows:
        ws.append(r)
    for idx, name in enumerate(rows[0], start=1):
        letter = get_column_letter(idx)
        ws.column_dimensions[letter].number_format = "@"
        ws.column_dimensions[letter].width = 38 if name == "id" else max(12, min(60, max(
            (len(str(r[idx - 1])) for r in rows), default=10) + 2))
        for cell in ws[letter]:
            cell.number_format = "@"
    ws.freeze_panes = "A2"
    buf = io.BytesIO()
    wb.save(buf)
    return buf.getvalue()
