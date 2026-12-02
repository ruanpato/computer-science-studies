[English](linear-algebra.md) · **Português**

# Álgebra linear no computador

Como um computador resolve $Ax = b$, ajusta uma reta a pontos com ruído e acha o maior autovalor de uma
matriz, e por que a resposta que ele imprime pode estar errada nos últimos dígitos, ou em todos. Cada método
abaixo é um algoritmo curto sobre linhas e colunas; o que os torna interessantes é o que o arredondamento faz
com eles.

**Antes de ler:** matrizes e vetores, o produto $Ax$, a transposta, a identidade, o que são um determinante e
uma inversa, e que um double guarda cerca de 16 dígitos decimais significativos.
**Neste repositório:** a [álgebra linear computacional](../linear-algebra/README.pt-BR.md), que implementa
cada método daqui e o compara com o NumPy.

```mermaid
flowchart TD
    Q{O que se pede?} -->|A x = b, A quadrada| LU[eliminação de Gauss / LU com pivoteamento parcial]
    Q -->|mais equações que incógnitas| LS{A é bem condicionada?}
    LS -->|sim, e a velocidade importa| NE[equações normais com Cholesky]
    LS -->|não se sabe| QR[QR por reflexões de Householder]
    Q -->|o maior autovalor| PM[método da potência]
    Q -->|o autovalor perto de s| II[iteração inversa com deslocamento s]
    Q -->|os k primeiros de uma A simétrica| DF[método da potência com deflação]
    LU --> K[olhar kappa A: quantos dígitos merecem confiança]
```

## Eliminação de Gauss

Um sistema de $n$ equações em $n$ incógnitas não muda de solução quando uma equação é trocada por ela mesma
menos um múltiplo de outra, nem quando duas equações trocam de lugar. A eliminação usa esses dois movimentos
para chegar a um sistema *triangular superior*, cuja última equação tem uma incógnita, a anterior duas, e
assim por diante.

### Como funciona

Escreva o sistema como a matriz aumentada $[A \mid b]$. Para cada coluna $k = 1, \dots, n-1$:

1. **Pivô.** Ache a linha $p \ge k$ com o maior $|a_{pk}|$ e troque as linhas $p$ e $k$ (*pivoteamento
   parcial*). Se todo $a_{pk}$ for zero, a matriz é singular.
2. **Elimine.** Para cada linha $i > k$, calcule o multiplicador $m_{ik} = a_{ik} / a_{kk}$ e faça
   $R_i \leftarrow R_i - m_{ik} R_k$, o que põe um zero em $a_{ik}$.

Depois resolva $Ux = c$ por *substituição regressiva*, da última linha para cima:

$$
x_i = \frac{1}{u_{ii}} \Bigl( c_i - \sum_{j > i} u_{ij} x_j \Bigr), \qquad i = n, n-1, \dots, 1.
$$

### Exemplo resolvido

Madame Grizelda prepara $x$ poções do sono, $y$ do riso e $z$ de levitação; três ervas dão três equações
(`examples/potion-shop.txt`):

```math
\left[\begin{array}{ccc|c} 0 & 1 & 4 & 13 \\ 2 & 1 & 3 & 19 \\ 1 & 3 & 1 & 21 \end{array}\right]
\xrightarrow{R_1 \leftrightarrow R_2}
\left[\begin{array}{ccc|c} 2 & 1 & 3 & 19 \\ 0 & 1 & 4 & 13 \\ 1 & 3 & 1 & 21 \end{array}\right]
\xrightarrow{R_3 - \frac12 R_1}
\left[\begin{array}{ccc|c} 2 & 1 & 3 & 19 \\ 0 & 1 & 4 & 13 \\ 0 & 2.5 & -0.5 & 11.5 \end{array}\right]
```

Na coluna 2 o maior valor é $2.5$, na linha 3, então as linhas trocam de novo, e o multiplicador é
$1 / 2.5 = 0.4$:

```math
\left[\begin{array}{ccc|c} 2 & 1 & 3 & 19 \\ 0 & 2.5 & -0.5 & 11.5 \\ 0 & 1 & 4 & 13 \end{array}\right]
\xrightarrow{R_3 - 0.4 R_2}
\left[\begin{array}{ccc|c} 2 & 1 & 3 & 19 \\ 0 & 2.5 & -0.5 & 11.5 \\ 0 & 0 & 4.2 & 8.4 \end{array}\right]
```

