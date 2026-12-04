[English](keyword-spotting.md) · **Português**

# Detecção de palavras-chave

Um aparelho que obedece a "stop" e "go" não precisa escrever tudo o que se diz. Ele precisa escolher, muitas vezes por
segundo, numa lista curta de palavras, e ficar quieto para todo o resto. Este texto segue essa escolha de um segundo de
som até uma decisão: os números que a rede lê, as duas classes que não são comandos, por que se separam pessoas e não
gravações para o teste, o que as cópias alteradas das gravações ensinam, por que uma rede convolucional vai melhor com
menos pesos, e como um som que não acaba vira uma lista de comandos.

**Antes de ler:** [processamento de sinais de fala](speech-signal-processing.pt-BR.md), para os MFCC;
[redes neurais](../../artificial-intelligence/notes/neural-networks.pt-BR.md), para as camadas, a retropropagação e a
descida do gradiente com momento.
**Neste repositório:** [detecção de palavras-chave](../speech/keyword-spotting/README.pt-BR.md), que usa os MFCC do
[processamento de sinais](../speech/signal-processing/README.pt-BR.md) e a rede das
[redes neurais do zero](../../artificial-intelligence/neural-networks/README.pt-BR.md).

## Um segundo, uma resposta

Um reconhecedor de frases [procura uma sequência de palavras](speech-recognition.pt-BR.md). Aqui o vocabulário é fechado e
o trecho tem uma palavra só, então o problema é uma classificação: entra um vetor, sai uma classe.

### Como funciona

```mermaid
flowchart LR
    A["1 s de som<br/>16000 amostras"] --> B["51 quadros<br/>de 32 ms"]
    B --> C["13 MFCC<br/>por quadro"]
    C --> D["663 números,<br/>padronizados"]
    D --> E["camada oculta"]
    E --> F["softmax sobre as classes"]
    F --> G["a mais provável"]
```

1. O trecho tem sempre um segundo. Um mais curto fica centrado entre zeros; um mais longo fica com o seu segundo mais
   forte, a janela com a maior soma de quadrados.
2. Os MFCC são tirados a cada 20 ms. Com quadros centrados, $N$ amostras e um passo de $H$ amostras dão
   $1 + \lfloor N / H \rfloor$ quadros.
3. A matriz de coeficientes por quadros é lida linha a linha, como um vetor só.
4. Cada número é padronizado com a média e o desvio padrão que ele tem no conjunto de treino:

```math
x'_i = \frac{x_i - \mu_i}{\sigma_i}
```

O primeiro coeficiente é uma soma de decibéis e pode estar nas centenas, enquanto os outros estão nas dezenas. Sem este
passo, o gradiente seguiria o primeiro. Os $\mu_i$ e $\sigma_i$ vêm só do conjunto de treino e são gravados com o modelo:
uma gravação que chega depois tem de ser tratada da mesma forma.

### Exemplo resolvido

Com $N = 16000$ e $H = 320$ são $1 + 50 = 51$ quadros, e $13 \times 51 = 663$ números. Uma camada oculta de 128 unidades e
uma saída de 12 classes precisam de

```math
(663 \times 128 + 128) + (128 \times 12 + 12) = 84992 + 1548 = 86540
```

pesos, dos quais 98% estão na primeira camada.

### Custo

Uma resposta é um segundo de MFCC, $O(F \cdot M \log M)$ para $F$ quadros de $M$ amostras, e dois produtos de matrizes com
tantas multiplicações quantos são os pesos. Um processador faz os dois em poucos milissegundos.

### No código

`Recipe` e `Scaler`, em `mfccs.py`, transformam trechos em matrizes padronizadas. `fit`, em `clips.py`, dá exatamente um
segundo. `Spotter`, em `model.py`, guarda a receita, a padronização e a rede num arquivo só.

## As classes que não são comandos

Quase tudo o que um microfone ouve não é um comando. Uma rede que só tem as classes "stop" e "go" precisa responder uma
delas a um espirro, porque as saídas de um softmax sempre somam 1. Por isso entram mais duas classes:

- **desconhecida** (`unknown`): qualquer outra palavra;
- **silêncio** (`silence`): ninguém falando, o que nunca é ausência de som.

### O que "desconhecida" consegue aprender

Um comando é uma região do espaço dos sons. "Desconhecida" é tudo o que está fora de todas essas regiões, e nenhuma lista
de palavras cobre isso. A rede vê exemplos de algumas palavras e traça uma fronteira que separa *aquelas* dos comandos.
Uma palavra que ela nunca ouviu cai de um lado ou do outro.

