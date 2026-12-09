-- =====================================================================
-- Projeto Final 3ª VA · Grupo 5 · Preço dos combustíveis em Goiás
-- Esquema do banco dados/projeto.db (SQLite)
-- Modelo fato e dimensão:
--   fatos:      fato_preco_uf_mes (Brasil, agregado) e fato_coleta_go (Goiás, por coleta)
--   dimensões:  dim_uf (IBGE), ipca_mensal e dolar_mensal (Banco Central)
-- Datas e meses ficam gravados como texto ('AAAA-MM-DD' e 'AAAA-MM') para o strftime funcionar.
-- =====================================================================

DROP VIEW IF EXISTS vw_go_mensal;
DROP VIEW IF EXISTS vw_uf_mes;
DROP TABLE IF EXISTS fato_coleta_go;
DROP TABLE IF EXISTS fato_preco_uf_mes;
DROP TABLE IF EXISTS dolar_mensal;
DROP TABLE IF EXISTS ipca_mensal;
DROP TABLE IF EXISTS dim_uf;

-- Dimensão de estados (API de Localidades do IBGE)
CREATE TABLE dim_uf (
    uf_sigla        TEXT    PRIMARY KEY,          -- 'GO'
    uf_codigo_ibge  INTEGER NOT NULL UNIQUE,      -- 52
    uf_nome         TEXT    NOT NULL,             -- 'Goiás'
    regiao_sigla    TEXT    NOT NULL,             -- 'CO'
    regiao_nome     TEXT    NOT NULL              -- 'Centro-Oeste'
);

-- IPCA mensal (Banco Central, SGS 433), com índice acumulado e fator de deflação
CREATE TABLE ipca_mensal (
    mes             TEXT    PRIMARY KEY,          -- 'AAAA-MM'
    ipca_var_pct    REAL    NOT NULL,             -- variação no mês, em %
    indice_ipca     REAL    NOT NULL,             -- dez/2022 = 100
    fator_deflacao  REAL    NOT NULL              -- leva o preço do mês para R$ do último mês com IPCA
);

-- Dólar PTAX de venda (Banco Central, SGS 1), agregado de diário para mensal
CREATE TABLE dolar_mensal (
    mes             TEXT    PRIMARY KEY,          -- 'AAAA-MM'
    ptax_media      REAL    NOT NULL,             -- R$ por US$, média dos dias úteis
    ptax_min        REAL    NOT NULL,
    ptax_max        REAL    NOT NULL,
    dias_uteis      INTEGER NOT NULL
);

-- Fato agregado: preço por UF, mês e produto (todas as coletas da ANP no Brasil)
CREATE TABLE fato_preco_uf_mes (
    uf_sigla        TEXT    NOT NULL REFERENCES dim_uf (uf_sigla),
    mes             TEXT    NOT NULL,             -- 'AAAA-MM'
    produto         TEXT    NOT NULL,             -- GASOLINA | GASOLINA ADITIVADA | ETANOL
    preco_medio     REAL    NOT NULL,             -- R$/litro, nominal
    preco_mediano   REAL    NOT NULL,
    preco_min       REAL    NOT NULL,
    preco_max       REAL    NOT NULL,
    desvio_padrao   REAL,
    n_coletas       INTEGER NOT NULL,
    n_postos        INTEGER NOT NULL,
    PRIMARY KEY (uf_sigla, mes, produto)
);

-- Fato detalhado: cada coleta de preço em postos de Goiás
CREATE TABLE fato_coleta_go (
    id_coleta        INTEGER PRIMARY KEY,
    data_coleta      TEXT    NOT NULL,            -- 'AAAA-MM-DD'
    mes              TEXT    NOT NULL,            -- 'AAAA-MM'
    regiao_sigla     TEXT    NOT NULL,
    uf_sigla         TEXT    NOT NULL REFERENCES dim_uf (uf_sigla),
    municipio        TEXT    NOT NULL,
    bairro           TEXT,
    cnpj             TEXT    NOT NULL,
    revenda          TEXT,
    bandeira         TEXT,
    produto          TEXT    NOT NULL,
    valor_venda      REAL    NOT NULL,            -- R$/litro, nominal
    valor_venda_real REAL,                        -- R$/litro do mês-base do IPCA (nulo se o mês não tem IPCA)
    outlier_iqr      INTEGER NOT NULL             -- 1 = fora de Q1 - 1,5 IQR / Q3 + 1,5 IQR (produto e mês)
);

CREATE INDEX idx_fato_uf_mes_produto ON fato_preco_uf_mes (produto, mes);
CREATE INDEX idx_coleta_go_mes ON fato_coleta_go (mes, produto);
CREATE INDEX idx_coleta_go_municipio ON fato_coleta_go (municipio, produto);
