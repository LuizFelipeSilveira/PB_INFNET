# Exit Report: Éter - Monitor Inteligente de Qualidade do Ar

> Relatório de encerramento do TDSP (fase *Customer Acceptance*), entrega final TP5.
> Repositório: https://github.com/LuizFelipeSilveira/PB_INFNET

## 1. Problema e resultado

**Problema de negócio:** a informação sobre qualidade do ar está espalhada (números em APIs, faixas
oficiais em resoluções em PDF, contexto em centenas de notícias) e é técnica demais para a maioria
das pessoas, sobretudo para grupos sensíveis.

**Pergunta:** como transformar esses dados públicos e dispersos em orientação simples, confiável e
acionável?

**Resultado:** um app Streamlit cuja página inicial, **"Do dado ao insight"**, mostra o ciclo
completo: as notícias coletadas e limpas, o sentimento de cada uma classificado por um LLM local,
boletins resumidos por local, mês e tema com a orientação oficial de saúde e as fontes para
conferir, e a geração de novos boletins em tempo real. O app calcula o IQAr pela norma vigente
(CONAMA 506/2024) e expõe tudo também por uma API FastAPI.

## 2. Ciclo de ciência de dados

| Etapa TDSP | O que foi feito | Evidência |
|---|---|---|
| Business Understanding | Problema, pergunta de negócio, métricas, ODS e ESG | `docs/project/Charter.md` |
| Data Acquisition & Understanding | OpenWeather (API), PDF do MMA (Quadro 1 extraído com pdfplumber e validado), 743 notícias (RSS, duas coletas acumuladas), textos da CETESB e da Wikipédia (sem menus), upload e API de leituras | `docs/data_report/DataSummaryReport.md`, `scripts/scraping/` |
| Limpeza | 130 páginas de índice do IQAir removidas (743 → 613 notícias válidas); local e mês detectados; tabela oficial validada | `src/sumarizacao.py`, `src/tabela_oficial.py` |
| Modeling | IQAr pela norma (reproduz o exemplo oficial: 168, 86, 60); LLM local escolhido e avaliado em 5 rodadas; sumarização avaliada em 5 rodadas | `docs/model/ModelSelection.md`, `docs/model/Sumarizacao.md` |
| Deployment | App multipage com dashboard final; API com 10 rotas, *response models* e erros padronizados | `pages/dashboard.py`, `api/` |
| Customer Acceptance | 94 testes automatizados; validação com dados reais; este relatório | `tests/`, `docs/project/ExitReport.md` |

## 3. Funcionalidade de IA escolhida: sumarização

O noticiário é a fonte que mais pede síntese (613 manchetes válidas) e a sumarização é a tarefa mais
confiável para um modelo pequeno, porque cada resumo parte de um contexto fornecido no *prompt*.

**Como funciona:** cadeia de *prompts* curtos, uma tarefa por chamada (fatos por lote de 20
manchetes → consolidação em árvore até 3 pontos → resumo de duas frases). Números e a orientação de
saúde vêm do código, não do LLM: a orientação é o texto oficial da categoria do IQAr mais grave
citada nas manchetes.

**Avaliação em 5 rodadas** (rodadas 1 a 4 com 9 recortes da coleta de 19/10; rodada 5 com 22 recortes da coleta de 06/12):

| Rodada | Abordagem | Formato correto | Fidelidade 100% | Orientação coerente |
|---|---|---|---|---|
| 1 | um *prompt* com tudo; recomendação em texto livre | 9/9 | 8/9 | texto inadequado em 3 |
| 2 | escolha da orientação por número | 7/9 | 8/9 | 6/7 |
| 3 | consolidação em árvore; escolha por nome | 7/9 | 8/9 | 4/7 |
| 4 | cadeia de *prompts* de uma tarefa; orientação por código | **9/9** | **9/9** | **9/9** |
| 5 | mesmo código, coleta nova (613 notícias, 22 recortes) | **22/22** | **22/22** | 16/19 (3 sinalizados no dashboard) |

