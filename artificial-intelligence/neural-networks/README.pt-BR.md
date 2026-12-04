[English](README.md) · **Português**

# Redes neurais do zero

Uma sequência de passos em Python e NumPy que constrói uma rede neural desde a base: um neurônio com
sigmoide, a descida do gradiente, o cálculo direto de um perceptron multicamadas 4-3-2, a retropropagação
para uma amostra e para um lote, e a conferência de cada gradiente por diferenças finitas. Cada passo é um
comando que imprime as suas fórmulas ao lado dos números, para que quem lê acompanhe um cálculo direto à
mão e veja a perda cair. O pacote `neuralnet` foi feito para ser importado por outros trabalhos.

| | |
|---|---|
| Área | [Inteligência artificial](../README.pt-BR.md) |
| Linguagem e ferramentas | Python 3.10 ou mais novo, NumPy; scikit-learn para a comparação e os dígitos, matplotlib para os gráficos; ruff |
| Roda em | `python` |

Python e NumPy foram escolhidos porque cada fórmula da retropropagação é uma operação de vetores no NumPy, e
porque o [detector de palavras-chave](../../self-study/speech/keyword-spotting/README.pt-BR.md) dos estudos de voz
importa a rede como pacote.

## O que pede

Construir redes neurais com operações de matrizes, sem biblioteca de aprendizado profundo, em passos
pequenos que rodam cada um por si:

- um neurônio com ativação sigmoide e o seu cálculo direto;
- a descida do gradiente para esse neurônio, com a perda mostrada a cada época;
- o cálculo direto de um perceptron multicamadas com camadas de 4, 3 e 2 unidades;
- a retropropagação para essa rede, primeiro para uma amostra de treino e depois para um lote de amostras;
- a conferência de cada gradiente analítico com um numérico, calculado por diferenças finitas;
- o treino num problema pequeno inventado, com a curva da perda;
- as fórmulas de cada passo, escritas por extenso.

## Conteúdo

| Arquivo | O que guarda |
|---|---|
| [neuralnet/neuron.py](neuralnet/neuron.py) | `Neuron`: um neurônio sigmoide, o seu gradiente e a descida do gradiente (regressão logística) |
| [neuralnet/network.py](neuralnet/network.py) | `Network`: o cálculo direto, `backward_sample` para uma amostra, `gradients` para um lote, arquivos JSON |
| [neuralnet/activations.py](neuralnet/activations.py), [neuralnet/losses.py](neuralnet/losses.py) | sigmoide, tanh, ReLU, identidade e softmax com as suas derivadas; erro quadrático, entropia cruzada binária e entropia cruzada |
| [neuralnet/training.py](neuralnet/training.py) | `train` e `SGD`: lote inteiro ou minilotes, com ou sem momento |
| [neuralnet/gradcheck.py](neuralnet/gradcheck.py) | diferenças centrais e o erro relativo, camada por camada |
| [neuralnet/data.py](neuralnet/data.py) | os problemas inventados do Whiskers e da rosquinha, e os dígitos 8x8 do scikit-learn |
| [neuralnet/compare.py](neuralnet/compare.py) | o mesmo treino no `MLPClassifier` do scikit-learn, peso por peso |
| [neuralnet/view.py](neuralnet/view.py), [neuralnet/plots.py](neuralnet/plots.py), [neuralnet/cli.py](neuralnet/cli.py) | tabelas, gráficos em texto, gráficos SVG e a linha de comando |
| [tests/](tests/) | testes de unidade, conferências de gradiente, a comparação com o scikit-learn e as execuções de ponta a ponta |
| [demo.sh](demo.sh) | a sessão roteirizada de `./run ... demo` |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run artificial-intelligence/neural-networks test           # formato, lint, testes de unidade e de ponta a ponta
./run artificial-intelligence/neural-networks run train      # passo 6: treina a rede 4-3-2
./run artificial-intelligence/neural-networks demo           # todos os passos, sem entrada
./run artificial-intelligence/neural-networks shell          # um shell onde python -m neuralnet roda
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. `./run <pasta> run` inicia
`python -m neuralnet` e acrescenta os próprios argumentos. Os gráficos vão para `build/`, que o Git ignora:
`./run artificial-intelligence/neural-networks run train --plot build/loss.svg`.