Substituição regressiva: $z = 8.4 / 4.2 = 2$, depois $y = (11.5 + 0.5 \cdot 2) / 2.5 = 5$, depois
$x = (19 - 5 - 3 \cdot 2) / 2 = 4$. O programa imprime essas etapas com `solve --steps`.

### Por que pivotear

Sem a primeira troca, a eliminação dividiria por $0$. Um pivô minúsculo em vez de zero é pior, porque nada o
detém. Tome $`A = \begin{bmatrix} 10^{-20} & 1 \\ 1 & 1 \end{bmatrix}`$ e $b = (1, 2)$, cuja solução está muito
perto de $(1, 1)$. O multiplicador é $10^{20}$, e a segunda linha vira $1 - 10^{20}$, que arredonda para
$-10^{20}$: a informação do $1$ se perdeu, e a substituição regressiva devolve $x_1 = 0$. Com a troca o
multiplicador é $10^{-20}$ e as duas incógnitas saem certas. O pivoteamento parcial mantém todo
$|m_{ik}| \le 1$, então nenhuma linha é multiplicada para dentro de uma muito maior.

### Custo

A coluna $k$ atualiza $(n - k)^2$ entradas com uma multiplicação e uma subtração cada:

$$
\sum_{k=1}^{n-1} 2 (n-k)^2 \approx \frac{2}{3} n^3 \text{ operações},
$$

e a substituição regressiva custa $n^2$. Dobrar $n$ multiplica o tempo por cerca de oito.

### No código

`linear_algebra/elimination.py`: `gaussian_elimination` monta `[A | b]`, escolhe o pivô com
`np.argmax(np.abs(augmented[k:, k]))` e faz uma operação de linha por linha de código,
`augmented[i, k:] -= multiplier * augmented[k, k:]`; `back_substitution` é a fórmula acima.
`pivoting="none"` pula a troca, para mostrar o caso do $10^{-20}$.

## Fatoração LU

A eliminação esquece os multiplicadores depois de usá-los. Guardá-los dá uma fatoração $PA = LU$: $P$ é a
permutação das trocas, $L$ é triangular inferior com diagonal unitária e os multiplicadores abaixo dela, e $U$
é a matriz triangular em que a eliminação termina. O trabalho é feito uma vez, e cada novo lado direito custa
só duas resoluções triangulares:

$$
Ax = b \iff LUx = Pb \iff Ly = Pb \text{ e } Ux = y.
$$

### Exemplo resolvido

A matriz das poções trocou as linhas 1 e 2, depois as linhas 2 e 3, então as linhas de $LU$ são as linhas 2,
3 e 1 de $A$. Os multiplicadores $\tfrac12$ e $0.4$ vão para $L$, mudando de lugar com as suas linhas quando
as linhas trocam:

```math
\underbrace{\begin{bmatrix} 0 & 1 & 0 \\ 0 & 0 & 1 \\ 1 & 0 & 0 \end{bmatrix}}_{P}
\underbrace{\begin{bmatrix} 0 & 1 & 4 \\ 2 & 1 & 3 \\ 1 & 3 & 1 \end{bmatrix}}_{A}
=
\underbrace{\begin{bmatrix} 1 & 0 & 0 \\ 0.5 & 1 & 0 \\ 0 & 0.4 & 1 \end{bmatrix}}_{L}
\underbrace{\begin{bmatrix} 2 & 1 & 3 \\ 0 & 2.5 & -0.5 \\ 0 & 0 & 4.2 \end{bmatrix}}_{U}.
```

A linha 2 de $LU$ é $0.5 \cdot (2, 1, 3) + (0, 2.5, -0.5) = (1, 3, 1)$, a linha 3 de $A$, como deve ser.

**Determinante.** $\det P \det A = \det L \det U$, com $\det L = 1$ e $\det P = (-1)^s$ para $s$ trocas:

$$
\det A = (-1)^s \prod_{i=1}^{n} u_{ii} = (-1)^2 \cdot 2 \cdot 2.5 \cdot 4.2 = 21,
$$