A forma honesta de medir isso tira palavras do treino, e não só pessoas: as palavras desconhecidas são divididas em
grupos, e as gravações de teste de cada grupo são julgadas por uma rede que treinou sem nenhuma das palavras dele. A
diferença para a revocação da rede de sempre é quanto valeu ter ouvido a palavra.

### Quantos exemplos dela

Um conjunto de dados pode ter vinte e cinco outras palavras para dez comandos. Com todas elas, o jeito mais barato de
baixar a perda é dizer "desconhecida" muitas vezes. O trabalho fica com o dobro de trechos desconhecidos em relação aos de
um comando, com o mesmo número de cada palavra até onde elas dão. A proporção é uma escolha sobre qual erro é pior: mais
trechos desconhecidos dão menos comandos falsos e mais comandos ignorados.

### No código

`Task.label`, em `clips.py`, leva cada palavra a uma classe. `fewer_unknown`, em `speech.py`, escolhe os trechos, `rooms`,
em `sets.py`, faz os de silêncio, e `new_words`, em `experiments.py`, tira palavras do treino.

## Pessoas novas

As gravações de uma pessoa se parecem: a mesma voz, o mesmo microfone, a mesma sala. Se algumas estão no treino e outras
no teste, a rede pode reconhecer a sala, e a acurácia não diz nada sobre a próxima pessoa que chegar. Por isso a divisão é
feita por **falante**: tudo o que uma pessoa disse fica do mesmo lado.

### Como funciona

O Speech Commands dá um número a cada pessoa e uma regra que dispensa listas. Com $h$ o SHA-1 desse número, lido como um
inteiro:

```math
p = 100 \cdot \frac{h \bmod 2^{27}}{2^{27} - 1}
\qquad
\begin{cases}
p < 10 & \text{validação} \cr
10 \le p < 20 & \text{teste} \cr
p \ge 20 & \text{treino}
\end{cases}
```

A mesma pessoa recebe o mesmo $p$ para sempre, então gravações acrescentadas depois nunca mudam ninguém de lado.

### Quanto vale o número

A acurácia no teste é uma estimativa, e a incerteza dela vem das pessoas que calharam de estar ali. O **bootstrap por
falante** repete muitas vezes: sortear tantas pessoas quantas há, com reposição, e calcular a acurácia em todos os trechos
delas. Os percentis 2,5% e 97,5% dessas acurácias formam um intervalo. Sortear trechos em vez de pessoas trataria vinte
gravações de uma pessoa como vinte evidências independentes, e o intervalo sairia estreito demais.

### Exemplo resolvido

Quarenta pessoas gravaram dez trechos cada uma. A rede acerta sempre com trinta delas e erra sempre com as outras dez: a
acurácia é de 75%.

- Por trechos, o erro padrão é $\sqrt{0.75 \times 0.25 / 400} = 2.2$ pontos.
- Por pessoas, é $\sqrt{0.75 \times 0.25 / 40} = 6.8$ pontos, três vezes mais. Havia quarenta evidências, e não
  quatrocentas.

### No código

`official_part`, em `speech.py`, é a regra acima. `split_speakers`, em `clips.py`, divide um conjunto mais uma vez, para a
validação. `Sets`, em `sets.py`, se recusa a existir quando uma pessoa está em duas das suas partes, e `speaker_interval`,
em `evaluate.py`, é o bootstrap.

## Ler os erros

A **matriz de confusão** conta $C_{ij}$, os trechos da classe $i$ que foram tomados pela classe $j$. A diagonal tem as
respostas certas. Dela saem, para cada classe,

```math
\text{revocação}_i = \frac{C_{ii}}{\sum_j C_{ij}}
\qquad
\text{precisão}_i = \frac{C_{ii}}{\sum_j C_{ji}}
```

A revocação de "stop" diz quantas vezes o aparelho obedece quando alguém fala a palavra. A precisão diz quantas vezes
alguém tinha falado quando o aparelho para.

### Exemplo resolvido

| real \ resposta | yes | no | desconhecida | revocação |
|---|---:|---:|---:|---:|
| yes | 8 | 1 | 1 | 80% |
| no | 2 | 7 | 1 | 70% |
| desconhecida | 3 | 1 | 16 | 80% |
| precisão | 62% | 78% | 89% | |

A acurácia é $`(8 + 7 + 16) / 40 = 77.5\%`$. Responder sempre "desconhecida" dá $`20 / 40 = 50\%`$: esta é a **linha de base
da classe majoritária**, e uma acurácia diz pouco sem ela. Em cinco das treze vezes em que a rede disse "yes", ninguém
tinha dito.

### No código

`confusion`, `per_class`, `majority` e `by_word`, em `evaluate.py`; `by_word` diz com o que cada palavra desconhecida foi
confundida.