### Nativo

Nesta pasta, com Python 3.10 ou mais novo e NumPy. O scikit-learn é preciso para `compare`, `digits` e os
seus testes (que são pulados sem ele), e o matplotlib para `--plot`.

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | `python3 -m pip install numpy scikit-learn matplotlib` | `python3 -m neuralnet train` |
| macOS | `python3 -m pip install numpy scikit-learn matplotlib` | `python3 -m neuralnet train` |
| Windows | `py -m pip install numpy scikit-learn matplotlib` | `py -m neuralnet train` |

`python3 -m unittest discover -s tests` roda os testes de unidade; `sh tests/run-tests.sh` roda tudo e
também precisa do ruff. Estes comandos nativos não foram rodados para este README: todos os comandos foram
conferidos no container, com Python 3.14, NumPy 2.5.5, scikit-learn 1.9.1 e matplotlib 3.11.2.

### Comandos

| Comando | Passo | O que mostra |
|---|---|---|
| `neuron` | 1 | $z = \mathbf{w}\cdot\mathbf{x} + b$ e $\sigma(z)$ para um gato, termo a termo |
| `descent` | 2 | a descida do gradiente para o neurônio: a perda, os pesos e a acurácia por época, e um gráfico |
| `forward` | 3 | cada camada da rede 4-3-2: $W$, $\mathbf{b}$, $\mathbf{z}$ e $\mathbf{a}$, para uma amostra e para um lote |
| `backprop` | 4 | os deltas e gradientes de uma amostra, os de um lote, e que os segundos são a média dos primeiros |
| `gradcheck` | 5 | cada matriz de gradiente de cada camada contra diferenças centrais; `--all` testa toda ativação e perda |
| `train` | 6 | o treino da rede 4-3-2: a perda e a acurácia por época, um gráfico e a tabela de confusão |
| `boundary` | além | a fronteira de decisão na rosquinha em várias épocas, desenhada com caracteres |
| `experiments` | além | taxas de aprendizado e momentos a partir dos mesmos pesos iniciais |
| `compare` | além | o mesmo treino no scikit-learn, época por época, peso por peso |
| `digits` | além | uma rede 64-32-10 nos dígitos manuscritos 8x8 |

| Opção | Significado | Padrão |
|---|---|---|
| `--seed N` | semente dos pesos iniciais | 1 |
| `--epochs N`, `--learning-rate` (`--eta`) | quanto tempo e de que tamanho é o passo | depende do comando |
| `--momentum`, `--batch-size`, `--shuffle` | `train`: o otimizador | 0, 20, desligado |
| `--loss bce\|mse` | `descent`: entropia cruzada ou erro quadrático | bce |
| `--sizes`, `--hidden`, `--output`, `--loss`, `--all` | `gradcheck`: a rede a conferir | 4,3,2, sigmoid, sigmoid, bce |
| `--sample N`, `--batch N` | `neuron`, `forward`, `backprop`: qual amostra, quantas no lote | 4 ou 0; 4 ou 8 |
| `--plot ARQUIVO` | `descent`, `train`, `boundary`, `experiments`: também grava um gráfico em SVG ou PNG | nenhum |
| `--save ARQUIVO` | `train`: grava a rede treinada em JSON | nenhum |
| `--no-color` | sem cores; a variável `NO_COLOR` faz o mesmo | cores num terminal |

### Exemplo

```text
$ python -m neuralnet neuron
Step 1: one neuron with a sigmoid activation
  z = w . x + b        a = sigmoid(z) = 1 / (1 + e^-z)
  The output a is read as the probability of class 1; a >= 0.5 means class 1.

Sample 4 of 'treats' (Whiskers: purrs with treats, hisses at the vacuum cleaner)
  treats 1, vacuum 42 dB -> purrs
  x (standardised) = [ -0.7532  -1.1482 ]
  w = [ 2.5000  -1.2500 ]    b = 1.0000

Forward computation
  z = (2.5000)(-0.7532) + (-1.2500)(-1.1482) + (1.0000) = 0.5522
  a = sigmoid(0.5522) = 1 / (1 + e^-0.5522) = 0.6347
  The neuron says: purrs (right)
```