o mesmo que a expansão em cofatores $0 - 1 \cdot (2 - 3) + 4 \cdot (6 - 1) = 21$, a $O(n^3)$ em vez de $O(n!)$.

**Inversa.** $AX = I$ são $n$ sistemas com as colunas de $I$ como lados direitos: uma fatoração e $2n$
resoluções triangulares, cerca de $2n^3$ operações ao todo. Para resolver $Ax = b$, a fatoração é mais barata e
mais exata do que formar $A^{-1}$ e multiplicar.

### No código

`linear_algebra/lu.py`: `lu_decompose` atualiza o bloco abaixo e à direita de cada pivô num passo do NumPy,
`upper[k + 1 :, k:] -= np.outer(lower[k + 1 :, k], upper[k, k:])`, e `perm` registra de onde veio cada linha,
de modo que `A[perm] == L @ U`. `LU.solve`, `LU.determinant` e `LU.inverse` seguem as fórmulas acima.

## Condicionamento

Alguns sistemas ampliam pequenas mudanças nos seus dados. O **número de condição**

```math
\kappa(A) = \lVert A \rVert \, \lVert A^{-1} \rVert \ge 1
```

limita a ampliação: se $b$ muda de $\delta b$, a solução muda de $\delta x$ com

```math
\frac{\lVert \delta x \rVert}{\lVert x \rVert} \le \kappa(A) \, \frac{\lVert \delta b \rVert}{\lVert b \rVert}.
```

Ele é do problema, não do algoritmo. Um bom algoritmo é *regressivamente estável* (*backward stable*): devolve
a solução exata de um problema vizinho, $(A + \delta A)\hat{x} = b$ com $\lVert \delta A \rVert / \lVert A \rVert$
um múltiplo pequeno de $\varepsilon = 2^{-52} \approx 2.2 \times 10^{-16}$. A eliminação com pivoteamento
parcial é regressivamente estável na prática, então o seu erro relativo é cerca de $`\kappa(A)\,\varepsilon`$, e
$\log_{10} \kappa(A)$ é mais ou menos o número de dígitos perdidos. O código usa a norma 1, a maior soma de
$|a_{ij}|$ numa coluna.

### Exemplo resolvido: a ponte bamba

Dois agrimensores dão duas retas quase paralelas (`examples/wobbly-bridge.txt`):

```math
A = \begin{bmatrix} 1 & 1 \\ 1 & 1.0001 \end{bmatrix},\quad
A^{-1} = \begin{bmatrix} 10001 & -10000 \\ -10000 & 10000 \end{bmatrix},\quad
\kappa_1(A) = 2.0001 \cdot 20001 \approx 40004.
```

Com $b = (2, 2.0001)$ a solução é $(1, 1)$. Mude $b_2$ de $0.0001$ e $\delta x = A^{-1} \delta b = (-1, 1)$:
a solução vai para $(0, 2)$. Uma mudança de $5 \times 10^{-5}$ em $b$, relativa ao seu tamanho, virou uma
mudança de $1$ em $x$, um fator de $20001$, dentro do limite de $40004$.

### Exemplo resolvido: matrizes de Hilbert

A matriz de Hilbert $h_{ij} = 1/(i + j - 1)$ é a matriz mal condicionada clássica. A sua inversa tem entradas
inteiras, conhecidas em forma fechada, então o seu número de condição exato pode ser calculado:
$\kappa_1(H_3) = 748$, $\kappa_1(H_4) = 28375$, e ele cresce cerca de 30 vezes a cada $n$. Resolver
$H_n x = H_n \mathbf{1}$, cuja resposta é $\mathbf{1} = (1, \dots, 1)$, deu no contêiner:

| $n$ | $\kappa_1(H_n)$ | dígitos perdidos | erro da LU daqui | erro do `numpy.linalg.solve` |
|---|---|---|---|---|
| 4 | $2.8 \times 10^{4}$ | 4.5 | $2.4 \times 10^{-13}$ | $6.6 \times 10^{-14}$ |
| 8 | $3.4 \times 10^{10}$ | 10.5 | $2.3 \times 10^{-7}$ | $1.2 \times 10^{-7}$ |
| 12 | $3.8 \times 10^{16}$ | 16.6 | $8.4 \times 10^{-2}$ | $7.0 \times 10^{-1}$ |

