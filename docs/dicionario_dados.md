# Dicionário de dados

Projeto Final da 3ª VA · Grupo 5 · Preço dos combustíveis em Goiás

As tabelas tratadas ficam em `dados/tratados/` (CSV com vírgula como separador e ponto como decimal) e no banco `dados/projeto.db` (SQLite). A **tabela final** da integração em Python é `tabela_final_uf_mes`. A tabela final que alimenta a EDA é a VIEW `vw_go_mensal`, montada em SQL a partir das tabelas fato e dimensão.

Fontes (detalhes e links no `README.md`):

- **ANP:** Série Histórica de Preços de Combustíveis, arquivos mensais de gasolina e etanol, jan/2023 a nov/2026.
- **BCB-433:** Banco Central, SGS 433, IPCA variação mensal (%).
- **BCB-1:** Banco Central, SGS 1, dólar comercial PTAX de venda, diário.
- **IBGE:** API de Localidades, estados.

## Fluxo do pipeline

![Diagrama do pipeline](diagrama_pipeline.png)

```mermaid
flowchart LR
    A[ANP · 47 CSVs mensais] --> E[01 · Extrair e limpar]
    B[BCB · SGS 433 IPCA] --> E
    C[BCB · SGS 1 dólar diário] --> E
    D[IBGE · estados] --> E
    E -->|concat · resample · chaves mes e UF| I[01 · Integrar e validar]
    I -->|merge inner / left · join · indicator| T[(dados/tratados)]
    T --> S[(02 · SQLite projeto.db)]
    S -->|10 consultas · VIEWs| V[03 · EDA e gráficos]
    V --> H[Resumo executivo · slides · pitch]
```

---

## 1. `tabela_final_uf_mes` (tabela final da integração em Python)

Grão: **uma linha por UF × mês × produto**. Junta a agregação das coletas da ANP com a dimensão do IBGE (merge `inner`), o IPCA (merge `left`) e o dólar mensal (`join` pelo índice).

| Coluna | Tipo | Origem | Descrição |
|---|---|---|---|
| `mes` | texto `AAAA-MM` | ANP (derivada) | Mês da coleta, a partir de `Data da Coleta` (`to_period("M")`) |
| `uf_sigla` | texto | ANP / IBGE | Sigla da UF (chave da junção com o IBGE) |
| `uf_codigo_ibge` | inteiro | IBGE | Código IBGE da UF (ex.: 52 = Goiás) |
| `uf_nome` | texto | IBGE | Nome oficial da UF |
| `regiao_sigla` | texto | IBGE | Sigla da região (N, NE, CO, SE, S) |
| `regiao_nome` | texto | IBGE | Nome da região |
| `produto` | texto | ANP | `GASOLINA` (comum), `GASOLINA ADITIVADA` ou `ETANOL` (hidratado) |
| `preco_medio` | real (R$/l) | ANP (derivada) | Média dos preços de venda coletados no mês, em valores nominais |
| `preco_mediano` | real (R$/l) | ANP (derivada) | Mediana dos preços coletados |
| `preco_min` / `preco_max` | real (R$/l) | ANP (derivada) | Menor e maior preço coletado no mês |
| `desvio_padrao` | real (R$/l) | ANP (derivada) | Desvio-padrão dos preços coletados no mês |
| `n_coletas` | inteiro | ANP (derivada) | Número de coletas (linhas da ANP) que entraram na média |
| `n_postos` | inteiro | ANP (derivada) | Número de postos distintos (CNPJ) pesquisados no mês |
| `ipca_var_pct` | real (%) | BCB-433 | Variação do IPCA no mês. Nula se o IPCA do mês ainda não foi publicado |
| `indice_ipca` | real | BCB-433 (derivada) | Índice acumulado do IPCA, com dez/2022 = 100 (`cumprod`) |
| `fator_deflacao` | real | BCB-433 (derivada) | `índice do mês-base ÷ índice do mês`. Leva o preço para R$ do último mês com IPCA |
| `preco_medio_real` | real (R$/l) | derivada | `preco_medio × fator_deflacao`, o preço sem a inflação |
| `ptax_media` | real (R$/US$) | BCB-1 (derivada) | Média do dólar PTAX de venda nos dias úteis do mês (`resample("MS")`) |
| `ptax_min` / `ptax_max` | real (R$/US$) | BCB-1 (derivada) | Menor e maior PTAX do mês |
| `dias_uteis` | inteiro | BCB-1 (derivada) | Quantidade de cotações (dias úteis) no mês |

## 2. `fato_coleta_go` (coletas de Goiás, uma linha por coleta; arquivo `fato_coleta_go.csv.gz`)