```text
$ python -m neuralnet train
Step 6: training the 4-3-2 network
  Data: 'mood', 200 samples; Whiskers: rested and in a quiet house, or tired but well fed, then purrs.
  Network(4-3-2, hidden=sigmoid, output=sigmoid, loss=bce), eta = 0.5, momentum = 0, batches of 20.

Loss over the whole set, and accuracy
  epoch    loss  accuracy
      0  1.4500     48.0%
     40  0.7560     81.0%
     80  0.3318     96.5%
    ...
    400  0.1425     98.0%
```

Como pacote:

```python
from neuralnet import Network, train, one_hot, check_gradients

net = Network([4, 3, 2], hidden="sigmoid", output="sigmoid", seed=1)
history = train(net, X, one_hot(labels, 2), epochs=400, learning_rate=0.5, batch_size=20)
worst = max(check.error for check in check_gradients(net, X[:10], one_hot(labels[:10], 2)))
```

## Conceitos

**Os dados.** O Whiskers é um gato inventado. Em `treats` ele ronrona quando ganhou petiscos e o
aspirador está quieto, o que é quase uma reta no plano dessas duas características, então um neurônio basta.
Em `mood` ele ronrona quando dormiu mais de seis horas e a casa está abaixo de 60 dB, ou quando dormiu menos
mas ganhou três petiscos ou mais; a escovação não lhe importa. Nenhuma reta separa isso, então a rede 4-3-2
precisa da camada oculta. As características são padronizadas antes do treino.

**Passo 1, um neurônio.** Uma soma ponderada das entradas e um viés passa pela sigmoide, que transforma
qualquer número numa probabilidade:

```math
z = \mathbf{w} \cdot \mathbf{x} + b, \qquad a = \sigma(z) = \frac{1}{1 + e^{-z}}, \qquad \sigma'(z) = \sigma(z)\,(1 - \sigma(z))
```

**Passo 2, descida do gradiente.** A entropia cruzada binária mede quão longe as saídas estão dos rótulos
$`y \in \{0, 1\}`$ em $n$ amostras. A sua derivada em relação a $z$ é simplesmente $a - y$, então o gradiente
é curto, e cada época move os pesos um passo $\eta$ contra ele:

$$
L = -\frac{1}{n} \sum_{i=1}^{n} \left[ y_i \ln a_i + (1 - y_i) \ln (1 - a_i) \right], \qquad
\frac{\partial L}{\partial \mathbf{w}} = \frac{1}{n} X^{\top} (\mathbf{a} - \mathbf{y}), \qquad
\frac{\partial L}{\partial b} = \frac{1}{n} \sum_{i} (a_i - y_i)
$$

```math
\mathbf{w} \leftarrow \mathbf{w} - \eta \, \frac{\partial L}{\partial \mathbf{w}}, \qquad b \leftarrow b - \eta \, \frac{\partial L}{\partial b}
```

**Passo 3, cálculo direto.** Com as amostras como linhas de $A^{[0]} = X$, a camada $l$ multiplica pela sua
matriz de pesos $W^{[l]}$, de formato (unidades da camada $l-1$) × (unidades da camada $l$), soma o seu viés e
aplica a sua ativação. Na rede 4-3-2, $W^{[1]}$ é 4×3 e $W^{[2]}$ é 3×2:

```math
Z^{[l]} = A^{[l-1]} W^{[l]} + \mathbf{b}^{[l]}, \qquad A^{[l]} = f\!\left(Z^{[l]}\right), \qquad l = 1, 2
```

**Passo 4, retropropagação.** A regra da cadeia, aplicada da saída para trás. Para uma amostra, com vetores
coluna, $\boldsymbol{\delta}^{[l]} = \partial L / \partial \mathbf{z}^{[l]}$; com saída sigmoide e entropia
cruzada, $\boldsymbol{\delta}^{[2]} = \mathbf{a}^{[2]} - \mathbf{y}$:

```math
\boldsymbol{\delta}^{[l]} = \left( W^{[l+1]} \boldsymbol{\delta}^{[l+1]} \right) \odot f'\!\left(\mathbf{z}^{[l]}\right), \qquad
\frac{\partial L}{\partial W^{[l]}} = \mathbf{a}^{[l-1]} \left(\boldsymbol{\delta}^{[l]}\right)^{\top}, \qquad
\frac{\partial L}{\partial \mathbf{b}^{[l]}} = \boldsymbol{\delta}^{[l]}
```

Para um lote, as linhas de $\Delta^{[l]}$ são os deltas das amostras, divididos por $n$ na saída, e os
produtos externos viram um produto de matrizes cada. O gradiente do lote é a média dos gradientes das suas
amostras, o que `backprop` confere:

```math
\Delta^{[2]} = \frac{1}{n}\left(A^{[2]} - Y\right), \qquad
\Delta^{[l]} = \left( \Delta^{[l+1]} W^{[l+1]\top} \right) \odot f'\!\left(Z^{[l]}\right), \qquad
\frac{\partial L}{\partial W^{[l]}} = A^{[l-1]\top} \Delta^{[l]}
```

**Passo 5, conferência do gradiente.** Cada parâmetro é deslocado de $\pm h$ e a perda é recalculada. A
diferença central tem erro da ordem de $h^2$, e o erro relativo entre ela e o gradiente analítico fica perto
de $10^{-8}$ quando a retropropagação está certa e perto de 1 quando está errada:

```math
\frac{\partial L}{\partial \theta_j} \approx \frac{L(\theta + h\,\mathbf{e}_j) - L(\theta - h\,\mathbf{e}_j)}{2h}, \qquad
\text{erro} = \frac{|g - \tilde g|}{|g| + |\tilde g|}
```

**Passo 6, treino.** Minilotes de 20 amostras, $\eta = 0.5$, 400 épocas: a perda em `mood` cai de 1,45 para
0,14 e a acurácia sobe de 48 % para 98 %. Os pesos iniciais são sorteados de $U(-r, r)$ com
$`r = \sqrt{2 / (\text{fan}_\text{in} + \text{fan}_\text{out})}`$ em redes sigmoides (a regra de Glorot, com o
fator que o scikit-learn usa), para que nenhuma unidade comece saturada.

**Momento.** `--momentum` guarda uma velocidade que acumula os passos anteriores, o que atravessa regiões
planas mais depressa: $\mathbf{v} \leftarrow \mu \mathbf{v} - \eta \mathbf{g}$, $\theta \leftarrow \theta + \mathbf{v}$.

A explicação completa, com um exemplo resolvido de cada passo, está em
[Redes neurais](../notes/neural-networks.pt-BR.md).

## Testes

`./run artificial-intelligence/neural-networks test` roda [tests/run-tests.sh](tests/run-tests.sh), que
imprime uma linha por conferência com o que ela demonstra:

- `ruff format --check` e `ruff check`;
- os testes de unidade de [tests/](tests/) (`python -m unittest`): o neurônio e uma rede pequena resolvidos à
  mão, a derivada de cada ativação, o gradiente do lote como média dos gradientes das amostras, a conferência
  de gradiente de cada camada para 18 redes (4 ativações ocultas × 4 camadas de saída e perdas, e duas mais
  profundas), um gradiente errado de propósito que a conferência tem de pegar, o treino que baixa a perda com
  sementes fixas, o momento, o embaralhamento, o arquivo JSON;
- a comparação com o scikit-learn ([tests/test_sklearn.py](tests/test_sklearn.py)): os mesmos pesos dão as
  mesmas probabilidades, e o mesmo treino dá os mesmos pesos depois de cada época, dentro de $10^{-10}$,
  para a rede 4-3-2 e para uma rede softmax nos dígitos;