O LAPACK não faz melhor do que as vinte linhas de Python: os dígitos se perdem pelo problema, não pelo código.
`run conditioning` imprime a tabela inteira.

## Mínimos quadrados

Com mais equações do que incógnitas, $Ax = b$ em geral não tem solução. Mínimos quadrados pede o $x$ que deixa
o resíduo $r = b - Ax$ o mais curto possível, $\min_x \lVert Ax - b \rVert_2$. Geometricamente, $Ax$ é o ponto
do espaço das colunas de $A$ mais perto de $b$, então $r$ é perpendicular a cada coluna:

$$
A^\top (b - Ax) = 0 \iff A^\top A x = A^\top b,
$$

as **equações normais**. O mesmo sai de igualar a zero o gradiente de $\lVert Ax - b \rVert^2$,
$2A^\top(Ax - b)$. Quando as colunas de $A$ são independentes, $A^\top A$ é simétrica positiva definida, e a
fatoração de Cholesky as resolve.

### Cholesky

Uma matriz simétrica positiva definida se fatora como $A = LL^\top$ com $L$ triangular inferior e diagonal
positiva, coluna por coluna:

$$
l_{jj} = \sqrt{a_{jj} - \sum_{k<j} l_{jk}^2}, \qquad
l_{ij} = \frac{1}{l_{jj}} \Bigl( a_{ij} - \sum_{k<j} l_{ik} l_{jk} \Bigr) \quad (i > j).
$$

Ela não precisa de pivoteamento e faz metade do trabalho da LU, $\tfrac13 n^3$. Uma raiz quadrada de um número
$\le 0$ quer dizer que a matriz não é positiva definida, ao menos não em ponto flutuante.

### Exemplo resolvido: uma reta por três pontos

Ajuste $y = c_0 + c_1 t$ a $(0, 1)$, $(1, 2)$, $(2, 4)$:

```math
A = \begin{bmatrix} 1 & 0 \\ 1 & 1 \\ 1 & 2 \end{bmatrix},\;
A^\top A = \begin{bmatrix} 3 & 3 \\ 3 & 5 \end{bmatrix},\;
A^\top y = \begin{bmatrix} 7 \\ 10 \end{bmatrix}
\;\Rightarrow\;
\begin{bmatrix} c_0 \\ c_1 \end{bmatrix} = \frac{1}{6}\begin{bmatrix} 5 & -3 \\ -3 & 3 \end{bmatrix}
\begin{bmatrix} 7 \\ 10 \end{bmatrix} = \begin{bmatrix} 5/6 \\ 3/2 \end{bmatrix}.
```

Os valores ajustados são $(0.833, 2.333, 3.833)$, o resíduo é $r = (1/6, -1/3, 1/6)$, e de fato
$A^\top r = (0, 0)$. Para as onze leituras de Sir Slimesalot, `run fit examples/snail-race.txt` dá
$c_1 \approx 3.12$ cm por minuto.

### QR, e por que as equações normais podem falhar

$\kappa(A^\top A) = \kappa(A)^2$ na norma 2: formar $A^\top A$ eleva o número de condição ao quadrado antes de
qualquer resolução. A **matriz de Läuchli** mostra o caso extremo:

```math
A = \begin{bmatrix} 1 & 1 \\ \epsilon & 0 \\ 0 & \epsilon \end{bmatrix},\qquad
A^\top A = \begin{bmatrix} 1 + \epsilon^2 & 1 \\ 1 & 1 + \epsilon^2 \end{bmatrix}.
```

Para $\epsilon = 10^{-8}$, $\epsilon^2 = 10^{-16}$ fica abaixo de $\varepsilon/2$, então $1 + \epsilon^2$
arredonda para $1$ e a $A^\top A$ calculada é singular, embora $A$ tenha colunas independentes e
$\kappa_2(A) \approx \sqrt{2}/\epsilon$. O Cholesky encontra um pivô zero e para.

O caminho é fatorar $A = QR$, com $Q$ ($m \times n$) de colunas ortonormais e $R$ ($n \times n$) triangular
superior. Como $Q$ preserva comprimentos,

