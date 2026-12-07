"""O scraping de referência descarta menus e caixas de navegação (Wikipédia e CETESB)."""
import importlib.util
from pathlib import Path

from bs4 import BeautifulSoup

_spec = importlib.util.spec_from_file_location(
    "scrape_iqar", Path(__file__).resolve().parents[1] / "scripts" / "scraping" / "scrape_iqar.py")
scrape = importlib.util.module_from_spec(_spec)
_spec.loader.exec_module(scrape)

TEXTO = ("O índice de qualidade do ar é uma ferramenta usada para informar a população sobre "
         "o nível de poluição atmosférica e os riscos à saúde.")

WIKIPEDIA = f"""<html><body><div id="mw-content-text"><div class="mw-parser-output">
<p>{TEXTO}</p>
<table class="wikitable"><tr><th>Categoria</th><th>Índice</th></tr>
<tr><td>Boa</td><td>0 - 40</td></tr><tr><td>Moderada</td><td>41 - 80</td></tr></table>
<table class="navbox"><tr><th>Poluição</th></tr><tr><td>Chuva ácida Índice de qualidade do ar
Modelização de dispersão atmosférica CFC Escurecimento global Aquecimento global Smog PM10</td></tr></table>
</div></div></body></html>"""

CETESB = f"""<html><body><header><ul><li>Licenciamento</li><li>Praias</li></ul></header>
<nav><table><tr><td>Menu</td><td>Mapa</td></tr><tr><td>Serviços</td><td>Contato</td></tr></table></nav>
<div class="carousel"><p>Cetesb firma parceria com universidade dos EUA COP31: SP amplia produção de biometano</p></div>
<main><article><p>{TEXTO}</p><p>Leia mais</p>
<table><tr><th>Poluente</th><th>Padrão final</th></tr><tr><td>MP10</td><td>45 µg/m³</td></tr></table>
</article></main><footer><p>Av. Prof. Frederico Hermann Jr., 345 - Alto de Pinheiros - São Paulo</p></footer></body></html>"""


def _soup(html):
    return BeautifulSoup(html, "html.parser")


def test_wikipedia_mantem_so_a_tabela_de_dados():
    tabelas, descartadas = scrape.extrair_tabelas(_soup(WIKIPEDIA), "wikipedia")
    assert len(tabelas) == 1 and descartadas >= 0
    assert list(tabelas[0].iloc[:, 0]) == ["Boa", "Moderada"]


def test_wikipedia_texto_sem_caixa_de_navegacao():
    texto = scrape.extrair_texto(_soup(WIKIPEDIA), "wikipedia")
    assert texto == TEXTO
    assert "Chuva ácida" not in texto


def test_cetesb_descarta_menu_carrossel_e_rodape():
    tabelas, _ = scrape.extrair_tabelas(_soup(CETESB), "cetesb")
    assert len(tabelas) == 1 and tabelas[0].iloc[0, 0] == "MP10"
    texto = scrape.extrair_texto(_soup(CETESB), "cetesb")
    assert texto == TEXTO


def test_tabela_de_uma_coluna_ou_de_listas_de_links_parece_menu():
    assert scrape.parece_menu([["Poluição"], ["Chuva ácida"]])
    lista = " ".join(["termo"] * 20)
    assert scrape.parece_menu([["Ar", lista], ["Água", lista]])
    assert not scrape.parece_menu([["Categoria", "Índice"], ["Boa", "0 - 40"]])
