"""
Quanto custa dever no cartão e no cheque especial.

O que faz:
1. Baixa (se ainda não estiverem em dados/) as séries do Banco Central:
   - SGS: taxa média de juros de pessoa física por modalidade, ao mês e ao ano;
   - Taxas de juros por instituição financeira (API Olinda), uma janela de 5 dias úteis.
2. Confere os dados e monta um banco SQLite (dados/juros.sqlite, recriado a cada execução).
3. Roda as consultas da pasta sql/ e salva cada resultado em resultados/.
4. Gera os gráficos em graficos/, resultados/numeros.json, resultados/conclusoes.md,
   resultados/painel_dados.json, o painel.html (a partir de painel_modelo.html, com os
   dados agregados embutidos como JSON) e a imagem do post linkedin-imagem.png.

Como rodar:  python -I analise.py
"""
import html
import json
import re
import sqlite3
import sys
import urllib.parse
import urllib.request
from pathlib import Path

import matplotlib

matplotlib.use("Agg")
import matplotlib.pyplot as plt
import pandas as pd

sys.stdout.reconfigure(encoding="utf-8")

PASTA = Path(__file__).resolve().parent
DADOS = PASTA / "dados"
SQL = PASTA / "sql"
GRAFICOS = PASTA / "graficos"
RESULTADOS = PASTA / "resultados"
BANCO = DADOS / "juros.sqlite"
CONFERENCIA = {}  # números da conferência que aparecem no texto

# Período fixo, para o resultado não mudar quando o BCB publicar meses novos.
INICIO = "2011-03"   # primeiro mês em que todas as séries existem
FIM = "2026-10"      # último mês publicado quando a base foi montada
# Janela da base por instituição (média de 5 dias úteis). A mais recente em dez/2026.
JANELA_IF = "2026-11-16"

# id, nome, série SGS ao mês, série SGS ao ano, nome na API por instituição, referência
MODALIDADES = [
    ("rotativo", "Cartão de crédito rotativo", 25477, 22022,
     "Cartão de crédito - rotativo total - Prefixado", 0),
    ("parcelado", "Cartão de crédito parcelado", 25478, 22023,
     "Cartão de crédito - parcelado - Prefixado", 0),
    ("cheque", "Cheque especial", 25463, 20741, "Cheque especial - Prefixado", 0),
    ("nao_consignado", "Crédito pessoal não consignado", 25464, 20742,
     "Crédito pessoal não consignado - Prefixado", 0),
    ("consig_privado", "Consignado trabalhador do setor privado", 25466, 20744,
     "Crédito pessoal consignado privado - Prefixado", 0),
    ("veiculos", "Financiamento de veículos", 25471, 20749,
     "Aquisição de veículos - Prefixado", 0),
    ("consig_publico", "Consignado servidor público", 25467, 20745,
     "Crédito pessoal consignado público - Prefixado", 0),
    ("consig_inss", "Consignado aposentado e pensionista INSS", 25468, 20746,
     "Crédito pessoal consignado INSS - Prefixado", 0),
    ("pf_total", "Total pessoa física (recursos livres)", 25462, 20740, None, 1),
]
NOMES = {m[0]: m[1] for m in MODALIDADES}
CURTO = {
    "rotativo": "Cartão rotativo", "parcelado": "Cartão parcelado",
    "cheque": "Cheque especial", "nao_consignado": "Pessoal não consignado",
    "consig_privado": "Consignado privado", "veiculos": "Veículos",
    "consig_publico": "Consignado público", "consig_inss": "Consignado INSS",
    "pf_total": "Total pessoa física",
}
POR_NOME = {m[1]: m[0] for m in MODALIDADES}
# nome no meio de uma frase
FRASE = {
    "rotativo": "cartão de crédito rotativo", "parcelado": "cartão de crédito parcelado",
    "cheque": "cheque especial", "nao_consignado": "crédito pessoal não consignado",
    "consig_privado": "consignado para trabalhador do setor privado",
    "veiculos": "financiamento de veículos", "consig_publico": "consignado para servidor público",
    "consig_inss": "consignado para aposentado e pensionista do INSS",
}

URL_SGS = "https://api.bcb.gov.br/dados/serie/bcdata.sgs.{codigo}/dados?formato=json&dataInicial={ini}&dataFinal={fim}"
URL_IF = "https://olinda.bcb.gov.br/olinda/servico/taxaJuros/versao/v2/odata/TaxasJurosDiariaPorInicioPeriodo"

AZUL = "#257de0"
LARANJA = "#f47230"
AQUA = "#00b894"
CINZA = "#9aa5b1"
TEXTO = "#222222"
GRADE = "#e6e9ed"
MESES = "jan fev mar abr mai jun jul ago set out nov dez".split()

plt.rcParams.update({
    "font.size": 11,
    "axes.spines.top": False,
    "axes.spines.right": False,
    "axes.edgecolor": "#b0b8c1",
    "axes.titlesize": 13,
    "axes.titleweight": "bold",
    "axes.titlelocation": "left",
    "axes.titlepad": 12,
    "text.color": TEXTO,
    "axes.labelcolor": "#444444",
    "xtick.color": "#444444",
    "ytick.color": "#444444",
    "text.parse_math": False,  # "R$" nos rótulos não vira fórmula
})


# ---------- formatação no padrão brasileiro ----------

def br(valor, casas=1):
    texto = f"{valor:,.{casas}f}"
    return texto.replace(",", "_").replace(".", ",").replace("_", ".")


def reais(valor):
    return "R$ " + br(valor, 0)


