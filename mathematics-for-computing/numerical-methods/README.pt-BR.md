[English](README.md) · **Português**

# Métodos numéricos

Raízes de equações, Gauss-Seidel, interpolação polinomial, integração numérica e problemas de valor inicial,
escritos do zero em Python. A ordem de convergência de cada método é medida e comparada com a teórica, os
gráficos mostram onde o arredondamento passa a dominar, e cada maneira de um método falhar é um erro com a sua
própria mensagem. Uma ferramenta de terminal trabalha com fórmulas digitadas e arquivos de matrizes, e se
confere com o SciPy.

| | |
|---|---|
| Área | [Matemática para computação](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; a [álgebra linear](../linear-algebra/README.pt-BR.md) deste repositório para as soluções diretas e os arquivos de matrizes; SciPy como referência; matplotlib para os gráficos; ruff; unittest |
| Roda em | `python` |

Python com NumPy deixa cada método tão curto quanto a sua fórmula, e é a linguagem dos trabalhos vizinhos. O
NumPy guarda os arrays e dá as funções elementares, em 16, 32 e 64 bits; a biblioteca padrão dá os decimais de
600 algarismos em que a ordem do método de Newton é medida. O SciPy tem uma rotina para cada um destes métodos,
e aqui ele só os confere.

## O que pede

Implementações dos métodos clássicos do cálculo numérico, cada um com gráficos do seu comportamento.

- bisseção e o método de Newton, com o erro em cada iteração;
- Gauss-Seidel para sistemas lineares, com uma verificação de convergência;
- interpolação polinomial na forma de Lagrange e na forma de Newton;
- as regras compostas do trapézio e de Simpson;
- Euler e o método de Runge-Kutta de quarta ordem para problemas de valor inicial;
- a ordem de convergência de cada método, medida e comparada com a teoria;
- cada método explicado com as suas fórmulas, ao lado dos gráficos.

## Como rodar

### Em container

Da raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) cobre a preparação da primeira vez):

