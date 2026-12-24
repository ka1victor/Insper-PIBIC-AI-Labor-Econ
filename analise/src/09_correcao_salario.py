"""Passo 9 — A correção do salário: a mesma regressão, com o registro igual em todos os meses.

O PROBLEMA. Até março de 2023, todo salário acima de US$ 2.884,61 por semana aparecia no CPS como
US$ 2.884,61. A partir de abril de 2023, os 3% mais altos passaram a aparecer com a média deles. A
mudança começou nos entrevistados no 4º mês da amostra e chegou a todos em abril de 2024 (Census,
2023 Current Population Survey User Note). O relatório usa o salário médio da ocupação, e o salto
entrou inteiro nas ocupações com muita gente no topo.

O TESTE. A especificação do relatório (passo 4: uso, automação e o produto, cada um com as dummies
de mês, efeito fixo de ocupação e de mês, peso igual ao tamanho da célula, erro-padrão agrupado por
ocupação) é estimada com o salário como veio e com quatro medidas que a mudança não afeta, ou afeta
pouco:

  (1) salário como veio, que refaz o resultado do relatório;
  (2) limitado a US$ 2.884,61 em todos os meses, o menor teto do período;
  (3) o mesmo, em log;
  (4) mediana da ocupação no mês, que não muda onde menos da metade ganha acima do teto;
  (5) limitado ao percentil 90 de cada mês, que acompanha a inflação e fica abaixo dos dois tetos.

O limite fixo da (2) corta, a cada ano, uma fatia maior das ocupações bem pagas, porque os salários
sobem com a inflação. Por isso a (5) é a medida principal.

O período é de jan/2015 a jun/2026, nas mesmas 321 ocupações do relatório. A série do relatório
começa em 2010, e por isso a linha (1) não é idêntica a ele: difere em menos de US$ 1.

Entrada: dados/cps-census/ (passo 8), dados/doses_por_ocupacao.csv, dados/panel.csv (só a lista de
ocupações), dados/cpi_u_mensal.csv e dados/crosswalks/occ_2010_para_2018.csv.
Saída:   tables/tab_correcao_salario.md e figures/fig_correcao_salario.png.
Uso:     python analise/src/09_correcao_salario.py
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd
import pyfixest as pf

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum

MICRO = comum.DADOS / "cps-census"
MESES_ESPERADOS = 137           # jan/2015 a jun/2026, menos out/2025, que não teve coleta
TETO = 2884.61                  # teto do CPS até mar/2023, em dólares da época
EVENTO = 2022 * 12 + 10         # nov/2022, em ano * 12 + mês - 1
MUDA_PARTE = 2023 * 12 + 3      # abr/2023: só quem está no 4º mês da amostra
MUDA_TODOS = 2024 * 12 + 3      # abr/2024: todos

TERMOS = [("usage_z", "Uso"), ("automation_z", "Automação"), ("ua_z", "Interação")]
MEDIDAS = [("cru", "(1) como veio, sem correção", 1),
           ("teto", "(2) limitado a US$ 2.884,61 em todos os meses", 1),
           ("log_teto", "(3) limitado a US$ 2.884,61, em log", 3),
           ("mediana", "(4) mediana da ocupação", 1),
           ("p90", "(5) limitado ao percentil 90 de cada mês", 1)]
TRECHOS = {"tudo": (0, 10_000),
           "nov/22 a mar/23": (0, MUDA_PARTE - EVENTO - 1),
           "abr/23 a mar/24": (MUDA_PARTE - EVENTO, MUDA_TODOS - EVENTO - 1),
           "abr/24 em diante": (MUDA_TODOS - EVENTO, 10_000)}


def quantil_ponderado(x, w, q):
    """O menor valor de x em que o peso acumulado chega à fração q do total."""
    x, w = np.asarray(x, float), np.asarray(w, float)
    o = np.argsort(x, kind="stable")
    return float(x[o][np.searchsorted(np.cumsum(w[o]), q * w.sum())])


def harmoniza(occ, ano, ponte):
    """Leva o código de ocupação de 2015 a 2019 (Census 2010) para o de 2020 em diante."""
    novo = occ.map(dict(zip(ponte["occ_2010"], ponte["occ_2018"])))
    return occ.where((ano >= 2020) | novo.isna(), novo).astype(int)


def carrega_micro():
    arquivos = sorted(MICRO.glob("cps_*.csv.gz"))
    if len(arquivos) != MESES_ESPERADOS:
        raise SystemExit(f"há {len(arquivos)} de {MESES_ESPERADOS} meses em {MICRO}. "
                         "Rode antes: python analise/src/08_baixa_cps_census.py")
    d = pd.concat([pd.read_csv(a) for a in arquivos], ignore_index=True)
    d["t"] = d["HRYEAR4"] * 12 + d["HRMONTH"] - 1
    cpi = pd.read_csv(comum.DADOS / "cpi_u_mensal.csv")
    d = d.merge(cpi.rename(columns={"ano": "HRYEAR4", "mes": "HRMONTH"}), how="left",
                on=["HRYEAR4", "HRMONTH"])
    assert d["deflator"].notna().all(), "há mês sem deflator"
    ponte = pd.read_csv(comum.DADOS / "crosswalks" / "occ_2010_para_2018.csv")
    d["OCC"] = harmoniza(d["PEIO1OCD"], d["HRYEAR4"], ponte)
    return d


def constroi_medidas(d):
    """As medidas de salário por pessoa, em dólares de janeiro de 2010."""
    d = d.copy()
    corte = {t: quantil_ponderado(g["PRERNWA"], g["PWORWGT"], 0.90) for t, g in d.groupby("t")}
    d["corte_p90"] = d["t"].map(corte)
    assert (d["corte_p90"] < TETO).all(), "o percentil 90 de algum mês passou do teto antigo"
    d["cru"] = d["PRERNWA"] * d["deflator"]
    d["teto"] = np.minimum(d["PRERNWA"], TETO) * d["deflator"]
    d["log_teto"] = np.log(d["teto"].where(d["teto"] > 0))
    d["p90"] = np.minimum(d["PRERNWA"], d["corte_p90"]) * d["deflator"]
    return d


def agrega(d):
    """Médias ponderadas (e a mediana) por ocupação e mês. `n` é o número de entrevistados."""
    chave = ["OCC", "t"]
    celulas = d.groupby(chave).size().rename("n").to_frame()
    for c in ("cru", "teto", "log_teto", "p90"):
        v = d[d[c].notna()]
        soma = (v[c] * v["PWORWGT"]).groupby([v["OCC"], v["t"]]).sum()
        celulas[c] = soma / v.groupby(chave)["PWORWGT"].sum()
    s = d.sort_values(chave + ["cru"])
    peso = s.groupby(chave)["PWORWGT"]
    metade = s[peso.cumsum() >= 0.5 * peso.transform("sum")]
    celulas["mediana"] = metade.groupby(chave)["cru"].first()
    celulas = celulas.reset_index()
    celulas["yearmonth_idx"] = celulas["t"]
    celulas["rel_time"] = celulas["t"] - EVENTO
    return celulas


def estima(y, painel):
    """Efeito médio por termo e trecho, e a série mensal de cada termo."""
    sub = painel.dropna(subset=[y])
    formula = " + ".join(f"i(rel_time, {t}, ref={comum.EVENT_REF})" for t, _ in TERMOS)
    m = pf.feols(f"{y} ~ {formula} | OCC + yearmonth_idx", data=sub, weights="n",
                 vcov={"CRV1": "OCC"})
    efeito, serie = {}, {}
    for termo, _ in TERMOS:
        k = {i: comum.extrai_k(nm) for i, nm in enumerate(m.coef().index)
             if nm.endswith(f":{termo}")}
        for trecho, (de, ate) in TRECHOS.items():
            ix = [i for i, v in k.items() if de <= v <= ate]
            b, ep = comum.combinacao(m, [(i, 1 / len(ix)) for i in ix])
            efeito[termo, trecho] = (b, b - 1.96 * ep, b + 1.96 * ep)
        serie[termo] = comum.es_coefs(m, f":{termo}")
    return efeito, serie


def quem_esta_no_teto(d):
    """Salário médio registrado de quem ganha US$ 2.884,61 ou mais, nos dois grupos da amostra."""
    x = d[(d["PRERNWA"] >= TETO - 0.005) & d["t"].between(MUDA_PARTE - 2, MUDA_TODOS + 1)]
    soma = (x["PRERNWA"] * x["PWORWGT"]).groupby([x["t"], x["HRMIS"]]).sum()
    g = x.groupby(["t", "HRMIS"])
    media = (soma / g["PWORWGT"].sum()).unstack()
    assert g.size().min() >= 5
    return media


def num(v, casas=1):
    return f"{v:+,.{casas}f}".replace(",", "_").replace(".", ",").replace("_", ".").replace("-", "−")


def intervalo(e, casas=1):
    return f"{num(e[0], casas)} [{num(e[1], casas)}; {num(e[2], casas)}]"


def tabela(res, teto, n_ocup, n_cel):
    cab = "| " + " | ".join(r for _, r in TERMOS) + " |"
    milhar = f"{n_cel:,}".replace(",", ".")
    L = ["# Correção do salário", "",
         "A especificação do relatório, com o salário medido de cinco formas. Efeito de um "
         "desvio-padrão, na média dos meses depois do ChatGPT, com intervalo de confiança de 95%, em "
         "dólares de janeiro de 2010 por semana. A linha (3) está em log: 0,010 é cerca de 1%.", "",
         "Período: jan/2015 a jun/2026. "
         f"Ocupações: {n_ocup}. Células de ocupação e mês: {milhar}.", "",
         "## Efeito médio", "", "| Salário " + cab, "|---|---:|---:|---:|"]
    for y, rotulo, casas in MEDIDAS:
        L.append(f"| {rotulo} | " + " | ".join(
            intervalo(res[y][0][t, "tudo"], casas) for t, _ in TERMOS) + " |")
    L += ["", "## Efeito por período", "",
          "A mudança no registro entrou em abril de 2023 em metade da amostra, e em abril de 2024 em "
          "toda. O efeito sem correção cresce nas duas datas.", "",
          "| Salário | Termo | nov/22 a mar/23 | abr/23 a mar/24 | abr/24 em diante |",
          "|---|---|---:|---:|---:|"]
    for y, rotulo, casas in MEDIDAS:
        for t, nome in TERMOS:
            L.append(f"| {rotulo} | {nome} | " + " | ".join(
                intervalo(res[y][0][t, k], casas) for k in list(TRECHOS)[1:]) + " |")
    L += ["", "## A mudança no registro", "",
          "Salário semanal médio registrado de quem ganha US$ 2.884,61 ou mais, em dólares da época, "
          "por grupo da amostra. Só quem está no 4º ou no 8º mês responde à pergunta de salário.", "",
          "| Mês | 4º mês da amostra | 8º mês da amostra |", "|---|---:|---:|"]
    for t, linha in teto.iterrows():
        L.append(f"| {t % 12 + 1:02d}/{t // 12} | {num(linha[4], 2)[1:]} | {num(linha[8], 2)[1:]} |")
    return "\n".join(L) + "\n"


def figura(res, destino):
    plt.rcParams.update({"font.size": 10.5, "font.family": ["Arial", "DejaVu Sans"]})
    fig, eixos = plt.subplots(1, 2, figsize=(8.4, 3.9), sharey=True, layout="constrained")
    for ax, (termo, nome) in zip(eixos, TERMOS[:2]):
        ax.axhline(0, color="#8C8C8C", lw=0.8)
        for y, cor, rotulo in [("cru", "#8C8C8C", "sem correção"),
                               ("p90", "#BB3E2A", "corrigido (limitado ao percentil 90)")]:
            s = res[y][1][termo]
            s = s[s["k"] >= -36]
            datas = [comum.k_para_data(k) for k in s["k"]]
            ax.fill_between(datas, s["est"] - 1.96 * s["se"], s["est"] + 1.96 * s["se"],
                            color=cor, alpha=0.2, lw=0)
            ax.plot(datas, s["est"], color=cor, lw=1.7, label=rotulo)
        ax.axvline(pd.Timestamp("2022-11-01"), color="#262626", lw=1)
        for data in ("2023-04-01", "2024-04-01"):
            ax.axvline(pd.Timestamp(data), color="#262626", lw=0.9, ls=(0, (3, 2.5)))
        ax.set_title(nome, loc="left", weight="bold", fontsize=11.5)
        ax.spines[["top", "right"]].set_visible(False)
        ax.yaxis.set_major_formatter(lambda v, _: "0" if v == 0 else f"{v:+.0f}".replace("-", "−"))
    eixos[0].set_ylabel("Efeito no salário (US$ por semana)")
    fig.legend(*eixos[0].get_legend_handles_labels(), loc="outside upper center", ncols=2,
               frameon=False)
    fig.savefig(destino, dpi=200, facecolor="white")
    plt.close(fig)


def main():
    d = constroi_medidas(carrega_micro())
    print(f"[9] {len(d):,} salários em {d['t'].nunique()} meses")
    doses = comum.carrega_doses()
    doses["ua_z"] = doses["usage_z"] * doses["automation_z"]
    do_painel = pd.read_csv(comum.PAINEL_CSV, usecols=["OCC"])["OCC"].unique()
    painel = agrega(d).merge(doses[doses["OCC"].isin(do_painel)], on="OCC")
    res = {}
    for y, rotulo, casas in MEDIDAS:
        res[y] = estima(y, painel)
        print(f"[9] {rotulo}: " + "; ".join(
            f"{nome} {intervalo(res[y][0][t, 'tudo'], casas)}" for t, nome in TERMOS), flush=True)
    destino = comum.TAB_DIR / "tab_correcao_salario.md"
    destino.write_text(tabela(res, quem_esta_no_teto(d), painel["OCC"].nunique(), len(painel)),
                       encoding="utf-8", newline="\n")
    figura(res, comum.FIG_DIR / "fig_correcao_salario.png")
    print(f"[9] {destino.name} e fig_correcao_salario.png")


if __name__ == "__main__":
    main()