$$
\lVert Ax - b \rVert^2 = \lVert Rx - Q^\top b \rVert^2 + \lVert (I - QQ^\top) b \rVert^2,
$$

e só o primeiro termo depende de $x$: resolva $Rx = Q^\top b$ por substituição regressiva. $R$ tem o número de
condição de $A$, não o seu quadrado. Para a matriz de Läuchli com $`b = A\,(1, 1)`$, o QR devolveu $(1, 1)$ com
um erro abaixo de $10^{-15}$ no contêiner.

Para os três pontos acima, Gram-Schmidt nas colunas dá $q_1 = (1, 1, 1)/\sqrt{3}$, $r_{11} = \sqrt{3}$,
$r_{12} = q_1 \cdot (0, 1, 2) = \sqrt{3}$, depois $`(0, 1, 2) - \sqrt{3}\, q_1 = (-1, 0, 1)`$, então
$r_{22} = \sqrt{2}$ e $q_2 = (-1, 0, 1)/\sqrt{2}$. Aí $`Q^\top y = (7/\sqrt{3},\, 3/\sqrt{2})`$, e
$`\sqrt{2}\, c_1 = 3/\sqrt{2}`$ dá $c_1 = 3/2$, e $`\sqrt{3}\, c_0 + \sqrt{3} \cdot 3/2 = 7/\sqrt{3}`$ dá
$c_0 = 5/6$, como antes.

### Reflexões de Householder

Gram-Schmidt perde a ortogonalidade em ponto flutuante. O código monta $Q$ com reflexões. Para um vetor $x$,
a reflexão

$$
H = I - 2 v v^\top, \qquad v = \frac{x - \alpha e_1}{\lVert x - \alpha e_1 \rVert}, \qquad
\alpha = -\mathrm{sign}(x_1) \lVert x \rVert,
$$

leva $x$ a $\alpha e_1$: uma coluna inteira fica zero abaixo da primeira entrada num só passo. O sinal de
$\alpha$ faz de $x_1 - \alpha$ uma soma de dois números de mesmo sinal, que nunca cancela. Aplicar
$H_1, \dots, H_n$ às colunas, uma de cada vez, dá $R = H_n \cdots H_1 A$ e $Q = H_1 \cdots H_n$. Cada $H_k$ é
ortogonal, então os erros de arredondamento não crescem. Para $x = (3, 4, 0)$, $\alpha = -5$,
$v \propto (8, 4, 0)$ e $Hx = (-5, 0, 0)$.

| Método | Operações para $A$ de $m \times n$ | Dígitos perdidos, cerca de |
|---|---|---|
| equações normais com Cholesky | $mn^2 + \tfrac13 n^3$ | $2 \log_{10} \kappa(A)$ |
| QR por Householder | $2mn^2 - \tfrac23 n^3$ | $\log_{10} \kappa(A)$ |

### No código

`linear_algebra/cholesky.py` tem `cholesky`; `linear_algebra/qr.py` tem `householder_vector` e
`qr_decompose`; `linear_algebra/least_squares.py` tem `lstsq_normal`, que é
`cholesky_solve(cholesky(A.T @ A), A.T @ b)`, e `lstsq_qr`, que recusa uma entrada da diagonal de $R$ abaixo
de $`\max(m, n)\,\varepsilon \max_j |r_{jj}|`$, como colunas dependentes.

## Autovalores por iteração

Um autovetor $v$ de $A$ mantém a sua direção: $Av = \lambda v$. Os autovalores são as raízes de
$\det(A - \lambda I)$, mas achar raízes de um polinômio de grau $n$ é ele mesmo mal condicionado, então os
métodos numéricos iteram sobre vetores.

### O método da potência

Multiplique um vetor por $A$ várias vezes. Se $x_0 = \sum_i c_i v_i$ numa base de autovetores com
$|\lambda_1| > |\lambda_2| \ge \dots$, então

$$
A^k x_0 = \lambda_1^k \Bigl( c_1 v_1 + \sum_{i \ge 2} c_i \Bigl(\frac{\lambda_i}{\lambda_1}\Bigr)^k v_i \Bigr),
$$

