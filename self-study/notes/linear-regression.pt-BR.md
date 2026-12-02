[English](linear-regression.md) · **Português**

# Regressão linear de três maneiras

A regressão linear ajusta um plano $\hat y = Xw + b$ aos pontos tornando pequenos os erros ao quadrado. É o
modelo mais simples do aprendizado de máquina e aquele em que todos os caminhos podem ser seguidos até o fim:
o mínimo tem forma fechada, a descida do gradiente chega ao mesmo ponto passo a passo, e as suas versões
penalizadas, Ridge e Lasso, mostram o que a regularização faz com os coeficientes. Este texto deriva cada
solução e explica por que elas concordam, e quando não concordam.

**Antes de ler:** matrizes, a transposta e a derivada de uma função de várias variáveis; as fatorações da
[álgebra linear computacional](../../mathematics-for-computing/notes/linear-algebra.pt-BR.md) (Cholesky, QR,
o método das potências e o número de condição).
**Neste repositório:** [regressão linear de três maneiras](../machine-learning/linear-regression/README.pt-BR.md);
o passo seguinte, a classificação, está em [Regressão logística e Naive Bayes](logistic-regression-and-naive-bayes.pt-BR.md).

```mermaid
flowchart LR
    P[mínimo do erro quadrático] --> OLS[mínimos quadrados]
    P --> R[Ridge: + alpha ||w||^2]
    P --> L[Lasso: + alpha ||w||_1]
    OLS --> NE[equações normais, Cholesky]
    OLS --> QR[QR de X]
    OLS --> GD[descida em lote, mini-lote, estocástica]
    R --> NE
    R --> QR
    R --> GD
    L --> CD[descida por coordenadas]
```

## Mínimos quadrados

Há $n$ amostras, cada uma uma linha $x_i^\top$ de $d$ variáveis na matriz $X$, e um alvo $y_i$. O modelo prevê
$\hat y_i = x_i^\top w + b$ e paga o resíduo ao quadrado $r_i = \hat y_i - y_i$:

```math
\min_{w, b} \; \lVert X w + b\mathbf 1 - y \rVert^2 = \sum_{i=1}^{n} (x_i^\top w + b - y_i)^2 .
```

### O intercepto pela centralização

A derivada em $b$ é $2\sum_i r_i$, então no mínimo os resíduos somam zero, o que dá $b = \bar y - \bar x^\top w$
com $\bar x$ e $\bar y$ as médias. Pondo esse $b$ de volta, o problema em $w$ é o mesmo sobre dados
centralizados, $X_c = X - \mathbf 1 \bar x^\top$ e $y_c = y - \bar y$, sem intercepto. O trabalho resolve $w$
nos dados centralizados e depois calcula $b$; é também assim que uma penalidade sobre $w$ deixa $b$ de fora.

### As equações normais

O objetivo $\lVert X_c w - y_c \rVert^2 = w^\top X_c^\top X_c w - 2 w^\top X_c^\top y_c + y_c^\top y_c$ é uma
quadrática em $w$. O seu gradiente $2X_c^\top X_c w - 2X_c^\top y_c$ se anula em

```math
X_c^\top X_c \, w = X_c^\top y_c ,
```

as **equações normais**: o resíduo é ortogonal (normal) a cada coluna de $X$. Quando as colunas são
independentes, $A = X_c^\top X_c$ é simétrica positiva definida, então se fatora como $A = LL^\top$
(Cholesky), e duas resoluções triangulares, $Lz = X_c^\top y_c$ e depois $L^\top w = z$, dão $w$.

### Exemplo resolvido

Quatro pontos: $x = (0, 1, 2, 3)$, $y = (1, 2, 2, 4)$. As médias são $\bar x = 1{,}5$ e $\bar y = 2{,}25$,
então $x_c = (-1{,}5;\ -0{,}5;\ 0{,}5;\ 1{,}5)$ e $y_c = (-1{,}25;\ -0{,}25;\ -0{,}25;\ 1{,}75)$. Com uma
variável, a equação normal é uma divisão:

$$
w = \frac{\sum x_c y_c}{\sum x_c^2} = \frac{1{,}875 + 0{,}125 - 0{,}125 + 2{,}625}{2{,}25 + 0{,}25 + 0{,}25 + 2{,}25} = \frac{4{,}5}{5} = 0{,}9,
\qquad b = 2{,}25 - 0{,}9 \cdot 1{,}5 = 0{,}9 .
$$

A reta ajustada é $\hat y = 0{,}9x + 0{,}9$, os resíduos são $(-0{,}1;\ -0{,}2;\ 0{,}7;\ -0{,}4)$, e somam 0.

### QR, e por que guarda mais dígitos

Formar $X^\top X$ eleva ao quadrado o número de condição: $\kappa(X^\top X) = \kappa(X)^2$. Com
$\kappa(X) = 10^9$, as equações normais trabalham com $\kappa = 10^{18}$, além dos $10^{16}$ que um double
consegue distinguir, e o Cholesky encontra um pivô que arredonda para zero ou menos. O caminho por **QR**
nunca forma $X^\top X$: com $X_c = QR$, $Q$ preserva comprimentos, então

$$
\lVert X_c w - y_c \rVert^2 = \lVert R w - Q^\top y_c \rVert^2 + \lVert (I - QQ^\top) y_c \rVert^2 ,
$$

e só o primeiro termo depende de $w$: resolva o sistema triangular $Rw = Q^\top y_c$. Custa cerca do dobro do
Cholesky, $2nd^2$ contra $nd^2$ operações para $n \gg d$, e trabalha com o próprio $\kappa(X)$.

### Custo

Montar $X^\top X$ custa $O(nd^2)$ e o Cholesky $O(d^3/3)$; o QR de Householder custa $O(2nd^2)$. Para poucas
variáveis e muitas linhas, os dois são um punhado de passadas pelos dados, e por isso a forma fechada é a
primeira escolha quando $d$ é pequeno.

### No código

`regression/closed_form.py`: `normal_equation(X, y, "cholesky")` chama `lstsq_normal` de
`mathematics-for-computing/linear-algebra`, e `"qr"` chama `lstsq_qr`. O teste
`test_qr_survives_nearly_equal_columns_where_cholesky_breaks` monta duas colunas que diferem em $10^{-9}$.

## Ridge

Quando as variáveis são correlacionadas ou muitas, os mínimos quadrados deixam os coeficientes crescerem,
com sinais opostos, para ajustar o ruído. O **Ridge** cobra pelo tamanho:

```math
\min_{w, b} \; \lVert X w + b\mathbf 1 - y \rVert^2 + \alpha \lVert w \rVert^2 ,
```

o objetivo do `Ridge` do scikit-learn. Igualando a zero o gradiente $2X_c^\top(X_c w - y_c) + 2\alpha w$,

```math
(X_c^\top X_c + \alpha I)\, w = X_c^\top y_c .
```

A matriz é positiva definida para todo $\alpha > 0$, mesmo quando $X_c^\top X_c$ é singular, então o Cholesky
sempre funciona. O mesmo $w$ é a solução de mínimos quadrados de um sistema mais alto, porque o seu resíduo é
exatamente o objetivo do Ridge:

```math
\begin{pmatrix} X_c \\ \sqrt{\alpha}\, I \end{pmatrix} w \approx \begin{pmatrix} y_c \\ 0 \end{pmatrix},
\qquad \left\lVert \begin{pmatrix} X_c w - y_c \\ \sqrt{\alpha}\, w \end{pmatrix} \right\rVert^2 = \lVert X_c w - y_c \rVert^2 + \alpha\lVert w \rVert^2 ,
```

que o QR resolve sem elevar ao quadrado o número de condição.

