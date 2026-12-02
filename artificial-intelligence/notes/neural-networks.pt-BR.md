[English](neural-networks.md) · **Português**

# Redes neurais

Uma rede neural é uma função feita de muitas funções pequenas: cada unidade faz uma soma ponderada das suas
entradas e a passa por uma ativação não linear. Os pesos são aprendidos pela descida do gradiente, e a
retropropagação é o jeito de calcular esse gradiente para todos os pesos ao custo de cerca de duas passadas
pela rede. Este texto constrói a ideia de um neurônio até um perceptron multicamadas, com os números que os
comandos do trabalho imprimem.

**Antes de ler:** derivadas e a regra da cadeia, vetores e produtos de matrizes.
**Neste repositório:** [neural-networks](../neural-networks/README.pt-BR.md), em que cada seção abaixo é um
comando de `python -m neuralnet`.

## Um neurônio

Um neurônio dá a cada entrada $x_j$ um peso $w_j$, soma um viés $b$ e comprime o resultado com uma ativação.
Com a sigmoide a saída fica entre 0 e 1 e é lida como a probabilidade da classe 1:

$$
z = \sum_{j} w_j x_j + b = \mathbf{w}\cdot\mathbf{x} + b, \qquad
a = \sigma(z) = \frac{1}{1 + e^{-z}}
$$

A sigmoide vale $1/2$ em $z = 0$, tende a 1 para $z$ grande e a 0 para $z$ muito negativo. A sua derivada
tem uma forma conveniente, $`\sigma'(z) = \sigma(z)\,(1 - \sigma(z))`$, que vale no máximo $1/4$. O conjunto
dos pontos em que $a = 1/2$ é o hiperplano $\mathbf{w}\cdot\mathbf{x} + b = 0$, então um neurônio separa
classes com uma reta (em duas dimensões); treinado com a entropia cruzada abaixo, ele é a regressão
logística.

### Exemplo resolvido

O Whiskers, um gato inventado, comeu 1 petisco e ouve o aspirador a 42 dB. Padronizados, esses
valores são $\mathbf{x} = (-0.7532, -1.1482)$. Com $\mathbf{w} = (2.5, -1.25)$ e $b = 1$
(`python -m neuralnet neuron`):

$$
z = 2.5 \cdot (-0.7532) + (-1.25)\cdot(-1.1482) + 1 = 0.5522, \qquad a = \sigma(0.5522) = 0.6347
$$

$a \ge 0.5$, então o neurônio diz que o gato ronrona, e acerta.

### Custo

$d$ multiplicações e somas por amostra, $O(nd)$ para $n$ amostras com $d$ entradas.

## Descida do gradiente

Aprender é escolher $\mathbf{w}$ e $b$ que deixem uma perda pequena. Para rótulos $`y \in \{0, 1\}`$, a
entropia cruzada binária pune com força uma resposta errada dada com confiança:

$$
L = -\frac{1}{n}\sum_{i=1}^{n}\left[y_i \ln a_i + (1 - y_i)\ln(1 - a_i)\right]
$$

A descida do gradiente move cada parâmetro um passo pequeno $\eta$ (a taxa de aprendizado) contra a sua
derivada, porque o gradiente negativo é a direção em que a perda cai mais depressa:

```math
\theta \leftarrow \theta - \eta\,\frac{\partial L}{\partial \theta}
```

### Como funciona

Pela regra da cadeia, $\partial L/\partial w_j = (\partial L/\partial a)(\partial a/\partial z)(\partial z/\partial w_j)$.
Para uma amostra, $\partial L/\partial a = -y/a + (1-y)/(1-a) = (a - y)/(a(1-a))$ e
$\partial a/\partial z = a(1-a)$, então os dois fatores se cancelam:

$$
\frac{\partial L}{\partial z_i} = \frac{a_i - y_i}{n}, \qquad
\frac{\partial L}{\partial \mathbf{w}} = \frac{1}{n} X^{\top}(\mathbf{a} - \mathbf{y}), \qquad
\frac{\partial L}{\partial b} = \frac{1}{n}\sum_i (a_i - y_i)
$$