```sh
./run mathematics-for-computing/numerical-methods test                                        # ruff e os 141 testes
./run mathematics-for-computing/numerical-methods demo                                        # nove cenas, cada uma conferida
./run mathematics-for-computing/numerical-methods run root "x**3 - 3*x**2 + 1" --bracket 0 1  # bisseção
./run mathematics-for-computing/numerical-methods run root "cos(x) - x" --start 1             # Newton, com a derivada exata
./run mathematics-for-computing/numerical-methods run root "x**2 - 2" --method secant --start 1 2
./run mathematics-for-computing/numerical-methods run root "x**3 - 3*x**2 + 1" --start 0.15 --plot build/plots   # e as suas tangentes
./run mathematics-for-computing/numerical-methods run solve examples/soup-swap.txt            # Gauss-Seidel, varredura por varredura
./run mathematics-for-computing/numerical-methods run interpolate "1/(1 + 25*x**2)" -1 1 --nodes 13 --kind chebyshev
./run mathematics-for-computing/numerical-methods run integrate "sin(x)" 0 pi                 # as duas regras conforme os painéis dobram
./run mathematics-for-computing/numerical-methods run ode "-2*t*y" --to 2 --exact "exp(-t**2)"   # y' = f(t, y)
./run mathematics-for-computing/numerical-methods run ode rumour                              # ou cuckoo, ou thermostat
./run mathematics-for-computing/numerical-methods run orders                                  # cada ordem, e onde o arredondamento domina
./run mathematics-for-computing/numerical-methods run stiff                                   # o passo estável mais longo
./run mathematics-for-computing/numerical-methods run compare                                 # cada rotina contra o SciPy
./run mathematics-for-computing/numerical-methods run plot                                    # oito gráficos SVG em build/plots
./run mathematics-for-computing/numerical-methods shell                                       # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. As fórmulas são digitadas como em Python,
entre aspas, com `pi`, `e`, `sin`, `cos`, `tan`, `atan`, `exp`, `log`, `sqrt`, `sinh`, `cosh`, `tanh` e `abs`;
um pequeno analisador as lê, e elas nunca são executadas como Python. Os números também podem ser fórmulas, como
`pi/2`. `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as cores, e `--help` depois de um
comando lista as opções dele. Um arquivo de matriz tem uma linha por linha da matriz e o lado direito depois de
um `|`, como no [trabalho de álgebra linear](../linear-algebra/README.pt-BR.md#como-rodar).

### Nativo

O trabalho importa `linear_algebra` da pasta ao lado, então essa pasta vai no `PYTHONPATH`; o `work.toml` faz o
mesmo no container.

| Sistema | Requisitos | Comandos, nesta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scipy matplotlib`; ruff para conferir o formato e o lint | `export PYTHONPATH=../linear-algebra`, depois `python3 -m numerical_methods demo`, `python3 -m numerical_methods orders`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell | `$env:PYTHONPATH = "..\linear-algebra"`, depois `python -m numerical_methods demo`, `python -m unittest discover -s tests -v` |

Tudo foi rodado só no container (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff 0.17.6); os
comandos nativos não foram testados no Linux, no macOS nem no Windows.

### Exemplo

```text
$ ./run mathematics-for-computing/numerical-methods run orders
method          problem                        theory  measured
bisection       the depth of the duck   rate   0.5000    0.5028  ok
newton          the depth of the duck   order  2.0000    2.0000  ok
secant          the depth of the duck   order  1.6180    1.6180  ok
newton          a double root           rate   0.5000    0.5000  ok
gauss-seidel    4 llama stalls          rate   0.6545    0.6545  ok
gauss-seidel    8 llama stalls          rate   0.8830    0.8830  ok
gauss-seidel    16 llama stalls         rate   0.9662    0.9662  ok
interpolation   exp, 2 nodes on [0, h]  order  2.0000    2.0341  ok
...
trapezoid       exp over [0, 1]         order  2.0000    2.0000  ok
simpson         exp over [0, 1]         order  4.0000    3.9993  ok
trapezoid       sqrt over [0, 1]        order  1.5000    1.4979  ok
simpson         sqrt over [0, 1]        order  1.5000    1.5000  ok
euler           the rumour              order  1.0000    0.9987  ok
...
rk4             the cuckoo              order  4.0000    3.9989  ok
dormand-prince  the rumour              order  5.0000    5.0716  ok
...
Where rounding takes over from the error of the method:
                              from  error there  error at the end
trapezoid, 32 bits     2048 panels      3.7e-08           3.7e-08
simpson, 32 bits         16 panels      1.6e-07           8.3e-08
simpson, 64 bits       4096 panels            0                 0
euler, 16 bits           256 steps      6.7e-03           1.4e-01
rk4, 32 bits             128 steps      9.2e-08           1.1e-06
rk4, 64 bits            8192 steps      3.2e-15           3.0e-15
exp, equispaced nodes     14 nodes      7.5e-14           4.5e-01
exp, chebyshev nodes      14 nodes      4.0e-15           5.3e-15
```

Os problemas são inventados e têm resposta em forma fechada: quanto afunda um pato de borracha, seis lhamas
dormindo numa fila de baias, três cozinheiros que trocam sopa, duas cabras teimosas para as quais Gauss-Seidel
diverge, um boato entre capivaras, um cuco numa mola e um termostato nervoso.

### Os gráficos

`run plot` os escreve em `build/plots/`, com a fórmula de cada método composta no título; `run plot ode stiff`
desenha só alguns. Um anel marca onde o arredondamento passa a dominar, e um erro de exatamente 0 é desenhado em
$5 \times 10^{-17}$.

| Gráfico | O que mostra |
|---|---|
| `roots` | o erro em cada iteração da bisseção, do método da secante e de Newton, e Newton numa raiz dupla |
| `gauss-seidel` | o erro por varredura para 4, 8 e 16 lhamas, sobre as retas $\rho(T)^k$ |
| `interpolation` | o maior erro conforme os nós aumentam, para a função de Runge e para a exponencial |
| `runge` | o polinômio de grau 12 que oscila, e o que passa pelos nós de Chebyshev |
| `quadrature` | o erro das duas regras em 32 e 64 bits |
| `ode` | o erro de Euler em 16 e 64 bits e de Runge-Kutta em 32 e 64 |
| `stiff` | o erro do termostato contra o número de passos, e Euler dos dois lados do limite |
| `descent` | a perda de uma regressão na descida do gradiente, com quatro taxas de aprendizado |

### Como usar em outro trabalho

Ponha esta pasta e a álgebra linear no caminho do Python. Dentro de um container do `./run` o repositório está
em `/work`:

```toml
run = "PYTHONPATH=/work/mathematics-for-computing/numerical-methods:/work/mathematics-for-computing/linear-algebra python -m my_work"
```

| Função | O que devolve |
|---|---|
| `bisection(f, a, b)`, `newton(f, derivative, x0)`, `secant(f, x0, x1)` | um `Root` com `root`, `residual` e cada `Step`; também rodam com `decimal.Decimal` |
| `gauss_seidel(A, b, x0=None, tol=1e-12)` | as `Sweeps`: `x`, os iterados em `history` e os resíduos em `residuals` |
| `convergence(A)`, `dominant_order(A)`, `spectral_radius(M)` | o que a matriz diz sobre Gauss-Seidel, e a ordem das linhas que a torna dominante |
| `lagrange(x, y, t)`, `newton_polynomial(x, y)`, `divided_differences(x, y)` | os valores em `t`, um polinômio para chamar e para estender com `add`, a tabela |
| `equispaced(a, b, n)`, `chebyshev(a, b, n)`, `lebesgue_constant(x, t)` | nós, e quanto eles amplificam erros |
| `trapezoid(f, a, b, panels)`, `simpson(f, a, b, panels)` | a integral, na precisão de `dtype` |
| `euler`, `rk4`: `(f, t0, y0, t1, steps)`; `adaptive(f, t0, y0, t1, rtol, atol)` | uma `Trajectory` com `t` e `y`, para um número ou um vetor |

Toda recusa é um `NumericalError` (um `ValueError`): `NoSignChangeError`, `NotARootError`,
`ZeroDerivativeError`, `CycleError`, `DivergedError`, `NotConvergedError` (que carrega onde parou),
`ZeroDiagonalError`, `RepeatedNodeError`, `UndefinedValueError` ou `InvalidInputError`.

## Conceitos

- **Ordem de convergência.** Um erro $C h^p$ fica $2^p$ vezes menor quando o passo cai pela metade; uma iteração
  com $|e_{k+1}| \approx C|e_k|^p$ multiplica os seus algarismos por $p$ ou, com $p = 1$, acrescenta o mesmo
  número a cada vez. O arredondamento põe um piso embaixo dos dois.
- **Raízes.** A bisseção corta ao meio um intervalo em que o sinal muda: taxa $1/2$, e nenhuma surpresa. Newton,
  $x_{k+1} = x_k - f(x_k)/f'(x_k)$, tem ordem 2 numa raiz simples e pode entrar em ciclo ou divergir; o método
  da secante troca a derivada por uma diferença, com ordem 1,618.
- **Gauss-Seidel.** Cada varredura resolve $(L + D)x^{(k+1)} = b - Ux^{(k)}$ e multiplica o erro por
  $T = -(L + D)^{-1}U$. Converge exatamente quando $\rho(T) < 1$, o que uma diagonal dominante ou uma matriz
  positiva definida garante.
- **Interpolação.** Um só polinômio, como $\sum y_i \ell_i(t)$ ou com diferenças divididas. Com $n$ nós a ordem
  é $n$, mas mais nós igualmente espaçados no mesmo intervalo podem piorá-lo (Runge), e amplificam o
  arredondamento pela constante de Lebesgue.
- **Integração.** Retas e parábolas em painéis dão $O(h^2)$ e $O(h^4)$ para funções suaves, e $O(h^{3/2})$ para
  $\sqrt x$ em 0.
- **Problemas de valor inicial.** Euler tem ordem 1 e Runge-Kutta 4. Os dois precisam de $h\lambda$ abaixo de um
  limite, 2 e 2,785, por mais suave que seja a solução. A descida do gradiente é Euler em $z' = -\nabla J(z)$, e
  a sua maior taxa de aprendizado, $2/L$, é o mesmo limite.

A explicação completa, com as deduções, os gráficos e exemplos resolvidos à mão, está em
[Métodos numéricos](../notes/numerical-methods.pt-BR.md).

## Conexões

- [Álgebra linear computacional](../linear-algebra/README.pt-BR.md) resolve $Ax = b$ diretamente. Este trabalho
  usa a LU dela como a resposta a que Gauss-Seidel tem que chegar, o Cholesky dela para reconhecer uma matriz
  positiva definida, a substituição progressiva para montar $T$, e os arquivos de matrizes.
- [Regressão linear de três jeitos](../../self-study/machine-learning/linear-regression/README.pt-BR.md) desce
  um gradiente com o passo $1/L$. `run stiff` mostra por que $2/L$ é o limite, nos quatro pontos resolvidos à
  mão lá, e um teste confere que Euler daqui e o `descend` de lá passam pelas mesmas perdas.

## Testes

`tests/run-tests.sh` faz três verificações: `ruff format --check`, `ruff check` com as regras do `ruff.toml`, e
os 141 testes de `tests/` com unittest, cada um com o nome do que mostra:

- `test_roots.py`: os primeiros passos à mão ($3/2$, $17/12$, $577/408$), a cota da bisseção, decimais de 100
  algarismos, e a falta de mudança de sinal, um polo, um salto, uma derivada nula, um ciclo, um ponto inicial
  longe demais e uma raiz dupla;
- `test_linear_systems.py`: varreduras em frações à mão, as duas condições e uma matriz que não satisfaz
  nenhuma, divergência, um raio espectral de exatamente 1, o raio contra os autovalores do NumPy em matrizes
  aleatórias;
- `test_interpolation.py`: as duas formas à mão e contra frações exatas, nós repetidos, a fórmula do erro, o
  fenômeno de Runge e as constantes de Lebesgue;
- `test_quadrature.py`: os graus para os quais cada regra é exata, as cotas do erro, uma singularidade num nó e
  uma entre os nós, um período inteiro;
- `test_ode.py`: passos à mão, as condições de ordem da tabela de coeficientes em frações, os limites de
  estabilidade, um passo longo demais para um problema rígido, um overflow, uma solução sem limite;
- `test_orders.py`: cada ordem medida dentro da tolerância em torno da teórica, e onde o arredondamento passa a
  dominar em 16, 32 e 64 bits;
- `test_reference.py`: dez rotinas contra o SciPy e o NumPy em problemas aleatórios, e a descida do gradiente do
  trabalho de regressão linear;
- `test_expression.py`: as fórmulas, as derivadas delas contra diferenças centrais, e o que é recusado;
- `test_note.py`: cada número e cada gráfico do texto de conceitos, nas duas línguas;
- `test_cli.py`: a interface de ponta a ponta, dois relatórios contra `tests/expected/`, as mensagens para
  pedidos errados, os gráficos e a demonstração. Os testes conferem os números por trás dos gráficos, e que cada
  arquivo é um SVG bem formado; não olham os pixels.

```sh
./run mathematics-for-computing/numerical-methods test
```

## Limitações

- Uma equação com uma incógnita para as raízes, e só raízes reais; não há um método protegido, que misture
  bisseção e Newton.
- Gauss-Seidel trabalha em arrays densos do NumPy com um laço de Python sobre as linhas, então mostra o método e
  não ganha da LU. Não há fator de relaxação nem armazenamento esparso.
- A interpolação é por um polinômio só; não há splines. A forma de Lagrange é a dos livros, $O(n^2)$ por ponto,
  e não a baricêntrica.
- As regras de integração precisam de um intervalo finito e de um valor finito em cada nó, e têm um número fixo
  de painéis.
- Todos os métodos para equações diferenciais são explícitos. O termostato é seguido com passos curtos, o que um
  método implícito evitaria.
- Os pontos em que o arredondamento passa a dominar dependem dos últimos bits de `exp` e `cos` na biblioteca
  matemática; os testes aceitam uma faixa em torno dos que aparecem aqui.
- Uma fórmula digitada tem uma variável para raízes e integrais, e uma equação para `ode`; sistemas são escritos
  em Python.
- Os gráficos são arquivos, e não uma visualização interativa.

## Além do enunciado

- **O método da secante**, com a sua ordem de 1,618 medida com 600 algarismos:
  `run root "x**2 - 2" --method secant --start 1 2`.
- **Um passo adaptativo** pelo par de Dormand e Prince, cujos coeficientes um teste confere com as condições de
  ordem: `run ode rumour --rtol 1e-9`.
- **Onde o arredondamento passa a dominar**, em 16, 32 e 64 bits: `run orders`, e os anéis nos gráficos.
- **A estabilidade** de Euler, de Runge-Kutta e da descida do gradiente: `run stiff`.
- **Qualquer fórmula**, com a sua derivada exata, e as tangentes que Newton seguiu:
  `run root "cos(x) - x" --start 1 --plot build/plots`.
- **O raio espectral** elevando ao quadrado repetidas vezes, e a ordem das linhas que torna uma matriz
  dominante: `run solve examples/stubborn-goats.txt`.
- **Uma comparação com o SciPy** em problemas aleatórios: `run compare`.
- **Uma demonstração roteirizada** de nove cenas, cada uma conferida: `demo`.

## Referências

- SÜLI, E.; MAYERS, D. F. An Introduction to Numerical Analysis. Cambridge University Press, 2003.
- RUGGIERO, M. A. G.; LOPES, V. L. R. Cálculo numérico: aspectos teóricos e computacionais. 2. ed. Makron Books,
  1996.
- FRANCO, N. M. B. Cálculo numérico. Prentice Hall, 2007.
- BARROSO, L. C. et al. Cálculo numérico (com aplicações). 2. ed. Harbra, 1987.
- TREFETHEN, L. N. Approximation Theory and Approximation Practice. SIAM, 2013.
- HAIRER, E.; NØRSETT, S. P.; WANNER, G. Solving Ordinary Differential Equations I: Nonstiff Problems. 2. ed.
  Springer, 1993.
- HAIRER, E.; WANNER, G. Solving Ordinary Differential Equations II: Stiff and Differential-Algebraic Problems.
  2. ed. Springer, 1996.
- DORMAND, J. R.; PRINCE, P. J. A family of embedded Runge-Kutta formulae. Journal of Computational and Applied
  Mathematics, 6(1), 19–26, 1980.

Onde e quando cada referência foi conferida está nas
[referências de matemática para computação](../../docs/references/mathematics-for-computing.md).
