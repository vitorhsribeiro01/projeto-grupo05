"""Gera docs/pitch_slides.pdf: 10 slides 16:9, um gráfico por slide, títulos que dizem a conclusão.

Uso (depois de rodar os três notebooks): python src/gerar_slides.py
"""
import textwrap

import matplotlib
matplotlib.use("Agg")
import matplotlib.image as mpimg
import matplotlib.pyplot as plt
from matplotlib.backends.backend_pdf import PdfPages
from matplotlib.patches import FancyBboxPatch

from historia import (AZUL, CINZA_ESCURO, FONTE_CURTA, INTEGRANTES, LARANJA, RAIZ, VERDE, brl, carregar,
                      graf_etanol_uf, graf_indice, graf_nominal_real, graf_razao, num, pct, textos)

go, uf, n = carregar()
t = textos(n)
W, H = 13.333, 7.5
TXT, CINZA_TXT = "#191919", "#5f5f5f"
plt.rcParams.update({"font.family": "DejaVu Sans"})


def novo_slide(numero, total=10):
    fig = plt.figure(figsize=(W, H))
    fig.patch.set_facecolor("white")
    fig.add_artist(plt.Rectangle((0, 0.985), 1, 0.015, transform=fig.transFigure, color=AZUL))
    fig.text(0.985, 0.025, f"{numero}/{total}", ha="right", fontsize=10, color="#999999")
    fig.text(0.015, 0.025, "Grupo 5 · Combustível em Goiás", fontsize=10, color="#999999")
    return fig


def titulo(fig, texto, sub=None, y=0.90):
    fig.text(0.055, y, texto, fontsize=27, fontweight="bold", color=TXT, va="top")
    if sub:
        fig.text(0.055, y - 0.085, sub, fontsize=14.5, color=CINZA_TXT, va="top")


def slide_grafico(pdf, numero, tit, sub, desenhar, dados, nota):
    fig = novo_slide(numero)
    titulo(fig, tit, sub)
    ax = fig.add_axes([0.08, 0.14, 0.84, 0.58])
    desenhar(ax, dados, n, fs=13)
    fig.text(0.055, 0.07, nota, fontsize=11.5, color=CINZA_TXT)
    fig.text(0.985, 0.07, FONTE_CURTA, fontsize=9.5, color="#999999", ha="right")
    pdf.savefig(fig)
    plt.close(fig)