```text
repita a cada época:
    a  <- sigmoid(X w + b)              cálculo direto para todas as amostras
    g  <- (a - y) / n                   dL/dz
    w  <- w - eta X^T g
    b  <- b - eta soma(g)
```

Com o erro quadrático $L = \frac{1}{2n}\sum (a - y)^2$ o fator $a(1-a)$ não se cancela:
$`\partial L/\partial z = (a - y)\,a(1-a)/n`$. Quando o neurônio erra com confiança, $a(1-a)$ fica perto de 0
e o aprendizado quase para; `python -m neuralnet descent --loss mse` mostra o começo mais lento.

### Exemplo resolvido

O gato do exemplo anterior ronrona, $y = 1$, e $a = 0.6347$, então a perda dessa amostra é
$-\ln 0.6347 = 0.4547$. O gradiente é

```math
a - y = -0.3653, \qquad \frac{\partial L}{\partial \mathbf{w}} = (a - y)\,\mathbf{x} = (0.2752,\ 0.4195), \qquad
\frac{\partial L}{\partial b} = -0.3653
```

Um passo com $\eta = 0.5$ dá $\mathbf{w} = (2.3624, -1.4597)$ e $b = 1.1827$. Agora $a = 0.7464$ e a perda
é $0.2925$: o passo levou a saída na direção do rótulo. Nos 60 gatos de `treats`, 60 épocas disso levam a
perda média de 0,9338 para 0,1953 (`python -m neuralnet descent`).

### Custo

Uma época de descida com o lote inteiro é um cálculo direto e um produto $X^{\top}\mathbf{g}$: $O(nd)$.

## O perceptron multicamadas

Um neurônio traça uma fronteira reta. O Whiskers ronrona quando dormiu bem e a casa está quieta, ou
quando dormiu mal mas ganhou três petiscos; nenhuma reta separa esses gatos. Uma camada oculta de unidades,
cada uma traçando a sua reta, seguida de uma camada de saída que as combina, consegue.

```mermaid
flowchart LR
    x1((nap)) --> h1((h1))
    x1 --> h2((h2))
    x1 --> h3((h3))
    x2((treats)) --> h1
    x2 --> h2
    x2 --> h3
    x3((brushed)) --> h1
    x3 --> h2
    x3 --> h3
    x4((vacuum)) --> h1
    x4 --> h2
    x4 --> h3
    h1 --> o1((hisses))
    h1 --> o2((purrs))
    h2 --> o1
    h2 --> o2
    h3 --> o1
    h3 --> o2
```

### Como funciona

Ponha as amostras nas linhas de $A^{[0]} = X$. A camada $l$ tem uma matriz de pesos $W^{[l]}$ com uma linha
por unidade da camada anterior e uma coluna por unidade sua, e um vetor de vieses $\mathbf{b}^{[l]}$, somado a
cada linha:

```math
Z^{[l]} = A^{[l-1]}W^{[l]} + \mathbf{b}^{[l]}, \qquad A^{[l]} = f^{[l]}\!\left(Z^{[l]}\right)
```

Na rede 4-3-2, $W^{[1]}$ é 4×3 (12 pesos) e $W^{[2]}$ é 3×2 (6 pesos); com os vieses, 23 parâmetros. Sem um
$f$ não linear as duas camadas se reduziriam a uma matriz $W^{[1]}W^{[2]}$ e traçariam uma reta de novo.

As duas saídas aqui são duas sigmoides, uma por classe, cada uma com a sua entropia cruzada. Com mais classes,
uma saída softmax, $a_k = e^{z_k}/\sum_j e^{z_j}$, faz as saídas somarem 1, e a sua perda é a entropia
cruzada $-\sum_k y_k \ln a_k$; para os dois pares, $\partial L/\partial Z^{[L]} = (A^{[L]} - Y)/n$.

### Exemplo resolvido

O primeiro gato de `mood` cochilou 1,5 h, comeu 5 petiscos, foi escovado há 68 minutos e ouve 65 dB; ele
ronrona. Com os pesos iniciais da semente 1 (`python -m neuralnet forward`):

