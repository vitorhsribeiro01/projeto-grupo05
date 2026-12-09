"""Gera docs/resumo_executivo.pdf: uma página com Big Idea, 3 gráficos, recomendações e limitações.

Uso (depois de rodar os três notebooks): python src/gerar_resumo_executivo.py
"""
import io

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
from reportlab.lib.colors import HexColor
from reportlab.lib.enums import TA_LEFT
from reportlab.lib.pagesizes import A4
from reportlab.lib.styles import ParagraphStyle
from reportlab.lib.units import mm
from reportlab.lib.utils import ImageReader
from reportlab.pdfgen import canvas
from reportlab.platypus import Paragraph

from historia import (AZUL, RAIZ, carregar, graf_indice, graf_nominal_real, graf_razao, num, pct, textos)

go, uf, n = carregar()
t = textos(n)

LARG, ALT = A4
M = 13 * mm
TXT, CINZA_TXT = HexColor("#191919"), HexColor("#5f5f5f")


def estilo(nome, tam=8.6, cor=TXT, negrito=False, entre=1.25, **kw):
    return ParagraphStyle(nome, fontName="Helvetica-Bold" if negrito else "Helvetica", fontSize=tam,
                          leading=tam * entre, textColor=cor, alignment=TA_LEFT, **kw)


def paragrafo(c, texto, x, y_topo, largura, st):
    p = Paragraph(texto, st)
    _, h = p.wrap(largura, 1000)
    p.drawOn(c, x, y_topo - h)
    return y_topo - h


def figura(desenhar, larg_mm, alt_mm):
    fig, ax = plt.subplots(figsize=(larg_mm / 25.4, alt_mm / 25.4))
    desenhar(ax, go, n, fs=7.2)
    fig.tight_layout(pad=0.4)
    buf = io.BytesIO()
    fig.savefig(buf, format="png", dpi=300, facecolor="white")
    plt.close(fig)
    buf.seek(0)
    return ImageReader(buf)


c = canvas.Canvas(str(RAIZ / "docs" / "resumo_executivo.pdf"), pagesize=A4)
c.setTitle("Resumo executivo · Combustível em Goiás · Grupo 5")
c.setAuthor("Grupo 5 · Data Science · UniEVANGÉLICA")

# Cabeçalho
c.setFillColor(HexColor(AZUL))
c.rect(0, ALT - 6 * mm, LARG, 6 * mm, fill=1, stroke=0)
y = ALT - 14 * mm
c.setFillColor(TXT)
c.setFont("Helvetica-Bold", 16)
c.drawString(M, y, "Combustível em Goiás: o que pesa no bolso da frota")
y -= 5.6 * mm
c.setFont("Helvetica", 8.6)
c.setFillColor(CINZA_TXT)
c.drawString(M, y, f"Resumo executivo para a gestão de frota do Governo de Goiás (SEAD) · dados de {n['periodo']}")
y -= 4.2 * mm
c.drawString(M, y, "Grupo 5 · Data Science · Engenharia de Software · UniEVANGÉLICA · dezembro de 2026")

# Big Idea
y -= 4 * mm
largura = LARG - 2 * M
st_big = estilo("big", 11, TXT, True, 1.3)
p = Paragraph(t["big_idea"], st_big)
_, h = p.wrap(largura - 10 * mm, 200)
caixa_h = h + 9 * mm
c.setFillColor(HexColor("#eaf2fc"))
c.roundRect(M, y - caixa_h, largura, caixa_h, 2.5 * mm, fill=1, stroke=0)
c.setFillColor(HexColor(AZUL))
c.rect(M, y - caixa_h, 1.6 * mm, caixa_h, fill=1, stroke=0)
c.setFont("Helvetica-Bold", 7.6)
c.drawString(M + 5 * mm, y - 4.2 * mm, "BIG IDEA")
p.drawOn(c, M + 5 * mm, y - 5.6 * mm - h)
y -= caixa_h + 4 * mm

