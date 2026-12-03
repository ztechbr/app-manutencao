"""Streamlit: `streamlit run dashboard/maximolock_dash/app.py`. Somente leitura; filtros por widgets nativos."""

import os
from pathlib import Path
from typing import Any

import streamlit as st

from maximolock_dash.client import ApiClient, AuthError, Unavailable
from maximolock_dash.render import page

CSS = Path(__file__).resolve().parent.parent / "static" / "dashboard.css"
API = os.environ.get("MAXIMOLOCK_API_URL", "http://127.0.0.1:8000")
CA = os.environ.get("MAXIMOLOCK_CA_BUNDLE")  # PKI corporativa; nunca desabilitar verificação


def css() -> str:
    return CSS.read_text(encoding="utf-8") if CSS.is_file() else ""


def login_form(client: ApiClient) -> None:
    st.subheader("Entrar no painel")
    with st.form("login"):
        user = st.text_input("Usuário")
        password = st.text_input("Senha", type="password")
        if st.form_submit_button("Entrar"):
            try:
                result = client.login(user, password)
                st.session_state["token"] = result["token"]
                st.session_state["user"] = result.get("user", {}).get("name", user)
                st.rerun()
            except AuthError as exc:
                st.error(str(exc))
            except Unavailable:
                st.error("Servidor indisponível.")


def filters() -> dict[str, str | None]:
    with st.sidebar:
        st.header("Filtros")
        kind = st.selectbox("Tipo", ["Todos", "ELETRICO", "MECANICO", "FORCE"])
        tag = st.text_input("TAG").strip().upper()
        scope = st.radio("Escopo da TAG", ["direto", "relacionados"], horizontal=True)
        level = st.selectbox("Nível", ["Todos", "AREA", "EQUIPAMENTO", "DISPOSITIVO"])
        serial = st.text_input("Número do cartão").strip()
        department = st.text_input("Departamento").strip()
        os_numero = st.text_input("Referência de OS").strip()
    return {"type": None if kind == "Todos" else kind, "tag": tag or None, "tagScope": scope,
            "level": None if level == "Todos" else level, "serial": serial or None,
            "department": department or None, "os": os_numero or None}


def main() -> None:
    st.set_page_config(page_title="Bloqueios e FORCE — Maximo Lock", layout="wide")
    st.html(f"<style>{css()}</style>")
    st.caption("Demonstração — dados fictícios")
    st.title("Bloqueios e FORCE")
    client = ApiClient(API, verify=CA or True)
    token = st.session_state.get("token")
    if not token:
        login_form(client)
        return
    f = filters()
    with st.sidebar:
        st.write(f"Sessão: {st.session_state.get('user', '')}")
        if st.button("Sair"):
            client.logout(token)
            st.session_state.clear()
            st.rerun()
        st.button("Atualizar")
    stale: str | None = None
    try:
        data: dict[str, Any] = client.dashboard(token, f)
        st.session_state["last"] = data
    except AuthError as exc:
        st.session_state.clear()
        st.error(str(exc))
        return
    except Unavailable as exc:
        data = st.session_state.get("last", {})
        stale = f"API indisponível ({exc})."
        if not data:
            st.error("Servidor indisponível e nenhum dado anterior nesta sessão.")
            return
    st.html(page(data, stale))


main()
