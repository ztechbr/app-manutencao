"""HTML controlado pela aplicação com classes Tailwind prefixadas (ml:) e todos os valores escapados."""

from datetime import datetime
from html import escape
from typing import Any

TYPE_LABEL = {"ELETRICO": "Elétrico", "MECANICO": "Mecânico", "FORCE": "FORCE"}

# Classes completas e literais (varridas pelo Tailwind via @source).
TONE = {
    "lock": "ml:border-l-4 ml:border-lock-active ml:bg-lock-active-bg ml:text-lock-active",
    "force": "ml:border-l-4 ml:border-force-active ml:bg-force-active-bg ml:text-force-active",
    "confirmed": "ml:border-l-4 ml:border-unlock-confirmed ml:bg-unlock-confirmed-bg ml:text-unlock-confirmed",
    "neutral": "ml:border-l-4 ml:border-border ml:bg-surface ml:text-on-surface",
}


def tone_for(item: dict[str, Any]) -> str:
    status = str(item.get("status", ""))
    if status.startswith("Desbloqueio confirmado"):
        return "confirmed"
    if "baixa pendente" in status or item.get("type") == "FORCE":
        return "force"
    return "lock"


def fmt_dt(value: str | None) -> str:
    if not value:
        return "—"
    try:
        return datetime.fromisoformat(value).strftime("%d/%m %H:%M")
    except ValueError:
        return value


def e(value: object) -> str:
    return escape("" if value is None else str(value), quote=True)


def kpis(data: dict[str, Any]) -> str:
    counts = data.get("counts", {})
    win = data.get("window", {})
    tiles = [
        ("Ativos", counts.get("ativos", 0), f"{counts.get('forceAtivos', 0)} FORCE ativo(s)", "lock"),
        ("Desbloqueios nos últimos 3 dias civis", counts.get("desbloqueadosRecentes", 0),
         f"Janela de {fmt_dt(win.get('start'))} a {fmt_dt(win.get('end'))}", "confirmed"),
        ("Baixa pendente", counts.get("baixaPendente", 0), "Aguardando confirmação central", "force"),
    ]
    cells = "".join(
        f'<div class="ml:rounded-md ml:p-md {TONE[t]}" role="group" aria-label="{e(title)}">'
        f'<div class="ml:text-label-md">{e(title)}</div>'
        f'<div class="ml:text-display-lg ml:tabular-nums">{e(value)}</div>'
        f'<div class="ml:text-body-md ml:text-text-secondary">{e(sub)}</div></div>'
        for title, value, sub, t in tiles)
    return f'<section class="ml:grid ml:grid-cols-1 ml:md:grid-cols-3 ml:gap-md">{cells}</section>'


def table(title: str, items: list[dict[str, Any]]) -> str:
    head = "".join(f'<th scope="col" class="ml:p-sm ml:text-left ml:text-label-md">{h}</th>' for h in
                   ("Cartão", "TAG", "Tipo", "Abertura", "Desbloqueio", "Status", "Pendências", "OS"))
    rows = []
    for it in items:
        pend = "; ".join(str(p) for p in it.get("pendencias", [])) or "—"
        rows.append(
            f'<tr class="{TONE[tone_for(it)]}">'
            f'<td class="ml:p-sm ml:font-semibold ml:tabular-nums">{e(it.get("serial"))}</td>'
            f'<td class="ml:p-sm ml:tabular-nums">{e(it.get("tag"))}</td>'
            f'<td class="ml:p-sm">{e(TYPE_LABEL.get(str(it.get("type")), it.get("type")))}</td>'
            f'<td class="ml:p-sm ml:tabular-nums">{e(fmt_dt(it.get("openedAt")))}</td>'
            f'<td class="ml:p-sm ml:tabular-nums">{e(fmt_dt(it.get("unlockAt")))}</td>'
            f'<td class="ml:p-sm ml:font-semibold">{e(it.get("status"))}</td>'
            f'<td class="ml:p-sm">{e(pend)}</td>'
            f'<td class="ml:p-sm">{e(it.get("os"))}</td></tr>')
    body = "".join(rows) or '<tr><td colspan="8" class="ml:p-sm">Nenhum registro para os filtros.</td></tr>'
    return (f'<section class="ml:mt-lg"><h2 class="ml:text-headline-md">{e(title)} ({len(items)})</h2>'
            f'<div class="ml:overflow-x-auto"><table class="ml:w-full ml:border-collapse ml:text-body-md">'
            f'<thead><tr class="ml:bg-surface-subtle">{head}</tr></thead><tbody>{body}</tbody></table></div></section>')


def notices(data: dict[str, Any], stale_reason: str | None) -> str:
    cov = data.get("coverage", {})
    parts = ['<p class="ml:text-body-md">Sistema exclusivamente documental. Não controla máquinas nem autoriza '
             'intervenção física.</p>',
             f'<p class="ml:text-body-md">{e(cov.get("notice", ""))}</p>',
             f'<p class="ml:text-body-md">Atualizado em {e(fmt_dt(data.get("asOf")))} ({e(data.get("timezone"))}). '
             f'Dispositivos sem contato recente: {e(cov.get("devicesWithoutRecentContact", 0))}.</p>']
    if stale_reason:
        parts.insert(0, f'<p class="ml:font-semibold ml:text-force-active" role="alert">Dados possivelmente '
                        f'desatualizados: {e(stale_reason)}</p>')
    return f'<section class="ml:rounded-md ml:p-md {TONE["neutral"]}">{"".join(parts)}</section>'


def page(data: dict[str, Any], stale_reason: str | None = None) -> str:
    return (f'<div class="ml:font-body ml:text-on-surface">{notices(data, stale_reason)}{kpis(data)}'
            f'{table("Ativos", data.get("ativos", []))}'
            f'{table("Desbloqueados recentemente", data.get("desbloqueadosRecentes", []))}</div>')