e todo termo, menos o primeiro, some como $|\lambda_2 / \lambda_1|^k$. Normalizar a cada passo mantém os
números dentro do alcance:

```text
x = vetor unitário aleatório
repita:
    y = A x
    lambda = x . y              # o quociente de Rayleigh do vetor unitário x
    pare quando |y - lambda x| <= tol * |lambda|
    x = y / |y|
```

Numa matriz simétrica o quociente de Rayleigh é duas vezes mais exato que o vetor: o seu erro cai como
$|\lambda_2/\lambda_1|^{2k}$. Se $c_1 = 0$ o método não enxerga $v_1$; um início aleatório torna isso
improvável, e o arredondamento traz $v_1$ de qualquer jeito. Se $|\lambda_1| = |\lambda_2|$, como para $2$ e
$-2$, ele nunca se acomoda.

### Exemplo resolvido

$`A = \begin{bmatrix} 2 & 1 \\ 1 & 2 \end{bmatrix}`$ tem autovalores $3$ e $1$. A partir de $x_0 = (1, 0)$:

| $k$ | $x_k$ (a menos do comprimento) | $\lambda_k = x_k^\top A x_k / x_k^\top x_k$ | erro | razão dos erros |
|---|---|---|---|---|
| 0 | $(1, 0)$ | $2$ | $1$ | |
| 1 | $(2, 1)$ | $14/5 = 2.8$ | $0.2$ | $0.2$ |
| 2 | $(5, 4)$ | $122/41 \approx 2.9756$ | $0.0244$ | $0.122$ |
| 3 | $(14, 13)$ | $1094/365 \approx 2.99726$ | $0.00274$ | $0.112$ |

A razão se aproxima de $(1/3)^2 \approx 0.111$, e $x_k$ se aproxima de $(1, 1)/\sqrt{2}$.

Na fofoca de Mossy Hollow (`examples/cat-gossip.txt`) cada coluna de $A$ soma 1, então
$\mathbf{1}^\top A = \mathbf{1}^\top$ e $1$ é um autovalor, o maior em tamanho. O seu autovetor, escalado para
somar 1, é a parte da fofoca que cada gato guarda no longo prazo: a distribuição estacionária de uma cadeia de
Markov, a ideia por trás de ordenar páginas da web pelos links.

### Iteração inversa e deflação

Os autovalores de $(A - sI)^{-1}$ são $1/(\lambda_i - s)$, e o maior deles pertence ao $\lambda_i$ mais perto
de $s$. Então o método da potência em $(A - sI)^{-1}$ acha o autovalor mais perto de qualquer
**deslocamento** $s$. O código fatora $A - sI$ uma vez pela LU e resolve com ela a cada passo, sem nunca formar
a inversa. Quanto mais perto o $s$, mais rápido converge: na matriz dos dragões o deslocamento $1$ levou 77
iterações para chegar a $\lambda = 1.441$, e o deslocamento $1.3$ levou 13.

Para uma $A$ simétrica com autovetores ortonormais, a **deflação de Hotelling** retira um par já achado:

$$
B = A - \lambda_1 v_1 v_1^\top \quad\Rightarrow\quad Bv_1 = 0,\quad Bv_i = \lambda_i v_i \ (i \ge 2),
$$

e o método da potência em $B$ acha $\lambda_2$. Para uma matriz de covariância, esses são as *componentes
principais*: as direções em que os dados mais se espalham. Os três autopares da covariância dos dragões são
$5.66$, $1.44$ e $0.40$, e o primeiro, quase só envergadura e comprimento da chama, explica
$5.66 / 7.5 \approx 75$% da variância total $`\mathrm{tr}\,A = 7.5`$.

### Custo

Cada iteração do método da potência custa um produto, $2n^2$ operações, e o número de iterações depende da
razão $|\lambda_2 / \lambda_1|$, não de $n$. A iteração inversa custa $\tfrac23 n^3$ uma vez e $2n^2$ por passo.

### No código

`linear_algebra/eigen.py`: `power_method` devolve um `EigenPair` com o valor, o vetor unitário, o número de
iterações, o resíduo $\lVert Av - \lambda v \rVert$ e o histórico das estimativas; `inverse_iteration` e
`symmetric_eigenpairs` se apoiam nele. `run eigen` imprime as primeiras estimativas e os seus erros.

