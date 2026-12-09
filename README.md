# Combustível em Goiás: inflação, dólar e etanol (2023 a 2026)

**Projeto Final da 3ª VA · Data Science · Engenharia de Software · UniEVANGÉLICA**
**Grupo 5 · Tema: Preço dos combustíveis (ANP, Série Histórica)**

> **Pergunta-guia:** descontada a inflação, a gasolina em Goiás ficou mais cara? O preço acompanha o dólar?
>
> **Público e decisão:** a gestão de frota do Governo de Goiás (Secretaria de Estado da Administração) precisa decidir **com que combustível abastecer a frota flex** e **por qual índice reajustar os contratos de combustível**.

🎬 **Vídeo do pitch:** _cole aqui o link (YouTube não listado ou Google Drive com acesso para "qualquer pessoa com o link")_

## Integrantes

| Integrante | Parte principal no projeto |
|---|---|
| Kauan | Extração e limpeza (notebook 01, seções 1 e 2) |
| Vinicius | Integração e validação das junções (notebook 01, seções 3 e 4), dicionário de dados |
| Hamilton | Banco SQLite e consultas SQL (notebook 02, `sql/`) |
| Beatriz | EDA: perguntas, hipóteses e conclusões (notebook 03) |
| Vitor Hugo | Visualização, painel final, resumo executivo e slides |

_A divisão acima é uma sugestão: ajustem aos papéis reais e completem os sobrenomes._

## Fontes de dados (todas reais e públicas)

