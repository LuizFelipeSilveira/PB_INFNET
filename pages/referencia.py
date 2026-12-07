"""Página: tabela oficial de referência do IQAr e calculadora rápida."""
from __future__ import annotations

import pandas as pd
import streamlit as st

from src import cliente_api
from src import data_loader as dl
from src import state
from src.iqar import FONTE_LIMITES, RECOMENDACOES, calcular_indice, categoria

state.iniciar_estado()

st.title("📋 Tabela IQAr")

# A tabela vem da API por HTTP (GET /iqar/tabela), como qualquer cliente faria;
# se a API não estiver rodando, a página usa o arquivo local gerado pelo scraper.
dados_api, erro_api = cliente_api.obter("/iqar/tabela")
if dados_api:
    tabela = pd.DataFrame(dados_api)
    origem = f"🟢 Dados obtidos por HTTP: `GET {cliente_api.url_api()}/iqar/tabela`"
else:
    tabela = state.carregar_csv(str(dl.ARQ_IQAR), state.mtime(dl.ARQ_IQAR))
    origem = (f"🟡 API indisponível ({erro_api}); exibindo o arquivo local "
              "`data/raw/tabela_iqar.csv`. Inicie a API com `uvicorn api.main:app`.")
if tabela is None:
    st.info("Rode `python scripts/scraping/scrape_iqar.py` para gerar a tabela de referência.")
else:
    pol = st.segmented_control("Poluente", tabela["poluente"].unique(), default="MP2.5")
    vis = tabela[tabela["poluente"] == pol] if pol else tabela
    st.dataframe(vis.drop(columns=["nome", "fonte"], errors="ignore"), hide_index=True,
                 width="stretch")
    st.caption(origem)
    st.caption(f"Fonte das faixas usadas no cálculo: **{FONTE_LIMITES}**. "
               "Atualize com `python scripts/scraping/scrape_iqar.py`.")

    st.markdown("##### Calculadora rápida")
    c1, c2 = st.columns(2)
    pol_calc = c1.selectbox("Poluente", tabela["poluente"].unique(), key="pol_calc")
    unidade = tabela.loc[tabela["poluente"] == pol_calc, "unidade"].iloc[0]
    valor = c2.number_input(f"Concentração ({unidade})", min_value=0.0, value=20.0, step=1.0)
    idx = calcular_indice(pol_calc, valor)
    st.markdown(f"IQAr **{idx}** → qualidade **{categoria(idx).lower()}**. {RECOMENDACOES[categoria(idx)]}")

    pasta = dl.DATA_RAW / "tabelas_web"
    brutas = sorted(pasta.glob("*.csv")) if pasta.exists() else []
    if brutas:
        with st.expander(f"Tabelas brutas extraídas da web ({len(brutas)})"):
            escolha = st.selectbox("Arquivo", [b.name for b in brutas])
            st.dataframe(pd.read_csv(pasta / escolha), width="stretch")