# Gráficos
larg_g = (largura - 2 * 4 * mm) / 3
alt_g = 60 * mm
graficos = [
    (graf_nominal_real, f"1. Sem a inflação, a gasolina ficou {pct(abs(n['var_real']))} {t['direcao']}"),
    (graf_indice, "2. A gasolina não seguiu o dólar" if not t["dolar_forte"] else "2. A gasolina seguiu o dólar"),
    (graf_razao, f"3. O etanol compensou em {n['meses_etanol']} de {n['meses']} meses"),
]
st_tit_g = estilo("titg", 9, TXT, True, 1.2)
alturas = []
for fn, tit in graficos:
    p_tit = Paragraph(tit, st_tit_g)
    alturas.append(p_tit.wrap(larg_g, 100)[1])
h_tit = max(alturas)
for i, (fn, tit) in enumerate(graficos):
    x = M + i * (larg_g + 4 * mm)
    paragrafo(c, tit, x, y, larg_g, st_tit_g)
    img = figura(fn, larg_g / mm, alt_g / mm)
    c.drawImage(img, x, y - h_tit - 1 * mm - alt_g, larg_g, alt_g)
y -= h_tit + 1 * mm + alt_g + 1.5 * mm
c.setFont("Helvetica", 6.6)
c.setFillColor(CINZA_TXT)
c.drawString(M, y - 2 * mm, "Gasolina comum, preço médio mensal em Goiás. Real = R$ de " + n["mes_base_rotulo"] +
             " (IPCA). Índice: jan/2023 = 100. Razão etanol/gasolina abaixo de 0,70 = etanol rende mais por real gasto.")
y -= 6.5 * mm

# O que os dados mostram
c.setFillColor(TXT)
c.setFont("Helvetica-Bold", 10.5)
c.drawString(M, y, "O que os dados mostram")
y -= 2.2 * mm
st_txt = estilo("txt", 8.5, TXT, False, 1.32)
for a in t["achados"]:
    y = paragrafo(c, "• " + a, M, y, largura, st_txt) - 1.2 * mm
y -= 4.5 * mm

# Recomendações e limitações em duas colunas
col_rec = largura * 0.60
col_lim = largura - col_rec - 6 * mm
y_col = y
c.setFont("Helvetica-Bold", 10.5)
c.drawString(M, y_col, "Recomendações")
c.drawString(M + col_rec + 6 * mm, y_col, "Limitações")
y_rec = y_col - 2.2 * mm
st_rec_t = estilo("rect", 8.6, HexColor(AZUL), True, 1.25)
for i, (titulo_r, corpo) in enumerate(t["recomendacoes"], 1):
    y_rec = paragrafo(c, f"{i}. {titulo_r}", M, y_rec, col_rec, st_rec_t) - 0.6 * mm
    y_rec = paragrafo(c, corpo, M + 4 * mm, y_rec, col_rec - 4 * mm, estilo(f"rec{i}", 8.1, TXT, False, 1.3)) - 2 * mm
y_lim = y_col - 2.2 * mm
for lim in t["limitacoes"]:
    y_lim = paragrafo(c, "• " + lim, M + col_rec + 6 * mm, y_lim, col_lim, estilo("lim", 8.1, TXT, False, 1.3)) - 1.4 * mm

# Rodapé
c.setStrokeColor(HexColor("#dddddd"))
c.line(M, 14 * mm, LARG - M, 14 * mm)
c.setFont("Helvetica", 6.8)
c.setFillColor(CINZA_TXT)
c.drawString(M, 10 * mm, "Fontes: ANP, Série Histórica de Preços de Combustíveis (47 arquivos mensais de gasolina e etanol); "
                         "Banco Central, SGS 433 (IPCA) e SGS 1 (dólar PTAX); IBGE, API de Localidades.")
c.drawString(M, 6.5 * mm, f"{n['coletas_go']:,} coletas de preço em {n['postos_go']:,} postos de {n['municipios_go']} municípios goianos. "
                          "Código, dados e metodologia no repositório do projeto (README).".replace(",", "."))
menor = min(y_rec, y_lim)
c.showPage()
c.save()
print(f"docs/resumo_executivo.pdf gerado (espaço livre no fim da página: {(menor - 16 * mm) / mm:.0f} mm)")
if menor < 16 * mm:
    print("ATENÇÃO: o texto passou do limite da página; encurte os textos em src/historia.py")
