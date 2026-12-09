-- =====================================================================
-- Projeto Final 3ª VA · Grupo 5 · Preço dos combustíveis em Goiás
-- Consultas SQL (SQLite >= 3.25, por causa das funções de janela)
--
-- Como usar: o notebook 02_etl_sql.ipynb lê este arquivo, separa as consultas
-- pelo marcador "-- name:" e executa cada uma com pd.read_sql. Também dá para
-- rodar tudo direto no DB Browser for SQLite ou no terminal (sqlite3 dados/projeto.db).
--
-- Mapa dos requisitos do enunciado:
--   Q01 consulta de qualidade (nulos, duplicidades e chaves sem par)
--   Q02 JOIN entre 4 tabelas + função de data (strftime)
--   Q03 GROUP BY com HAVING
--   Q04 CASE WHEN para criar uma categoria + CTE
--   Q05 CTE (WITH) + função de janela LAG
--   Q06 função de janela RANK
--   Q07 soma acumulada com SUM() OVER
--   Q08 funções de texto (UPPER, TRIM, REPLACE) e de data (strftime)
--   Q09 VIEW vw_uf_mes (preço real por UF, base da comparação entre estados)
--   Q10 VIEW final vw_go_mensal, que alimenta a EDA e os gráficos
-- =====================================================================


-- name: q01_qualidade
-- Q01 · Auditoria de qualidade do banco antes da análise.
-- Cada linha é uma verificação: nulos (COUNT(*) - COUNT(coluna)), duplicidades
-- (GROUP BY ... HAVING COUNT(*) > 1) e chaves sem par (LEFT JOIN ... WHERE direita IS NULL).
SELECT 'coletas GO: bandeira nula'                         AS verificacao,
       COUNT(*) - COUNT(bandeira)                          AS ocorrencias
FROM fato_coleta_go
UNION ALL
SELECT 'coletas GO: preço real nulo (mês ainda sem IPCA)',
       COUNT(*) - COUNT(valor_venda_real)
FROM fato_coleta_go
UNION ALL
SELECT 'coletas GO: mesmo posto, produto e dia repetidos',
       COUNT(*)
FROM (SELECT cnpj, produto, data_coleta
      FROM fato_coleta_go
      GROUP BY cnpj, produto, data_coleta
      HAVING COUNT(*) > 1)
UNION ALL
SELECT 'fato UF-mês: UF sem par na dimensão do IBGE',
       COUNT(*)
FROM fato_preco_uf_mes f
LEFT JOIN dim_uf u ON u.uf_sigla = f.uf_sigla
WHERE u.uf_sigla IS NULL
UNION ALL
SELECT 'fato UF-mês: linhas de meses sem IPCA publicado',
       COUNT(*)
FROM fato_preco_uf_mes f
LEFT JOIN ipca_mensal i ON i.mes = f.mes
WHERE i.mes IS NULL
UNION ALL
SELECT 'fato UF-mês: linhas de meses sem dólar',
       COUNT(*)
FROM fato_preco_uf_mes f
LEFT JOIN dolar_mensal d ON d.mes = f.mes
WHERE d.mes IS NULL;


-- name: q02_join_preco_real_por_regiao
-- Q02 · Preço médio nominal e real da gasolina comum por região e ano.
-- JOIN entre 4 tabelas: fato + dimensão de UF (IBGE) + IPCA + dólar (Banco Central).
-- A média é ponderada pelo número de coletas, o que equivale à média de todas as coletas.
-- strftime precisa de uma data completa, então o mês 'AAAA-MM' vira 'AAAA-MM-01'.
-- Atenção: o JOIN com o IPCA é INNER de propósito, porque o preço real só existe
-- nos meses com IPCA publicado (o último mês da série pode ficar de fora).
SELECT u.regiao_nome,
       strftime('%Y', f.mes || '-01')                                         AS ano,
       ROUND(SUM(f.preco_medio * f.n_coletas) / SUM(f.n_coletas), 3)           AS gasolina_nominal,
       ROUND(SUM(f.preco_medio * i.fator_deflacao * f.n_coletas)
             / SUM(f.n_coletas), 3)                                           AS gasolina_real,
       ROUND(AVG(d.ptax_media), 3)                                            AS dolar_medio,
       SUM(f.n_coletas)                                                       AS coletas
FROM fato_preco_uf_mes f
JOIN dim_uf       u ON u.uf_sigla = f.uf_sigla
JOIN ipca_mensal  i ON i.mes = f.mes
JOIN dolar_mensal d ON d.mes = f.mes
WHERE f.produto = 'GASOLINA'
GROUP BY u.regiao_nome, ano
ORDER BY u.regiao_nome, ano;