| Coluna | Tipo | Origem | Descrição |
|---|---|---|---|
| `id_coleta` | inteiro (PK) | gerada | Identificador sequencial |
| `data_coleta` | texto `AAAA-MM-DD` | ANP | Data da coleta (`Data da Coleta`, convertida de `dd/mm/aaaa`) |
| `mes` | texto `AAAA-MM` | derivada | Mês da coleta |
| `regiao_sigla` / `uf_sigla` | texto | ANP | Região e UF (sempre `CO` / `GO` nesta tabela) |
| `municipio` | texto | ANP | Município, em maiúsculas e sem acento |
| `bairro` | texto | ANP | Bairro, em maiúsculas e sem acento (pode ser nulo) |
| `cnpj` | texto | ANP | CNPJ do posto, sem os espaços extras do arquivo original |
| `revenda` | texto | ANP | Razão social do posto |
| `bandeira` | texto | ANP | Distribuidora do posto. `BRANCA` = posto sem bandeira |
| `produto` | texto | ANP | `GASOLINA`, `GASOLINA ADITIVADA` ou `ETANOL` |
| `valor_venda` | real (R$/l) | ANP | Preço de venda ao consumidor (texto `"5,69"` convertido para número) |
| `valor_venda_real` | real (R$/l) | derivada | Preço em R$ do mês-base do IPCA. Nulo nos meses sem IPCA publicado |
| `outlier_iqr` | inteiro (0/1) | derivada | 1 se o preço está fora de Q1 − 1,5 × IQR ou Q3 + 1,5 × IQR (por produto e mês). Marcado, não removido |

Colunas da ANP **descartadas** depois de conferidas: `Valor de Compra` (100% vazia), `Unidade de Medida` (constante, `R$ / litro`), `Nome da Rua`, `Numero Rua`, `Complemento` e `Cep` (endereço, fora do escopo da análise).

## 3. Tabelas de apoio (banco SQLite)

| Tabela | Grão | Colunas | Origem |
|---|---|---|---|
| `fato_preco_uf_mes` | UF × mês × produto | `uf_sigla`, `mes`, `produto`, `preco_medio`, `preco_mediano`, `preco_min`, `preco_max`, `desvio_padrao`, `n_coletas`, `n_postos` | ANP (agregada) |
| `dim_uf` | UF | `uf_sigla` (PK), `uf_codigo_ibge`, `uf_nome`, `regiao_sigla`, `regiao_nome` | IBGE |
| `ipca_mensal` | mês | `mes` (PK), `ipca_var_pct`, `indice_ipca`, `fator_deflacao` | BCB-433 |
| `dolar_mensal` | mês | `mes` (PK), `ptax_media`, `ptax_min`, `ptax_max`, `dias_uteis` | BCB-1 |

## 4. VIEW `vw_go_mensal` (tabela final da EDA)

Grão: **um mês**. Criada em `sql/consultas.sql` (Q10).

| Coluna | Tipo | Descrição |
|---|---|---|
| `mes`, `ano` | texto, inteiro | Mês (`AAAA-MM`) e ano |
| `gasolina`, `gasolina_aditivada`, `etanol` | real (R$/l) | Preço médio nominal em Goiás |
| `gasolina_real`, `etanol_real` | real (R$/l) | Preço médio em R$ do mês-base (IPCA) |
| `razao_etanol_gasolina` | real | `etanol ÷ gasolina` em Goiás |
| `combustivel_vantajoso` | texto | `ETANOL` se a razão < 0,70; senão, `GASOLINA` (CASE WHEN) |
| `gasolina_br`, `etanol_br`, `razao_br` | real | Média do Brasil (ponderada pelo número de coletas) e razão nacional |
| `ipca_var_pct`, `indice_ipca`, `fator_deflacao` | real | IPCA do mês, índice acumulado e fator de deflação |
| `dolar` | real (R$/US$) | Dólar PTAX médio do mês |
| `n_coletas` | inteiro | Coletas de Goiás no mês (três produtos) |

## 5. Arquivos de controle

| Arquivo | Conteúdo |
|---|---|
| `dados/brutos/catalogo_fontes.csv` | Uma linha por arquivo bruto: fonte, publicador, URL, formato, data da coleta e tamanho |
| `dados/tratados/qualidade_anp_por_mes.csv` | Diagnóstico de cada arquivo mensal: linhas brutas, duplicatas, preços nulos ou fora da faixa, datas inválidas e linhas finais |
| `dados/tratados/numeros_chave.json` | Números da EDA usados no resumo executivo e nos slides |
