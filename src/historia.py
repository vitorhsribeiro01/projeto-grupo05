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
    k = min(7, len(go) - 1)   # rótulos no começo da série, onde as linhas estão separadas
    curto = fs < 10
    ax.annotate("real" if curto else "real (R$ de hoje)", (go["data"].iloc[k], go["gasolina_real"].iloc[k]),
                xytext=(0, 9), textcoords="offset points", color=AZUL, fontsize=fs, fontweight="bold", ha="center")
    k2 = min(19, len(go) - 1)
    ax.annotate("nominal" if curto else "nominal (preço da época)", (go["data"].iloc[k2], go["gasolina"].iloc[k2]),
                xytext=(0, -22), textcoords="offset points", color=CINZA_ESCURO, fontsize=fs, ha="center")
    ax.set_xlim(go["data"].min(), go["data"].max() + pd.Timedelta(days=30))
    ax.yaxis.set_major_formatter(VIRGULA)
    ax.set_ylabel("R$ por litro", fontsize=fs, color="#444444")


def graf_indice(ax, go, n, fs=9):
    estilo(ax, fs)
    eixo_anos(ax)
    series = {
        "Dólar": (100 * go["dolar"] / go["dolar"].iloc[0], LARANJA, 2.0),
        "IPCA": (100 * go["indice_ipca"] / go["indice_ipca"].iloc[0], VERDE, 2.0),
        "Gasolina": (100 * go["gasolina"] / go["gasolina"].iloc[0], AZUL, 2.8),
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
    if fs < 10:
        ax.text(0.03, 0.03, "abaixo de 0,70:\netanol compensa", transform=ax.transAxes, fontsize=fs - 0.5, color=LARANJA, va="bottom")
    else:
        ax.text(pd.Timestamp("2023-11-01"), 0.697, "abaixo de 0,70: etanol compensa", fontsize=fs - 0.5, color=LARANJA, va="top")
    ax.set_ylim(ymin, max(go["razao_etanol_gasolina"].max(), go["razao_br"].max()) + 0.02)
    ax.yaxis.set_major_locator(mtick.MultipleLocator(0.05))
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
    dolar_forte = max(n["r_mesmo_mes"], n["r_defasado"]) >= 0.5
    inicio = n["periodo"].split(" a ")[0]

    big_idea = (f"Em Goiás, a gasolina ficou {pct(abs(n['var_real']))} {direcao} que a inflação desde {inicio} e não "
                f"acompanha o dólar (r = {num(n['r_mesmo_mes'])}). A frota economiza escolhendo o etanol sempre que ele "
                f"custa menos de 70% da gasolina, o que aconteceu em {n['meses_etanol']} de {n['meses']} meses, e "
                f"reajustando os contratos pelo preço medido pela ANP.")

    achados = [
        f"<b>Acima da inflação:</b> de {inicio} a {n['mes_base_rotulo']}, a gasolina comum em Goiás foi de "
        f"{brl(n['gasolina_ini'])} para {brl(n['gasolina_base'])} ({pct(n['var_nominal'], 1, True)}), enquanto o IPCA "
        f"subiu {pct(n['inflacao'], 1)}. Em valores reais, ficou {pct(abs(n['var_real']), 1)} {direcao} "
        f"(comparando as médias de {n['ano_ini']} e {n['ano_fim']}: {pct(n['var_real_anual'], 1, True)}).",
        f"<b>Sem ligação com o dólar:</b> mês a mês, a variação do dólar não explica a da gasolina "
        f"(r = {num(n['r_mesmo_mes'])}). Em {n['ultimo_mes_rotulo']}, o dólar subiu {pct(n['var_dolar_ultimo_mes'], 1)} "
        f"no mês e a gasolina, {pct(n['var_gas_ultimo_mes'], 1)}.",
        f"<b>Etanol na maior parte do tempo:</b> custou menos de 70% da gasolina em {n['meses_etanol']} de "
        f"{n['meses']} meses em Goiás ({n['meses_etanol_br']} no Brasil). Nesses meses, trocar para o etanol reduziu o "
        f"custo por km em {pct(n['economia_quando_compensa'], 1)}. Em {n['ultimo_mes_rotulo']}, a razão era "
        f"{num(n['razao_ultimo'])}: o etanol compensava.",
        f"<b>Onde abastecer pesa:</b> postos sem bandeira cobraram {brl(n['dif_bandeira'])} a menos por litro "
        f"(mais baratos em {n['meses_branca_barata']} de {n['meses_bandeira']} meses). Em {n['ano_recente']}, a média da "
        f"gasolina variou de {brl(n['mun_barato_preco'])} ({n['mun_barato'].title()}) a {brl(n['mun_caro_preco'])} "
        f"({n['mun_caro'].title()}).",
    ]
    recomendacoes = [
        ("Abastecer com etanol pela regra dos 70%, revista todo mês",
         f"Quem: a gestão de frota da SEAD, com a regra no sistema de abastecimento. Resultado esperado: custo por km "
         f"cerca de {pct(n['economia_quando_compensa'])} menor nos meses em que o etanol vale a pena "
         f"({n['meses_etanol']} de {n['meses']} no histórico; vale hoje)."),
        ("Reajustar os contratos pelo preço médio da ANP em Goiás",
         f"Quem: SEAD, área de compras e Procuradoria, nos contratos novos e aditivos. Resultado: o preço contratado "
         f"acompanha o mercado nos dois sentidos. O IPCA subiu {pct(n['inflacao'])} contra {pct(n['var_nominal'])} da "
         f"gasolina, e o dólar não tem relação com o preço."),
        ("Priorizar postos sem bandeira e comparar preços por cidade",
         f"Quem: SEAD, no credenciamento de postos. Resultado: cerca de {brl(n['dif_bandeira'])} a menos por litro, ou "
         f"{brl(n['dif_bandeira'] * 100_000, 0)} a cada 100 mil litros."),
    ]
    limitacoes = [
        f"A ANP pesquisa uma amostra de postos ({n['municipios_go']} municípios em Goiás) e mede o preço de bomba, "
        f"não o preço com desconto dos contratos.",
        f"O IPCA de {n['ultimo_mes_rotulo']} ainda não estava publicado. A regra dos 70% é uma média, e o rendimento muda de carro para carro.",
        "Correlação não é causa: impostos e a política de preços da Petrobras mudaram no período.",
    ]
    return {"big_idea": big_idea, "achados": achados, "recomendacoes": recomendacoes, "limitacoes": limitacoes,
            "direcao": direcao, "dolar_forte": dolar_forte}