-- name: q03_municipios_go_having
-- Q03 · Municípios de Goiás com cobertura suficiente na pesquisa da ANP em 2026.
-- GROUP BY município + HAVING: só entram municípios com pelo menos 100 coletas
-- de gasolina comum no ano (abaixo disso a média fica frágil, como já tinha
-- acontecido com o Amapá no trabalho de limpeza).
SELECT municipio,
       COUNT(*)                                   AS coletas,
       COUNT(DISTINCT cnpj)                       AS postos,
       ROUND(AVG(valor_venda), 3)                 AS gasolina_media,
       ROUND(MIN(valor_venda), 2)                 AS minimo,
       ROUND(MAX(valor_venda), 2)                 AS maximo,
       ROUND(MAX(valor_venda) - MIN(valor_venda), 2) AS amplitude
FROM fato_coleta_go
WHERE produto = 'GASOLINA'
  AND strftime('%Y', data_coleta) = '2026'
GROUP BY municipio
HAVING COUNT(*) >= 100
ORDER BY gasolina_media;


-- name: q04_case_when_regra_70
-- Q04 · Regra dos 70% em Goiás, mês a mês.
-- O etanol rende cerca de 70% da gasolina por litro. Por isso, ele compensa quando
-- custa menos de 70% do preço da gasolina. O CASE WHEN cria a categoria a partir
-- da razão etanol/gasolina. A CTE "go" coloca os produtos lado a lado (pivot com CASE).
WITH go AS (
    SELECT mes,
           MAX(CASE WHEN produto = 'ETANOL'   THEN preco_medio END) AS etanol,
           MAX(CASE WHEN produto = 'GASOLINA' THEN preco_medio END) AS gasolina
    FROM fato_preco_uf_mes
    WHERE uf_sigla = 'GO'
    GROUP BY mes
)
SELECT mes,
       ROUND(etanol, 3)              AS etanol,
       ROUND(gasolina, 3)            AS gasolina,
       ROUND(etanol / gasolina, 3)   AS razao_etanol_gasolina,
       CASE
           WHEN etanol / gasolina < 0.70 THEN 'ETANOL compensa'
           ELSE 'GASOLINA compensa'
       END                           AS combustivel_vantajoso
FROM go
ORDER BY mes;


-- name: q05_cte_lag_variacao_mensal
-- Q05 · Variação mensal da gasolina em Goiás e do dólar.
-- A CTE monta a base mensal (LEFT JOIN com o IPCA para não perder o último mês).
-- LAG traz o valor do mês anterior para a linha atual, sem agrupar as linhas,
-- e assim calculamos a variação percentual de um mês para o outro.
WITH base AS (
    SELECT f.mes,
           f.preco_medio                     AS gasolina,
           f.preco_medio * i.fator_deflacao  AS gasolina_real,
           d.ptax_media                      AS dolar
    FROM fato_preco_uf_mes f
    LEFT JOIN ipca_mensal  i ON i.mes = f.mes
    JOIN dolar_mensal      d ON d.mes = f.mes
    WHERE f.uf_sigla = 'GO' AND f.produto = 'GASOLINA'
)
SELECT mes,
       ROUND(gasolina, 3)       AS gasolina,
       ROUND(gasolina_real, 3)  AS gasolina_real,
       ROUND(dolar, 4)          AS dolar,
       ROUND(100.0 * (gasolina / LAG(gasolina) OVER (ORDER BY mes) - 1), 2) AS var_gasolina_pct,
       ROUND(100.0 * (dolar    / LAG(dolar)    OVER (ORDER BY mes) - 1), 2) AS var_dolar_pct
FROM base
ORDER BY mes;


-- name: q06_rank_goias
-- Q06 · Posição de Goiás no ranking de preços, mês a mês (1 = estado mais barato).
-- RANK() OVER (PARTITION BY mes, produto ORDER BY preco_medio) numera as 27 UFs
-- dentro de cada mês e produto. Depois resumimos só as linhas de Goiás.
WITH ranking AS (
    SELECT mes, uf_sigla, produto, preco_medio,
           RANK() OVER (PARTITION BY mes, produto ORDER BY preco_medio) AS posicao
    FROM fato_preco_uf_mes
)
SELECT produto,
       COUNT(*)                                        AS meses,
       MIN(posicao)                                    AS melhor_posicao,
       MAX(posicao)                                    AS pior_posicao,
       ROUND(AVG(posicao), 1)                          AS posicao_media,
       SUM(CASE WHEN posicao <= 5 THEN 1 ELSE 0 END)   AS meses_entre_5_mais_baratos
FROM ranking
WHERE uf_sigla = 'GO'
GROUP BY produto
ORDER BY posicao_media;


-- name: q07_soma_acumulada_ipca
-- Q07 · Inflação acumulada desde jan/2023: soma simples × índice composto.
-- SUM(...) OVER (ORDER BY mes) faz a soma acumulada das variações mensais.
-- A comparação com o índice composto (calculado no notebook 01 com cumprod) mostra
-- por que somar porcentagens subestima a inflação acumulada.
SELECT mes,
       ipca_var_pct,
       ROUND(SUM(ipca_var_pct) OVER (ORDER BY mes
             ROWS BETWEEN UNBOUNDED PRECEDING AND CURRENT ROW), 2) AS ipca_acum_soma_simples,
       ROUND(indice_ipca - 100, 2)                                 AS ipca_acum_composto