with PdfPages(RAIZ / "docs" / "pitch_slides.pdf") as pdf:
    # 1 · Gancho
    fig = novo_slide(1)
    fig.text(0.055, 0.80, "PITCH · GESTÃO DE FROTA DO GOVERNO DE GOIÁS", fontsize=13, color=AZUL, fontweight="bold")
    fig.text(0.055, 0.70, f"{n['meses_etanol']} de {n['meses']}", fontsize=96, fontweight="bold", color=AZUL, va="top")
    fig.text(0.055, 0.42, "\n".join(textwrap.wrap(
        f"meses em que abastecer com etanol foi mais barato que com gasolina em Goiás ({n['periodo']}).", 52)),
        fontsize=24, color=TXT, va="top")
    fig.text(0.055, 0.17, "Combustível em Goiás: inflação, dólar e etanol", fontsize=16, fontweight="bold", color=TXT)
    fig.text(0.055, 0.12, "Grupo 5 · " + ", ".join(INTEGRANTES[:-1]) + " e " + INTEGRANTES[-1] +
             " · Data Science · UniEVANGÉLICA", fontsize=12.5, color=CINZA_TXT)
    pdf.savefig(fig)
    plt.close(fig)

    # 2 · Contexto
    fig = novo_slide(2)
    titulo(fig, "A frota precisa decidir duas coisas", "Público: gestão de frota do Governo de Goiás (SEAD)")
    for i, (q, d) in enumerate([
        ("Com que combustível abastecer os carros flex?", "Etanol ou gasolina, mês a mês"),
        ("Como reajustar os contratos de combustível?", "IPCA, dólar ou o preço medido pela ANP"),
    ]):
        x = 0.055 + i * 0.465
        fig.add_artist(FancyBboxPatch((x, 0.25), 0.43, 0.38, boxstyle="round,pad=0.01,rounding_size=0.02",
                                      transform=fig.transFigure, facecolor="#eaf2fc", edgecolor="none"))
        fig.text(x + 0.025, 0.58, f"{i + 1}", fontsize=44, fontweight="bold", color=AZUL, va="top")
        fig.text(x + 0.025, 0.43, "\n".join(textwrap.wrap(q, 30)), fontsize=19, fontweight="bold", color=TXT, va="top")
        fig.text(x + 0.025, 0.30, d, fontsize=14, color=CINZA_TXT, va="top")
    fig.text(0.055, 0.14, "Por que agora: os contratos são renovados todo ano, e o preço do combustível muda todo mês.",
             fontsize=13.5, color=CINZA_TXT)
    pdf.savefig(fig)
    plt.close(fig)

    # 3 · Conflito e Big Idea
    fig = novo_slide(3)
    titulo(fig, "O senso comum diz: combustível segue o dólar e a inflação",
           "Os dados de 47 meses contam outra história" if not t["dolar_forte"] else "Os dados confirmam parte disso")
    fig.add_artist(FancyBboxPatch((0.055, 0.2), 0.89, 0.42, boxstyle="round,pad=0.01,rounding_size=0.02",
                                  transform=fig.transFigure, facecolor="#eaf2fc", edgecolor="none"))
    fig.add_artist(plt.Rectangle((0.055, 0.2), 0.008, 0.42, transform=fig.transFigure, color=AZUL))
    fig.text(0.085, 0.58, "BIG IDEA", fontsize=13, fontweight="bold", color=AZUL, va="top")
    fig.text(0.085, 0.52, "\n".join(textwrap.wrap(t["big_idea"], 66)), fontsize=19, color=TXT, va="top", linespacing=1.4)
    pdf.savefig(fig)
    plt.close(fig)

    # 4 · Como chegamos aqui (no máximo 30 segundos)
    fig = novo_slide(4)
    coletas_txt = f"{n['coletas_go']:,}".replace(",", ".")
    titulo(fig, "Como chegamos aqui", f"{coletas_txt} preços coletados pela ANP em Goiás, comparados com o resto do país")
    img = mpimg.imread(RAIZ / "docs" / "diagrama_pipeline.png")
    ax = fig.add_axes([0.06, 0.08, 0.88, 0.68])
    ax.imshow(img)
    ax.axis("off")
    pdf.savefig(fig)
    plt.close(fig)

    # 5 a 8 · Evidências (um gráfico por slide)
    slide_grafico(pdf, 5, f"Sem a inflação, a gasolina ficou {pct(abs(n['var_real']))} {t['direcao']}",
                  f"Gasolina comum em Goiás: de {brl(n['gasolina_ini'])} para {brl(n['gasolina_base'])} "
                  f"({n['periodo'].split(' a ')[0]} a {n['mes_base_rotulo']}), com IPCA de {pct(n['inflacao'], 1)}",
                  graf_nominal_real, go, f"Preço real em R$ de {n['mes_base_rotulo']}. Pico real: {n['pico_real_mes']} ({brl(n['pico_real'])}).")
    slide_grafico(pdf, 6, "A gasolina não seguiu o dólar" if not t["dolar_forte"] else "A gasolina seguiu o dólar",
                  f"Correlação das variações mensais: r = {num(n['r_mesmo_mes'])} (o máximo seria 1)",
                  graf_indice, go, f"Índice base 100 em jan/2023. Dólar: {pct(n['var_dolar_total'], 0, True)}; "
                                   f"gasolina: {pct(n['var_gas_total'], 0, True)}; IPCA: {pct(n['inflacao'], 0, True)}.")
    slide_grafico(pdf, 7, f"Em Goiás, o etanol compensou em {n['meses_etanol']} de {n['meses']} meses",
                  f"No Brasil, foram {n['meses_etanol_br']} meses. Regra: etanol vale a pena abaixo de 70% do preço da gasolina",
                  graf_razao, go, f"Nesses meses, trocar para o etanol reduziu o custo por km em {pct(n['economia_quando_compensa'])}, em média.")
    slide_grafico(pdf, 8, f"Goiás tem o {n['pos_etanol_ultimo']}º etanol mais barato do país",
                  f"Os 10 estados com etanol mais barato em {n['ultimo_mes_rotulo']} (R$ por litro)",
                  graf_etanol_uf, uf, f"Em {n['ultimo_mes_rotulo']}, a razão etanol/gasolina em Goiás era {num(n['razao_ultimo'])}.")

    # 9 · Recomendações
    fig = novo_slide(9)
    titulo(fig, "Três ações para a frota", "O que fazer, quem faz e o que esperar")
    for i, (tit, corpo) in enumerate(t["recomendacoes"]):
        y = 0.66 - i * 0.19
        fig.text(0.055, y, f"{i + 1}", fontsize=34, fontweight="bold", color=AZUL, va="top")
        fig.text(0.105, y - 0.005, tit, fontsize=18, fontweight="bold", color=TXT, va="top")
        fig.text(0.105, y - 0.055, "\n".join(textwrap.wrap(corpo, 120)), fontsize=12, color=CINZA_TXT, va="top", linespacing=1.35)
    pdf.savefig(fig)
    plt.close(fig)

    # 10 · Limitações e fechamento
    fig = novo_slide(10)
    titulo(fig, "Limites da análise e o recado final")
    y_lim = 0.76
    for lim in t["limitacoes"]:
        linhas_lim = textwrap.wrap(lim, 115)
        fig.text(0.055, y_lim, "• " + "\n  ".join(linhas_lim), fontsize=13, color=CINZA_TXT, va="top", linespacing=1.3)
        y_lim -= 0.045 * len(linhas_lim) + 0.03
    fig.add_artist(FancyBboxPatch((0.055, 0.1), 0.89, 0.34, boxstyle="round,pad=0.01,rounding_size=0.02",
                                  transform=fig.transFigure, facecolor=AZUL, edgecolor="none"))
    fig.text(0.085, 0.4, "\n".join(textwrap.wrap(t["big_idea"], 70)), fontsize=18, color="white",
             fontweight="bold", va="top", linespacing=1.4)
    pdf.savefig(fig)
    plt.close(fig)

    meta = pdf.infodict()
    meta["Title"] = "Pitch · Combustível em Goiás · Grupo 5"
    meta["Author"] = "Grupo 5 · Data Science · UniEVANGÉLICA"

print("docs/pitch_slides.pdf gerado (10 slides)")
