"""Painel: escape de valores dinâmicos, textos de estado e aviso de desatualização."""

from typing import Any

import httpx
import pytest

from maximolock_dash.client import ApiClient, AuthError, Unavailable
from maximolock_dash.render import page, tone_for

DATA: dict[str, Any] = {
    "asOf": "2026-11-30T10:20:00-03:00", "timezone": "America/Sao_Paulo",
    "window": {"start": "2026-11-28T00:00:00-03:00", "end": "2026-12-01T00:00:00-03:00"},
    "counts": {"ativos": 2, "forceAtivos": 1, "baixaPendente": 0, "desbloqueadosRecentes": 1},
    "coverage": {"notice": "O painel mostra apenas registros recebidos pelo servidor.",
                 "devicesWithoutRecentContact": 1},
    "ativos": [
        {"serial": "<script>alert(1)</script>", "tag": "X8K12", "type": "ELETRICO",
         "openedAt": "2026-11-27T09:10:00-03:00",
         "unlockAt": None, "status": "Bloqueio ativo", "pendencias": [], "os": "Integração futura"},
        {"serial": "91003", "tag": "X8K12SN01", "type": "FORCE", "openedAt": "2026-11-29T11:00:00-03:00",
         "unlockAt": None, "status": "FORCE ativo", "pendencias": ["Sem foto final"],
         "os": "Referência não verificada"},
    ],
    "desbloqueadosRecentes": [
        {"serial": "91004", "tag": "X8K12", "type": "ELETRICO", "openedAt": "2026-11-25T07:30:00-03:00",
         "unlockAt": "2026-11-28T16:30:00-03:00", "status": "Desbloqueio confirmado", "pendencias": [],
         "os": "Integração futura"}],
}


def test_escapes_dynamic_values() -> None:
    html = page(DATA)
    assert "<script>" not in html and "&lt;script&gt;" in html


def test_states_and_terms() -> None:
    html = page(DATA)
    for text in ("Bloqueio ativo", "FORCE ativo", "Desbloqueio confirmado", "Integração futura",
                 "Referência não verificada", "Sistema exclusivamente documental", "28/11 00:00"):
        assert text in html
    for forbidden in ("Equipamento liberado", "Sem risco", "OS aprovada"):
        assert forbidden not in html
    assert tone_for(DATA["ativos"][1]) == "force" and tone_for(DATA["desbloqueadosRecentes"][0]) == "confirmed"


def test_stale_notice() -> None:
    assert "possivelmente desatualizados" in page(DATA, "API indisponível")
    assert "possivelmente desatualizados" not in page(DATA)


def test_client_errors(monkeypatch: pytest.MonkeyPatch) -> None:
    def transport(status: int) -> httpx.MockTransport:
        return httpx.MockTransport(lambda request: httpx.Response(status, json={}))

    real = httpx.Client

    for status, exc in ((401, AuthError), (503, Unavailable)):
        monkeypatch.setattr(httpx, "Client", lambda *a, t=transport(status), **k: real(transport=t, base_url="http://x"))
        with pytest.raises(exc):
            ApiClient("http://x").dashboard("tok", {})