| grandeza | valor |
|---|---|
| $\mathbf{z}^{[1]} = \mathbf{x}W^{[1]} + \mathbf{b}^{[1]}$ | $(0.4962,\ -0.5289,\ 0.1531)$ |
| $\mathbf{a}^{[1]} = \sigma(\mathbf{z}^{[1]})$ | $(0.6216,\ 0.3708,\ 0.5382)$ |
| $\mathbf{z}^{[2]} = \mathbf{a}^{[1]}W^{[2]} + \mathbf{b}^{[2]}$ | $(-0.5216,\ -0.2751)$ |
| $\mathbf{a}^{[2]} = \sigma(\mathbf{z}^{[2]})$ | $(0.3725,\ 0.4317)$ para (sibila, ronrona) |

A rede sem treino pende para "ronrona", mas por pouco; a perda dessa amostra é
$-\ln(1 - 0.3725) - \ln 0.4317 = 0.4660 + 0.8400 = 1.3061$.

### Custo

Uma camada com $s_{l-1}$ entradas e $s_l$ unidades custa $`n\,s_{l-1}s_l`$ multiplicações, então o cálculo
direto inteiro é $`O\!\left(n \sum_l s_{l-1}s_l\right)`$, linear no número de pesos.

## Retropropagação

Para treinar a rede precisamos de $\partial L/\partial W^{[l]}$ para cada camada. Calcular cada derivada por
si repetiria a maior parte do trabalho; a retropropagação calcula o sinal de erro de cada camada uma vez, da
saída para a entrada, e o reaproveita.

### Como funciona

Defina $\boldsymbol{\delta}^{[l]} = \partial L/\partial \mathbf{z}^{[l]}$, a sensibilidade da perda às
pré-ativações da camada $l$. Para uma amostra, escrita com vetores coluna como
$\mathbf{z}^{[l]} = W^{[l]\top}\mathbf{a}^{[l-1]} + \mathbf{b}^{[l]}$:

1. Na saída, com um par canônico (sigmoide e entropia cruzada binária, ou softmax e entropia cruzada),
   $\boldsymbol{\delta}^{[L]} = \mathbf{a}^{[L]} - \mathbf{y}$. Com outra perda,
   $\boldsymbol{\delta}^{[L]} = \partial L/\partial \mathbf{a}^{[L]} \odot f'(\mathbf{z}^{[L]})$.
2. Voltando, $\mathbf{z}^{[l]}$ só afeta a perda por meio de $\mathbf{z}^{[l+1]}$, então, pela regra da cadeia,

   $`\displaystyle \boldsymbol{\delta}^{[l]} = \left(W^{[l+1]}\boldsymbol{\delta}^{[l+1]}\right)\odot f'\!\left(\mathbf{z}^{[l]}\right)`$
3. Cada peso $W^{[l]}_{jk}$ multiplica $a^{[l-1]}_j$ em $z^{[l]}_k$, portanto

   $`\displaystyle \frac{\partial L}{\partial W^{[l]}} = \mathbf{a}^{[l-1]}\left(\boldsymbol{\delta}^{[l]}\right)^{\top}, \qquad \frac{\partial L}{\partial \mathbf{b}^{[l]}} = \boldsymbol{\delta}^{[l]}`$

```text
direto:  guarde z[l] e a[l] de cada camada
delta <- a[L] - y
para l = L até 1:
    dW[l] <- externo(a[l-1], delta)
    db[l] <- delta
    se l > 1: delta <- (W[l] delta) * f'(z[l-1])
```

Para um lote, os mesmos passos rodam em matrizes, uma linha por amostra. O delta da saída é dividido por $n$
porque a perda é uma média, os produtos externos se somam num produto só, e o gradiente do viés soma as
linhas:

```math
\Delta^{[L]} = \frac{1}{n}\left(A^{[L]} - Y\right), \qquad
\Delta^{[l]} = \left(\Delta^{[l+1]}W^{[l+1]\top}\right)\odot f'\!\left(Z^{[l]}\right), \qquad
\frac{\partial L}{\partial W^{[l]}} = A^{[l-1]\top}\Delta^{[l]}
```

