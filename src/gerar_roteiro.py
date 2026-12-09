"""Gera docs/roteiro_pitch.md: roteiro de 5 a 7 minutos com a fala de cada integrante.

Uso (depois do notebook 03): python src/gerar_roteiro.py
O roteiro é um ponto de partida: ensaiem, cortem e falem com as próprias palavras, sem ler.
"""
from historia import RAIZ, brl, carregar, num, pct, textos

go, uf, n = carregar()
t = textos(n)
direcao = t["direcao"]
inicio = n["periodo"].split(" a ")[0]

blocos = [
    ("1 · Gancho", "0:00 – 0:30", "Kauan", "Slide 1",
     f"Oi, eu sou o Kauan. Uma pergunta: nos últimos {n['meses']} meses, em quantos deles abastecer com etanol saiu "
     f"mais barato que com gasolina aqui em Goiás? A resposta é {n['meses_etanol']}. Mesmo assim, muita frota roda "
     f"sempre com gasolina e reajusta o contrato pelo dólar ou pela inflação. Nos próximos minutos, a gente mostra por "
     f"que isso custa caro e o que dá para fazer."),
    ("2 · Contexto", "0:30 – 1:15", "Vinicius", "Slide 2",
     "Eu sou o Vinicius. A nossa conversa é com a gestão de frota do Governo de Goiás, que compra combustível para "
     "viaturas, ambulâncias e carros administrativos. Essa equipe precisa tomar duas decisões. A primeira: com que "
     "combustível abastecer os carros flex. A segunda: como reajustar os contratos de fornecimento, se pelo IPCA, pelo "
     "dólar ou por outro índice. Os contratos são renovados todo ano, mas o preço muda todo mês. Uma regra errada "
     "se repete em cada abastecimento, e por isso a decisão importa agora."),
    ("3 · Conflito e Big Idea", "1:15 – 2:00", "Hamilton", "Slides 3 e 4",
     "Eu sou o Hamilton. O senso comum diz que combustível segue o dólar e a inflação. Para testar isso, juntamos "
     + f"{n['coletas_go']:,}".replace(",", ".")
     + " preços coletados pela ANP em postos de Goiás com a inflação e o dólar do Banco Central. "
     + "(Slide 4, no máximo 20 segundos: as fontes e o caminho do dado bruto até o banco de dados.) "
     + f"A nossa conclusão em uma frase: {t['big_idea']}"),
    ("4 · Evidência (gráficos 1 e 2)", "2:00 – 3:15", "Beatriz", "Slides 5 e 6",
     f"Eu sou a Beatriz. Vou mostrar a primeira parte das evidências. Primeiro gráfico: em {inicio}, a gasolina comum "
     f"em Goiás custava {brl(n['gasolina_ini'])}. "
     f"Em {n['mes_base_rotulo']}, custava {brl(n['gasolina_base'])}. Parece que subiu, mas a inflação do período foi de "
     f"{pct(n['inflacao'])}. Descontada a inflação, a gasolina ficou {pct(abs(n['var_real']))} {direcao}. "
     f"Segundo gráfico: colocamos gasolina, dólar e inflação na mesma base. "
     + (f"O dólar variou {pct(n['var_dolar_total'], 0, True)} e a gasolina {pct(n['var_gas_total'], 0, True)}. Mês a mês, "
        f"a correlação entre os dois é de {num(n['r_mesmo_mes'])}, numa escala que vai até 1. Ou seja, o dólar não explica "
        f"o preço da bomba em Goiás. O exemplo mais claro é {n['ultimo_mes_rotulo']}: o dólar subiu "
        f"{pct(n['var_dolar_ultimo_mes'], 1)} no mês, e a gasolina, {pct(n['var_gas_ultimo_mes'], 1)}. "
        f"Para a frota, isso quer dizer que reajustar contrato pelo dólar é reajustar sem motivo." if not t["dolar_forte"] else
        f"A correlação entre as variações do dólar e da gasolina é de {num(max(n['r_mesmo_mes'], n['r_defasado']))}. "
        f"O dólar ajuda a antecipar o preço.")),
    ("4 · Evidência (gráficos 3 e 4)", "3:15 – 4:30", "Vitor Hugo", "Slides 7 e 8",
     f"Eu sou o Vitor Hugo. Terceiro gráfico: o etanol rende uns 70% da gasolina, então ele compensa quando custa menos "
     f"de 70% do preço dela. A linha azul é Goiás. Ela ficou abaixo dessa marca em {n['meses_etanol']} de {n['meses']} "
     f"meses, contra {n['meses_etanol_br']} na média do Brasil. Nesses meses, trocar para o etanol reduziu o custo por "
     f"quilômetro em {pct(n['economia_quando_compensa'])}, em média. Quarto gráfico: em {n['ultimo_mes_rotulo']}, Goiás "
     f"tinha o {n['pos_etanol_ultimo']}º etanol mais barato entre os 27 estados. Ou seja, Goiás é um dos lugares "
     f"onde a regra dos 70% mais funciona, mas não sempre: em 2024 o etanol ganhou nos 12 meses e em 2025, em só 4. "
     f"Por isso a decisão tem que ser revista todo mês."),
    ("5 · Recomendação", "4:30 – 5:45", "Kauan e Vinicius", "Slide 9",
     f"Kauan: Nossa primeira recomendação é abastecer a frota flex com etanol sempre que ele custar menos de 70% da "
     f"gasolina. A SEAD configura essa regra no sistema da frota, e o resultado esperado é um custo por quilômetro cerca "
     f"de {pct(n['economia_quando_compensa'])} menor nesses meses. "
     f"Vinicius: A segunda é reajustar os contratos pelo preço médio da ANP em Goiás, com desconto fixo, em vez do IPCA "
     f"ou do dólar. Assim o contrato acompanha o preço real da bomba, para cima e para baixo. A terceira é dar "
     f"preferência, no credenciamento, a postos sem bandeira e comparar o preço por cidade: os postos sem bandeira "
     f"cobraram em média {brl(n['dif_bandeira'])} a menos por litro, o que dá {brl(n['dif_bandeira'] * 100_000, 0)} "
     f"a cada 100 mil litros. O painel que montamos se atualiza todo mês com o arquivo novo da ANP."),
    ("6 · Limitações e fechamento", "5:45 – 6:30", "Beatriz e Vitor Hugo", "Slide 10",
     "Beatriz: Os dados têm limites. A ANP pesquisa uma amostra de postos e mede o preço de bomba, não o preço com "
     "desconto do contrato. E a regra dos 70% é uma média: o rendimento muda de carro para carro. "
     "E o IPCA de novembro ainda não tinha saído, então a comparação com a inflação vai até outubro. "
     f"Vitor Hugo: Mesmo assim, o recado é claro. {t['big_idea']} A gente deixa o painel e o código prontos para "
     f"a equipe atualizar todo mês. Obrigado."),
]