## 4. Insights gerados com dados reais (coleta de 06/12/2026)

Cada insight aparece no dashboard com o ODS e o pilar ESG a que responde.

- **72%** das notícias classificadas pela IA relatam piora do ar ou danos à saúde (ODS 3.9, ESG
  Social).
- **Manaus** é o local mais citado (**28%** das notícias válidas, contra 56% na coleta de
  outubro), seguida de Santarém, Belo Horizonte, Rio de Janeiro e São Paulo (ODS 11.6, ESG
  Ambiental).
- O pico foi em **17/10/2026**, com **62** notícias num só dia, no episódio de fumaça das
  queimadas na Amazônia (ODS 13, ESG Ambiental).
- Quando as manchetes citam uma categoria do IQAr, a mais citada é **Péssima** (44 manchetes); é
  dela que vem a orientação dos boletins (ODS 16.10, ESG Governança).
- Boletim de Santarém (52 notícias): 434 casos de intoxicação por fumaça em 2026, decreto de
  emergência em saúde pública e UBS para atender atingidos; orientação oficial "Muito Ruim".
- Boletim de Belo Horizonte (38 notícias): poluentes acima das recomendações da OMS e nova
  plataforma municipal com dados em tempo real; sem orientação, porque nenhuma manchete cita uma
  categoria do IQAr.

## 5. Impacto em ESG e ODS

| Dimensão | Contribuição |
|---|---|
| ODS 3.9 | Orientação de saúde por perfil e boletins com a orientação oficial |
| ODS 11.6 | Monitoramento da qualidade do ar em capitais |
| ODS 13 | Torna visíveis os episódios de queimadas que dominam o noticiário |
| ODS 16.10 | Norma oficial extraída do documento do governo; cada dado com a sua fonte |
| ESG: Ambiental | Monitorar e comunicar a qualidade do ar |
| ESG: Social | Proteger grupos sensíveis com linguagem simples |
| ESG: Governança | Fontes rastreáveis, logs de coleta, avaliação documentada da IA, decisões de saúde fora do LLM |

## 6. Uso eficiente e justificado do modelo

- **Modelo:** Qwen3.5-0.8B (Hugging Face, Apache 2.0), local, via Transformers, em FP16 numa GTX
  1050 Ti (4 GB): 1,46 GB de VRAM e 11,5 a 14,8 tokens/s.
- **Por que local:** custo zero por consulta, nenhum texto sai da máquina, resultados reproduzíveis
  (decodificação determinística), funciona offline.
- **Por que este tamanho:** na comparação final (rodada 5, norma CONAMA 506/2024), acertou 100% das
  perguntas e 92% do sentimento, contra 100% e 100% do 2B, e foi quase 5 vezes mais rápido
  (14,8 contra 3,0 tokens/s).
- **Eficiência:** boletins pré-gerados ficam versionados (o dashboard funciona sem o modelo); só a
  geração sob demanda chama o LLM.

## 7. Limitações e próximos passos

- O índice usa leituras horárias, não as médias oficiais de 1 h, 8 h e 24 h; é uma aproximação.
- A sumarização ainda tem exageros pontuais ("pescadores perdem vidas"); por isso o dashboard mostra
  as manchetes de origem ao lado de cada boletim.
- O noticiário ainda pesa para a Amazônia e traz notícias antigas (desde 2010) nas buscas por
  capital; um filtro de data na coleta é o próximo ajuste.
- A orientação segue a categoria mais grave citada; quando as manchetes só citam "moderada", ela
  fica branda mesmo com notícias negativas (3 de 19 recortes, sinalizados no dashboard).
- O panorama geral pode trazer fatos fora do foco ("centros de dados nos EUA"): o modelo escolhe
  os fatos pelas manchetes, não pela relevância para o usuário.
- Próximos passos: coleta agendada das notícias, testes com usuários e um modelo maior quando houver
  hardware disponível.