def sinal(valor, casas=1):
    """Variação com sinal: +0,7 ou -1,8."""
    return ("+" if valor > 0 else "") + br(valor, casas)


def juntar(itens):
    """['a', 'b', 'c'] -> 'a, b e c'."""
    return ", ".join(itens[:-1]) + " e " + itens[-1]


def data_br(iso):
    return f"{iso[8:]}/{iso[5:7]}/{iso[:4]}"


def rotulo_mes(mes):
    ano, numero = mes.split("-")
    return f"{MESES[int(numero) - 1]}/{ano}"


# ---------- 1. download ----------

def baixar(url, destino):
    """Baixa só se o arquivo ainda não existe (os dados ficam fora do Git)."""
    if destino.exists():
        return
    print(f"  baixando {destino.name}")
    pedido = urllib.request.Request(url, headers={"User-Agent": "analise-dados-publicos"})
    with urllib.request.urlopen(pedido, timeout=120) as resposta:
        destino.write_bytes(resposta.read())


def baixar_tudo():
    DADOS.mkdir(exist_ok=True)
    ini = f"01/{INICIO[5:]}/{INICIO[:4]}"
    fim = f"01/{FIM[5:]}/{FIM[:4]}"
    for _, _, cod_am, cod_aa, _, _ in MODALIDADES:
        for codigo in (cod_am, cod_aa):
            baixar(URL_SGS.format(codigo=codigo, ini=ini, fim=fim), DADOS / f"sgs_{codigo}.json")
    # %20 nos espaços: a API Olinda não aceita "+" no $filter
    filtro = f"InicioPeriodo eq '{JANELA_IF}' and Segmento eq 'PESSOA FÍSICA'"
    url = (URL_IF + "?$filter=" + urllib.parse.quote(filtro, safe="'")
           + "&$format=json&$top=10000")
    baixar(url, DADOS / f"taxas_instituicoes_{JANELA_IF}.json")


# ---------- 2. leitura, conferência e banco ----------

def ler_sgs(codigo):
    df = pd.DataFrame(json.loads((DADOS / f"sgs_{codigo}.json").read_text(encoding="utf-8")))
    df["mes"] = pd.to_datetime(df["data"], format="%d/%m/%Y").dt.strftime("%Y-%m")
    df["valor"] = pd.to_numeric(df["valor"], errors="coerce")
    return df[(df["mes"] >= INICIO) & (df["mes"] <= FIM)][["mes", "valor"]]


def carregar_banco():
    BANCO.unlink(missing_ok=True)
    con = sqlite3.connect(BANCO)
    meses_esperados = pd.period_range(INICIO, FIM, freq="M").strftime("%Y-%m").tolist()

    print("Conferência das séries SGS (uma linha por modalidade)")
    linhas = []
    for id_, nome, cod_am, cod_aa, _, _ in MODALIDADES:
        am = ler_sgs(cod_am).rename(columns={"valor": "taxa_am"})
        aa = ler_sgs(cod_aa).rename(columns={"valor": "taxa_aa"})
        df = am.merge(aa, on="mes", how="outer")
        df["id"] = id_
        faltando = sorted(set(meses_esperados) - set(df["mes"]))
        repetidos = int(df["mes"].duplicated().sum())
        nulos = int(df[["taxa_am", "taxa_aa"]].isna().any(axis=1).sum())
        negativos = int((df[["taxa_am", "taxa_aa"]] < 0).any(axis=1).sum())
        # a taxa ao ano deve ser a taxa ao mês capitalizada por 12 meses
        diferenca = ((1 + df["taxa_am"] / 100) ** 12 - 1) * 100 - df["taxa_aa"]
        print(f"  {nome}: {len(df)} meses, {len(faltando)} faltando, {repetidos} repetidos, "
              f"{nulos} sem valor, {negativos} negativos, maior diferença entre "
              f"(1+mês)^12 e a série anual = {br(diferenca.abs().max(), 2)} p.p.")
        CONFERENCIA["maior_dif_mes_ano_pp"] = max(CONFERENCIA.get("maior_dif_mes_ano_pp", 0),
                                                  float(diferenca.abs().max()))
        if faltando or repetidos or nulos or negativos:
            raise SystemExit(f"Problema na série de {nome}; confira os arquivos em dados/.")
        linhas.append(df)
    pd.concat(linhas)[["id", "mes", "taxa_am", "taxa_aa"]].to_sql("taxas", con, index=False)

    pd.DataFrame(
        [{"id": m[0], "nome": m[1], "cod_am": m[2], "cod_aa": m[3], "nome_if": m[4],
          "referencia": m[5], "ordem": i} for i, m in enumerate(MODALIDADES, start=1)]
    ).to_sql("modalidades", con, index=False)

    bruto = json.loads((DADOS / f"taxas_instituicoes_{JANELA_IF}.json").read_text(encoding="utf-8"))
    inst = pd.DataFrame(bruto["value"])
    mapa = {m[4]: m[0] for m in MODALIDADES if m[4]}
    inst["id"] = inst["Modalidade"].map(mapa)
    fora = inst["id"].isna().sum()
    inst = inst.dropna(subset=["id"])
    repetidas = int(inst.duplicated(subset=["id", "cnpj8"]).sum())
    negativas = int((inst["TaxaJurosAoAno"] < 0).sum())
    zeradas = int((inst["TaxaJurosAoAno"] == 0).sum())
    print(f"\nConferência da base por instituição (janela {JANELA_IF})")
    print(f"  {len(inst)} linhas nas 8 modalidades ({fora} de outras modalidades ignoradas), "
          f"{inst['cnpj8'].nunique()} instituições, {repetidas} repetidas, {negativas} negativas, "
          f"{zeradas} com taxa zero (mantidas: é o que a instituição informou)")
    if repetidas or negativas:
        raise SystemExit("Problema na base por instituição; confira o arquivo em dados/.")
    inst = inst.rename(columns={"InicioPeriodo": "inicio", "FimPeriodo": "fim",
                                "InstituicaoFinanceira": "instituicao",
                                "TaxaJurosAoMes": "taxa_am", "TaxaJurosAoAno": "taxa_aa",
                                "Posicao": "posicao"})
    inst[["id", "inicio", "fim", "instituicao", "cnpj8", "posicao", "taxa_am", "taxa_aa"]] \
        .to_sql("taxas_if", con, index=False)
    con.commit()
    return con


