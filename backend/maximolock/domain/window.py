"""Classificação do painel (RF11/RN06). Derivada a cada consulta; não é estado físico nem é persistida."""

from dataclasses import dataclass
from datetime import date, datetime, time, timedelta
from zoneinfo import ZoneInfo

from maximolock.domain.enums import Presentation


@dataclass(frozen=True)
class CivilWindow:
    start: datetime
    end: datetime
    today: date


def civil_window(now: datetime, tz: ZoneInfo) -> CivilWindow:
    """Janela [00:00 de hoje-2, 00:00 de amanhã) no fuso corporativo."""
    today = now.astimezone(tz).date()
    start = datetime.combine(today - timedelta(days=2), time.min, tzinfo=tz)
    end = datetime.combine(today + timedelta(days=1), time.min, tzinfo=tz)
    return CivilWindow(start=start, end=end, today=today)


def classify(now: datetime, tz: ZoneInfo, unlock_at: datetime | None, confirmed: bool) -> Presentation:
    """Ativo ou baixa pendente: DESTAQUE sem limite de idade. Baixa confirmada: NEUTRO na janela civil.

    Data efetiva futura não confirma baixa e mantém o destaque (revisão exigida).
    """
    if not confirmed or unlock_at is None or unlock_at > now:
        return Presentation.DESTAQUE
    window = civil_window(now, tz)
    if window.start <= unlock_at < window.end:
        return Presentation.NEUTRO
    return Presentation.HISTORICO
