# Tabela 02 — Média dos coeficientes posteriores a nov/2022 por quarto (vs. Q1)

> **Salário sem a correção.** Os efeitos no salário seguem o método do relatório e
> não se sustentam: vêm de uma mudança no registro dos salários mais altos no CPS.
> Ver [`docs/CORRECAO.md`](../../../docs/CORRECAO.md).

Quartos cortados por: intensidade do uso

Ocupações: 322 | células: 54794

| Quarto | Desemprego (pontos de taxa) [IC 95%] | Salário (US$/sem) [IC 95%] |
|---|---:|---:|
| Q2 | +0.0010 [-0.0056; +0.0076] | +102.90 [+3.08; +202.73] |
| Q3 | +0.0024 [-0.0033; +0.0082] | +178.59 [+52.98; +304.19] |
| Q4 | +0.0026 [-0.0076; +0.0129] | +170.23 [+102.99; +237.47] |
| Q4 − Q3 | +0.0002 (e.p. 0.0052) | -8.35 (e.p. 70.51) |

Leitura: a resposta que cresce com a métrica sustenta a especificação contínua
da seção 3.2; a ausência disso indicaria não-linearidade que a forma contínua
mascararia. A linha Q4 − Q3 é o teste do achatamento no topo: indistinguível de
zero significa que a resposta cresce e satura, em vez de crescer sem parar.

## Diagnóstico de pré-tendência da série Q4 (k = −25..−2)

Veredito de pré-teste não vai sozinho: com 24 coeficientes bem estimados o Wald
rejeita desvios economicamente irrelevantes, então quem decide são a escala das
violações e a direção da inclinação. Inclinação que corre contra o efeito
posterior não pode fabricá-lo, porque extrapolá-la preveria o oposto.

| Desfecho | Wald 24m (p) | Violação média | Efeito posterior | razão ef/viol | Inclinação (p) |
|---|---:|---:|---:|---:|---:|
| Desemprego (pontos de taxa) | 0.000299 | 0.0072 | +0.0026 | 0.37 | +0.00017 (0.44) |
| Salário (US$/sem) | 0.000169 | 75.0099 | +170.2310 | 2.27 | -2.14989 (0.00019) |

Razão abaixo de 1 significa que as oscilações anteriores ao evento são maiores
que o efeito que se quer medir: ali o desfecho não é testado por este desenho, o
que é conclusão diferente de não haver efeito.
