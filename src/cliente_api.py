"""Cliente HTTP do app Streamlit para a API do Éter (api/main.py).

As páginas principais consultam a API por HTTP (ex.: GET /iqar/tabela, GET /leituras),
como faria qualquer outro sistema. Se a API não estiver rodando, a função devolve o
erro em vez de travar a página, e a página decide o que mostrar (ex.: o arquivo local).

Endereço da API, em ordem de prioridade: campo "Endereço da API" do app
(st.session_state["url_base"]), variável de ambiente ETER_API_URL, http://127.0.0.1:8000.
"""
from __future__ import annotations

import os

import requests

URL_PADRAO = "http://127.0.0.1:8000"


def url_api() -> str:
    try:
        import streamlit as st
        url = st.session_state.get("url_base")
    except Exception:  # fora do Streamlit (ex.: testes)
        url = None
    return (url or os.getenv("ETER_API_URL") or URL_PADRAO).rstrip("/")


def obter(caminho: str, params: dict | None = None, timeout: float = 4) -> tuple[object, str | None]:
    """GET na API. Devolve (dados, None) se deu certo, ou (None, mensagem de erro)."""
    url = f"{url_api()}{caminho}"
    try:
        resp = requests.get(url, params=params, timeout=timeout)
    except requests.ConnectionError:
        return None, f"a API não está respondendo em {url_api()}"
    except requests.Timeout:
        return None, f"a API não respondeu em {timeout:g} s"
    except requests.RequestException as erro:
        return None, f"falha de comunicação ({type(erro).__name__})"
    try:
        dados = resp.json()
    except ValueError:
        return None, f"resposta inesperada ({resp.status_code})"
    if not resp.ok:  # erros da API vêm no formato ErroAPI
        return None, f"{dados.get('erro', resp.status_code)}: {dados.get('mensagem', '')}"
    return dados, None
