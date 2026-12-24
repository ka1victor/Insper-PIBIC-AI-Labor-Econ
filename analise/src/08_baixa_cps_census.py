"""Passo 8 — Baixa do Census o microdado do CPS que a correção do salário usa.

O relatório usou o CPS pelo IPUMS, que não permite redistribuir o microdado. O Census publica
os mesmos arquivos mensais, abertos e sem cadastro, e é deles que a correção parte. Este passo
os baixa, de jan/2015 a jun/2026, e guarda só as seis colunas necessárias e só quem respondeu à
pergunta de salário.

São cerca de 140 arquivos, um por mês. Os meses já baixados não são baixados de novo, então dá
para interromper e continuar. Out/2025 não existe: a pesquisa não foi a campo, porque o governo
federal americano estava paralisado.

As posições das colunas são as dos dicionários do Census e não mudam entre 2015 e 2026. Os nomes
mudam depois de 2020 (PEIO1OCD vira PTIO1OCD, e PRERNWA vira PTERNWA).

Saída: dados/cps-census/cps_AAAA_MM.csv.gz (fora do git).
Uso:   python analise/src/08_baixa_cps_census.py
"""
import gzip
import io
import sys
import time
import urllib.error
import urllib.request
import zipfile
from concurrent.futures import ThreadPoolExecutor, as_completed
from pathlib import Path

import pandas as pd

DESTINO = Path(__file__).resolve().parents[2] / "dados" / "cps-census"
URL = "https://www2.census.gov/programs-surveys/cps/datasets/{a}/basic/{m}{aa:02d}pub.dat.gz"
MESES = ["jan", "feb", "mar", "apr", "may", "jun", "jul", "aug", "sep", "oct", "nov", "dec"]
PERIODO = [(a, m) for a in range(2015, 2027) for m in range(1, 13) if (a, m) <= (2026, 6)]
SEM_COLETA = {(2025, 10)}

# nome: (início, fim), contando de 1 e com o fim incluído, como nos dicionários
POSICOES = {
    "HRMONTH": (16, 17), "HRYEAR4": (18, 21), "HRINTSTA": (57, 58), "HRMIS": (63, 64),
    "PRTAGE": (122, 123), "PRPERTYP": (161, 162), "PEMLR": (180, 181), "PRERELG": (498, 499),
    "PRERNWA": (527, 534), "PWORWGT": (603, 612), "PEIO1OCD": (860, 863),
}
DECIMAIS = {"PRERNWA": 2, "PWORWGT": 4}     # casas decimais implícitas no arquivo
GUARDA = ["HRYEAR4", "HRMONTH", "HRMIS", "PEIO1OCD", "PRERNWA", "PWORWGT"]


def baixa(ano, mes, tentativas=4):
    """O arquivo do mês. O Census às vezes devolve uma página de erro com status 200, então
    a resposta só vale se começar como gzip ou zip."""
    gz = URL.format(a=ano, aa=ano % 100, m=MESES[mes - 1])
    erro = None
    for t in range(tentativas):
        for url in (gz, gz.replace(".dat.gz", ".zip")):
            try:
                with urllib.request.urlopen(url, timeout=120) as r:
                    bruto = r.read()
                if bruto[:2] in (b"\x1f\x8b", b"PK"):
                    return bruto
                erro = "a resposta não é um arquivo compactado"
            except (urllib.error.URLError, OSError) as e:
                erro = e
        time.sleep(2 ** (t + 1))
    raise RuntimeError(f"{ano}-{mes:02d}: {erro}")


def descompacta(bruto):
    if bruto[:2] == b"PK":      # parte dos .dat.gz do Census é, na verdade, zip
        with zipfile.ZipFile(io.BytesIO(bruto)) as z:
            nomes = [n for n in z.namelist() if not n.endswith("/")]
            if len(nomes) != 1:
                raise RuntimeError(f"zip com {len(nomes)} arquivos")
            return z.read(nomes[0])
    return gzip.decompress(bruto)


def le(bruto):
    """Adultos civis de 16 anos ou mais, ocupados, com resposta válida de salário."""
    d = pd.read_fwf(io.BytesIO(descompacta(bruto)), header=None, names=list(POSICOES),
                    colspecs=[(i - 1, f) for i, f in POSICOES.values()], encoding="latin-1")
    d = d.apply(pd.to_numeric, errors="coerce")
    for c, casas in DECIMAIS.items():
        d[c] = d[c] / 10 ** casas
    d = d[(d.HRINTSTA == 1) & (d.PRPERTYP == 2) & (d.PRTAGE >= 16) & d.PEMLR.isin([1, 2])
          & (d.PRERELG == 1) & (d.PRERNWA >= 0) & (d.PWORWGT > 0) & (d.PEIO1OCD > 0)]
    d = d[GUARDA]
    return d.astype({c: int for c in ("HRYEAR4", "HRMONTH", "HRMIS", "PEIO1OCD")})


def um_mes(ano, mes):
    alvo = DESTINO / f"cps_{ano}_{mes:02d}.csv.gz"
    if alvo.exists():
        return "já estava aqui"
    d = le(baixa(ano, mes))
    if set(zip(d.HRYEAR4, d.HRMONTH)) != {(ano, mes)}:
        raise RuntimeError(f"o arquivo de {ano}-{mes:02d} traz outro mês")
    parcial = alvo.with_suffix(".parcial")
    d.to_csv(parcial, index=False, compression="gzip")
    parcial.replace(alvo)       # só ganha o nome final depois de completo
    return f"{len(d):,} salários"


def main():
    DESTINO.mkdir(parents=True, exist_ok=True)
    alvos = [p for p in PERIODO if p not in SEM_COLETA]
    falhas = []
    with ThreadPoolExecutor(4) as ex:
        tarefas = {ex.submit(um_mes, a, m): (a, m) for a, m in alvos}
        for i, t in enumerate(as_completed(tarefas), 1):
            a, m = tarefas[t]
            try:
                print(f"[8] {i}/{len(alvos)}  {a}-{m:02d}: {t.result()}", flush=True)
            except Exception as e:
                falhas.append(f"{a}-{m:02d}")
                print(f"[8] {i}/{len(alvos)}  {a}-{m:02d}: FALHOU ({e})", flush=True)
    if falhas:
        sys.exit(f"[8] faltam {len(falhas)} meses: {', '.join(sorted(falhas))}. Rode de novo.")
    print(f"[8] {len(alvos)} meses em {DESTINO.name}/")


if __name__ == "__main__":
    main()