Então o gradiente de um lote é exatamente a média dos gradientes das suas amostras, fato que os testes usam
para conferir uma forma contra a outra.

### Exemplo resolvido

Para o gato acima, $\mathbf{y} = (0, 1)$ (`python -m neuralnet backprop`):

$$
\boldsymbol{\delta}^{[2]} = \mathbf{a}^{[2]} - \mathbf{y} = (0.3725,\ -0.5683)
$$

A primeira linha de $\partial L/\partial W^{[2]}$ é $`a^{[1]}_1\,\boldsymbol{\delta}^{[2]} = 0.6216\cdot(0.3725, -0.5683) = (0.2315, -0.3533)`$.
Para a primeira unidade oculta, os seus pesos para as saídas são $(-0.0588, -0.4629)$ e
$`\sigma'(z^{[1]}_1) = 0.6216\,(1 - 0.6216) = 0.2352`$:

$$
\delta^{[1]}_1 = \left(0.3725\cdot(-0.0588) + (-0.5683)\cdot(-0.4629)\right)\cdot 0.2352
= 0.2412 \cdot 0.2352 = 0.0567
$$

O mesmo para as outras duas unidades dá $\boldsymbol{\delta}^{[1]} = (0.0567, 0.0391, -0.0726)$, e
$\partial L/\partial W^{[1]} = \mathbf{x}^{\top}\boldsymbol{\delta}^{[1]}$, uma matriz 4×3 cuja primeira linha é
$-1.1929\cdot\boldsymbol{\delta}^{[1]} = (-0.0677, -0.0466, 0.0866)$.

### Custo

A passada para trás multiplica por cada $W^{[l]}$ uma vez e forma um produto por camada para o gradiente dos
pesos: cerca de duas vezes o cálculo direto, $`O\!\left(n\sum_l s_{l-1}s_l\right)`$. Calcular cada uma das $P$
derivadas separadamente por diferenças finitas custaria $O(P)$ cálculos diretos.

## Conferência do gradiente

Uma passada para trás com um erro muitas vezes ainda treina, só que pior, e o erro passa despercebido. A
conferência compara cada derivada analítica com uma numérica, calculada só a partir da perda.

### Como funciona

Mova um parâmetro de $+h$ e de $-h$, recalcule a perda e divida:

```math
\frac{\partial L}{\partial\theta_j} \approx \frac{L(\theta + h\,\mathbf{e}_j) - L(\theta - h\,\mathbf{e}_j)}{2h}
```

Pelo teorema de Taylor, os termos de ordem $h^2$ se cancelam na diferença central, então o seu erro é
$O(h^2)$, contra $O(h)$ da diferença de um lado só. Um $h$ pequeno demais deixa o erro de arredondamento das
duas perdas, cerca de $10^{-16}/h$, dominar; $h = 10^{-5}$ equilibra os dois em precisão dupla. A comparação
usa o erro relativo, que não depende da escala do gradiente:

$$
\text{erro} = \frac{|g - \tilde g|}{|g| + |\tilde g|}
$$

Uma passada para trás correta dá $10^{-7}$ ou menos; uma errada dá algo entre $10^{-1}$ e 1.

### Exemplo resolvido

Para $f(\theta) = \theta^3$ em $\theta = 2$ com $h = 0.01$:
$\left(2.01^3 - 1.99^3\right)/0.02 = (8.120601 - 7.880599)/0.02 = 12.0001$, contra o exato $f'(2) = 12$. O
erro, $10^{-4} = h^2$, é o $O(h^2)$ da fórmula. Na rede 4-3-2 (`python -m neuralnet gradcheck`), cada matriz
das duas camadas concorda dentro de cerca de $10^{-8}$. Tirar o fator $f'(z)$ do delta oculto, um erro
clássico, faz o erro de $W^{[1]}$ saltar acima de $0.1$; um teste de unidade faz exatamente isso.

### Custo

Dois cálculos diretos por parâmetro: $O(P)$ passadas para $P$ parâmetros, então só para redes pequenas e lotes
pequenos.