| Fonte | Publicador | O que usamos | Link |
|---|---|---|---|
| Série Histórica de Preços de Combustíveis e de GLP (**fonte principal**) | ANP | 47 arquivos mensais de **gasolina e etanol**, jan/2023 a nov/2026 (CSV `;`) | [Portal da série histórica](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/serie-historica-de-precos-de-combustiveis) · [metadados](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/metadados-serie-historica-precos-combustiveis-1.pdf) · [exemplo: mar/2026](https://www.gov.br/anp/pt-br/centrais-de-conteudo/dados-abertos/arquivos/shpc/dsan/2026/03-dados-abertos-precos-gasolina-etanol.csv) |
| IPCA, variação mensal (SGS 433) | Banco Central (dado do IBGE) | inflação mensal para tirar a inflação dos preços | [API SGS 433](https://api.bcb.gov.br/dados/serie/bcdata.sgs.433/dados?formato=json&dataInicial=01/01/2023&dataFinal=30/11/2026) |
| Dólar comercial PTAX de venda (SGS 1) | Banco Central | cotação diária, agregada por mês | [API SGS 1](https://api.bcb.gov.br/dados/serie/bcdata.sgs.1/dados?formato=json&dataInicial=01/01/2023&dataFinal=30/11/2026) |
| API de Localidades: estados | IBGE | nome, código e região das 27 UFs | [API IBGE](https://servicodados.ibge.gov.br/api/v1/localidades/estados?orderBy=nome) |

A lista completa dos 50 arquivos baixados, com URL e data da coleta, fica em `dados/brutos/catalogo_fontes.csv`, gerado pelo notebook 01.

## Estrutura do repositório

```
projeto-grupo05/
├── README.md
├── requirements.txt
├── dados/
│   ├── brutos/            # arquivos originais (os CSVs da ANP, ~500 MB, não sobem: o notebook 01 baixa)
│   │   ├── anp/  bcb/  ibge/
│   │   └── catalogo_fontes.csv
│   ├── tratados/          # CSVs após limpeza e integração + numeros_chave.json
│   └── projeto.db         # banco SQLite final (19 MB; gerado pelo notebook 02)
├── notebooks/
│   ├── 01_extracao_integracao.ipynb
│   ├── 02_etl_sql.ipynb
│   └── 03_eda_visualizacao.ipynb
├── sql/
│   ├── schema.sql         # tabelas fato e dimensão (tipos e chaves)
│   └── consultas.sql      # 10 consultas comentadas + VIEWs
├── src/                   # scripts que geram o diagrama, o resumo executivo e os slides
├── figuras/               # gráficos exportados em PNG
└── docs/
    ├── dicionario_dados.md
    ├── diagrama_pipeline.png
    ├── resumo_executivo.pdf
    ├── pitch_slides.pdf
    ├── roteiro_pitch.md
    └── pitch_video.md     # link do vídeo
```

## Como rodar

Requisitos: Python 3.10 ou superior e internet na primeira execução (para baixar os dados).

```bash
git clone <url-do-repositorio>
cd projeto-grupo05
python -m venv .venv
# Windows: .venv\Scripts\activate   |   Linux/Mac: source .venv/bin/activate
pip install -r requirements.txt
jupyter notebook
```

Rode os notebooks **na ordem**, cada um com **Kernel → Restart & Run All**:

1. `01_extracao_integracao.ipynb`: baixa as fontes para `dados/brutos/` (só na primeira vez, ~500 MB), limpa, integra e grava `dados/tratados/`.
2. `02_etl_sql.ipynb`: cria `dados/projeto.db`, carrega as tabelas e roda as consultas de `sql/consultas.sql`.
3. `03_eda_visualizacao.ipynb`: EDA, gráficos em `figuras/` e `dados/tratados/numeros_chave.json`.

Para regerar os documentos depois dos notebooks:

```bash
python src/gerar_diagrama.py
python src/gerar_resumo_executivo.py
python src/gerar_slides.py
python src/gerar_roteiro.py
```

**Atalho:** `python src/rodar_tudo.py` executa os três notebooks em sequência (o equivalente ao Restart & Run All) e depois gera todos os documentos.

Os notebooks 02 e 03 rodam sem internet, porque usam o que o 01 gravou. Os arquivos brutos ficam em cache: se já existirem em `dados/brutos/`, o 01 não baixa de novo.

## Principais resultados

> **Big Idea:** em Goiás, a gasolina ficou 11% mais cara que a inflação desde jan/2023 e não acompanha o dólar (r = 0,08). A frota economiza escolhendo o etanol sempre que ele custa menos de 70% da gasolina, o que aconteceu em 29 de 47 meses, e reajustando os contratos pelo preço medido pela ANP.

| Hipótese | Resultado | Número |
|---|---|---|
| H1: a gasolina real ficou pelo menos 5% mais cara | **confirmada** | R$ 4,92 (jan/2023) → R$ 6,46 (out/2026): +31,2% nominal com IPCA de 18,4%, ou **+10,8% real** (+5,5% comparando as médias de 2023 e 2026) |
| H2: o preço acompanha o dólar (r ≥ 0,5) | **refutada** | r = 0,08 (mesmo mês) e 0,02 (um mês depois). Em nov/2026, o dólar subiu 10,4% e a gasolina, 0,5% |
| H3: o etanol compensa em mais da metade dos meses | **confirmada** | razão etanol/gasolina abaixo de 0,70 em **29 de 47 meses** (24 no Brasil). Economia média de 6,4% no custo por km nesses meses |
| H4: etanol entre os 5 mais baratos em 80% dos meses; gasolina acima da média nacional | **refutada / inconclusiva** | etanol no top 5 em 64% dos meses (4º mais barato em nov/2026). Gasolina no nível da média nacional (diferença média menor que R$ 0,01) |
| H5: bandeira branca R$ 0,10 mais barata; R$ 0,50 de diferença entre municípios | **refutada / confirmada** | bandeira branca R$ 0,07 mais barata (em 43 de 47 meses). Diferença de R$ 0,82 entre municípios em 2026 |

**Recomendações para a gestão de frota:**

1. Abastecer com etanol pela regra dos 70%, revista todo mês.
2. Reajustar os contratos pelo preço médio mensal da ANP em Goiás, e não pelo IPCA ou pelo dólar.
3. Dar preferência a postos sem bandeira e comparar o preço por cidade.

Detalhes em `docs/resumo_executivo.pdf` e no notebook 03.

**Números do pipeline:**

- 2.322.276 coletas da ANP em 47 arquivos mensais, com 12 duplicatas removidas.
- 87.959 coletas em Goiás (572 postos, 17 municípios).
- IPCA de jan/2023 a out/2026: o de nov/2026 ainda não estava publicado em 09/12/2026.
- 981 cotações diárias do dólar.

## Limitações

- A ANP pesquisa uma **amostra** de postos (cerca de 460 municípios no país), não todos os postos.
- O preço é o **de bomba**. Contratos públicos costumam ter desconto, que a ANP não mede.
- O último mês da série pode ficar **sem IPCA publicado** e, portanto, sem preço real.
- Correlação não é causa: impostos, a política de preços da Petrobras e a mistura de etanol na gasolina mudaram no período.