def rodar_consultas(con):
    RESULTADOS.mkdir(exist_ok=True)
    r = {}
    for arquivo in sorted(SQL.glob("*.sql")):
        df = pd.read_sql_query(arquivo.read_text(encoding="utf-8"), con)
        df.to_csv(RESULTADOS / f"{arquivo.stem}.csv", index=False, encoding="utf-8-sig")
        r[arquivo.stem] = df
        if arquivo.stem not in ("05_historico_mensal", "08_taxas_por_instituicao"):
            print(f"\n{arquivo.name}\n{df.to_string(index=False)}")
    return r


# ---------- 3. gráficos ----------

def salvar(fig, nome):
    fig.tight_layout()
    fig.savefig(GRAFICOS / nome, dpi=150, bbox_inches="tight", facecolor="white")
    plt.close(fig)


def barras(ax, nomes, valores, rotulos, cores, limite_x):
    ax.barh(range(len(valores)), valores, color=cores, height=0.66)
    ax.set_yticks(range(len(valores)))
    ax.set_yticklabels(nomes)
    ax.invert_yaxis()
    for y, (valor, rotulo) in enumerate(zip(valores, rotulos)):
        ax.text(valor, y, "  " + rotulo, va="center", fontsize=9.5)
    ax.set_xlim(0, limite_x)
    ax.xaxis.set_visible(False)
    ax.spines["bottom"].set_visible(False)
    ax.tick_params(axis="y", length=0)


def cor_cartao(id_):
    return AZUL if id_ in ("rotativo", "parcelado", "cheque") else CINZA


def grafico_ranking(rank):
    ids = [POR_NOME[n] for n in rank["modalidade"]]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    rotulos = [f"{br(aa)}% ao ano  ({br(am, 2)}% ao mês)"
               for aa, am in zip(rank["taxa_ao_ano"], rank["taxa_ao_mes"])]
    barras(ax, [CURTO[i] for i in ids], rank["taxa_ao_ano"], rotulos,
           [cor_cartao(i) for i in ids], rank["taxa_ao_ano"].max() * 1.45)
    mes = rotulo_mes(rank["mes"].iloc[0])
    ax.set_title(f"Taxa média de juros para pessoa física, por modalidade ({mes})\n"
                 "em azul: cartão de crédito e cheque especial", loc="left")
    salvar(fig, "ranking_taxas.png")


def grafico_divida(div):
    ids = [POR_NOME[n] for n in div["modalidade"]]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    rotulos = []
    for v, teto in zip(div["valor_12_meses"], div["com_teto_da_lei"]):
        texto = reais(v)
        if pd.notna(teto) and teto < v:
            texto += f"  (com o teto da lei: até {reais(teto)})"
        rotulos.append(texto)
    barras(ax, [CURTO[i] for i in ids], div["valor_12_meses"], rotulos,
           [cor_cartao(i) for i in ids], div["valor_12_meses"].max() * 1.75)
    ax.axvline(1000, color=TEXTO, linewidth=1, linestyle=(0, (3, 3)), zorder=0)
    ax.text(1000, len(div) - 0.4, " R$ 1.000 emprestados", fontsize=9, va="top")
    ax.set_title("Ilustração: quanto viram R$ 1.000 depois de 12 meses sem pagar nada\n"
                 "juros compostos pela taxa média do último mês, sem IOF, multa ou tarifas",
                 loc="left")
    salvar(fig, "divida_1000_12_meses.png")


def grafico_linha(hist):
    fig, ax = plt.subplots(figsize=(10.5, 4.8))
    h = hist[hist["mes"] >= "2016-01"]
    meses = sorted(h["mes"].unique())
    pos = {m: i for i, m in enumerate(meses)}
    for id_, cor in (("rotativo", AZUL), ("cheque", LARANJA), ("parcelado", AQUA)):
        s = h[h["id"] == id_]
        x = [pos[m] for m in s["mes"]]
        ax.plot(x, s["taxa_ao_ano"], color=cor, linewidth=2, label=CURTO[id_])
        ax.text(x[-1] + 1.5, s["taxa_ao_ano"].iloc[-1], f"{CURTO[id_]}\n{br(s['taxa_ao_ano'].iloc[-1])}%",
                color=TEXTO, fontsize=9, va="center")
    marco = pos["2024-01"]
    ax.axvline(marco, color=TEXTO, linewidth=1, linestyle=(0, (3, 3)))
    ax.text(marco + 1, 12, "teto do rotativo:\njuros e encargos\naté 100% da dívida",
            fontsize=9, va="bottom")
    marco_ch = pos["2020-01"]
    ax.axvline(marco_ch, color=TEXTO, linewidth=1, linestyle=(0, (3, 3)))
    ax.text(marco_ch + 1, 12, "teto do cheque\nespecial: 8% ao mês",
            fontsize=9, va="bottom")
    anos = [m for m in meses if m.endswith("-01")]
    ax.set_xticks([pos[m] for m in anos])
    ax.set_xticklabels([m[:4] for m in anos])
    ax.set_xlim(0, len(meses) + 16)
    ax.set_ylim(0, None)
    ax.yaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.grid(axis="y", color=GRADE)
    ax.set_axisbelow(True)
    ax.legend(loc="lower left", frameon=False, ncol=3, bbox_to_anchor=(0, 1.0))
    ax.set_title("Taxa média ao ano: cartão de crédito e cheque especial, mês a mês", loc="left",
                 pad=26)
    salvar(fig, "cartao_cheque_mensal.png")


