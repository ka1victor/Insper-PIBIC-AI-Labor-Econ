# Tabela 21 — a especificação dinâmica de três termos

> **Salário sem a correção.** Os efeitos no salário seguem o método do relatório e
> não se sustentam: vêm de uma mudança no registro dos salários mais altos no CPS.
> Ver [`docs/CORRECAO.md`](../../../docs/CORRECAO.md).

Uma única regressão por desfecho: u, a e u×a, cada um interagido com as dummies
de mês, com efeitos fixos de ocupação e de mês, WLS pelo tamanho da célula e
erros-padrão agrupados por ocupação.

Ocupações: 321 | células: 54717

## Salário (US$/sem)

Células: 40503 | ocupações: 318

**Colinearidade dos três regressores**, no peso que a WLS usa. A ortogonalidade
que justifica a troca de coordenadas é entre u e a; o produto u·a não é
ortogonal a a, e é o VIF que diz se isso atrapalha:

| par | correlação ponderada |
|---|---:|
| u × a | -0.049 |
| u × u·a | -0.023 |
| a × u·a | -0.615 |

| regressor | VIF |
|---|---:|
| u | 1.01 |
| a | 1.62 |
| u·a | 1.62 |

**Efeito médio pós-tratamento por termo** — média dos coeficientes de k ≥ 0,
com o erro-padrão da combinação linear (c'Vc, vcov agrupado):

| Termo | efeito médio pós | e.p. | n coefs |
|---|---:|---:|---:|
| Uso (*u*) | +68.4\*\*\* | (13.5) | 43 |
| Automação (*a*) | -103.4\*\* | (38.5) | 43 |
| Interação (*u·a*) | -52.9\*\* | (20.3) | 43 |

**Efeito mínimo detectável (MDE) por termo** — 2,8 × e.p., que é o menor
efeito verdadeiro que este desenho rejeitaria em 80% das amostras a 5% de
significância:

| Termo | e.p. | MDE (80% de potência) |
|---|---:|---:|
| Uso (*u*) | (13.5) | 37.8 |
| Automação (*a*) | (38.5) | 107.9 |
| Interação (*u·a*) | (20.3) | 57.0 |

**Diagnóstico de pré-tendência por termo** — mesmo modelo e mesmos
coeficientes; muda só quais meses entram no teste:

| Termo | Janela | p (Wald) | \|pré\| médio | % indiv. sig. | efeito/violação |
|---|---|---:|---:|---:|---:|
| Uso (*u*) | 24m convencional (out/2020–set/2022) | 0.000131 | 16.98 | 46% | 4.03× |
| Uso (*u*) | 24m pré-pandemia (mar/2018–fev/2020) | 2.24e-05 | 13.78 | 17% | 4.96× |
| Uso (*u*) | 2022, pós-fase-aguda (dez/2021–set/2022) | 0.0171 | 12.19 | 30% | 5.61× |
| Automação (*a*) | 24m convencional (out/2020–set/2022) | 7.84e-06 | 16.39 | 12% | 6.31× |
| Automação (*a*) | 24m pré-pandemia (mar/2018–fev/2020) | 0.00414 | 21.12 | 4% | 4.90× |
| Automação (*a*) | 2022, pós-fase-aguda (dez/2021–set/2022) | 0.0297 | 11.03 | 10% | 9.37× |
| Interação (*u·a*) | 24m convencional (out/2020–set/2022) | 1.39e-05 | 13.04 | 25% | 4.05× |
| Interação (*u·a*) | 24m pré-pandemia (mar/2018–fev/2020) | 0.00885 | 11.51 | 4% | 4.59× |
| Interação (*u·a*) | 2022, pós-fase-aguda (dez/2021–set/2022) | 0.0125 | 11.27 | 20% | 4.69× |

**Efeito marginal da composição, por nível de uso** — ∂y/∂a = γ + δ·u,
com o erro-padrão da mesma combinação linear. Os níveis cobrem o intervalo
observado de u, de -2.33 a +2.60 d.p.:

| nível de uso | ∂y/∂a | e.p. |
|---|---:|---:|
| u = -2.33 d.p.  ← mínimo observado | +19.7 | (21.2) |
| u = -1.96 d.p.  ← cruzamento de sinal | -0.0 | (17.7) |
| u = -1.00 d.p. | -50.5\* | (22.1) |
| u = +0.00 d.p. | -103.4\*\* | (38.5) |
| u = +1.00 d.p. | -156.3\*\* | (57.5) |
| u = +2.00 d.p. | -209.1\*\* | (77.2) |
| u = +2.60 d.p.  ← máximo observado | -240.9\*\* | (89.1) |

O sinal de ∂y/∂a cruza zero em u = -1.96 d.p., que está **dentro** do
intervalo observado: 4 das 318 ocupações (1.3%) ficam abaixo desse ponto. Ali a estimativa já
não se separa de zero, de modo que o cruzamento é a reta saindo do suporte,
e não penalidade medida com o sinal invertido.

**A forma contínua contra o recorte por quartos** — o que o coeficiente por
d.p. prevê para o contraste entre os quartos extremos, dado o vão entre eles.
A estimativa sem reta do mesmo contraste está na `tab02`:

| dimensão | coef./d.p. | vão Q4−Q1 (d.p.) | previsão da reta |
|---|---:|---:|---:|
| Intensidade (*u*) | +68.4 | 2.53 | +173.1 |
| Composição (*a*) | -103.4 | 2.44 | -252.1 |

Figura: `fig21_es_tres_series_salarios_US_pooled.png`

## Desemprego (p.p. na taxa)

Células: 53301 | ocupações: 321

**Colinearidade dos três regressores**, no peso que a WLS usa. A ortogonalidade
que justifica a troca de coordenadas é entre u e a; o produto u·a não é
ortogonal a a, e é o VIF que diz se isso atrapalha:

| par | correlação ponderada |
|---|---:|
| u × a | -0.020 |
| u × u·a | -0.056 |
| a × u·a | -0.606 |

| regressor | VIF |
|---|---:|
| u | 1.01 |
| a | 1.59 |
| u·a | 1.59 |

**Efeito médio pós-tratamento por termo** — média dos coeficientes de k ≥ 0,
com o erro-padrão da combinação linear (c'Vc, vcov agrupado):

| Termo | efeito médio pós | e.p. | n coefs |
|---|---:|---:|---:|
| Uso (*u*) | +0.08 | (0.17) | 43 |
| Automação (*a*) | +0.30 | (0.21) | 43 |
| Interação (*u·a*) | +0.10 | (0.17) | 43 |

**Efeito mínimo detectável (MDE) por termo** — 2,8 × e.p., que é o menor
efeito verdadeiro que este desenho rejeitaria em 80% das amostras a 5% de
significância:

| Termo | e.p. | MDE (80% de potência) |
|---|---:|---:|
| Uso (*u*) | (0.17) | 0.47 |
| Automação (*a*) | (0.21) | 0.59 |
| Interação (*u·a*) | (0.17) | 0.49 |

**Diagnóstico de pré-tendência por termo** — mesmo modelo e mesmos
coeficientes; muda só quais meses entram no teste:

| Termo | Janela | p (Wald) | \|pré\| médio | % indiv. sig. | efeito/violação |
|---|---|---:|---:|---:|---:|
| Uso (*u*) | 24m convencional (out/2020–set/2022) | 0.0473 | 0.1955 | 8% | 0.39× |
| Uso (*u*) | 24m pré-pandemia (mar/2018–fev/2020) | 0.506 | 0.1273 | 0% | 0.59× |
| Uso (*u*) | 2022, pós-fase-aguda (dez/2021–set/2022) | 0.74 | 0.1266 | 0% | 0.60× |
| Automação (*a*) | 24m convencional (out/2020–set/2022) | 0.0204 | 0.6314 | 54% | 0.48× |
| Automação (*a*) | 24m pré-pandemia (mar/2018–fev/2020) | 0.305 | 0.22 | 0% | 1.39× |
| Automação (*a*) | 2022, pós-fase-aguda (dez/2021–set/2022) | 0.126 | 0.3089 | 10% | 0.99× |
| Interação (*u·a*) | 24m convencional (out/2020–set/2022) | 0.0456 | 0.2224 | 4% | 0.43× |
| Interação (*u·a*) | 24m pré-pandemia (mar/2018–fev/2020) | 0.000252 | 0.1672 | 0% | 0.58× |
| Interação (*u·a*) | 2022, pós-fase-aguda (dez/2021–set/2022) | 0.975 | 0.1543 | 0% | 0.63× |

**Efeito marginal da composição, por nível de uso** — ∂y/∂a = γ + δ·u,
com o erro-padrão da mesma combinação linear. Os níveis cobrem o intervalo
observado de u, de -2.33 a +2.60 d.p.:

| nível de uso | ∂y/∂a | e.p. |
|---|---:|---:|
| u = -2.33 d.p.  ← mínimo observado | +0.08 | (0.32) |
| u = -1.00 d.p. | +0.21 | (0.17) |
| u = +0.00 d.p. | +0.30 | (0.21) |
| u = +1.00 d.p. | +0.40 | (0.34) |
| u = +2.00 d.p. | +0.50 | (0.50) |
| u = +2.60 d.p.  ← máximo observado | +0.56 | (0.60) |

O sinal de ∂y/∂a não cruza zero no intervalo observado de u.

**A forma contínua contra o recorte por quartos** — o que o coeficiente por
d.p. prevê para o contraste entre os quartos extremos, dado o vão entre eles.
A estimativa sem reta do mesmo contraste está na `tab02`:

| dimensão | coef./d.p. | vão Q4−Q1 (d.p.) | previsão da reta |
|---|---:|---:|---:|
| Intensidade (*u*) | +0.08 | 2.53 | +0.19 |
| Composição (*a*) | +0.30 | 2.44 | +0.75 |

Figura: `fig21_es_tres_series_desemprego_US_pooled.png`
