"""Funções compartilhadas pelo resumo executivo e pelos slides.

Lê o banco (dados/projeto.db) e os números-chave da EDA (dados/tratados/numeros_chave.json),
desenha as versões dos gráficos do painel no tamanho de cada documento e monta os textos.

Os TEXTOS saem dos números, mas são um ponto de partida: o grupo deve revisar e reescrever
com as próprias palavras (regra do enunciado para as interpretações e o resumo executivo).
"""
import json
import sqlite3
from pathlib import Path

import matplotlib.dates as mdates
import matplotlib.pyplot as plt
import matplotlib.ticker as mtick
import pandas as pd

try:  # "R$ 5,00 e R$ 6,00" não pode virar fórmula matemática
    plt.rcParams["text.parse_math"] = False
except KeyError:
    pass

RAIZ = Path(__file__).resolve().parents[1]
AZUL, LARANJA, VERDE, CINZA, CINZA_ESCURO = "#257de0", "#f47230", "#00b894", "#c9c9c9", "#7a7a7a"
MESES_PT = ["jan", "fev", "mar", "abr", "mai", "jun", "jul", "ago", "set", "out", "nov", "dez"]
FONTE_CURTA = "Fonte: ANP, Banco Central (SGS 433 e 1) e IBGE. Elaboração: Grupo 5."
INTEGRANTES = ["Kauan", "Vinicius", "Hamilton", "Beatriz", "Vitor Hugo"]


def rotulo_mes(mes: str) -> str:
    ano, m = mes.split("-")
    return f"{MESES_PT[int(m) - 1]}/{ano}"


def brl(valor: float, casas: int = 2) -> str:
    return f"R$ {valor:,.{casas}f}".replace(",", "X").replace(".", ",").replace("X", ".")


def pct(valor: float, casas: int = 0, sinal: bool = False) -> str:
    texto = f"{valor * 100:+.{casas}f}%" if sinal else f"{valor * 100:.{casas}f}%"
    return texto.replace(".", ",")


def num(valor: float, casas: int = 2) -> str:
    return f"{valor:.{casas}f}".replace(".", ",")


VIRGULA = mtick.FuncFormatter(lambda v, _: f"{v:.2f}".replace(".", ","))


def carregar():
    con = sqlite3.connect(RAIZ / "dados" / "projeto.db")
    go = pd.read_sql("SELECT * FROM vw_go_mensal", con)
    uf = pd.read_sql("SELECT * FROM vw_uf_mes", con)
    con.close()
    go["data"] = pd.to_datetime(go["mes"] + "-01")
    n = json.loads((RAIZ / "dados" / "tratados" / "numeros_chave.json").read_text(encoding="utf-8"))
    return go, uf, n


# --------------------------------------------------------------------------- gráficos
def estilo(ax, fs=9):
    for lado in ("top", "right"):
        ax.spines[lado].set_visible(False)
    ax.spines["left"].set_color("#9a9a9a")
    ax.spines["bottom"].set_color("#9a9a9a")
    ax.grid(True, color="#e8e8e8", linewidth=0.8)
    ax.set_axisbelow(True)
    ax.tick_params(labelsize=fs, colors="#555555")


def eixo_anos(ax):
    ax.xaxis.set_major_locator(mdates.YearLocator())
    ax.xaxis.set_major_formatter(mdates.DateFormatter("%Y"))
    ax.xaxis.set_minor_locator(mdates.MonthLocator(bymonth=[4, 7, 10]))


def graf_nominal_real(ax, go, n, fs=9):
    estilo(ax, fs)
    eixo_anos(ax)
    ax.plot(go["data"], go["gasolina"], color=CINZA_ESCURO, lw=1.6)
    ax.plot(go["data"], go["gasolina_real"], color=AZUL, lw=2.6)
    real = go.dropna(subset=["gasolina_real"])
    ax.annotate("real", (real["data"].iloc[-1], real["gasolina_real"].iloc[-1]), xytext=(4, 0),
                textcoords="offset points", color=AZUL, fontsize=fs, fontweight="bold", va="center")
    ax.annotate("nominal", (go["data"].iloc[-1], go["gasolina"].iloc[-1]), xytext=(4, 0),
                textcoords="offset points", color=CINZA_ESCURO, fontsize=fs, va="center")
    ax.set_xlim(go["data"].min(), go["data"].max() + pd.Timedelta(days=170))
    ax.yaxis.set_major_formatter(VIRGULA)
    ax.set_ylabel("R$ por litro", fontsize=fs, color="#444444")