## Erros comuns

- **Inverter para resolver.** `inv(A) @ b` faz cerca de três vezes o trabalho de uma fatoração e é menos
  exato; resolva com os fatores.
- **Confiar num resíduo pequeno.** Um método regressivamente estável sempre deixa um $\lVert Ax - b \rVert$
  pequeno, mesmo quando $x$ está errado em todos os dígitos: para $H_{12}$ o resíduo é minúsculo e o erro é
  $10^{-1}$. Olhe também $\kappa(A)$.
- **Testar singularidade com $\det A = 0$.** $\det(0.1 I_{100}) = 10^{-100}$ para uma matriz perfeitamente
  condicionada; é o número de condição, não o determinante, que diz se uma matriz é quase singular.
- **Usar as equações normais com colunas quase dependentes.** Ajustes polinomiais de grau alto e atributos em
  escalas muito diferentes deixam $\kappa(A)$ grande; $\kappa(A)^2$ pode então passar de $10^{16}$.
- **Comparar autovetores sem o sinal.** Se $v$ é autovetor, $-v$ também é; os testes os comparam a menos do
  sinal.

## Confira

1. Por que o pivoteamento parcial mantém todo multiplicador em $[-1, 1]$, e por que isso importa?
2. Uma matriz tem $\kappa(A) = 10^{10}$. Quantos dígitos certos, mais ou menos, se pode esperar na solução de
   $Ax = b$ em precisão dupla?
3. Mostre que $\kappa_2(A^\top A) = \kappa_2(A)^2$ usando os valores singulares de $A$.
4. Rode `solve examples/potion-shop.txt --no-pivoting` e explique a mensagem.
5. Com `eigen examples/dragon-measurements.txt --shift s`, ache um deslocamento que chegue a $\lambda = 0.397$
   em menos de dez iterações.
6. Ajuste `examples/snail-race.txt` com graus 1 e 2: o termo quadrático diz que o caracol acelera?

## Referências

- TREFETHEN, L. N.; BAU, D. Numerical Linear Algebra. SIAM, 1997. Condicionamento e estabilidade, QR de
  Householder, mínimos quadrados e o método da potência, em lições curtas.
- GOLUB, G. H.; VAN LOAN, C. F. Matrix Computations. 4. ed. Johns Hopkins University Press, 2013. A referência
  para os algoritmos e os seus custos: LU, Cholesky, QR e as iterações para autovalores.
- HIGHAM, N. J. Accuracy and Stability of Numerical Algorithms. 2. ed. SIAM, 2002. Análise de erros de
  arredondamento: por que a eliminação com pivoteamento parcial é regressivamente estável, e quando não é.
- ANTON, H.; RORRES, C. Álgebra linear com aplicações. 8. ed. Bookman, 2001. Um texto introdutório, em
  português, sobre sistemas, determinantes, inversas e autovalores.
- BOLDRINI, J. L. et al. Álgebra linear. 3. ed. HARBRA, 1986. Um texto introdutório, em português, sobre
  sistemas, determinantes e autovalores.
- LEON, S. J. Álgebra linear com aplicações. 4. ed. LTC, 1999. Um texto introdutório, em português, com
  aplicações.
- HOUSEHOLDER, A. S. Unitary Triangularization of a Nonsymmetric Matrix. Journal of the ACM, 5(4), 339–342,
  1958. As reflexões do QR.
- VON MISES, R.; POLLACZEK-GEIRINGER, H. Praktische Verfahren der Gleichungsauflösung. ZAMM, 9(1), 58–77,
  1929. O método da potência.
- HILBERT, D. Ein Beitrag zur Theorie des Legendre'schen Polynoms. Acta Mathematica, 18, 155–159, 1894. A
  matriz que leva o seu nome.
- LÄUCHLI, P. Jordan-Elimination und Ausgleichung nach kleinsten Quadraten. Numerische Mathematik, 3(1),
  226–240, 1961. A matriz que leva o seu nome.

Onde e quando cada entrada foi conferida está nas
[referências de matemática para computação](../../docs/references/mathematics-for-computing.md).