### Encolhimento

Com a decomposição em valores singulares $X_c = U D V^\top$, a solução é

```math
w_{\text{ridge}} = \sum_{j} \frac{d_j}{d_j^2 + \alpha}\, (u_j^\top y_c)\, v_j ,
```

enquanto os mínimos quadrados têm $1/d_j$ no lugar de $d_j/(d_j^2 + \alpha)$. Cada direção é encolhida por
$d_j^2/(d_j^2 + \alpha)$: as direções em que os dados variam pouco ($d_j$ pequeno), as que amplificam o ruído,
são as mais encolhidas. Nenhum coeficiente chega a zero com $\alpha$ finito.

### Exemplo resolvido

Os quatro pontos com $\alpha = 1$: $w = 4{,}5/(5 + 1) = 0{,}75$ e $b = 2{,}25 - 0{,}75 \cdot 1{,}5 = 1{,}125$.
A inclinação foi de 0,9 em direção a 0, e o intercepto absorveu a diferença, já que não é penalizado.

## Descida do gradiente

Para um problema grande ou que chega aos poucos, ou como primeiro passo para modelos sem forma fechada,
chega-se ao mínimo por passos contra o gradiente. O trabalho divide o objetivo por $2n$, o que mantém o
mínimo e faz do gradiente uma média sobre as amostras:

$$
J(w, b) = \frac{1}{2n}\lVert X w + b\mathbf 1 - y \rVert^2 + \frac{\alpha}{2n}\lVert w \rVert^2,
\qquad \nabla_w J = \frac{1}{n} X^\top r + \frac{\alpha}{n} w, \qquad \frac{\partial J}{\partial b} = \frac{1}{n}\sum_i r_i .
$$

### Como funciona

```text
w <- 0, b <- 0
repita até ||gradiente|| <= tol:
    r <- X w + b - y
    w <- w - eta * (X^T r / n + alpha w / n)
    b <- b - eta * média(r)
```

### O passo e o número de condição

$J$ é uma quadrática cuja hessiana é $H = \tilde X^\top \tilde X / n$ (mais $\alpha/n$ em $w$), com
$`\tilde X = [X \; \mathbf 1]`$. Com $L$ o seu maior autovalor e $\mu$ o menor, um passo $\eta = 1/L$ nunca
aumenta $J$, e o erro encolhe a cada passo por pelo menos o fator

$$
1 - \frac{\mu}{L} = 1 - \frac{1}{\kappa(H)} .
$$

