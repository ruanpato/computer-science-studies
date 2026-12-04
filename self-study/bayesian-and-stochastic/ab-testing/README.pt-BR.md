[English](README.md) · **Português**

# Teste A/B bayesiano

Duas variantes, duas taxas desconhecidas, e a pergunta de com qual ficar: a probabilidade de B ser melhor, por
sorteios, por uma integral e por uma soma exata, e a perda esperada de cada escolha, ao lado do teste z de duas
proporções nas mesmas contagens. Depois alguém olha os dados a cada 50 pessoas, e o trabalho mede o que isso faz com
as duas abordagens, por simulação e sem sorteios. O capitão Nestor quer saber qual placa enche a balsa.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), estatística bayesiana e processos estocásticos |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; os trabalhos [modelo Beta-Binomial](../beta-binomial/README.pt-BR.md), [cadeias de Markov](../markov-chains/README.pt-BR.md) e [Monte Carlo](../../../probability-and-statistics/monte-carlo/README.pt-BR.md) deste repositório; SciPy nos testes e matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

É escrito em Python com NumPy porque continua o modelo Beta-Binomial, de onde tira a distribuição Beta e a função beta
incompleta. A distribuição normal vem do trabalho de Monte Carlo, e as tabelas e as tolerâncias, das cadeias de
Markov.

## O que pede

Uma comparação de duas taxas de conversão com posterioris Beta, ao lado do teste frequentista nos mesmos dados.

- modelar cada variante com uma posteriori Beta-Binomial;
- calcular a probabilidade de B superar A por simulação e por integração numérica;
- calcular a perda esperada de escolher cada variante;
- fazer o teste z de duas proporções nos mesmos dados e comparar as conclusões;
- simular olhadas repetidas nos dados, e mostrar o efeito nas duas abordagens;
- explicar como ler cada resultado, com gráficos das posterioris e da diferença.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run self-study/bayesian-and-stochastic/ab-testing test                       # ruff e os 48 testes
./run self-study/bayesian-and-stochastic/ab-testing run report 24/200 36/200   # o relatório completo das suas contagens
./run self-study/bayesian-and-stochastic/ab-testing run report bell            # ou de um dos quatro casos
./run self-study/bayesian-and-stochastic/ab-testing run cases                  # quatro casos, três regras
./run self-study/bayesian-and-stochastic/ab-testing run prob                   # P(B > A) e as perdas por todos os caminhos
./run self-study/bayesian-and-stochastic/ab-testing run prior choir            # as mesmas contagens com cinco prioris
./run self-study/bayesian-and-stochastic/ab-testing run size                   # alarmes falsos de uma olhada no teste z
./run self-study/bayesian-and-stochastic/ab-testing run looks                  # alarmes falsos de vinte olhadas
./run self-study/bayesian-and-stochastic/ab-testing run worlds                 # o que é afirmado na parada, e o que é verdade
./run self-study/bayesian-and-stochastic/ab-testing run plot                   # cinco gráficos SVG em build/plots
./run self-study/bayesian-and-stochastic/ab-testing demo                       # oito cenas, cada uma conferida
./run self-study/bayesian-and-stochastic/ab-testing shell                      # um shell na imagem python
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `--prior a b` é a priori Beta das duas variantes.
`--alpha`, `--sure` e `--care` são o nível do teste, a menor probabilidade de uma vencedora e a maior perda que não
importa. `--step` e `--looks` dizem com que frequência alguém olha. `--no-color` (antes do comando) ou a variável
`NO_COLOR` desliga as cores, e `python -m abtest --help` lista os comandos.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `pip install scipy` para os testes de referência e `matplotlib` para o `plot`; ruff para as checagens de formato e de lint | `python3 -m abtest report 24/200 36/200`, `python3 -m abtest demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou `uv` | `uv run --no-project --with numpy python -m abtest demo` e `uv run --no-project --with numpy --with scipy --with matplotlib python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib
3.11.2, ruff 0.17.6). Nada rodou nativamente: a máquina Windows deste trabalho só tem Python pelo `uv`, sem o NumPy.

### Exemplo

O meio e o fim de `run report`, para as duas placas da balsa. O relatório também mostra como ler cada número:

```text
The difference B - A, and which variant it favours
-0.083 to -0.062 A
-0.062 to -0.042 A
-0.042 to -0.021 A  ##
-0.021 to +0.000 A  ######
+0.000 to +0.021 B  ################
+0.021 to +0.042 B  ##############################
+0.042 to +0.062 B  ########################################
+0.062 to +0.083 B  ######################################
+0.083 to +0.104 B  ##########################
+0.104 to +0.125 B  #############
+0.125 to +0.146 B  #####
+0.146 to +0.166 B  #
+0.166 to +0.187 B

                               centre        95% interval
credible, from the posterior  +0.0594  -0.0103 to +0.1296
confidence, from the counts   +0.0600  -0.0097 to +0.1297

Is B better?
P(B > A) by quadrature          0.952654
P(B > A) by 100,000 draws       0.952230, give or take 0.000674
expected loss of keeping A      0.06011
expected loss of keeping B      0.00070412
z of the two-proportion test    +1.6803
p-value, two sides              0.0929

Who wins, after one look
  z test, p < 0.05        nobody
  posterior, 0.975 sure   nobody
  expected loss <= 0.005  B
```

## O que ele encontra

**As mesmas contagens, três regras.** Em quatro casos inventados, o teste z a 5% e a posteriori que pede 0,975 dizem a
mesma coisa. A regra da perda esperada sempre escolhe, mesmo entre duas sopas que ninguém distingue, porque ali a
escolha não importa:

| | A | B | $P(B > A)$ | Perda de A | Perda de B | Valor-p | Teste z | Posteriori | Perda |
|---|---|---|---|---|---|---|---|---|---|
| `ferry` (balsa) | 24/200 | 36/200 | 0,9527 | 0,0601 | 0,0007 | 0,0929 | ninguém | ninguém | B |
| `soup` (sopa) | 100/1000 | 103/1000 | 0,5877 | 0,0070 | 0,0040 | 0,8242 | ninguém | ninguém | B |
| `bell` (sino) | 1/8 | 5/9 | 0,9601 | 0,3489 | 0,0034 | 0,0637 | ninguém | ninguém | B |
| `choir` (coral) | 90/1000 | 54/1000 | 0,0009 | 0,000003 | 0,0359 | 0,0018 | A | A | A |

**Uma olhada.** Com taxas iguais e 1000 pessoas em cada variante, o teste z a 5% rejeita 5,0% das vezes para uma taxa
de 0,12 e 5,2% para taxas de 0,02 e 0,5. Com 20 pessoas e uma taxa de 0,02, ele rejeita 0,08% das vezes.

**Vinte olhadas.** As duas taxas são 0,12, e alguém olha a cada 50 pessoas. O teste z acha uma vencedora que não
existe em 25,1% dos experimentos, e a posteriori em 24,1%. A regra bayesiana não é imune.

**O que a posteriori cumpre.** Quando as taxas vêm da priori da análise, a probabilidade afirmada na parada é
verdadeira para as três regras, qualquer que seja o número de olhadas. Quando não vêm, não é: com taxas de
$\mathrm{Beta}(60, 440)$ e uma priori uniforme, a posteriori afirma 98,4% e acerta 89,5%.

## Conceitos

- **Posterioris.** $\mathrm{Beta}(a_0 + x,\ b_0 + n - x)$ para cada variante, independentes uma da outra.
- **$P(B > A)$.** A integral da densidade de uma posteriori vezes a função de distribuição da outra, no logit e com
  passos iguais. Para um $c$ inteiro, uma soma de termos positivos. Por sorteios, uma proporção com o seu erro padrão.
- **Perda esperada.** A média do que uma escolha entrega, $E[\max(B - A, 0)]$ para ficar com A, com forma fechada.
- **Teste z.** A diferença das taxas observadas em erros padrão, com uma taxa para as duas. O valor-p supõe que as
  taxas são iguais, e não é a probabilidade de que sejam.
- **Olhadas repetidas.** A probabilidade de cada par de contagens ainda em andamento é levada de uma olhada a outra, e
  o que cai onde a regra para é retirado.
- **Calibração.** Uma regra de parada que usa só os dados não muda a posteriori. Então as afirmações dela são
  verdadeiras em média sobre a priori, e só se a priori estiver certa.

A explicação completa, com as fórmulas deduzidas e os exemplos feitos à mão, está em
[teste A/B bayesiano](../../notes/bayesian-ab-testing.pt-BR.md).

## Testes

`tests/run-tests.sh` faz três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 48
testes de `tests/` com unittest. Cada teste diz numa frase o que mostra:

- `test_posterior.py`: um caso à mão com $P(B > A) = 5/6$; a quadratura e a soma contra frações exatas; os sorteios a
  até 4,5 erros padrão da quadratura; a forma fechada da perda contra a integral e contra sorteios; a densidade e o
  intervalo da diferença;
- `test_ztest.py`: um teste à mão, e a taxa de falsos positivos com variantes iguais, perto do nível nominal e igual
  na soma e na simulação;
- `test_looks.py`: as tabelas contra uma integral de cada vez; duas olhadas com três pessoas em cada grupo, contra a
  soma das 256 maneiras; a simulação contra as proporções exatas em cada olhada; a calibração com a priori certa, e a
  falta dela com a errada;
- `test_reference.py`: a comparação com o SciPy nas mesmas contagens, com `stats.beta` e `integrate.quad` para a
  probabilidade, as perdas e o intervalo, e `stats.chi2_contingency` para $z^2$ e o valor-p;
- `test_cli.py`: a interface de ponta a ponta, três relatórios contra `tests/expected/`, as mensagens para valores
  errados, os gráficos, e a demonstração, que para quando uma cena falha.

```sh
./run self-study/bayesian-and-stochastic/ab-testing test
```

## Limitações

- Duas variantes, respostas de sim ou não, e a mesma priori para as duas. Não há modelo para quantias, para mais de
  duas variantes, nem para pessoas que veem as duas.
- As duas posterioris são independentes. Uma priori que diga "elas são provavelmente iguais", com parte da
  probabilidade em $A = B$, não está aqui, e mudaria o que acontece com taxas iguais.
- O teste z é o simples, sem correção para contagens pequenas e sem método para olhadas repetidas. O intervalo de
  confiança da diferença é o de Wald, que não tem largura nenhuma quando uma variante não tem nenhum sim e a outra não
  tem nenhum não.
- O intervalo de credibilidade da diferença ficou a até 0,00001 do seu nível nas contagens dos testes. Com uma pessoa
  em cada variante e a priori de Jeffreys, a quarta casa decimal dele pode estar errada.
- As prioris vão de 0,5 a 100.000 em cada parâmetro, e as tabelas das olhadas, até 2000 pessoas em cada variante.
- As olhadas são igualmente espaçadas, e as duas variantes têm sempre o mesmo número de pessoas.
- Com posterioris que valem centenas de milhares de pessoas, os logaritmos da função gama perdem dígitos, e $P(B > A)$
  fica com cerca de oito casas decimais.

## Além do enunciado

- **Um comando que lê contagens** e mostra o relatório inteiro, com como ler cada número: `run report 24/200 36/200`.
- **Sensibilidade à priori**, de uma que vale uma pessoa a uma que vale 10.000: `run prior`.
- **Olhadas repetidas sem sorteios**, para que a simulação tenha um número exato com que concordar: `run looks`.
- **Mundos em que a priori está certa, e em que está errada**, com o que foi afirmado ao lado do que era verdade:
  `run worlds`.
- **Três caminhos sem sorteios** para a mesma probabilidade, um deles em frações exatas.
- **Uma terceira regra**, a da perda esperada, seguida em todos os experimentos.

## Referências

- GELMAN, A. et al. Bayesian Data Analysis. 3. ed. CRC Press, 2013.
- ARMITAGE, P.; MCPHERSON, C. K.; ROWE, B. C. Repeated Significance Tests on Accumulating Data. Journal of the Royal
  Statistical Society, Series A, 132(2), 1969.
- WASSERSTEIN, R. L.; LAZAR, N. A. The ASA Statement on p-Values: Context, Process, and Purpose. The American
  Statistician, 70(2), 129–133, 2016.
- ROUDER, J. N. Optional stopping: No problem for Bayesians. Psychonomic Bulletin & Review, 21(2), 301–308, 2014.
- DE HEIDE, R.; GRÜNWALD, P. D. Why optional stopping can be a problem for Bayesians. Psychonomic Bulletin & Review,
  28(3), 795–812, 2021.
- DENG, A.; LU, J.; CHEN, S. Continuous Monitoring of A/B Tests without Pain: Optional Stopping in Bayesian Testing.
  In: IEEE International Conference on Data Science and Advanced Analytics, 243–252, 2016.
- TREFETHEN, L. N.; WEIDEMAN, J. A. C. The Exponentially Convergent Trapezoidal Rule. SIAM Review, 56(3), 385–458,
  2014.
- SciPy 1.18, `scipy.stats` e `scipy.integrate`.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../../docs/references/self-study.md).