def grafico_bancos(ban):
    ids = [POR_NOME[n] for n in ban["modalidade"]]
    fig, ax = plt.subplots(figsize=(10, 5.2))
    y = range(len(ban))
    for i, (id_, linha) in enumerate(zip(ids, ban.itertuples())):
        cor = cor_cartao(id_)
        ax.plot([linha.p10, linha.p90], [i, i], color=cor, linewidth=6, solid_capstyle="round",
                alpha=0.45)
        ax.plot(linha.mediana, i, "o", color=cor, markersize=9,
                markeredgecolor="white", markeredgewidth=2)
        ax.text(linha.p90, i, f"   {br(linha.p10, 0)}% a {br(linha.p90, 0)}%  "
                f"(mediana {br(linha.mediana, 0)}%, {linha.instituicoes} instituições)",
                va="center", fontsize=9)
    ax.set_yticks(list(y))
    ax.set_yticklabels([CURTO[i] for i in ids])
    ax.invert_yaxis()
    ax.set_xlim(0, ban["p90"].max() * 1.55)
    ax.xaxis.set_major_formatter(plt.FuncFormatter(lambda v, _: f"{v:.0f}%"))
    ax.grid(axis="x", color=GRADE)
    ax.set_axisbelow(True)
    ax.tick_params(axis="y", length=0)
    jan = ban["janela"].iloc[0].split(" a ")
    ax.set_title("Mesma modalidade, taxas diferentes: taxa ao ano entre instituições\n"
                 f"faixa = 10% mais baratas até 10% mais caras; ponto = mediana "
                 f"({jan[0][8:]}/{jan[0][5:7]} a {jan[1][8:]}/{jan[1][5:7]}/{jan[1][:4]})",
                 loc="left")
    salvar(fig, "diferenca_entre_bancos.png")


# ---------- 4. números e conclusões ----------