def graf_indice(ax, go, n, fs=9):
    estilo(ax, fs)
    eixo_anos(ax)
    series = {
        "Dólar": (100 * go["dolar"] / go["dolar"].iloc[0], LARANJA, 2.0),
        "IPCA": (100 * go["indice_ipca"] / go["indice_ipca"].iloc[0], VERDE, 2.0),
        "Gasolina GO": (100 * go["gasolina"] / go["gasolina"].iloc[0], AZUL, 2.8),
    }
    finais = {}
    for nome, (s, cor, lw) in series.items():
        ax.plot(go["data"], s, color=cor, lw=lw)
        ult = s.dropna()
        finais[nome] = (go.loc[ult.index[-1], "data"], ult.iloc[-1], cor)
    # rótulos no fim das linhas, afastados se ficarem muito perto
    ordem = sorted(finais.items(), key=lambda kv: kv[1][1])
    faixa = max(v[1] for v in finais.values()) - min(v[1] for v in finais.values())
    ultimo_y = None
    for nome, (x, y, cor) in ordem:
        y_txt = y if ultimo_y is None or y - ultimo_y > max(2.2, faixa * 0.09) else ultimo_y + max(2.2, faixa * 0.09)
        ax.annotate(f"{nome} {num(y, 0)}", (x, y), xytext=(x + pd.Timedelta(days=12), y_txt), color=cor,
                    fontsize=fs, fontweight="bold", va="center")
        ultimo_y = y_txt
    ax.axhline(100, color="#999999", lw=0.9, ls=":")
    ax.set_xlim(go["data"].min(), go["data"].max() + pd.Timedelta(days=330))
    ax.set_ylabel("Índice (jan/2023 = 100)", fontsize=fs, color="#444444")


def graf_dispersao(ax, go, n, fs=9):
    estilo(ax, fs)
    vg = go["gasolina"].pct_change() * 100
    vd = go["dolar"].pct_change() * 100
    ax.scatter(vd, vg, s=34, color=AZUL, edgecolor="white", linewidths=1, zorder=3)
    dados = pd.DataFrame({"x": vd, "y": vg}).dropna()
    a, b = pd.Series(dados["y"]).cov(dados["x"]) / dados["x"].var(), None
    b = dados["y"].mean() - a * dados["x"].mean()
    xs = pd.Series([dados["x"].min(), dados["x"].max()])
    ax.plot(xs, a * xs + b, color=LARANJA, lw=2)
    ax.axhline(0, color="#999999", lw=0.8)
    ax.axvline(0, color="#999999", lw=0.8)
    fmt = mtick.FuncFormatter(lambda v, _: f"{v:+.0f}%")
    ax.xaxis.set_major_formatter(fmt)
    ax.yaxis.set_major_formatter(fmt)
    ax.set_xlabel("Dólar, variação no mês", fontsize=fs, color="#444444")
    ax.set_ylabel("Gasolina GO, variação no mês", fontsize=fs, color="#444444")
    ax.text(0.97, 0.05, f"r = {num(n['r_mesmo_mes'])}", transform=ax.transAxes, ha="right", fontsize=fs + 1,
            fontweight="bold", color="#333333")


def graf_razao(ax, go, n, fs=9):
    estilo(ax, fs)
    eixo_anos(ax)
    ax.axhline(0.70, color="#555555", lw=1.2, ls="--")
    ax.plot(go["data"], go["razao_br"], color=CINZA_ESCURO, lw=1.6)
    ax.plot(go["data"], go["razao_etanol_gasolina"], color=AZUL, lw=2.6)
    ax.annotate("Goiás", (go["data"].iloc[-1], go["razao_etanol_gasolina"].iloc[-1]), xytext=(4, 0),
                textcoords="offset points", color=AZUL, fontsize=fs, fontweight="bold", va="center")
    ax.annotate("Brasil", (go["data"].iloc[-1], go["razao_br"].iloc[-1]), xytext=(4, 0),
                textcoords="offset points", color=CINZA_ESCURO, fontsize=fs, va="center")
    ymin = min(go["razao_etanol_gasolina"].min(), go["razao_br"].min()) - 0.02
    ax.axhspan(ymin, 0.70, color=LARANJA, alpha=0.08)
    ax.text(go["data"].iloc[0], 0.695, "etanol compensa", fontsize=fs - 0.5, color=LARANJA, va="top")
    ax.set_ylim(ymin, max(go["razao_etanol_gasolina"].max(), go["razao_br"].max()) + 0.02)
    ax.set_xlim(go["data"].min(), go["data"].max() + pd.Timedelta(days=170))
    ax.yaxis.set_major_formatter(VIRGULA)
    ax.set_ylabel("Etanol ÷ gasolina", fontsize=fs, color="#444444")


def graf_etanol_uf(ax, uf, n, fs=9, top=10):
    estilo(ax, fs)
    e = uf[(uf["mes"] == n["ultimo_mes"]) & (uf["produto"] == "ETANOL")].sort_values("preco_medio")
    if top:
        e = e.head(top)
    e = e.sort_values("preco_medio", ascending=False)
    ax.barh(e["uf_sigla"], e["preco_medio"], color=[AZUL if s == "GO" else CINZA for s in e["uf_sigla"]], height=0.7)
    for y, (s, v) in enumerate(zip(e["uf_sigla"], e["preco_medio"])):
        ax.text(v + 0.03, y, num(v), va="center", fontsize=fs - 0.5, color=AZUL if s == "GO" else "#444444",
                fontweight="bold" if s == "GO" else "normal")
    ax.set_xlim(0, e["preco_medio"].max() * 1.16)
    ax.grid(axis="y", visible=False)
    ax.xaxis.set_major_formatter(VIRGULA)
    ax.set_xlabel("Etanol, R$ por litro", fontsize=fs, color="#444444")