## Cópias alteradas

Uma rede com dezenas de milhares de pesos decora alguns milhares de gravações. O **aumento de dados** dá mais gravações a
ela sem gravar nada: são cópias com uma mudança que não altera a palavra.

- **Um deslocamento no tempo.** A palavra pode começar um pouco antes ou depois dentro da janela. Numa camada totalmente
  conectada, cada peso pertence a um coeficiente de um quadro, então uma palavra que anda cinco quadros encontra outros
  pesos. As cópias precisam mostrá-la em cada lugar.
- **Ruído.** Uma cozinha é somada a uma palavra gravada numa sala quieta. A razão entre as duas se mede em decibéis.

### Como funciona

Com $P$ a média dos quadrados de um som, uma palavra $x$ e um ruído $n$ são misturados como $`x + g\,n`$, e o ganho que dá
uma relação sinal-ruído de $r$ dB é

```math
r = 10 \log_{10} \frac{P_x}{g^2 P_n}
\quad\Longrightarrow\quad
g = \sqrt{\frac{P_x}{P_n \, 10^{r / 10}}}
```

Só o conjunto de treino é alterado. O de teste fica como é, e as versões alteradas dele, com outras sementes e outros
ruídos, medem quanto cada rede aguenta.

### Exemplo resolvido

Uma palavra tem $P_x = 0.01$ e uma torneira tem $P_n = 0.0004$.

- A 10 dB, $g = \sqrt{0.01 / (0.0004 \times 10)} = \sqrt{2.5} = 1.58$.
- A 0 dB, $g = \sqrt{0.01 / 0.0004} = 5$: o ruído tem a mesma energia da palavra no segundo inteiro, e é mais forte que
  ela nas partes em que ninguém fala.

### No código

`shift`, `mix`, `coloured` e `copies`, em `augment.py`.

## Pesos que deslizam

Uma camada **convolucional** tem filtros pequenos em vez de um peso por entrada. Cada filtro passa pelos quadros e pelos
coeficientes, e dá um número em cada lugar:

```math
y_{c,t} = b + \sum_{i}\sum_{j} w_{i,j}\, x_{c+i,\,t+j}
```

Ele percebe a mesma coisa onde quer que ela aconteça. Depois vem um **máximo** sobre blocos pequenos, que guarda que a
coisa aconteceu e esquece um pouco onde.

### Exemplo resolvido

Em uma dimensão, o filtro $(1, 3)$ procura um valor pequeno seguido de outro três vezes maior.

| entrada | saída do filtro | o máximo dela |
|---|---|---:|
| 0 0 1 3 0 0 0 | 0 3 10 3 0 0 | 10 |
| 0 0 0 0 1 3 0 | 0 0 0 3 10 3 | 10 |

O padrão andou duas posições, e a resposta também; o máximo não mudou. Uma unidade de uma camada totalmente conectada que
aprendeu a primeira entrada tem os pesos $(0, 0, 1, 3, 0, 0, 0)$. Ela dá 10 para a primeira e 0 para a segunda.

### Custo

A rede do trabalho tem 16 filtros de 3 por 5 sobre a matriz, depois 32 filtros de 3 por 5 sobre esses 16 mapas, cada
camada seguida de um máximo sobre 2 por 2, e uma camada de pesos até as classes. Para 13 coeficientes, 51 quadros e 12
classes:

| camada | saída | pesos |
|---|---|---:|
| 16 filtros de 3 × 5 | 16 × 13 × 51 | 16 × (15 + 1) = 256 |
| máximo | 16 × 6 × 25 | 0 |
| 32 filtros de 3 × 5 × 16 | 32 × 6 × 25 | 32 × (240 + 1) = 7712 |
| máximo | 32 × 3 × 12 = 1152 | 0 |
| até as classes | 12 | 1152 × 12 + 12 = 13836 |

São 21804 pesos, um quarto dos da rede acima. As multiplicações são mais, porém: cada filtro é usado em todos os lugares,
o que pede $256 \times 663 + 7712 \times 150 + 13836 \approx 1.3$ milhão delas contra 86 mil.

### No código

`convolutional`, em `convnet.py`, no PyTorch. `twin`, no mesmo arquivo, é a rede feita do zero copiada para o PyTorch, e
`train_twins` treina as duas com os mesmos lotes para mostrar que elas continuam iguais.

## Um som que continua

Um microfone não dá trechos. O som é cortado em janelas de um segundo que avançam um décimo de segundo, e a rede responde
para cada uma. Uma palavra é então vista várias vezes, inteira em algumas janelas e cortada em outras, e uma decisão
precisa sair da sequência.

### Como funciona

