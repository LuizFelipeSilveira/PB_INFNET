# Histórico de mudanças: Éter

A evolução do projeto por entrega (TP). Para cada etapa: o que mudou, por quê e onde está.
Os commits citados estão no histórico do repositório (`git log`).

## TP5: sumarização com LLM e dashboard final (novembro e dezembro de 2026)

**Sumarização do noticiário** (`src/sumarizacao.py`, `scripts/llm/sumarizar_noticias.py`)
- Limpeza das notícias: remoção de páginas de índice do IQAir; local e mês detectados por código.
- Sumarização em cadeia de *prompts* (fatos → consolidação em árvore → resumo), avaliada em 4
  rodadas sobre 9 recortes. A orientação de saúde saiu do LLM e passou a vir da norma (categoria
  mais grave citada nas manchetes). Detalhes: `docs/model/Sumarizacao.md`.
- Rotas `POST /sumarizar_noticias` e `GET /noticias/recortes`.

**Dashboard "Do dado ao insight"** (`pages/dashboard.py`, página inicial)
- Panorama com indicadores, insights calculados e gráficos; boletins da IA com fontes; geração em
  tempo real pela API; dados processados com download.
- Cada insight traz o ODS e o pilar ESG a que responde.

**Integração por HTTP** (`src/cliente_api.py`)
- As páginas Tabela IQAr (`GET /iqar/tabela`) e Meus dados (`GET /leituras`) consultam a API por
  HTTP, com reserva no arquivo local quando a API está fora do ar.

**Dados**
- A coleta de notícias passou a acumular o histórico e a buscar também São Paulo, Rio de Janeiro
  e Belo Horizonte.
- Nova coleta em 06/12/2026: 743 notícias (613 válidas); 22 boletins regerados (rodada 5 da
  sumarização: formato e fidelidade 22/22; 3 orientações incoerentes sinalizadas no dashboard).
- O scraping da Wikipédia e da CETESB passou a descartar tabelas e textos de menu e navegação,
  conferido com o HTML real das duas páginas; a CETESB passou a usar a página "Ar" do portal novo.

**Seleção do modelo, rodada 5**
- Comparação final entre o 0,8B e o 2B nas mesmas condições, já com a norma CONAMA 506/2024:
  100% e 100% em perguntas, 92% e 100% em sentimento, 14,8 e 3,0 tokens/s. A escolha do 0,8B
  se mantém (`docs/model/ModelSelection.md`, seção 6).

**Documentação TDSP**
- Charter e Data Summary Report reescritos para o ciclo completo; relatório de encerramento
  (`docs/project/ExitReport.md`).

## TP4: LLM local na API (novembro de 2026)

- **Seleção do modelo** (`docs/model/ModelSelection.md`): três candidatos medidos na GTX 1050 Ti;
  a decisão passou do Qwen3.5-2B (teoria) para o Qwen3.5-0.8B (medição: mesmo acerto, 3,7 vezes
  mais rápido).
- **Engenharia de *prompts*:** sentimento de 67% para 92% (definições e exemplos); perguntas
  sobre a norma de 33% para 100% (contexto sem números que confundiam o modelo).
- **API:** `POST /processar_texto` (resumo, sentimento e pergunta), *response models*, formato
  único de erros e exceções específicas (modelo ausente, memória, ocupado, tempo esgotado).
- **Tabela oficial:** extraída do PDF do MMA (CONAMA 506/2024) e validada; o cálculo reproduz o
  exemplo resolvido da norma.
- **Correções:** modo inicial com chave da API, normalização do poluente (PM/MP) e campos do
  Data Summary Report preenchidos.

## TP3: app multipage, scraping e API (outubro de 2026)

Os três commits de 19/10/2026 concentram esta etapa:
- `7c28288` **Commit TP3**: estrutura TDSP do repositório; app Streamlit multipage (Monitor,
  Notícias, Tabela IQAr, Meus dados, API & IA, Sobre) com cache e estado de sessão; scrapers de
  notícias (Google Notícias) e de referência (CETESB, Wikipédia); API FastAPI com 5 rotas
  (`GET /`, `GET /cidades`, `GET /iqar/tabela`, `GET /iqar/calcular`, `GET` e `POST /leituras`);
  corpus para LLM (`src/llm_prep.py`); Charter e Data Summary Report iniciais.
- `572554f` **remove referência órfã de submódulo**: retira a pasta `eter/`, registrada por
  engano como submódulo.
- `6ca9f20` **Commit resultado de testes**: nova coleta das notícias e dos textos de referência
  e registro no Charter do teste com Selenium na CETESB (0 tabelas extraídas).

## TP1 e TP2: proposta e protótipo

Proposta do problema, protótipo do app com consulta à OpenWeather, cálculo do IQAr e
recomendações por perfil. Essas etapas foram desenvolvidas antes do repositório atual, que começa
no TP3.