FROM ipca_mensal
ORDER BY mes;


-- name: q08_texto_data_bandeiras
-- Q08 · Postos de Goiás por bandeira e ano, com o preço médio da gasolina comum.
-- Texto: UPPER(TRIM()) padroniza a grafia; REPLACE troca o rótulo 'BRANCA' por
-- 'SEM BANDEIRA (BRANCA)', mais claro para quem lê. Data: strftime extrai o ano.
-- HAVING deixa de fora as bandeiras com menos de 10 postos no ano.
SELECT strftime('%Y', data_coleta)                                  AS ano,
       REPLACE(UPPER(TRIM(bandeira)), 'BRANCA', 'SEM BANDEIRA (BRANCA)') AS bandeira,
       COUNT(DISTINCT cnpj)                                         AS postos,
       COUNT(*)                                                     AS coletas,
       ROUND(AVG(valor_venda), 3)                                   AS gasolina_media
FROM fato_coleta_go
WHERE produto = 'GASOLINA'
GROUP BY ano, REPLACE(UPPER(TRIM(bandeira)), 'BRANCA', 'SEM BANDEIRA (BRANCA)')
HAVING COUNT(DISTINCT cnpj) >= 10
ORDER BY ano, postos DESC;


-- name: q09_view_uf_mes
-- Q09 · VIEW vw_uf_mes: preço nominal e real por UF, mês e produto, com nome,
-- região e dólar. É a base das comparações entre estados na EDA.
DROP VIEW IF EXISTS vw_uf_mes;
CREATE VIEW vw_uf_mes AS
SELECT f.mes,
       CAST(substr(f.mes, 1, 4) AS INTEGER)  AS ano,
       f.uf_sigla,
       u.uf_nome,
       u.regiao_sigla,
       u.regiao_nome,
       f.produto,
       f.preco_medio,
       f.preco_mediano,
       f.desvio_padrao,
       f.n_coletas,
       f.n_postos,
       f.preco_medio * i.fator_deflacao      AS preco_medio_real,
       d.ptax_media                          AS dolar
FROM fato_preco_uf_mes f
JOIN dim_uf            u ON u.uf_sigla = f.uf_sigla
LEFT JOIN ipca_mensal  i ON i.mes = f.mes
LEFT JOIN dolar_mensal d ON d.mes = f.mes;


-- name: q10_view_go_mensal
-- Q10 · VIEW final vw_go_mensal: uma linha por mês, com os três produtos em Goiás,
-- a média do Brasil, os preços reais, a razão etanol/gasolina, o IPCA e o dólar.
-- É a tabela que o notebook 03 usa na EDA e nos gráficos.
DROP VIEW IF EXISTS vw_go_mensal;
CREATE VIEW vw_go_mensal AS
WITH go AS (
    SELECT mes,
           MAX(CASE WHEN produto = 'GASOLINA'           THEN preco_medio END) AS gasolina,
           MAX(CASE WHEN produto = 'GASOLINA ADITIVADA' THEN preco_medio END) AS gasolina_aditivada,
           MAX(CASE WHEN produto = 'ETANOL'             THEN preco_medio END) AS etanol,
           SUM(n_coletas)                                                     AS n_coletas
    FROM fato_preco_uf_mes
    WHERE uf_sigla = 'GO'
    GROUP BY mes
),
br AS (
    SELECT mes,
           SUM(CASE WHEN produto = 'GASOLINA' THEN preco_medio * n_coletas END)
             / SUM(CASE WHEN produto = 'GASOLINA' THEN n_coletas END)          AS gasolina_br,
           SUM(CASE WHEN produto = 'ETANOL' THEN preco_medio * n_coletas END)
             / SUM(CASE WHEN produto = 'ETANOL' THEN n_coletas END)            AS etanol_br
    FROM fato_preco_uf_mes
    GROUP BY mes
)
SELECT go.mes,
       CAST(substr(go.mes, 1, 4) AS INTEGER)            AS ano,
       go.gasolina,
       go.gasolina_aditivada,
       go.etanol,
       go.gasolina * i.fator_deflacao                   AS gasolina_real,
       go.etanol   * i.fator_deflacao                   AS etanol_real,
       go.etanol / go.gasolina                          AS razao_etanol_gasolina,
       CASE WHEN go.etanol / go.gasolina < 0.70
            THEN 'ETANOL' ELSE 'GASOLINA' END           AS combustivel_vantajoso,
       br.gasolina_br,
       br.etanol_br,
       br.etanol_br / br.gasolina_br                    AS razao_br,
       i.ipca_var_pct,
       i.indice_ipca,
       i.fator_deflacao,
       d.ptax_media                                     AS dolar,
       go.n_coletas
FROM go
JOIN br                ON br.mes = go.mes
LEFT JOIN ipca_mensal  i ON i.mes = go.mes
LEFT JOIN dolar_mensal d ON d.mes = go.mes
ORDER BY go.mes;