Então o número de passos cresce com $\kappa(H)$: cerca de $\tfrac{\kappa}{2}\ln(1/\varepsilon)$ para reduzir
$J - J^\ast$ por um fator $\varepsilon$. Um passo acima de $2/L$ faz a direção de $L$ crescer e a execução
divergir. O trabalho acha $L$ com o método das potências e $\mu$ com a iteração inversa com deslocamento 0.
[Métodos numéricos](../../mathematics-for-computing/notes/numerical-methods.pt-BR.md#a-descida-do-gradiente-é-euler)
explica o limite $2/L$ como a estabilidade do método de Euler.

### Exemplo resolvido

Os quatro pontos. $`\tilde X^\top \tilde X / 4 = \begin{pmatrix} 3{,}5 & 1{,}5 \\ 1{,}5 & 1 \end{pmatrix}`$ tem
autovalores $4{,}2026$ e $0{,}2974$, então $\eta = 1/L = 0{,}2380$ e $\kappa = 14{,}1$. Em $w = b = 0$,
$r = -y$ e

$$
J = \frac{1 + 4 + 4 + 16}{8} = 3{,}125, \qquad \frac{\partial J}{\partial w} = \frac{0 - 2 - 4 - 12}{4} = -4{,}5, \qquad \frac{\partial J}{\partial b} = -\frac{9}{4} .
$$

Um passo dá $w = 1{,}0708$, $b = 0{,}5354$ e $J = 0{,}1116$; o mínimo é $J^\ast = 0{,}0875$ em
$w = b = 0{,}9$.

### Escala das variáveis

$\kappa(H)$ depende das unidades das variáveis. No Airfoil Self-Noise a frequência chega a 20000 Hz e a
espessura do lado de sucção a 0,06 m, e a hessiana das variáveis brutas tem $\kappa \approx 2{,}7 \times 10^{11}$:
a descida com $\eta = 1/L$ se arrasta ao longo da espessura e não converge depois de milhares de passos.

| escala | $\kappa(H)$ | passos até $J - J^\ast \le 10^{-6} J^\ast$ |
|---|---|---|
| nenhuma | $2{,}68 \times 10^{11}$ | mais de 5000 |
| mín-máx, para $[0, 1]$ | 153 | 1014 |
| padronizada, média 0 e desvio padrão 1 | 12,1 | 62 |

O escalonador aprende o deslocamento e a escala só nas linhas de treino. A forma fechada não liga para
unidades: dá as mesmas previsões com qualquer escala.

### Mini-lotes e linhas isoladas

Um **mini-lote** $B$ de $m$ linhas estima o gradiente com $\frac{1}{m}X_B^\top r_B + \frac{\alpha}{n}w$. Numa
passada que cobre cada linha uma vez, a média dessas estimativas é o gradiente completo: cada passo é não
enviesado, mas ruidoso, e o ruído não some no mínimo. Com taxa constante, os iterados acabam vagando em volta
de $w^\ast$. Dois remédios:

- **Uma taxa decrescente.** Robbins e Monro mostraram que os iterados convergem quando
  $\sum_t \eta_t = \infty$ (os passos alcançam qualquer lugar) e $\sum_t \eta_t^2 < \infty$ (o ruído soma
  algo finito). O cronograma **inverso** $\eta_t = \eta_0/(1 + t/\tau)$, com $t$ contado em épocas, atende
  às duas. O **exponencial**, $\eta_0 \gamma^t$, tem $\sum_t \eta_t < \infty$: depois de um tempo para de se
  mover, onde quer que esteja.
- **A média.** Polyak e Juditsky mostraram que a média dos iterados converge na melhor taxa mesmo quando
  cada iterado vaga. O trabalho tira a média dos iterados da segunda metade das épocas.

A primeira taxa é $1/L$ para o lote inteiro e $`\min(1/L, \; m/\max_i \lVert(x_i, 1)\rVert^2)`$ para $m$ linhas,
já que uma linha sozinha pode curvar $J$ em até $\lVert(x_i, 1)\rVert^2$.

| lote | atualizações por época | cada atualização | ruído |
|---|---|---|---|
| todas as $n$ linhas | 1 | $O(nd)$ | nenhum |
| $m$ linhas | $\lceil n/m \rceil$ | $O(md)$ | cai como $1/m$ |
| 1 linha | $n$ | $O(d)$ | o maior |

### Conferindo o gradiente

Um gradiente com o sinal trocado ou sem o $1/n$ ainda deixa a descida rodar, para o lugar errado. Cada
componente é comparado com a diferença central $\big(J(w + h e_j) - J(w - h e_j)\big)/2h$, cujo erro é
$O(h^2)$; para uma quadrática como $J$ ela é exata a menos de arredondamento. O trabalho confere os gradientes
simples, com Ridge e de mini-lote em pontos aleatórios, com erros abaixo de $10^{-7}$.

### No código

`regression/descent.py`: `loss_and_gradient`, `smoothness` (o método das potências sobre $H$), `Schedule` e
`descend(X, y, alpha, batch_size, epochs, schedule, average=...)`. `regression/gradient_check.py` guarda as
diferenças finitas.

## Lasso

O Ridge encolhe mas mantém todas as variáveis. O **Lasso** cobra os valores absolutos,

$$
P(w) = \frac{1}{2n}\lVert y_c - X_c w \rVert^2 + \alpha \lVert w \rVert_1 ,
$$

o objetivo do `Lasso` do scikit-learn, e o seu mínimo tem coeficientes **exatamente zero**: ele seleciona
variáveis. $\lvert w_j \rvert$ não tem derivada em 0, então não há forma fechada, e a descida do gradiente
simples não pousa em zeros.

### O limiar suave

Fixe todas as coordenadas menos $w_j$. Com $r$ o resíduo do $w$ atual, defina

$$
\rho_j = \frac{1}{n} x_j^\top (r + x_j w_j), \qquad z_j = \frac{1}{n}\lVert x_j \rVert^2 .
$$

Então $P$, como função só de $w_j$, é $\tfrac{z_j}{2} w_j^2 - \rho_j w_j + \alpha\lvert w_j \rvert$ mais uma
constante. Para $w_j > 0$ o mínimo está em $(\rho_j - \alpha)/z_j$, que só vale se $\rho_j > \alpha$; do mesmo
modo para $w_j < 0$; e quando $\lvert\rho_j\rvert \le \alpha$ o melhor é $w_j = 0$. Juntando:

```math
w_j = \frac{S(\rho_j, \alpha)}{z_j}, \qquad S(\rho, \alpha) = \mathrm{sinal}(\rho)\,\max(\lvert\rho\rvert - \alpha, 0).
```

A **descida por coordenadas** percorre $j = 1, \dots, d$ e repete, atualizando $r$ depois de cada mudança.
Cada volta custa $O(nd)$, e $P$ nunca sobe.

### Exemplo resolvido

Os quatro pontos têm $\rho = 4{,}5/4 = 1{,}125$ e $z = 5/4 = 1{,}25$. Com $\alpha = 0{,}5$,
$w = (1{,}125 - 0{,}5)/1{,}25 = 0{,}5$; com $\alpha \ge 1{,}125$, $w = 0$. Em geral, todo coeficiente é zero
quando

$$
\alpha \ge \alpha_{\max} = \frac{1}{n}\lVert X_c^\top y_c \rVert_\infty ,
$$

já que em $w = 0$ todo $\lvert\rho_j\rvert \le \alpha$.

### Quando parar: o gap de dualidade

O Lasso tem um problema dual, $D(\nu) = \frac{1}{n}\nu^\top y_c - \frac{1}{2n}\lVert\nu\rVert^2$ sobre
$\lVert X_c^\top \nu \rVert_\infty \le n\alpha$, cujo máximo é igual ao mínimo de $P$. O resíduo escalado para
ser viável, $`\nu = s\,r`$ com $s = \min(1, n\alpha/\lVert X_c^\top r\rVert_\infty)$, dá um gap
$P(w) - D(\nu) \ge P(w) - P(w^\ast) \ge 0$. Quando o gap é minúsculo, $w$ é tão bom quanto o mínimo, quaisquer
que tenham sido os passos. O trabalho para quando o gap fica abaixo de $10^{-12}$ vezes $P(0)$.

### As condições de otimalidade

No mínimo, $`\frac{1}{n}x_j^\top r = \alpha\,\mathrm{sinal}(w_j)`$ para todo $w_j \neq 0$, e
$\lvert\frac{1}{n}x_j^\top r\rvert \le \alpha$ para todo $w_j = 0$: uma variável fica de fora enquanto a sua
correlação com o resíduo está abaixo de $\alpha$. Com colunas ortonormais ($X_c^\top X_c / n = I$) as
coordenadas não interagem, e o Lasso é o limiar suave dos mínimos quadrados, $w_j = S(w_j^{\text{mq}}, \alpha)$.

### No código

`regression/lasso.py`: `soft_threshold`, `duality_gap`, `alpha_max`, `lasso` e `lasso_path`.

## Caminhos de regularização

O **caminho** é a curva dos coeficientes conforme $\alpha$ varia. No Ridge ele é suave, e todos os
coeficientes se aproximam de zero juntos. No Lasso ele é linear por partes: começando em $\alpha_{\max}$ com
tudo zero, as variáveis entram uma a uma conforme $\alpha$ cai, na ordem da sua correlação com o que falta
explicar. Cada ponto do caminho do Lasso parte do anterior (um **início aquecido**), então poucas voltas
bastam.

Na feira de abóboras inventada do trabalho, doze medidas das quais quatro importam (água, chuva, adubo e dias
no pé), o Lasso mantém exatamente essas quatro em $\alpha = 1{,}5$; o primeiro pedaço de folclore, as músicas
cantadas para a abóbora, entra perto de $\alpha = 1$, e os gnomos só abaixo de $\alpha = 0{,}3$, mais ou menos.

## Erros comuns

- **Penalizar o intercepto.** Centralizar antes, ou deixar $b$ fora da penalidade, mantém as previsões
  independentes da origem de $y$.
- **Escalar com as linhas de teste.** A média e o desvio padrão vêm só da parte de treino; senão o teste vaza
  para o modelo.
- **Comparar penalidades entre bibliotecas sem a sua escala.** O `Ridge` penaliza $\alpha\lVert w\rVert^2$
  contra uma soma de quadrados, o `Lasso` $\alpha\lVert w\rVert_1$ contra uma média dividida por 2. O mesmo
  número significa forças diferentes.
- **Julgar a descida estocástica pelo último iterado.** Com taxa constante ela vaga em volta do mínimo; tire a
  média dos iterados ou diminua a taxa.
- **Esperar que o Ridge selecione variáveis.** Só a penalidade $\ell_1$ dá zeros exatos.

## Confira

1. Por que o resíduo dos mínimos quadrados soma zero quando há intercepto?
2. Com $\kappa(X) = 10^7$, quantos dígitos significativos as equações normais podem perder? E o QR?
3. Rode `./run self-study/machine-learning/linear-regression run scaling --dataset ice-cream`. Qual escala
   converge primeiro, e como o número de passos se relaciona com $\kappa$?
4. Para os quatro pontos, em que $\alpha$ o Lasso zera $w$? Confira com a fórmula de $\alpha_{\max}$.
5. Rode `descent --schedule exponential --decay 0.5` e explique onde a execução estocástica para.

## Referências

- HASTIE, T.; TIBSHIRANI, R.; FRIEDMAN, J. The Elements of Statistical Learning. 2. ed. Springer, 2009.
  Capítulo 3: mínimos quadrados, o Ridge com os valores singulares, o Lasso e o seu caminho.
- BISHOP, C. M. Pattern Recognition and Machine Learning. Springer, 2006. Capítulo 3: modelos lineares de
  regressão, mínimos quadrados regularizados e aprendizado sequencial (estocástico).
- MURPHY, K. P. Machine Learning: A Probabilistic Perspective. MIT Press, 2012. Capítulo 7 (regressão
  linear) e capítulo 13 (modelos esparsos e descida por coordenadas para o Lasso).
- BOYD, S.; VANDENBERGHE, L. Convex Optimization. Cambridge University Press, 2004. Seção 9.3: a descida do
  gradiente e a sua dependência do número de condição.
- HOERL, A. E.; KENNARD, R. W. Ridge regression, 1970; TIBSHIRANI, R. Regression shrinkage and selection via
  the lasso, 1996; FRIEDMAN, J.; HASTIE, T.; TIBSHIRANI, R. Regularization paths via coordinate descent,
  2010; ROBBINS, H.; MONRO, S. A stochastic approximation method, 1951; POLYAK, B. T.; JUDITSKY, A. B.
  Acceleration of stochastic approximation by averaging, 1992.

Os DOIs e ISBNs, e onde foram conferidos, estão nas [referências de estudo por conta própria](../../docs/references/self-study.md).