- execuções de ponta a ponta de cada comando, comparadas com [tests/expected/](tests/expected/), ou, onde a
  saída traz diferenças da ordem do erro de arredondamento, conferidas pela linha de veredito;
- a demonstração, que tem de tocar até o fim.

Uma falha imprime a diferença com o arquivo esperado, ou a saída do comando que falhou.
`sh tests/run-tests.sh --record` reescreve os arquivos esperados a partir do que o programa imprime agora.

## Limitações

- Só redes totalmente conectadas, com uma ativação para todas as camadas ocultas; sem convoluções, sem
  regularização, sem dropout, sem parada antecipada e sem otimizador além da descida do gradiente com
  momento.
- A saída softmax só funciona com a entropia cruzada, em que o seu jacobiano não é necessário.
- A conferência do gradiente faz dois cálculos diretos por parâmetro, então serve para redes pequenas: a rede
  4-3-2 tem 23 parâmetros, a dos dígitos cerca de 2.400.
- Os arquivos esperados foram gravados no container numa máquina x86-64. As perdas impressas com quatro casas
  não devem mudar em outro lugar, mas outro processador ou outra biblioteca BLAS pode arredondar diferente, e
  um caractere na beira de uma fronteira de decisão pode mudar.
- Os comandos nativos da tabela não foram rodados para este README; só as execuções no container foram
  conferidas.
- Os dígitos vêm do scikit-learn, então `digits` e `compare --problem digits` precisam dele instalado.

## Além do enunciado

- **A fronteira de decisão ao longo do treino**: `python -m neuralnet boundary` desenha, com caracteres, a
  classe que a rede dá a cada ponto do plano em várias épocas, ao lado da rosquinha de verdade;
  `--plot build/boundary.svg` desenha a probabilidade e os pontos com o matplotlib.
- **Uma comparação com uma biblioteca, peso por peso**: `python -m neuralnet compare` inicia o
  `MLPClassifier` do scikit-learn com os mesmos pesos, treina os dois com os mesmos minilotes e o mesmo
  momento, e imprime a maior diferença entre os pesos depois de cada época (cerca de $10^{-15}$);
  `--problem digits` faz o mesmo com uma rede softmax de 64-32-10 unidades.
- **Experimentos com taxa de aprendizado e momento**: `python -m neuralnet experiments` treina a mesma rede a
  partir dos mesmos pesos com $`\eta \in \{0.5, 2, 30\}`$ e $`\mu \in \{0, 0.5, 0.9\}`$, e mostra quando cada uma
  chega a uma perda de 0,5; com $\eta = 30$ os passos passam do ponto e a perda fica alta.
- **Erro quadrático contra entropia cruzada**: `python -m neuralnet descent --loss mse` mantém o fator
  $\sigma'(z)$ no gradiente, e o mesmo neurônio aprende mais devagar.
- **Os dígitos 8x8**: `python -m neuralnet digits` treina uma rede 64-32-10 nos dígitos que vêm com o
  scikit-learn, imprime a tabela de confusão do conjunto de teste e desenha alguns dos erros.
- **Toda ativação e perda**: camadas ocultas tanh, ReLU e identidade; camadas de saída sigmoide, softmax e
  identidade; `gradcheck --all` confere cada combinação.
- **Um pacote e um formato de arquivo**: `Network.save` e `Network.load` guardam uma rede treinada em JSON, e
  o pacote é importado como mostrado acima.

## Referências

- RUSSELL, S.; NORVIG, P. Artificial intelligence: a modern approach. 3. ed. Prentice Hall, 2010.
- LUGER, G. F. Artificial intelligence: structures and strategies for complex problem solving. 6. ed. Addison-Wesley, 2008.
- COPPIN, B. Inteligência artificial. LTC, 2010.
- RUMELHART, D. E.; HINTON, G. E.; WILLIAMS, R. J. Learning representations by back-propagating errors. Nature, 323, 533-536, 1986. DOI 10.1038/323533a0.
- Documentação do scikit-learn 1.9.1: MLPClassifier.

Veja as [referências de inteligência artificial](../../docs/references/artificial-intelligence.md).
