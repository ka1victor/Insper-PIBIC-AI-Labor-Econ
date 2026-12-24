# Correção do resultado salarial

Até março de 2023, todo salário acima de US$ 2.884,61 por semana aparecia no microdado
público do CPS como US$ 2.884,61. A partir de abril de 2023, cinco meses depois do
ChatGPT, os 3% mais altos passaram a aparecer com o valor médio deles. A mudança começou
em parte da amostra e chegou a toda ela em abril de 2024
([nota do Census](https://www.census.gov/programs-surveys/cps/technical-documentation/user-notes/cps_2023_01.html)).

O salário médio das ocupações mais bem pagas subiu nos dados, mesmo sem um aumento de
verdade. As tarefas dessas ocupações tendem a concentrar mais uso de IA, com menos
automação. Por isso, a mudança no registro apareceu como efeito da IA. A tabela traz o efeito de um desvio-padrão, em
dólares de janeiro de 2010 por semana, com intervalo de confiança de 95%. A primeira linha usa os
dados de 2010 a 2026, e as outras, de 2015 a 2026:

| Salário | Uso | Automação | Interação |
|---|---:|---:|---:|
| como no relatório | +66 [+42; +91] | −103 [−172; −34] | −53 [−90; −17] |
| o mesmo método, com os dados desta correção | +66 [+42; +91] | −102 [−172; −33] | −53 [−90; −17] |
| limitado ao percentil 90 de cada mês | +10 [−4; +23] | −2 [−21; +17] | −4 [−19; +10] |
| limitado a US$ 2.884,61 em todos os meses | +7 [−8; +22] | +3 [−18; +24] | −2 [−18; +14] |
| mediana da ocupação | +20 [+0; +40] | −18 [−47; +11] | −18 [−41; +5] |

Com a mediana, sobra um ganho pequeno para o uso, no limite da significância. Para os
salários do topo, estes dados não separam o efeito da IA da mudança no registro.

![Efeito mensal do uso e da automação no salário, sem correção e com o salário limitado ao percentil 90 de cada mês. Sem correção, os dois efeitos crescem em abril de 2023 e em abril de 2024, quando o registro mudou. Com a correção, ficam perto de zero.](../analise/output/figures/fig_correcao_salario.png)

A linha cheia marca o ChatGPT, e as tracejadas, as duas datas da mudança no registro. O efeito sem
correção cresce nas duas. As faixas são intervalos de confiança de 95%.

## Como refazer

```bash
python analise/src/08_baixa_cps_census.py   # baixa o microdado do Census
python analise/src/09_correcao_salario.py   # refaz a tabela e a figura
```

O relatório usou o CPS pelo IPUMS, que não permite redistribuir o microdado. A correção usa os
mesmos arquivos, baixados direto do Census, que são públicos e não pedem cadastro. Ela começa em
2015, e o relatório, em 2010. Por isso a segunda linha da tabela difere do relatório em menos de um dólar.
Os números completos estão em
[`tab_correcao_salario.md`](../analise/output/tables/tab_correcao_salario.md).

**As outras tabelas e figuras de salário deste repositório seguem o método do relatório, sem a
correção.** O salário em `dados/panel.csv` também não está corrigido. Esses números diferem um pouco dos do relatório,
porque o painel público deixa em branco os grupos com menos de cinco entrevistados. Ver
[Como reproduzir](REPRODUCAO.md#diferenças-esperadas-ao-rodar).

## Outros erros do relatório

- O Resumo e outros trechos falam em "ocupações que mais usam" IA. A medida não mostra isso. Ela
  conta as conversas sobre as tarefas de cada ocupação, sem saber quem conversou. O certo é
  "ocupações cujas tarefas concentram mais uso". O relatório só explica isso na seção 3.1.3 e no Apêndice A.
- A seção 3.2.1 diz que o problema dos pesos negativos não se aplica ao nosso método. Ele
  se aplica: no coeficiente de uso, ocupações que somam 56% do emprego entram com peso
  negativo. O código dessa conta não está neste repositório.
- A Tabela 2 traz dois arredondamentos errados na janela de 24 meses antes da pandemia. No
  uso, 4,8× deveria ser 4,7×. Na interação, 13,6 deveria ser 13,5.
- Das 321 ocupações, 67 não têm dados antes de 2020, porque a pesquisa americana mudou a lista de
  ocupações naquele ano. Por isso, o teste da tendência de antes da pandemia usa menos ocupações.
