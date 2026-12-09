"""Desenha o diagrama do fluxo do pipeline (docs/diagrama_pipeline.png).

Uso: python src/gerar_diagrama.py
"""
from pathlib import Path

import matplotlib.pyplot as plt
from matplotlib.patches import FancyArrowPatch, FancyBboxPatch

RAIZ = Path(__file__).resolve().parents[1]
AZUL, LARANJA, VERDE, CINZA = "#257de0", "#f47230", "#00b894", "#7a7a7a"

fig, ax = plt.subplots(figsize=(16, 9))
ax.set_xlim(0, 16)
ax.set_ylim(0, 9)
ax.axis("off")


def caixa(x, y, w, h, titulo, linhas, cor, fundo="#ffffff"):
    ax.add_patch(FancyBboxPatch((x, y), w, h, boxstyle="round,pad=0.02,rounding_size=0.12",
                                linewidth=1.8, edgecolor=cor, facecolor=fundo))
    ax.text(x + 0.15, y + h - 0.22, titulo, fontsize=11.5, fontweight="bold", color=cor, va="top")
    ax.text(x + 0.15, y + h - 0.62, "\n".join(linhas), fontsize=9.2, color="#222222", va="top", linespacing=1.45)


def seta(x1, y1, x2, y2):
    ax.add_patch(FancyArrowPatch((x1, y1), (x2, y2), arrowstyle="-|>", mutation_scale=18, linewidth=1.6, color="#555555"))


ax.text(0.2, 8.75, "Pipeline do projeto: do dado bruto à recomendação", fontsize=17, fontweight="bold", va="top")
ax.text(0.2, 8.28, "Grupo 5 · Preço dos combustíveis em Goiás · ANP + Banco Central + IBGE", fontsize=11, color="#555555", va="top")

# Fontes
fontes = [
    ("ANP · Série Histórica", ["47 CSVs mensais (gasolina e etanol)", "jan/2023 a nov/2026"]),
    ("Banco Central · SGS 433", ["IPCA, variação mensal (%)", "API JSON"]),
    ("Banco Central · SGS 1", ["Dólar PTAX venda, diário", "API JSON"]),
    ("IBGE · API de Localidades", ["27 UFs: nome, código, região", "API JSON"]),
]
for i, (t, l) in enumerate(fontes):
    caixa(0.2, 6.35 - i * 1.55, 3.3, 1.3, t, l, CINZA, "#f7f7f7")
    seta(3.55, 7.0 - i * 1.55, 4.15, 5.0)

caixa(4.2, 3.3, 3.5, 3.6, "1 · Extrair e transformar", [
    "requests + cache em dados/brutos/",
    "catálogo: URL, formato, data da coleta",
    "texto -> número (vírgula decimal)",
    "datas, maiúsculas, sem acento, strip",
    "duplicatas e preços impossíveis fora",
    "outliers marcados (IQR), não removidos",
    "pd.concat dos 47 meses",
    "dólar diário -> mensal (resample)",
], AZUL)
ax.text(4.2, 3.05, "notebooks/01_extracao_integracao.ipynb", fontsize=8.5, color=AZUL, style="italic")

seta(7.75, 5.1, 8.25, 5.1)
caixa(8.3, 3.3, 3.5, 3.6, "2 · Integrar e validar", [
    "chaves: mes (AAAA-MM) e UF",
    "agregação UF × mês × produto",
    "merge inner com IBGE (m:1)",
    "merge left com IPCA (m:1)",
    "join pelo índice com o dólar",
    "merge left das coletas de GO",
    "indicator=True, validate=,",
    "linhas antes/depois conferidas",
], AZUL)

seta(11.85, 5.1, 12.35, 5.1)
caixa(12.4, 3.3, 3.4, 3.6, "3 · Carregar e consultar", [
    "dados/tratados/*.csv",
    "SQLite dados/projeto.db",
    "dim_uf, ipca_mensal, dolar_mensal",
    "fato_preco_uf_mes, fato_coleta_go",
    "10 consultas em sql/consultas.sql",
    "VIEWs vw_uf_mes e vw_go_mensal",
    "conferência SQL × Pandas",
], VERDE)
ax.text(12.4, 3.05, "notebooks/02_etl_sql.ipynb", fontsize=8.5, color=VERDE, style="italic")

seta(15.2, 3.25, 15.2, 2.45)
caixa(10.3, 0.35, 5.5, 2.05, "4 · Explorar e visualizar", [
    "5 perguntas com hipóteses escritas antes",
    "uni, bi e multivariada; tempo e segmento",
    "9 gráficos (6 tipos), antes/depois e painel final",
], LARANJA)
ax.text(10.3, 0.12, "notebooks/03_eda_visualizacao.ipynb", fontsize=8.5, color=LARANJA, style="italic")

seta(10.25, 1.4, 9.15, 1.4)
caixa(4.2, 0.35, 4.9, 2.05, "5 · Contar a história", [
    "público: gestão de frota do Governo de Goiás",
    "Big Idea, recomendações e limitações",
    "resumo executivo (1 página) e slides do pitch",
], "#6a4ce2")

fig.savefig(RAIZ / "docs" / "diagrama_pipeline.png", dpi=160, bbox_inches="tight", facecolor="white")
print("docs/diagrama_pipeline.png gerado")