# --------------------------------------------------------------------------- textos
def textos(n: dict) -> dict:
    """Textos do resumo e dos slides, montados a partir dos números (revisar antes de entregar)."""
    direcao = "mais cara" if n["var_real"] > 0 else "mais barata"
    r_max = max(n["r_mesmo_mes"], n["r_defasado"])
    dolar_forte = r_max >= 0.5
    etanol_maioria = n["meses_etanol"] > n["meses"] / 2

    if dolar_forte:
        frase_dolar = f"o preço acompanha o dólar (r = {num(r_max)})"
    else:
        frase_dolar = f"o preço não acompanha o dólar (r = {num(n['r_mesmo_mes'])})"

    if etanol_maioria and not dolar_forte:
        big_idea = (f"Em Goiás, o etanol foi o combustível mais barato por quilômetro em {n['meses_etanol']} de "
                    f"{n['meses']} meses, e a gasolina não segue o dólar. A frota economiza abastecendo com etanol "
                    f"sempre que ele custar menos de 70% da gasolina e reajustando contratos pelo preço da ANP, não pelo câmbio.")
    elif etanol_maioria:
        big_idea = (f"Em Goiás, o etanol foi o combustível mais barato por quilômetro em {n['meses_etanol']} de "
                    f"{n['meses']} meses. Como a gasolina acompanha o dólar, o câmbio serve de alerta antecipado para a frota.")
    else:
        big_idea = (f"Descontada a inflação, a gasolina em Goiás ficou {pct(abs(n['var_real']))} {direcao} desde jan/2023, "
                    f"e {frase_dolar}. A frota precisa acompanhar o preço da ANP mês a mês, e não índices gerais.")

    achados = [
        f"<b>Inflação:</b> de {n['periodo'].split(' a ')[0]} a {n['mes_base_rotulo']}, a gasolina comum em Goiás foi de "
        f"{brl(n['gasolina_ini'])} para {brl(n['gasolina_base'])} ({pct(n['var_nominal'], 1, True)}). O IPCA subiu "
        f"{pct(n['inflacao'], 1)}, então, em valores reais, a gasolina ficou {pct(abs(n['var_real']), 1)} {direcao}.",
        f"<b>Dólar:</b> mês a mês, a variação do dólar quase não explica a variação da gasolina "
        f"(r = {num(n['r_mesmo_mes'])} no mesmo mês e {num(n['r_defasado'])} um mês depois)." if not dolar_forte else
        f"<b>Dólar:</b> a variação do dólar acompanha a da gasolina (r = {num(r_max)}).",
        f"<b>Etanol:</b> custou menos de 70% da gasolina em {n['meses_etanol']} de {n['meses']} meses em Goiás, contra "
        f"{n['meses_etanol_br']} na média do Brasil. Nesses meses, trocar para o etanol reduziu o custo por km em "
        f"{pct(n['economia_quando_compensa'])}, em média.",
        f"<b>Comparação nacional:</b> em {n['ultimo_mes_rotulo']}, Goiás tinha o {n['pos_etanol_ultimo']}º etanol mais "
        f"barato entre as 27 UFs e a {n['pos_gasolina_ultimo']}ª gasolina mais barata.",
    ]
    recomendacoes = [
        ("Abastecer a frota flex com etanol pela regra dos 70%",
         f"A SEAD configura a regra no sistema de gestão da frota: etanol quando a razão em Goiás estiver abaixo de 0,70 "
         f"(em {n['ultimo_mes_rotulo']}: {num(n['razao_ultimo'])}). Resultado esperado: custo por km cerca de "
         f"{pct(n['economia_quando_compensa'])} menor nos meses em que o etanol vale a pena."),
        ("Reajustar contratos pelo preço médio da ANP em Goiás",
         "Compras e Procuradoria trocam o índice de reajuste (IPCA ou câmbio) pelo preço médio mensal da ANP no estado, "
         f"com desconto fixo. Assim o contrato acompanha o mercado real: em {n['meses']} meses, gasolina, IPCA e dólar "
         f"variaram {pct(n['var_gas_total'])}, {pct(n['inflacao'])} e {pct(n['var_dolar_total'])}."),
        ("Monitorar o painel todo mês",
         "A equipe de frota atualiza o pipeline com o novo arquivo da ANP e o IPCA do mês. Em 10 minutos, sabe qual "
         "combustível usar e se o preço contratado está fora do mercado."),
    ]
    limitacoes = [
        "A ANP pesquisa uma amostra de postos e municípios, e mede o preço de bomba, não o preço com desconto dos contratos.",
        "O último mês pode ainda não ter IPCA publicado; a regra dos 70% é uma média, e o rendimento varia por veículo.",
        "Correlação não é causa: impostos, a política da Petrobras e a mistura de etanol na gasolina mudaram no período.",
    ]
    return {"big_idea": big_idea, "achados": achados, "recomendacoes": recomendacoes, "limitacoes": limitacoes,
            "direcao": direcao, "dolar_forte": dolar_forte}
