"""Confere os dados publicados, o código da correção e os números dos textos.

    pip install pytest
    python -m pytest testes

Não usa rede nem o microdado: roda com o que está no repositório.
"""
import gzip
import importlib
import re
import sys
from pathlib import Path

import pandas as pd
import pytest

RAIZ = Path(__file__).resolve().parents[1]
sys.path.insert(0, str(RAIZ / "analise" / "src"))
baixa = importlib.import_module("08_baixa_cps_census")
correcao = importlib.import_module("09_correcao_salario")


# O passo 2 refeito com os dados públicos cobre 321 ocupações, e não as 330 do arquivo publicado.
# Os textos citam os números do arquivo publicado (docs/REPRODUCAO.md, "Diferenças esperadas").
doses_publicadas = pytest.mark.skipif(
    len(correcao.comum.carrega_doses()) != 330,
    reason="o passo 2 regravou dados/doses_por_ocupacao.csv; volte com: git checkout -- dados analise",
)


def le(caminho):
    return (RAIZ / caminho).read_text(encoding="utf-8")


def numeros(texto):
    """Os números de uma célula de tabela, com vírgula ou ponto decimal e qualquer sinal de menos."""
    texto = texto.replace("−", "-").replace(",", ".")
    return [float(x) for x in re.findall(r"[+-]?\d+(?:\.\d+)?", texto)]


# ---------------------------------------------------------------- dados
def test_nenhuma_celula_com_menos_de_cinco_entrevistados():
    p = pd.read_csv(RAIZ / "dados" / "panel.csv")
    for valor, contagem in [("real_weekly_earnings", "n_earnings_obs"),
                            ("unemployment_rate", "total_labor_force")]:
        assert p[contagem].min() >= 5
        assert p.loc[p[contagem].isna(), valor].isna().all()


def test_emprego_so_das_ocupacoes_do_painel():
    painel = set(pd.read_csv(RAIZ / "dados" / "panel.csv", usecols=["OCC"])["OCC"])
    e = pd.read_csv(RAIZ / "dados" / "emp_pretreat_por_ocupacao.csv")
    assert set(e["OCC"]) <= painel


# ---------------------------------------------------------------- código da correção
def test_leitura_do_arquivo_do_census():
    def linha(**campos):
        s = [" "] * 1000
        for nome, valor in campos.items():
            i, f = baixa.POSICOES[nome]
            s[i - 1:f] = str(valor).rjust(f - i + 1)
        return "".join(s)

    ok = dict(HRMONTH=4, HRYEAR4=2023, HRINTSTA=1, HRMIS=4, PRTAGE=30, PRPERTYP=2, PEMLR=1,
              PRERELG=1, PRERNWA=288461, PWORWGT=15000000, PEIO1OCD=1010)
    texto = "\n".join([linha(**ok), linha(**{**ok, "PRTAGE": 15}), linha(**{**ok, "PEMLR": 3}),
                       linha(**{**ok, "PRERNWA": -1})])
    d = baixa.le(gzip.compress(texto.encode("latin-1")))
    assert len(d) == 1
    assert d.iloc[0]["PRERNWA"] == 2884.61
    assert d.iloc[0]["PWORWGT"] == 1500
    assert d.iloc[0]["PEIO1OCD"] == 1010


def test_quantil_ponderado():
    assert correcao.quantil_ponderado([30, 10, 20], [1, 1, 1], 0.5) == 20
    assert correcao.quantil_ponderado([30, 10, 20], [8, 1, 1], 0.5) == 30


def test_codigos_antigos_so_mudam_ate_2019():
    ponte = pd.DataFrame({"occ_2010": [1020], "occ_2018": [1021]})
    occ = correcao.harmoniza(pd.Series([1020, 1020, 50]), pd.Series([2019, 2020, 2019]), ponte)
    assert list(occ) == [1021, 1020, 50]


def test_medidas_limitam_so_o_topo():
    d = pd.DataFrame({"OCC": 1, "t": 1, "PRERNWA": [500.0] * 9 + [9000.0], "PWORWGT": 1.0,
                      "deflator": 0.5})
    m = correcao.constroi_medidas(d)
    assert m["cru"].max() == 4500
    assert m["teto"].max() == pytest.approx(correcao.TETO * 0.5)
    assert m["p90"].max() == 250
    a = correcao.agrega(m)
    assert a.loc[0, "mediana"] == 250 and a.loc[0, "n"] == 10


# ---------------------------------------------------------------- números dos textos
ROTULOS = {  # começo da linha em docs/CORRECAO.md: começo da linha na tabela gerada
    "o mesmo método, com os dados desta correção": "(1)",
    "limitado ao percentil 90 de cada mês": "(5)",
    "limitado a US$ 2.884,61 em todos os meses": "(2)",
    "mediana da ocupação": "(4)",
}


def test_linha_do_relatorio_na_correcao():
    """A primeira linha da tabela sai da Tabela 1 do relatório: coeficiente e erro-padrão."""
    linha = next(l for l in le("docs/CORRECAO.md").splitlines() if l.startswith("| como no relatório"))
    tabela_1 = [(66.4, 12.5), (-102.8, 35.2), (-53.3, 18.5)]
    for celula, (coef, ep) in zip(linha.split("|")[2:5], tabela_1):
        assert numeros(celula) == [round(coef), round(coef - 1.96 * ep), round(coef + 1.96 * ep)]


@doses_publicadas
@pytest.mark.parametrize("no_texto, na_tabela", ROTULOS.items())
def test_correcao_bate_com_a_tabela_gerada(no_texto, na_tabela):
    texto = next(ln for ln in le("docs/CORRECAO.md").splitlines() if ln.startswith(f"| {no_texto} "))
    tabela = next(ln for ln in le("analise/output/tables/tab_correcao_salario.md").splitlines()
                  if ln.startswith(f"| {na_tabela} "))
    a, b = numeros("|".join(texto.split("|")[2:])), numeros("|".join(tabela.split("|")[2:]))
    assert len(a) == len(b) == 9
    for x, y in zip(a, b):
        assert abs(x - y) <= 0.5 + 1e-9, (x, y)


@doses_publicadas
def test_reproducao_bate_com_a_tabela_21():
    """A coluna "Painel público" da tabela de diferenças esperadas."""
    tab = le("analise/output/tables/tab21_especificacao_dinamica_US_pooled.md")
    salario = tab.split("**Efeito médio pós-tratamento")[1].splitlines()
    texto = le("docs/REPRODUCAO.md")
    for nome, chave in [("Uso", "| Uso"), ("Automação", "| Automação"), ("Interação", "| Interação")]:
        gerado = numeros(next(ln for ln in salario if ln.startswith(chave)).split("|")[2])[0]
        escrito = numeros(re.search(rf"^\| {nome} \|.*$", texto, re.M).group().split("|")[3])[0]
        assert gerado == escrito


@doses_publicadas
def test_correlacao_do_readme():
    comum = correcao.comum
    painel = pd.read_csv(comum.PAINEL_CSV, usecols=["OCC"])["OCC"].unique()
    d = comum.carrega_doses()
    no_mapa = d[d["OCC"].isin(painel)]
    assert (len(d), len(no_mapa)) == (330, 321)
    assert round(d["usage_z"].corr(d["automation_z"]), 2) == -0.04
    assert round(no_mapa["usage_z"].corr(no_mapa["automation_z"]), 2) == -0.03