def calcular_numeros(r):
    rank = r["01_ranking_modalidades"]
    div = r["02_divida_1000"].set_index("modalidade")
    antes = r["04_rotativo_antes_depois"]
    ban = r["06_diferenca_entre_bancos"].set_index("modalidade")
    hist = r["05_historico_mensal"]
    tetos = r["07_dois_tetos"].set_index("modalidade")
    teto_ch, teto_rot = tetos.loc[NOMES["cheque"]], tetos.loc[NOMES["rotativo"]]
    jan_if = ban["janela"].iloc[0].split(" a ")

    def linha(df, id_, janela):
        x = df[(df["modalidade"] == NOMES[id_]) & (df["janela"] == janela)]
        return x.iloc[0]

    jan_antes, jan_1, jan_rec = antes["janela"].unique()[:3]
    rot_antes, rot_1, rot_rec = (linha(antes, "rotativo", j) for j in (jan_antes, jan_1, jan_rec))
    pf_antes, pf_rec = linha(antes, "pf_total", jan_antes), linha(antes, "pf_total", jan_rec)
    par_rec = linha(antes, "parcelado", jan_rec)

    rot_hist = hist[hist["id"] == "rotativo"]
    pico = rot_hist.loc[rot_hist["taxa_ao_ano"].idxmax()]
    mais_cara, mais_barata = rank.iloc[0], rank.iloc[-1]
    n_rot, n_ns, n_inss = NOMES["rotativo"], NOMES["nao_consignado"], NOMES["consig_inss"]
    b_rot, b_ns, b_cheque = ban.loc[n_rot], ban.loc[n_ns], ban.loc[NOMES["cheque"]]
    ban_razao = ban["p90_sobre_p10"]

    t = {
        "series_sgs": 2 * len(MODALIDADES),
        "meses_por_serie": len(hist) // len(MODALIDADES),
        "maior_dif_mes_ano_pp": br(CONFERENCIA["maior_dif_mes_ano_pp"], 2),
        "mes_referencia": rotulo_mes(rank["mes"].iloc[0]),
        "periodo_series": f"{rotulo_mes(INICIO)} a {rotulo_mes(FIM)}",
        "mais_cara": FRASE[POR_NOME[mais_cara["modalidade"]]],
        "mais_cara_aa": br(mais_cara["taxa_ao_ano"]),
        "mais_cara_am": br(mais_cara["taxa_ao_mes"], 2),
        "mais_barata": FRASE[POR_NOME[mais_barata["modalidade"]]],
        "mais_barata_aa": br(mais_barata["taxa_ao_ano"]),
        "mais_barata_am": br(mais_barata["taxa_ao_mes"], 2),
        "rotativo_vezes_inss": br(mais_cara["vezes_consignado_inss"]),
        "cheque_aa": br(rank.set_index("modalidade").loc[NOMES["cheque"], "taxa_ao_ano"]),
        "cheque_am": br(rank.set_index("modalidade").loc[NOMES["cheque"], "taxa_ao_mes"], 2),
        "parcelado_aa": br(rank.set_index("modalidade").loc[NOMES["parcelado"], "taxa_ao_ano"]),
        "nao_consig_aa": br(rank.set_index("modalidade").loc[n_ns, "taxa_ao_ano"]),
        # 2º, 3º e 4º do ranking, na ordem que o SQL devolveu
        "seguintes": juntar([
            f"o {FRASE[POR_NOME[n]]} ({br(v)}%)"
            for n, v in zip(rank["modalidade"].iloc[1:4], rank["taxa_ao_ano"].iloc[1:4])]),
        "divida_rotativo": reais(div.loc[n_rot, "valor_12_meses"]),
        "divida_rotativo_teto": reais(div.loc[n_rot, "com_teto_da_lei"]),
        "divida_cheque": reais(div.loc[NOMES["cheque"], "valor_12_meses"]),
        "divida_parcelado": reais(div.loc[NOMES["parcelado"], "valor_12_meses"]),
        "divida_nao_consig": reais(div.loc[n_ns, "valor_12_meses"]),
        "divida_inss": reais(div.loc[n_inss, "valor_12_meses"]),
        "divida_veiculos": reais(div.loc[NOMES["veiculos"], "valor_12_meses"]),
        "economia_cheque_para_inss": reais(div.loc[NOMES["cheque"], "a_mais_que_consignado_inss"]),
        "economia_cheque_para_nao_consig": reais(
            div.loc[NOMES["cheque"], "valor_12_meses"] - div.loc[n_ns, "valor_12_meses"]),
        "economia_rot_teto_para_nao_consig": reais(
            div.loc[n_rot, "com_teto_da_lei"] - div.loc[n_ns, "valor_12_meses"]),
        "rot_2023_aa": br(rot_antes["media_ao_ano"]),
        "rot_2024_aa": br(rot_1["media_ao_ano"]),
        "rot_recente_aa": br(rot_rec["media_ao_ano"]),
        "rot_recente_janela": rot_rec["meses_usados"],
        "rot_var_2024_pct": sinal(rot_1["variacao_pct_vs_2023"]),
        "rot_var_recente_pct": sinal(rot_rec["variacao_pct_vs_2023"]),
        "rot_var_recente_pp": sinal(rot_rec["diferenca_pp_vs_2023"]),
        "pf_var_recente_pct": sinal(pf_rec["variacao_pct_vs_2023"]),
        "pf_2023_aa": br(pf_antes["media_ao_ano"]),
        "pf_recente_aa": br(pf_rec["media_ao_ano"]),
        "par_var_recente_pct": sinal(par_rec["variacao_pct_vs_2023"]),
        "rot_max_am_desde_teto": br(teto_rot["maior_taxa_ao_mes_depois"], 2),
        "cheque_2019_aa": br(teto_ch["media_ao_ano_antes"]),
        "cheque_2021_aa": br(teto_ch["media_ao_ano_depois"]),
        "cheque_var_teto_pct": sinal(teto_ch["variacao_pct"]),
        "cheque_max_am_desde_teto": br(teto_ch["maior_taxa_ao_mes_depois"], 2),
        "rot_pico_aa": br(pico["taxa_ao_ano"]),
        "rot_pico_mes": rotulo_mes(pico["mes"]),
        # faixa do rotativo nos 12 meses até o mês de referência
        "rot_12m_min_aa": br(rot_hist["taxa_ao_ano"].tail(12).min()),
        "rot_12m_max_aa": br(rot_hist["taxa_ao_ano"].tail(12).max()),
        "ban_janela": f"{data_br(jan_if[0])} a {data_br(jan_if[1])}",
        "ban_rot_n": int(b_rot["instituicoes"]),
        "ban_rot_p10": br(b_rot["p10"]),
        "ban_rot_mediana": br(b_rot["mediana"]),
        "ban_rot_p90": br(b_rot["p90"]),
        "ban_ns_p10": br(b_ns["p10"]),
        "ban_ns_p90": br(b_ns["p90"]),
        "ban_cheque_p10": br(b_cheque["p10"]),
        "ban_cheque_p90": br(b_cheque["p90"]),
        "ban_cheque_n": int(b_cheque["instituicoes"]),
        "ban_cheque_acima_8": int(b_cheque["acima_de_8_ao_mes"]),
        "ban_maior_razao_mod": ban_razao.idxmax(),
        "ban_maior_razao": br(ban_razao.max()),
        "ban_inss_p10": br(ban.loc[n_inss, "p10"]),
        "ban_inss_p90": br(ban.loc[n_inss, "p90"]),
        "ban_instituicoes_total": int(r["00_visao_geral"]["instituicoes_na_janela"].sum()),
    }

    conclusoes = [
        f"Ranking: em {t['mes_referencia']}, a modalidade mais cara para pessoa física foi o "
        f"{t['mais_cara']}, com taxa média de {t['mais_cara_aa']}% ao ano "
        f"({t['mais_cara_am']}% ao mês), {t['rotativo_vezes_inss']} vezes a taxa do "
        f"{t['mais_barata']} ({t['mais_barata_aa']}% ao ano), a mais barata da lista. "
        f"Depois vêm {t['seguintes']}.",
        f"R$ 1.000 em 12 meses (ilustração, juros compostos, sem pagamento): viram "
        f"{t['divida_rotativo']} pela taxa do rotativo, {t['divida_parcelado']} no parcelado, "
        f"{t['divida_cheque']} no cheque especial, {t['divida_nao_consig']} no crédito pessoal "
        f"não consignado, {t['divida_veiculos']} no financiamento de veículos e {t['divida_inss']} "
        f"no consignado do INSS. No cartão, o teto da Lei 14.690/2023 limita juros e encargos a "
        f"100% do valor original, então a dívida do rotativo fica em até "
        f"{t['divida_rotativo_teto']}; a conta sem teto serve só para mostrar o tamanho da taxa.",
        f"Teto do rotativo: a taxa média quase não mudou. Foi {t['rot_2023_aa']}% ao ano em 2023, "
        f"{t['rot_2024_aa']}% em 2024 ({t['rot_var_2024_pct']}%) e {t['rot_recente_aa']}% nos "
        f"últimos 12 meses ({t['rot_var_recente_pct']}% contra 2023). Na mesma comparação, a "
        f"taxa média de toda a pessoa física foi de {t['pf_2023_aa']}% para {t['pf_recente_aa']}% "
        f"ao ano ({t['pf_var_recente_pct']}%), e a Selic também mudou no período; com os juros em "
        f"geral subindo, a comparação sozinha não diz se o teto segurou a taxa do rotativo. A lei "
        f"limita juros e encargos a 100% da dívida; a taxa continua livre. No cheque especial, onde o teto é na "
        f"própria taxa (8% ao mês desde 2020), a média caiu de {t['cheque_2019_aa']}% ao ano em "
        f"2019 para {t['cheque_2021_aa']}% em 2021 ({t['cheque_var_teto_pct']}%), e a taxa média "
        f"mensal não passou de {t['cheque_max_am_desde_teto']}% desde jun/2020. A Selic também "
        f"caiu nesse período, então a comparação de antes e depois sozinha não separa as duas coisas.",
        f"Diferença entre instituições: na janela de {t['ban_janela']}, entre as "
        f"{t['ban_rot_n']} instituições que informaram taxa de rotativo, as 10% mais baratas cobravam até "
        f"{t['ban_rot_p10']}% ao ano e as 10% mais caras {t['ban_rot_p90']}% ou mais "
        f"(mediana {t['ban_rot_mediana']}%). No cheque especial a faixa foi de "
        f"{t['ban_cheque_p10']}% a {t['ban_cheque_p90']}%, e no crédito pessoal não consignado de "
        f"{t['ban_ns_p10']}% a {t['ban_ns_p90']}%. No consignado do INSS ela é estreita: "
        f"{t['ban_inss_p10']}% a {t['ban_inss_p90']}%.",
        f"Trocar dívida cara por mais barata reduz o custo: na mesma ilustração de R$ 1.000 por "
        f"12 meses, sair do cheque especial para o crédito pessoal não consignado na taxa média "
        f"deixaria {t['economia_cheque_para_nao_consig']} a menos de juros, e para o consignado "
        f"do INSS, {t['economia_cheque_para_inss']} a menos. Cada contrato tem taxa, prazo e "
        f"tarifas próprios; a conta usa médias de mercado e não é recomendação financeira.",
    ]
    return t, conclusoes


