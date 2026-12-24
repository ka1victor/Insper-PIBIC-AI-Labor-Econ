"""Passo 7: o mapa das ocupações que abre o README. Não aparece no relatório.

Cada ponto é uma das 321 ocupações da regressão. No eixo horizontal, quanto uso de IA
corresponde às tarefas dela, por trabalhador; no vertical, a fração desse uso que automatiza a tarefa. O tamanho do ponto cresce com o
emprego de 2019 a 2022.

Saída: figures/fig_mapa_ocupacoes.png
"""
import sys
from pathlib import Path

import matplotlib
matplotlib.use("Agg")
import matplotlib.pyplot as plt
import numpy as np
import pandas as pd

sys.path.insert(0, str(Path(__file__).resolve().parent))
import comum

DESTAQUE, ESCURO, CLARO, TINTA = "#BB3E2A", "#595959", "#BDBDBD", "#262626"
ROTULOS = {  # código da ocupação: nome, deslocamento do texto em pontos, alinhamento
    5820: ("Digitadores", (8, 4), "left"),
    5740: ("Secretárias", (8, 4), "left"),
    1010: ("Programadores", (8, 5), "left"),
    4720: ("Caixas", (8, 5), "left"),
    5240: ("Atendentes", (8, 5), "left"),
    4110: ("Garçons", (-8, 4), "right"),
    9130: ("Motoristas de caminhão", (4, -14), "left"),
    2100: ("Advogados e juízes", (8, 4), "left"),
    3255: ("Enfermeiros", (8, -12), "left"),
    3090: ("Médicos", (8, -10), "left"),
    2830: ("Editores", (8, 4), "left"),
    1800: ("Economistas", (-8, -4), "right"),
    1360: ("Engenheiros civis", (8, -4), "left"),
}


def dados():
    painel = pd.read_csv(comum.PAINEL_CSV, usecols=["OCC"])
    d = comum.carrega_doses()
    d = comum.repadroniza(d[d["OCC"].isin(painel["OCC"].unique())])
    fracao = f"automation_share_{comum.METRICA}"
    bruto = pd.read_csv(comum.DOSES_CSV, usecols=["OCC", fracao, "emp_pretreat_2019_2022"])
    d = d.merge(bruto, on="OCC")
    d["automatiza"] = 100 * d[fracao]
    return d


def main():
    d = dados()
    corte = d["automatiza"].median()
    plt.rcParams.update({"font.size": 11, "font.family": ["Arial", "DejaVu Sans"]})
    fig, ax = plt.subplots(figsize=(8, 4.8), layout="constrained")
    emp = d["emp_pretreat_2019_2022"]
    ax.scatter(d["usage_z"], d["automatiza"], s=6 + 130 * np.sqrt(emp / emp.max()),
               color=CLARO, alpha=0.5, linewidth=0)
    ax.axvline(d["usage_z"].median(), color="#8C8C8C", lw=0.8, ls=(0, (4, 4)))
    ax.axhline(corte, color="#8C8C8C", lw=0.8, ls=(0, (4, 4)))
    por_occ = d.set_index("OCC")
    for occ, (nome, desloca, lado) in ROTULOS.items():
        x, y = por_occ.loc[occ, ["usage_z", "automatiza"]]
        ax.scatter(x, y, s=60, color=DESTAQUE if y > corte else ESCURO, edgecolor="white", lw=1.2, zorder=3)
        ax.annotate(nome, (x, y), xytext=desloca, textcoords="offset points", ha=lado,
                    color=TINTA, weight="bold", fontsize=10.5, zorder=4)
        print(f"{nome:24s} uso {x:+.2f}  automatiza {y:.0f}%")
    canto = dict(transform=ax.transAxes, ha="right", fontsize=10.5, style="italic")
    ax.text(0.995, 0.98, "muito uso, mais automação", va="top", color=DESTAQUE, **canto)
    ax.text(0.995, 0.02, "muito uso, menos automação", va="bottom", color=ESCURO, **canto)
    ax.set_xlabel("Uso de IA nas tarefas da ocupação (por trabalhador, em desvios-padrão)")
    ax.set_ylabel("Uso que automatiza a tarefa (%)")
    ax.xaxis.set_major_formatter(lambda v, _: f"{v:.0f}".replace("-", "\u2212"))
    ax.set_xticks(range(-2, 3))
    ax.set_ylim(5, 95)
    ax.spines[["top", "right"]].set_visible(False)
    fig.savefig(comum.FIG_DIR / "fig_mapa_ocupacoes.png", dpi=200, facecolor="white")
    print(f"{len(d)} ocupações; correlação {d['usage_z'].corr(d['automation_z']):.3f}; "
          f"conferência fração x métrica {d['automatiza'].corr(d['automation_z']):.3f}")


if __name__ == "__main__":
    main()
