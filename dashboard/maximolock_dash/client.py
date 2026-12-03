"""Cliente da API interna. Token fica na memória do servidor Streamlit, nunca no navegador."""

from dataclasses import dataclass
from typing import Any

import httpx


class AuthError(Exception):
    """Credencial inválida, sessão expirada ou perfil sem acesso ao painel."""


class Unavailable(Exception):
    """API indisponível: o painel mostra os últimos dados com aviso de desatualização."""


@dataclass
class ApiClient:
    base_url: str
    verify: bool | str = True
    timeout: float = 10.0

    def _client(self) -> httpx.Client:
        return httpx.Client(base_url=self.base_url, verify=self.verify, timeout=self.timeout, trust_env=False)

    def login(self, login: str, password: str) -> dict[str, Any]:
        try:
            with self._client() as c:
                r = c.post("/api/v1/auth/login", json={"login": login, "password": password, "channel": "DASHBOARD"})
        except httpx.HTTPError as exc:
            raise Unavailable("API indisponível") from exc
        if r.status_code in (401, 403, 422, 423):
            raise AuthError("Usuário, senha ou perfil inválido para o painel.")
        if r.status_code >= 400:
            raise Unavailable(f"HTTP {r.status_code}")
        data: dict[str, Any] = r.json()
        return data

    def dashboard(self, token: str, filters: dict[str, str | None]) -> dict[str, Any]:
        params = {k: v for k, v in filters.items() if v}
        try:
            with self._client() as c:
                r = c.get("/api/v1/dashboard", params=params, headers={"Authorization": f"Bearer {token}"})
        except httpx.HTTPError as exc:
            raise Unavailable("API indisponível") from exc
        if r.status_code in (401, 403):
            raise AuthError("Sessão expirada ou sem permissão. Entre novamente.")
        if r.status_code >= 400:
            raise Unavailable(f"HTTP {r.status_code}")
        data: dict[str, Any] = r.json()
        return data

    def logout(self, token: str) -> None:
        try:
            with self._client() as c:
                c.post("/api/v1/auth/logout", headers={"Authorization": f"Bearer {token}"})
        except httpx.HTTPError:
            pass
