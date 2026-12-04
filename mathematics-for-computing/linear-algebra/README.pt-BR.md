[English](README.md) · **Português**

# Álgebra linear computacional

Eliminação de Gauss, LU, QR, Cholesky, mínimos quadrados e autovalores pelo método da potência, escritos do
zero em Python sobre arrays do NumPy e comparados com o NumPy a cada passo. Uma ferramenta de terminal resolve
os sistemas da pasta `examples/`, imprime a eliminação etapa por etapa, mostra como o condicionamento come
dígitos e cronometra o código contra o LAPACK; o pacote `linear_algebra` é feito para ser importado por outros
trabalhos.

| | |
|---|---|
| Área | [Matemática para computação](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; SciPy e matplotlib para um teste de referência e os gráficos; ruff; unittest |
| Roda em | `python` |

O NumPy guarda os arrays e faz a aritmética de vetores (fatias, `@`, `outer`); todo algoritmo que o
`numpy.linalg` oferece para esses problemas está escrito aqui, e o `numpy.linalg` serve só de referência para
os testes e a ferramenta compararem. Python com NumPy deixa cada algoritmo curto o bastante para ser lido ao
lado da sua fórmula, e é a linguagem dos trabalhos de aprendizado de máquina que vão importar este pacote.

## O que pede

Implementações, do zero, dos métodos diretos e iterativos clássicos da álgebra linear numérica, cada um
conferido com uma biblioteca de referência.

- eliminação de Gauss com pivoteamento parcial, seguida de substituição regressiva;
- uma fatoração LU com pivoteamento, usada para resolver sistemas e calcular determinantes e inversas;
- mínimos quadrados pelas equações normais e por uma fatoração QR;
- o autovalor dominante e o seu autovetor pelo método da potência;
- uma comparação de cada resultado com o NumPy em matrizes aleatórias, com o erro relatado;
- o efeito do condicionamento, mostrado numa matriz mal condicionada;
- cada método explicado com as suas fórmulas.

## Como rodar

### Em container

Da raiz do repositório (o [guia de execução](../../docs/running.pt-BR.md) cobre a preparação da primeira vez):

```sh
./run mathematics-for-computing/linear-algebra test                                          # ruff e os 103 testes
./run mathematics-for-computing/linear-algebra run solve examples/potion-shop.txt --steps     # a eliminação, etapa por etapa
./run mathematics-for-computing/linear-algebra run lu examples/goblin-vault.txt              # P A = L U, det A e A^-1
./run mathematics-for-computing/linear-algebra run fit examples/snail-race.txt --degree 1    # uma reta por mínimos quadrados
./run mathematics-for-computing/linear-algebra run eigen examples/cat-gossip.txt             # o método da potência
./run mathematics-for-computing/linear-algebra run eigen examples/dragon-measurements.txt --count 3   # deflação
./run mathematics-for-computing/linear-algebra run eigen examples/dragon-measurements.txt --shift 1.3 # iteração inversa
./run mathematics-for-computing/linear-algebra run conditioning --plot build/plots            # matrizes de Hilbert e de Läuchli
./run mathematics-for-computing/linear-algebra run compare                                    # cada rotina contra o NumPy
./run mathematics-for-computing/linear-algebra run timing --plot build/plots                  # segundos contra o NumPy conforme n cresce
./run mathematics-for-computing/linear-algebra demo                                           # nove cenas, cada uma conferida
./run mathematics-for-computing/linear-algebra shell                                          # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. O `solve` também aceita `--method lu` e
`--no-pivoting`; `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as cores, e
`python -m linear_algebra --help` lista as opções. Os gráficos vão para `build/plots/` dentro do trabalho.

Um arquivo de matriz tem uma linha por linha da matriz, números separados por espaços e o lado direito depois
de uma `|`; as linhas de comentário do topo o descrevem:

```text
# Madame Grizelda's potion shop brewed sleeping, giggling and levitation potions this week.
0 1 4 | 13    # dragon pepper
2 1 3 | 19    # moonwort
1 3 1 | 21    # toadstool
```

### Nativo

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy`; `scipy` para `tests/test_reference.py`, `matplotlib` para `--plot`, ruff para as conferências de formato e lint | `python3 -m linear_algebra demo`, `python3 -m linear_algebra solve examples/potion-shop.txt --steps`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell | `python -m linear_algebra demo` e `python -m unittest discover -s tests -v` |

Tudo rodou só no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, ruff 0.17.6); os
comandos nativos não foram testados no Linux, no macOS nem no Windows.

### Usando a partir de outro trabalho

Ponha esta pasta no caminho do Python e importe de `linear_algebra`. Um trabalho em outro lugar do repositório
pode fazer isso no seu `work.toml`, já que o repositório fica montado em `/work` no contêiner:

```toml
test = "PYTHONPATH=/work/mathematics-for-computing/linear-algebra python -m unittest discover -s tests"
```

```python
from linear_algebra import lstsq_qr, lstsq_normal, cholesky_solve, symmetric_eigenpairs

# coeficientes da regressão, sem formar X^T X
beta = lstsq_qr(X, y)
# as duas primeiras componentes principais
components = symmetric_eigenpairs(covariance, 2)
```

| Função | O que devolve |
|---|---|
| `gaussian_elimination(A, b, pivoting="partial", trace=None)` | x com A x = b; `trace` recolhe cada etapa |
| `lu_decompose(A)` | um `LU` com `lower`, `upper`, `perm`, `permutation`, `solve(b)`, `determinant()`, `inverse()` |
| `solve(A, b)`, `determinant(A)`, `inverse(A)` | o mesmo, pela LU; `b` pode ter vários lados direitos como colunas |
| `qr_decompose(A, mode="reduced")` | um `QR` com `q` e `r`, por reflexões de Householder |
| `cholesky(A)`, `cholesky_solve(L, b)` | L com A = L L^T, e a resolução que a usa |
| `lstsq_normal(A, b)`, `lstsq_qr(A, b)` | o x de mínimos quadrados, pelas equações normais ou por QR |
| `vandermonde(t, d)`, `fit_polynomial(t, y, d)`, `evaluate_polynomial(c, t)` | ajustes polinomiais, coeficientes do menor grau para o maior |
| `power_method(A)`, `inverse_iteration(A, shift)` | um `EigenPair` com `value`, `vector`, `iterations`, `residual`, `history` |
| `symmetric_eigenpairs(A, k)` | os k autopares de maior \|lambda\| de uma matriz simétrica, por deflação |
| `condition_number(A, norm="1")`, `norm_1`, `norm_inf`, `hilbert(n)`, `lauchli(e)` | ferramentas de condicionamento |

Cada rotina trabalha sobre uma cópia float64 da entrada e levanta um `LinearAlgebraError` (um `ValueError`)
que diz o que estava errado: `SingularMatrixError`, `NotPositiveDefiniteError`, `RankDeficientError`,
`NotConvergedError` (que leva a última estimativa) ou `ShapeError`.

A [regressão linear de três maneiras](../../self-study/machine-learning/linear-regression/README.pt-BR.md)
importa o pacote assim: `lstsq_normal` e `lstsq_qr` para a equação normal, `cholesky` e `cholesky_solve`
para o Ridge, `power_method` para o passo da descida do gradiente e `inverse_iteration` para o número de
condição.
[k-means, PCA e misturas de gaussianas](../../self-study/machine-learning/clustering-and-mixtures/README.pt-BR.md) usa
`symmetric_eigenpairs` para as componentes principais, `qr_decompose` para a sua SVD e `cholesky` para as densidades.
[Métodos numéricos](../numerical-methods/README.pt-BR.md) resolve sistemas por Gauss-Seidel e os confere com `solve`,
reconhece matrizes positivas definidas com `cholesky`, e lê os mesmos arquivos de matrizes.
[Programas paralelos e o ganho deles](../../distributed-systems/parallel-speedup/README.pt-BR.md) multiplica matrizes com threads
e com processos, e mostra o que a ordem dos laços faz com o tempo.

### Exemplo

```text
$ ./run mathematics-for-computing/linear-algebra run lu examples/goblin-vault.txt
...
P A = L U, with 2 row swaps; the rows of A in the order 4 2 1 3
L
   1.0000  0.0000  0.0000  0.0000
   0.5000  1.0000  0.0000  0.0000
   0.2500  0.5000  1.0000  0.0000
  -0.7500 -0.0714 -0.8857  1.0000
U
   4.0000  1.0000  0.0000 -2.0000
   0.0000  3.5000  3.0000  2.0000
   0.0000  0.0000 -2.5000  3.5000
   0.0000  0.0000  0.0000  6.7429

det A = (-1)^2 * (product of the diagonal of U) = -236.000000
...
ok  L U against P A: below 1e-12
ok  determinant against numpy.linalg.det: below 1e-12
ok  inverse against numpy.linalg.inv: below 1e-12
ok  A A^-1 against I: below 1e-12
kappa_1(A) = 11.6: up to about 1.1 of the 16 significant digits can be lost.
```

Os exemplos são inventados: as poções de Madame Grizelda, a matriz-chave do cofre de um banco de goblins, dois
agrimensores numa ponte bamba, Sir Slimesalot, o caracol de corrida, a fofoca de quatro gatos e as medidas dos
dragões do Vale Enfumaçado. A demo passa por todos e confere cada cena com o NumPy ou com uma resposta
conhecida.

## Conceitos

- **Eliminação de Gauss.** Operações de linha $R_i \leftarrow R_i - m_{ik} R_k$ com
  $m_{ik} = a_{ik}/a_{kk}$ levam $[A \mid b]$ a um sistema triangular superior, resolvido da última linha para
  cima. O pivoteamento parcial traz para cima a linha com o maior $|a_{ik}|$, de modo que $|m_{ik}| \le 1$.
  Custa cerca de $\tfrac{2}{3} n^3$ operações.
- **LU.** Guardar os multiplicadores dá $PA = LU$; então $Ax = b$ vira $Ly = Pb$ e $Ux = y$, a $O(n^2)$ por
  lado direito, $\det A = (-1)^s \prod u_{ii}$, e $A^{-1}$ sai das $n$ colunas de $I$.
- **Condicionamento.** $\kappa(A) = \lVert A \rVert \lVert A^{-1} \rVert$ limita quanto uma mudança relativa em
  $b$ é ampliada em $x$; um método regressivamente estável perde cerca de $\log_{10} \kappa$ dígitos.
- **Mínimos quadrados.** As equações normais $A^\top A x = A^\top b$, resolvidas por Cholesky, elevam o número
  de condição ao quadrado; $A = QR$ por reflexões de Householder dá $Rx = Q^\top b$ sem essa perda.
- **Método da potência.** $x_{k+1} = Ax_k / \lVert Ax_k \rVert$ converge para o autovetor dominante à taxa
  $|\lambda_2/\lambda_1|$; a iteração inversa o aplica a $(A - sI)^{-1}$, e a deflação
  $A - \lambda_1 v_1 v_1^\top$ revela o próximo autopar de uma matriz simétrica.

A explicação completa, com exemplos resolvidos, está em
[Álgebra linear no computador](../notes/linear-algebra.pt-BR.md).

## Testes

`tests/run-tests.sh` roda três conferências: `ruff format --check`, `ruff check` com as regras de `ruff.toml`
e os 103 testes de `tests/` com unittest, cada um com o nome do que mostra:

- `test_elimination.py`: as substituições, sistemas inteiros contra Gauss-Jordan em frações exatas, vários
  lados direitos, o pivô de $10^{-20}$ que arruína a eliminação sem trocas, matrizes singulares, o registro das
  etapas e multiplicadores dentro de $[-1, 1]$;
- `test_lu.py`: os fatores da chave do cofre, determinantes contra a fórmula de Leibniz em inteiros, o sinal de
  cada troca, um cofator da inversa e matrizes singulares;
- `test_least_squares.py`: a reflexão de Householder, $QR$ nas duas formas, Cholesky, retas exatas, o resíduo
  ortogonal às colunas, a forma fechada do ajuste de uma reta, a matriz de Läuchli e colunas dependentes;
- `test_eigen.py`: matrizes diagonais e $2 \times 2$, a matriz de fofoca estocástica por colunas, a razão dos
  erros $(\lambda_2/\lambda_1)^2$ numa matriz simétrica, autovalores de mesmo tamanho que nunca convergem, a
  iteração inversa num autovalor exato, e a deflação;
- `test_conditioning.py`: as normas, os números de condição das matrizes de Hilbert contra as suas inversas
  inteiras exatas, e os erros do experimento de Hilbert abaixo de $n \kappa \varepsilon$;
- `test_properties.py`: em 50 a 200 matrizes aleatórias de tamanhos aleatórios por propriedade, $PA = LU$ com
  $|l_{ij}| \le 1$, $Q^\top Q = I$ e $QR = A$, um resíduo pequeno, $\det(AB) = \det A \det B$,
  $(A^{-1})^{-1} = A$, $A^\top(b - Ax) = 0$, $LL^\top = A$, $Av = \lambda v$ e a iteração inversa achando o
  autovalor mais perto do deslocamento;
- `test_reference.py`: cada rotina contra o `numpy.linalg` (`solve`, `det`, `inv`, `qr`, `lstsq`,
  `cholesky`, `eigh`, `eigvals`, `cond`) e o `polyfit` em matrizes com semente, de tamanhos 1 a 40, e os fatores
  da LU contra o `scipy.linalg.lu`;
- `test_matrix_file.py`: o formato dos arquivos e cada mensagem para um arquivo que não o segue;
- `test_cli.py`: a interface de ponta a ponta, cinco relatórios contra `tests/expected/`, as mensagens para
  entradas erradas, os gráficos, a demo e a saída só em ASCII.

```sh
./run mathematics-for-computing/linear-algebra test
```

## Limitações

- Só matrizes densas, em memória; nada de armazenamento esparso ou em banda, e nada de números complexos.
- O método da potência acha autovalores reais; quando os dois maiores têm o mesmo tamanho (como $2$ e $-2$, ou
  um par complexo) ele não converge e diz isso. A deflação é só para matrizes simétricas, e o conjunto
  completo de autovalores (o algoritmo QR, a SVD) não está aqui.
- Uma matriz só é chamada de singular quando um pivô é exatamente zero, como faz o LAPACK; uma matriz quase
  singular é resolvida, e a ferramenta avisa pelo número de condição.
- Mínimos quadrados exige colunas independentes: o QR recusa uma matriz de posto incompleto em vez de devolver
  a solução de norma mínima que o `numpy.linalg.lstsq` dá.
- O número de condição vem de $A^{-1}$, que custa $O(n^3)$, onde o LAPACK o estima em $O(n^2)$.
- O código são laços Python sobre linhas do NumPy: numa execução com $n = 400$, a LU deste pacote levou cerca
  de 27 vezes o tempo do `numpy.linalg.solve` numa thread de BLAS, e a eliminação linha a linha cerca de 180
  vezes.

## Além do enunciado

- **A eliminação etapa por etapa**, com cada troca e operação de linha:
  `./run ... run solve examples/potion-shop.txt --steps`.
- **Iteração inversa e deflação** para o autovalor mais perto de um deslocamento e para vários autopares, estes
  prontos para componentes principais: `run eigen examples/dragon-measurements.txt --count 3`.
- **Cholesky**, que as equações normais usam, e a **matriz de Läuchli**, em que elas quebram e o QR não:
  `run conditioning`.
- **Tempo contra o NumPy** conforme $n$ cresce, com os três métodos numa thread de BLAS, e um gráfico SVG:
  `run timing --plot build/plots`.
- **Ajustes polinomiais** de qualquer grau, com os resíduos: `run fit examples/snail-race.txt --degree 2`.
- **Uma demo roteirizada** de nove cenas, cada uma conferida: `./run ... demo`.

## Referências

- TREFETHEN, L. N.; BAU, D. Numerical Linear Algebra. SIAM, 1997.
- GOLUB, G. H.; VAN LOAN, C. F. Matrix Computations. 4. ed. Johns Hopkins University Press, 2013.
- HIGHAM, N. J. Accuracy and Stability of Numerical Algorithms. 2. ed. SIAM, 2002.
- ANTON, H.; RORRES, C. Álgebra linear com aplicações. 8. ed. Bookman, 2001.
- HOUSEHOLDER, A. S. Unitary Triangularization of a Nonsymmetric Matrix. Journal of the ACM, 5(4), 339–342,
  1958.
- VON MISES, R.; POLLACZEK-GEIRINGER, H. Praktische Verfahren der Gleichungsauflösung. ZAMM, 9(1), 58–77, 1929.
- LÄUCHLI, P. Jordan-Elimination und Ausgleichung nach kleinsten Quadraten. Numerische Mathematik, 3(1),
  226–240, 1961.

Onde e quando cada entrada foi conferida está nas
[referências de matemática para computação](../../docs/references/mathematics-for-computing.md).
