# IA generativa e o mercado de trabalho americano

> **In English.** Does generative AI change wages and unemployment across US occupations? I separate how much AI use matches each occupation's tasks from how much of that use automates the task instead of helping the person. The two are almost independent across occupations (correlation −0.03). I find no effect on unemployment, though this design would miss effects below roughly 0.5 to 0.6 percentage points per standard deviation. My original report found a wage effect, and it does not hold: it came from a change in how the survey records top salaries. [The correction](docs/CORRECAO.md), in Portuguese, comes with code that rebuilds it from public Census files. AI use comes from conversations with Claude classified by task, so it does not show who was using it.

Código e dados da Iniciação Científica (PIBIC/Insper, 2026) de Kauã Victor Dias dos Santos.

O trabalho pergunta como a IA generativa afeta o salário e o desemprego das ocupações nos
Estados Unidos. Ele separa duas coisas: **quanto** do uso de IA corresponde às tarefas de cada
ocupação, por trabalhador, e que parte desse uso **automatiza** a tarefa, em vez de auxiliar quem a faz.

O uso vem de conversas com o Claude, classificadas por tarefa. A fonte não mostra a profissão de quem
conversou. Um estudante que pede ajuda com uma regressão, por exemplo, pode contar como uso nas
tarefas de economista.

![Mapa de 321 ocupações: quanto uso de IA corresponde às tarefas de cada uma e que parte dele automatiza a tarefa](analise/output/figures/fig_mapa_ocupacoes.png)

As tarefas de economistas e de programadores concentram muito uso, mas de tipos diferentes: cerca de
30% do uso nas tarefas de economista é automação, contra 60% nas de programador. Cada ponto é uma ocupação,
e os maiores empregam mais gente. As linhas tracejadas marcam as medianas.

## Resultados

- **Medida:** uso e automação são quase independentes entre as ocupações (correlação de −0,03 nas 321 do mapa;
  o relatório traz −0,04, que inclui outras nove, sem dados no painel).
- **Desemprego:** não encontrei efeito. Este desenho só enxergaria efeitos a partir de cerca de 0,5 a 0,6
  ponto percentual por desvio-padrão, e a taxa não mostra quem tenta o primeiro emprego e não consegue.
- **Salário:** o efeito que o relatório mostra não se sustenta. Ele vem de uma mudança no
  registro dos salários mais altos na pesquisa americana. Com o mesmo registro em todos os meses, o efeito do uso cai de
  +66 para +10 dólares por semana, e o da automação, de −103 para −2. Nessa medida, nenhum dos dois se distingue de zero.
  Na mediana da ocupação, sobra um ganho pequeno para o uso, no limite da significância.
  [Ver a correção](docs/CORRECAO.md).

O [relatório](docs/relatorio.pdf) foi entregue antes da correção. O texto dele não mudou, e a primeira página avisa.

As tabelas e figuras de salário em `analise/output/` seguem o método do relatório, sem a correção, menos as que têm
`correcao_salario` no nome. Todas, também as de desemprego, diferem um pouco das dele, porque os
grupos com menos de cinco entrevistados ficaram em branco.

## Como rodar

```bash
pip install -r requirements.txt
python analise/src/04_especificacao.py
```

Esse script refaz as Tabelas 1 e 2 e as Figuras 2 e 4 do relatório, com o painel público, em cerca de um
minuto e sem baixar nada. A correção do salário
baixa antes o microdado público do Census:

```bash
python analise/src/08_baixa_cps_census.py
python analise/src/09_correcao_salario.py
```

Os outros scripts estão em [Como reproduzir](docs/REPRODUCAO.md). Para conferir os dados e os números dos textos:
`pip install pytest` e `python -m pytest testes`.

## O que tem aqui

| Pasta | Conteúdo |
|---|---|
| [`analise/src/`](analise/src) | nove scripts em Python e um módulo comum |
| [`analise/output/`](analise/output) | tabelas e figuras do relatório, a correção do salário e o mapa acima |
| [`dados/`](dados) | painel por ocupação e mês (2010 a 2026) e métricas de uso de IA |
| [`testes/`](testes) | conferência dos dados, do código da correção e dos números dos textos |
| [`docs/`](docs) | [relatório](docs/relatorio.pdf), [correção](docs/CORRECAO.md), [reprodução](docs/REPRODUCAO.md) e [construção da métrica](docs/METRICA-AEI.md) |

## Fontes e licença

- **Emprego e salário:** Sarah Flood, Miriam King, Renae Rodgers, Steven Ruggles, J. Robert Warren, Daniel Backman,
  Etienne Breton, Grace Cooper, Julia A. Rivera Drew, Stephanie Richards, David Van Riper, and Kari C.W. Williams.
  IPUMS CPS: Version 13.0 [dataset]. Minneapolis, MN: IPUMS, 2025. https://doi.org/10.18128/D030.V13.0. Dados a partir da Current Population Survey do
  U.S. Census Bureau e do Bureau of Labor Statistics. O IPUMS não permite redistribuir o microdado. Aqui há
  só médias por ocupação e mês, e as células com menos de cinco entrevistados estão em branco. A correção do salário
  usa os [arquivos públicos do Census](https://www.census.gov/data/datasets/time-series/demo/cps/cps-basic.html), que o passo 8 baixa.
- **Uso de IA:** [Anthropic Economic Index](https://huggingface.co/datasets/Anthropic/EconomicIndex), licença MIT.
- **Tarefas:** this project includes information from the [O*NET Database](https://www.onetcenter.org/database.html)
  by the U.S. Department of Labor, Employment and Training Administration (USDOL/ETA). Used under the
  [CC BY 4.0](https://creativecommons.org/licenses/by/4.0/) license. O*NET® is a trademark of USDOL/ETA. Kauã Victor
  Dias dos Santos has modified this information. USDOL/ETA has not approved, endorsed, or tested these modifications.

O código tem licença [MIT](LICENSE). Os dados seguem as regras de cada fonte.