def teste_permutacao(hist, id_, antes, depois, sorteios=10000):
    """Teste de permutação da diferença de médias da taxa ao mês entre dois períodos.

    Embaralha os meses entre os dois grupos muitas vezes e conta em quantas a diferença
    sorteada fica tão grande quanto a real. Não supõe distribuição normal. Meses vizinhos
    se parecem (não são independentes), então o valor p é uma aproximação.
    """
    import numpy as np
    h = hist[hist["id"] == id_]
    a = h[h["mes"].between(*antes)]["taxa_ao_mes"].to_numpy()
    b = h[h["mes"].between(*depois)]["taxa_ao_mes"].to_numpy()
    real = b.mean() - a.mean()
    juntos = np.concatenate([a, b])
    rng = np.random.default_rng(42)
    extremos = 0
    for _ in range(sorteios):
        rng.shuffle(juntos)
        if abs(juntos[len(a):].mean() - juntos[:len(a)].mean()) >= abs(real) - 1e-12:
            extremos += 1
    p = (extremos + 1) / (sorteios + 1)
    ic = ic_bootstrap_blocos(a, b, sorteios)
    return {"n_antes": len(a), "n_depois": len(b), "media_antes": a.mean(),
            "media_depois": b.mean(), "diferenca_pp": real, "p": p,
            "ic_baixo": ic[0], "ic_alto": ic[1]}