linhas = [
    "# Roteiro do pitch (5 a 7 minutos)",
    "",
    "**Público:** gestão de frota do Governo de Goiás (SEAD). **Slides:** `docs/pitch_slides.pdf` (10 slides).",
    "",
    "> Regras do enunciado: todos falam e aparecem na câmera pelo menos uma vez, cada um diz o nome na primeira fala, "
    "não aparece código e o slide \"como chegamos aqui\" (slide 4) dura no máximo 30 segundos. Este roteiro é uma base: "
    "ensaiem com cronômetro e falem com as próprias palavras, sem ler.",
    "",
    f"**Big Idea:** {t['big_idea']}",
    "",
]
for bloco, tempo, quem, slide, fala in blocos:
    linhas += [f"## {bloco} ({tempo}) · {quem} · {slide}", "", fala, ""]
palavras = sum(len(b[4].split()) for b in blocos)
linhas += ["---", "", f"Cerca de {palavras} palavras, ou {palavras / 140:.1f} minutos a 140 palavras por minuto. "
           "Dá para ajustar o ritmo e ficar entre 5 e 7 minutos.", "",
           "**Checklist da gravação:** 720p ou mais, áudio limpo, todos aparecem na câmera, link do YouTube "
           "(não listado) ou do Google Drive (\"qualquer pessoa com o link\") testado numa aba anônima, e o link "
           "colado no README e no AVA."]
(RAIZ / "docs" / "roteiro_pitch.md").write_text("\n".join(linhas) + "\n", encoding="utf-8")
print(f"docs/roteiro_pitch.md gerado ({palavras} palavras)")