1. **Tirar a média** das probabilidades das últimas três janelas. Uma janela estranha sozinha não decide nada.
2. **Anunciar** um comando quando a média dele é a maior e chega a um limiar.
3. **Descansar** por um segundo depois de um anúncio. A mesma palavra ainda está nas janelas seguintes, e não pode contar
   duas vezes.

O limiar troca um erro por outro: um mais alto dá menos anúncios de nada e mais comandos perdidos.

### Exemplo resolvido

A probabilidade de "stop" em cinco janelas, com um limiar de 0,7:

| janela | 1 | 2 | 3 | 4 | 5 |
|---|---:|---:|---:|---:|---:|
| probabilidade | 0,10 | 0,90 | 0,95 | 0,60 | 0,10 |
| média de três | | | 0,65 | 0,82 | 0,55 |
| anunciado | | | | stop | |

A palavra é anunciada uma janela depois da melhor dela. A média custa um pouco de tempo e compra o silêncio dos picos
isolados.

### Como medir

A acurácia por trechos diz pouco aqui, porque nunca conta o que o aparelho diz enquanto ninguém fala com ele. Com os
instantes dos comandos conhecidos, cada um é anunciado certo, anunciado como outro comando ou perdido, e todo anúncio que
sobra não responde a nada. Esse último tipo é contado por minuto: é ele que faz alguém tirar o aparelho da tomada.

### No código

`listen` e `score`, em `stream.py`; `street`, em `experiments.py`, faz um som longo com os trechos de teste.

## Erros comuns

- **Dividir gravações em vez de pessoas.** A acurácia sobe e significa menos. Antes de qualquer outra coisa, procure o
  mesmo falante dos dois lados.
- **Padronizar com o teste dentro.** A média e o desvio fazem parte do modelo e vêm do treino.
- **Escolher com o conjunto de teste.** O tamanho da rede, o número de cópias e a época são escolhidos com falantes de
  validação. Uma escolha feita no teste transforma a acurácia dele numa promessa que as próximas pessoas não vão cumprir.
- **Tomar silêncio digital por silêncio.** Uma rede que só aprendeu zeros responde um comando a uma sala vazia. O silêncio
  precisa de salas, e de salas diferentes.
- **Confiar numa probabilidade de 99%.** O softmax compara as classes que conhece. Um trombone pode ganhar 99% de "music".
- **Comparar acurácias sem a linha de base.** Com dez comandos, desconhecida e silêncio em partes iguais, o palpite dá 8,3%.
  Com 90% dos trechos numa classe só, o palpite dá 90%.

## Confira se entendeu

1. Quantos quadros tem um trecho de um segundo com um passo de 160 amostras? O que acontece com o número de pesos da
   primeira camada? Confira com `Recipe(hop=160).shape`.
2. Por que o intervalo por falantes do exemplo acima sai cerca de três vezes mais largo que o por trechos? Quanto ele seria
   se cada pessoa tivesse gravado um trecho?
3. Um aparelho anuncia todos os comandos que são ditos, e mais dez por hora. Qual das duas é perfeita, a revocação ou a
   precisão? O que você mudaria na regra, e quanto custaria?
4. Rode `python -m keyword_spotting listen` num arquivo WAV com `--all` e `--threshold 0.95`, e depois com 0.4. Que anúncios
   aparecem, e eles eram comandos?
5. Por que a rede totalmente conectada ganha mais com cópias deslocadas no tempo que a convolucional?

## Referências

- WARDEN, P. Speech Commands: A Dataset for Limited-Vocabulary Speech Recognition. arXiv, 2018. O conjunto de dados, como
  as vozes foram coletadas, as classes "unknown" e "silence", e as medidas para um som que continua.
- CHEN, G.; PARADA, C.; HEIGOLD, G. Small-footprint keyword spotting using deep neural networks. ICASSP, 4087–4091, 2014.
  Uma rede profunda que prevê as palavras diretamente, com um passo que transforma as probabilidades numa pontuação.
- SAINATH, T. N.; PARADA, C. Convolutional neural networks for small-footprint keyword spotting. Interspeech, 1478–1482,
  2015\. A rede convolucional contra a totalmente conectada, com poucos pesos.
- LECUN, Y.; BOTTOU, L.; BENGIO, Y.; HAFFNER, P. Gradient-based learning applied to document recognition. Proceedings of
  the IEEE, 86(11), 2278–2324, 1998. Pesos compartilhados, subamostragem e por que eles servem a padrões que se movem.
- BISANI, M.; NEY, H. Bootstrap estimates for confidence intervals in ASR performance evaluation. ICASSP, 2004. O bootstrap
  para o reconhecimento de fala.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