## Momento e taxa de aprendizado

A descida do gradiente pura ziguezagueia em vales estreitos da perda e se arrasta nos planos. O momento guarda
uma velocidade, uma soma dos passos anteriores que decai por $\mu$ a cada vez:

```math
\mathbf{v} \leftarrow \mu\,\mathbf{v} - \eta\,\mathbf{g}, \qquad \theta \leftarrow \theta + \mathbf{v}
```

Passos numa direção constante se somam, até cerca de $\eta/(1-\mu)$ vezes o gradiente, enquanto passos que
se alternam se cancelam. A partir dos mesmos pesos iniciais em `mood`, com o lote inteiro e 300 épocas
(`python -m neuralnet experiments`):

| $\eta$ | $\mu$ | primeira época com perda < 0,5 | perda final |
|---|---|---|---|
| 0.5 | 0 | nunca | 0.8202 |
| 0.5 | 0.9 | 72 | 0.2655 |
| 2 | 0 | 138 | 0.3219 |
| 2 | 0.9 | 28 | 0.2398 |
| 30 | 0 | nunca | 1.6325 |
| 30 | 0.9 | nunca | 6.9417 |

Um passo maior ou mais momento chega antes, até que os passos fiquem maiores do que o vale, e então a perda
fica alta ou cresce.

## Erros comuns

- **Esquecer $f'(z)$** nos deltas ocultos. A rede ainda pode aprender alguma coisa; a conferência do
  gradiente pega.
- **Esquecer o $1/n$** de uma perda média: o gradiente do lote fica $n$ vezes grande demais, e uma taxa de
  aprendizado que funcionava para um tamanho de lote diverge com outro.
- **Misturar as convenções de linha e coluna.** Aqui $W^{[l]}$ é (entradas × unidades) e as amostras são
  linhas. Com vetores coluna os mesmos pesos aparecem transpostos, $\mathbf{z} = W^{\top}\mathbf{a} + \mathbf{b}$.
- **Juntar uma softmax com o erro quadrático** e usar $A - Y$ como o seu delta: esse atalho só vale para a
  entropia cruzada.
- **Começar todos os pesos em zero.** Todas as unidades ocultas calculam então a mesma coisa e recebem o
  mesmo gradiente, para sempre; um começo aleatório quebra a simetria.
- **Conferir gradientes no bico da ReLU** ($z = 0$ exatamente), onde a derivada não existe e a estimativa
  numérica discorda por um bom motivo.

## Confira

1. Por que $\partial L/\partial z = a - y$ para uma sigmoide com a entropia cruzada binária, mas não para
   uma sigmoide com o erro quadrático?
2. Quantos parâmetros tem uma rede 64-32-10? (Resposta: $64\cdot32 + 32 + 32\cdot10 + 10 = 2410$.)
3. Por que o gradiente de um lote é a média dos gradientes das suas amostras?
4. Mude `backward_sample` em [network.py](../neural-networks/neuralnet/network.py) para deixar de fora
   `self.hidden.derivative(...)` e rode `python -m neuralnet gradcheck`: quais matrizes falham e quais ainda
   passam?
5. Rode `python -m neuralnet train --momentum 0.9` e `python -m neuralnet train --learning-rate 5`. Qual
   chega a uma perda menor em 400 épocas?

## Referências

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010. Um livro
  geral da bibliografia da disciplina: leia para redes neurais entre os outros métodos de aprendizado a
  partir de exemplos.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed.
  Addison-Wesley, 2008. Um livro geral da bibliografia da disciplina: leia para o aprendizado conexionista, o
  perceptron e a retropropagação.
- COPPIN, B. Inteligência artificial. LTC, 2010. Um livro geral da bibliografia da disciplina, em português:
  leia para redes neurais.
- RUMELHART, D. E.; HINTON, G. E.; WILLIAMS, R. J. Learning representations by back-propagating errors.
  Nature, 323, 533-536, 1986. DOI 10.1038/323533a0. O artigo que tornou conhecida a retropropagação com
  unidades ocultas.

A lista, com os registros que foram conferidos, está nas
[referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
