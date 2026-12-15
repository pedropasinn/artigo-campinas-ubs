# A linha reta engana

**Distância pela rede, disponibilidade de equipes e desigualdade no acesso às Unidades Básicas de Saúde de Campinas-SP**

Pedro Henrique Gomes Pasin · 2026

Trabalho desenvolvido na disciplina *Introdução à Estatística Espacial* do Curso de Verão 2026 do IME-USP e revisado em dezembro de 2026. Versão revisada, ainda não submetida.

- Texto completo: [`artigo/A linha reta engana - Pedro Pasin.pdf`](artigo/A%20linha%20reta%20engana%20-%20Pedro%20Pasin.pdf) (21 páginas)
- Página do artigo: https://pedropasin.cc/artigos/campinas-ubs

## Resumo

Avaliamos o acesso às UBS dos 1.139.047 residentes de Campinas-SP com dados do Censo 2022 por setor censitário, endereços do CNEFE, equipes de Saúde da Família do CNES, redes do OpenStreetMap, beneficiários de planos de saúde (ANS) e internações do SIH/SUS. A distância a pé pela rede é, na mediana, 1,45 vez a distância em linha reta; com o limiar de 2 km, a população fora do alcance passa de 6,5% para 16,6%, e 114,6 mil pessoas seriam classificadas como atendidas pela linha reta. Estimamos que 48% dos moradores dependem do SUS; nesse cenário, os dois quintis mais pobres somam 38% dos SUS-dependentes distantes. As internações por condições sensíveis à atenção primária não aumentam com a distância, mas o seu excesso sobre um desfecho de controle cai com a renda.

## Conteúdo

| Pasta | O que tem |
|---|---|
| `artigo/` | Fonte Typst (`artigo.typ`), PDF e figuras (`figuras_v2/`, PNG e PDF) |
| `analise-v2/` | Sete scripts Python que reproduzem dados derivados, tabelas e figuras |
| `analise-v2/resultados/` | Tabelas (CSV) e resultados (JSON) de onde saem os números do texto |
| `RM_Campinas/` | IVS por UDH e malhas da Região Metropolitana de Campinas (Atlas da Vulnerabilidade Social, IPEA) |
| `dados/processed/` | Localização das UBS usada na preparação |

Os dados brutos não estão no repositório por tamanho (cerca de 7 GB). Todos são públicos; os caminhos esperados estão abaixo.

## Como reproduzir

```bash
cd analise-v2
uv venv .venv && uv pip install --python .venv/bin/python geopandas pyogrio osmnx networkx scipy numpy pandas libpysal esda spreg matplotlib openpyxl typst statsmodels pyreaddbc dbfread
.venv/bin/python 01_preparar_dados.py     # setores, população e renda do Censo 2022, CNEFE, UBS e equipes do CNES, IVS
.venv/bin/python 02_distancias.py         # redes OSM (pé e carro) e matrizes setor → UBS
.venv/bin/python 03_analise.py            # distâncias, E2SFCA, equidade, Moran/LISA, regressões, MCLP
.venv/bin/python 04_figuras.py            # figuras 1 a 7
.venv/bin/python 05_extensoes.py          # SUS-dependência (ANS + PNS) e internações evitáveis (SIH/SUS)
.venv/bin/python 06_figuras_extensoes.py  # figuras 8 e 9
.venv/bin/python 07_revisao_parecer.py    # bootstrap em blocos e incerteza da cobertura
cd ../artigo && typst compile artigo.typ
```

## Fontes de dados

| Caminho esperado | Fonte |
|---|---|
| `dados/raw/ibge/temp_setores/SP_setores_CD2022.shp` | Malha de setores censitários 2022 (IBGE) |
| `dados/raw/ibge2022/` | Agregados por setor do Censo 2022 (Básico, Rendimento do Responsável, demografia) e CNEFE de Campinas (`3509502_CAMPINAS.csv`), em `ftp.ibge.gov.br/Censos/Censo_Demografico_2022/` |
| `dados/cnes_2025/` | Base do CNES de dezembro de 2025 (`tbEstabelecimento`, `tbEquipe`) |
| `dados/raw/ans/pda-024-icb-SP-2025_12.zip` | Beneficiários de planos de saúde, ANS Dados Abertos |
| `dados/raw/pns/sidra_7575_plano_medico_renda.json` | PNS 2019, SIDRA tabela 7575 |
| `dados/raw/sih/RDSP23*.dbc`, `RDSP24*.dbc` | SIH/SUS, FTP do DATASUS |
| (baixado pelo `osmnx`) | OpenStreetMap |

## Licença

- **Código** (`analise-v2/*.py`): [MIT](LICENSE).
- **Texto, figuras e resultados** (`artigo/`, `analise-v2/resultados/`): [CC BY 4.0](artigo/LICENSE.md). Pode ser reutilizado com crédito ao autor.
- **Dados de terceiros** (IBGE, CNES, ANS, DATASUS, IPEA, OpenStreetMap): seguem as condições de cada fonte; o OpenStreetMap é ODbL.

## Como citar

Pasin, P. H. G. (2026). *A linha reta engana: distância pela rede, disponibilidade de equipes e desigualdade no acesso às Unidades Básicas de Saúde de Campinas-SP*. Versão revisada. https://github.com/pedropasinn/artigo-campinas-ubs