def ic_bootstrap_blocos(a, b, sorteios, bloco=3):
    """Intervalo de 95% da diferença de médias (b - a) por bootstrap em blocos.

    Sorteia, com reposição, pedaços de 3 meses seguidos dentro de cada período, para
    manter parte da semelhança entre meses vizinhos que um sorteio mês a mês apagaria.
    """
    import numpy as np
    rng = np.random.default_rng(7)

    def media_sorteada(x):
        inicios = rng.integers(0, len(x) - bloco + 1, size=-(-len(x) // bloco))
        return np.concatenate([x[i:i + bloco] for i in inicios])[:len(x)].mean()

    difs = [media_sorteada(b) - media_sorteada(a) for _ in range(sorteios)]
    return np.percentile(difs, [2.5, 97.5])


def numeros_estatistica(hist):
    rot = teste_permutacao(hist, "rotativo", ("2023-01", "2023-12"), ("2024-01", FIM))
    che = teste_permutacao(hist, "cheque", ("2019-01", "2019-12"), ("2021-01", "2021-12"))
    def pv(x):
        return "menor que 0,001" if x < 0.001 else br(x, 2)
    return {
        "est_rot_n_antes": rot["n_antes"], "est_rot_n_depois": rot["n_depois"],
        "est_rot_janela_depois": f"jan/2024 a {rotulo_mes(FIM)}",
        "est_rot_media_antes_am": br(rot["media_antes"], 2),
        "est_rot_media_depois_am": br(rot["media_depois"], 2),
        "est_rot_dif_pp": sinal(rot["diferenca_pp"], 2),
        "est_rot_p": pv(rot["p"]),
        "est_rot_ic_baixo": sinal(rot["ic_baixo"], 2),
        "est_rot_ic_alto": sinal(rot["ic_alto"], 2),
        "est_cheque_ic_baixo": sinal(che["ic_baixo"], 2),
        "est_cheque_ic_alto": sinal(che["ic_alto"], 2),
        "est_cheque_media_antes_am": br(che["media_antes"], 2),
        "est_cheque_media_depois_am": br(che["media_depois"], 2),
        "est_cheque_dif_pp": sinal(che["diferenca_pp"], 2),
        "est_cheque_p": pv(che["p"]),
        "est_sorteios": "10.000",
    }


# ---------- 5. painel e imagem do post ----------

def gerar_painel(t, r):
    """Preenche painel_modelo.html com os números do texto e um JSON pequeno, já agregado."""
    rank = r["01_ranking_modalidades"]
    div = r["02_divida_1000"]
    ban = r["06_diferenca_entre_bancos"]
    hist = r["05_historico_mensal"]
    pontos = r["08_taxas_por_instituicao"]
    ano = r["03_cartao_por_ano"].copy()
    ano["id"] = ano["modalidade"].map(POR_NOME)
    anual = ano.pivot(index="ano", columns="id", values="media_ao_ano").reset_index()
    meses_ano = ano.groupby("ano")["meses"].min()
    dados = {
        "mes_referencia": t["mes_referencia"],
        "ranking": [{"id": POR_NOME[x.modalidade], "nome": x.modalidade, "curto": CURTO[POR_NOME[x.modalidade]],
                     "am": float(x.taxa_ao_mes), "aa": float(x.taxa_ao_ano),
                     "media12": float(x.media_12_meses_ao_ano), "vezes": float(x.vezes_consignado_inss)}
                    for x in rank.itertuples()],
        # taxa ao mês do último mês; o teto vale onde o SQL calculou "com_teto_da_lei"
        "simulador": [{"id": POR_NOME[x.modalidade], "nome": x.modalidade,
                       "frase": FRASE[POR_NOME[x.modalidade]], "am": float(x.taxa_ao_mes),
                       "teto": bool(pd.notna(x.com_teto_da_lei))} for x in div.itertuples()],
        "mensal": {id_: {"meses": g["mes"].tolist(), "ao_ano": g["taxa_ao_ano"].tolist()}
                   for id_, g in hist.groupby("id", sort=False)
                   if id_ in ("rotativo", "parcelado", "cheque", "pf_total")},
        "anual": [{"ano": int(x.ano), "meses": int(meses_ano[x.ano]), "rotativo": float(x.rotativo),
                   "parcelado": float(x.parcelado), "cheque": float(x.cheque)} for x in anual.itertuples()],
        "bancos": [{"id": POR_NOME[x.modalidade], "nome": x.modalidade, "n": int(x.instituicoes),
                    "p10": float(x.p10), "p25": float(x.p25), "mediana": float(x.mediana),
                    "p75": float(x.p75), "p90": float(x.p90), "razao": float(x.p90_sobre_p10)}
                   for x in ban.itertuples()],
        # uma lista de [taxa ao ano, taxa ao mês] por modalidade, sem nome de instituição
        "pontos": {id_: g[["taxa_ao_ano", "taxa_ao_mes"]].values.tolist()
                   for id_, g in pontos.groupby("id", sort=False)},
    }
    (RESULTADOS / "painel_dados.json").write_text(
        json.dumps(dados, ensure_ascii=False, indent=1), encoding="utf-8")

    valores = {chave: html.escape(str(valor)) for chave, valor in t.items()}
    rank_aa = rank.set_index("modalidade")["taxa_ao_ano"]
    topo = rank_aa.max()
    # larguras da régua do topo (CSS pede ponto decimal)
    valores["regua_cheque_css"] = f"{100 * rank_aa[NOMES['cheque']] / topo:.2f}"
    valores["regua_inss_css"] = f"{100 * rank_aa[NOMES['consig_inss']] / topo:.2f}"
    valores["n_consultas"] = str(len(list(SQL.glob("*.sql"))))
    # "</" escapado para o JSON não fechar a tag <script> por engano
    valores["dados_json"] = json.dumps(dados, ensure_ascii=False).replace("</", "<\\/")
    modelo = (PASTA / "painel_modelo.html").read_text(encoding="utf-8")
    faltando = sorted(set(re.findall(r"\{\{(\w+)\}\}", modelo)) - set(valores))
    if faltando:
        raise SystemExit(f"Chaves sem valor no modelo do painel: {faltando}")
    pagina = re.sub(r"\{\{(\w+)\}\}", lambda m: valores[m.group(1)], modelo)
    (PASTA / "painel.html").write_text(pagina, encoding="utf-8")


def imagem_linkedin(rank, t):
    """Imagem 1080x1350 para o post: o número principal e o gráfico que prova."""
    papel, tinta, grafite, marca, cobalto = "#F6F1E7", "#2B211C", "#5E5249", "#E8603C", "#0F5E66"
    fig = plt.figure(figsize=(7.2, 9), dpi=150, facecolor=papel)
    fig.text(0.07, 0.935, f"JUROS PARA PESSOA FÍSICA · BANCO CENTRAL · {t['mes_referencia'].upper()}",
             fontsize=11, color=grafite, fontweight="bold")
    fig.text(0.07, 0.80, f"{t['mais_cara_aa']}%", fontsize=72, fontweight="bold", color=tinta)
    fig.text(0.07, 0.715, f"ao ano: a taxa média do rotativo do cartão,\n"
             f"{t['rotativo_vezes_inss']} vezes a do consignado do INSS",
             fontsize=15.5, color=tinta, linespacing=1.35)
    fig.text(0.07, 0.655, "Taxa média ao ano por modalidade", fontsize=12, color=tinta, fontweight="bold")
    ax = fig.add_axes([0.07, 0.2, 0.86, 0.43], facecolor=papel)
    ids = [POR_NOME[n] for n in rank["modalidade"]]
    valores = rank["taxa_ao_ano"].tolist()
    cores = [marca if i == "rotativo" else cobalto if i in ("parcelado", "cheque") else "#7D8696" for i in ids]
    y = list(range(len(ids)))
    ax.barh(y, valores, color=cores, height=0.42, edgecolor=[tinta if i == "rotativo" else c
                                                              for i, c in zip(ids, cores)], linewidth=1.2)
    for i, (v, id_) in enumerate(zip(valores, ids)):
        ax.text(v + max(valores) * 0.015, i, f"{br(v)}%", va="center", fontsize=12, fontweight="bold", color=tinta)
        ax.text(0, i - 0.27, CURTO[id_], va="bottom", fontsize=11, color=tinta)
    ax.set_ylim(len(ids) - 0.5, -0.85)
    ax.set_xlim(0, max(valores) * 1.2)
    ax.axis("off")
    fig.text(0.07, 0.155, "Taxa média de mercado. Análise de dados históricos, não é recomendação\n"
             "de investimento. Dados abertos do Banco Central (licença ODbL).",
             fontsize=9.5, color=grafite, linespacing=1.4)
    fig.text(0.07, 0.075, "Luan Carvalho · github.com/CarvalhoO3/juros-cartao-cheque-especial",
             fontsize=11.5, color=tinta, fontweight="bold")
    fig.text(0.07, 0.05, "SQL com CTE e funções de janela (SQLite) · Python · painel interativo",
             fontsize=10, color=grafite)
    fig.savefig(PASTA / "linkedin-imagem.png", dpi=150, facecolor=fig.get_facecolor())
    plt.close(fig)


def main():
    GRAFICOS.mkdir(exist_ok=True)
    baixar_tudo()
    con = carregar_banco()
    r = rodar_consultas(con)
    con.close()

    grafico_ranking(r["01_ranking_modalidades"])
    grafico_divida(r["02_divida_1000"])
    grafico_linha(r["05_historico_mensal"])
    grafico_bancos(r["06_diferenca_entre_bancos"])

    t, conclusoes = calcular_numeros(r)
    t.update(numeros_estatistica(r["05_historico_mensal"]))
    conclusoes.append(
        f"Teste estatístico (permutação em Python, {t['est_sorteios']} sorteios): a taxa média "
        f"do rotativo foi {t['est_rot_media_antes_am']}% ao mês em 2023 e "
        f"{t['est_rot_media_depois_am']}% de {t['est_rot_janela_depois']} "
        f"({t['est_rot_dif_pp']} ponto percentual; intervalo de 95% por bootstrap em blocos de "
        f"3 meses: {t['est_rot_ic_baixo']} a {t['est_rot_ic_alto']}). Se os meses fossem embaralhados ao acaso "
        f"entre os dois períodos, uma diferença desse tamanho ou maior apareceria com chance "
        f"{t['est_rot_p']}, então os dados não mostram queda da taxa depois do teto. No cheque "
        f"especial, de {t['est_cheque_media_antes_am']}% ao mês em 2019 para "
        f"{t['est_cheque_media_depois_am']}% em 2021 (intervalo de {t['est_cheque_ic_baixo']} a "
        f"{t['est_cheque_ic_alto']} ponto percentual), a chance foi {t['est_cheque_p']}. Meses "
        f"vizinhos se parecem, por isso o valor é aproximado.")
    # os 3 números do cartão deste projeto no portfólio, cada um entendido sozinho
    destaques = [
        {"numero": f"{t['mais_cara_aa']}%",
         "texto": f"ao ano: taxa média do rotativo do cartão em {t['mes_referencia']}"},
        {"numero": t["divida_rotativo"],
         "texto": "viram R$ 1.000 em 12 meses na taxa do rotativo, sem o teto da lei"},
        {"numero": f"{t['rot_var_recente_pct']}%",
         "texto": "na taxa média do rotativo nos últimos 12 meses contra 2023, após o teto"},
    ]
    (RESULTADOS / "numeros.json").write_text(
        json.dumps({"texto": t, "conclusoes": conclusoes, "destaques": destaques},
                   ensure_ascii=False, indent=2),
        encoding="utf-8")
    (RESULTADOS / "conclusoes.md").write_text(
        "\n".join(f"{i}. {c}" for i, c in enumerate(conclusoes, start=1)) + "\n",
        encoding="utf-8")
    gerar_painel(t, r)
    imagem_linkedin(r["01_ranking_modalidades"], t)

    print("\nConclusões")
    for i, c in enumerate(conclusoes, start=1):
        print(f"  {i}. {c}")
    print("\nPronto: graficos/, resultados/, painel.html e linkedin-imagem.png atualizados.")


if __name__ == "__main__":
    main()
