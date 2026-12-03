[English](speech-recognition.md) · **Português**

# Reconhecimento de fala e a taxa de erro

Um reconhecedor recebe uma gravação e devolve as palavras. Este texto explica os dois tipos de reconhecedor que o
repositório roda, um que procura as palavras mais prováveis e um que as escreve uma depois da outra, e depois a
metade mais difícil do assunto: como dizer, em números, qual deles errou menos, e quanto esses números valem.

**Antes de ler:** [processamento de sinais de fala](speech-signal-processing.pt-BR.md), para as energias mel e os
MFCCs; [modelos ocultos de Markov](hidden-markov-models.pt-BR.md), para estados e Viterbi;
[modelos de linguagem de n-gramas](ngram-language-models.pt-BR.md), para a probabilidade de uma frase.
**Neste repositório:** [reconhecimento de fala sem internet](../speech/recognition/README.pt-BR.md), que compara o
Vosk e o Whisper em português com uma taxa de erro de palavras própria.

## Procurar as palavras

Chame de $X$ a sequência de vetores de atributos de uma gravação, um a cada 10 ms mais ou menos, e de $W$ uma
sequência de palavras. Queremos as palavras mais prováveis dado o som. Pela regra de Bayes, e porque $P(X)$ é
igual para todas:

```math
\hat{W} = \arg\max_W P(W \mid X) = \arg\max_W \; P(X \mid W)\, P(W)
```

Dois modelos dividem o trabalho:

- o **modelo acústico** dá $P(X \mid W)$: quão bem os sons de $W$ explicam a gravação;
- o **modelo de linguagem** dá $P(W)$: quão provável é aquela frase, antes de ouvir qualquer coisa.

### Como funciona

Ninguém viu todas as frases, então $W$ é desmontado. O modelo de linguagem separa a frase em palavras com os seus
vizinhos, como faz um modelo de n-gramas. Um **dicionário de pronúncia** escreve cada palavra como fones, e cada
fone é um pequeno modelo oculto de Markov cujos estados emitem vetores de atributos. Juntar os três dá um único
modelo oculto de Markov, muito grande, e o melhor caminho dele dá as palavras:

```mermaid
flowchart LR
    A[gravação] --> B[MFCCs]
    B --> C[modelo acústico]
    C -->|uma pontuação para cada estado em cada quadro| D[busca]
    E[dicionário de pronúncia] --> F[grafo]
    G[modelo de linguagem] --> F
    F --> D
    D --> H[palavras]
```

- As pontuações dos estados vêm de uma rede neural nos sistemas modernos deste tipo, chamados de **híbridos**.
  Antes vinham de misturas de gaussianas.
- O dicionário e o modelo de linguagem são compostos uma vez, antes de qualquer gravação, num grafo chamado de
  **transdutor de estados finitos com pesos**: os arcos leem estados de fones e escrevem palavras.
- A busca é o algoritmo de Viterbi nesse grafo, quadro a quadro. Ela guarda só os caminhos com pontuação próxima
  da melhor, o **feixe**. O caminho certo pode ser descartado, e uma palavra dita com clareza pode se perder.

As palavras que ele consegue escrever são as do dicionário. Um nome que não está lá vira as palavras conhecidas
que soam mais parecido.

### Exemplo resolvido

Alguém diz "a sela da capivara". "Sela" e "cela" têm a mesma pronúncia, então só o som não escolhe. Com
probabilidades inventadas:

| $W$ | $P(X \mid W)$ | $P(W)$ | Produto |
|---|---|---|---|
| a sela da capivara | 0,020 | 0,0006 | **0,000012** |
| a cela da capivara | 0,020 | 0,0002 | 0,000004 |
| a sela da capa vara | 0,030 | 0,000001 | 0,00000003 |

A terceira candidata combina melhor com o som, e o modelo de linguagem a rejeita. As duas primeiras empatam no
som, e o modelo de linguagem desempata. Ele desempataria do mesmo jeito no dia em que alguém falasse mesmo da
cela: o modelo de linguagem é um hábito, não um ouvido.

### No código

O Vosk é uma biblioteca em volta do decodificador do Kaldi, e funciona assim. O modelo que o repositório usa tem
as peças do diagrama como arquivos: `mfcc.conf` com os atributos (20 bandas mel e 20 coeficientes), `final.mdl`
com o modelo acústico, e `HCLr.fst` e `Gr.fst` com o grafo, em duas partes que são compostas durante a busca.
`recognition/recognisers.py`, `Vosk`, entrega a ele um quarto de segundo por vez:

```python
for first in range(0, heard.samples.size, VOSK_BLOCK):
    block = heard.samples[first : first + VOSK_BLOCK]
    if decoder.AcceptWaveform(block.astype("<i2").tobytes()):
        results.append(json.loads(decoder.Result()))
results.append(json.loads(decoder.FinalResult()))
```

## Escrever as palavras

O outro tipo de reconhecedor não tem dicionário nem grafo. É uma única rede neural que lê o som e escreve texto,
treinada com gravações e as suas transcrições.

### Como funciona

O Whisper corta o áudio em janelas de 30 segundos, completa a última com silêncio e transforma cada uma num
espectrograma log-mel. Um **codificador** transforma o espectrograma em vetores. Um **decodificador** então
escreve **tokens**, pedaços de palavras como os da [tokenização em subpalavras](subword-tokenization.pt-BR.md), e
olha para os vetores e para os tokens já escritos antes de escolher o próximo:

```math
P(w_1, \dots, w_n \mid X) = \prod_{k=1}^{n} P(w_k \mid w_1, \dots, w_{k-1},\, X)
```

Os primeiros tokens não são palavras: dizem a língua e a tarefa. Outros marcam tempos. O decodificador **guloso**
pega o token mais provável em cada passo. O Whisper acrescenta uma checagem: quando o texto se repete demais, ou
quando os tokens eram improváveis, ele decodifica a janela de novo, sorteando tokens de uma distribuição mais
achatada.

Nada nesse produto pergunta se cada palavra foi ouvida. O decodificador também é um modelo de linguagem, e numa
janela de silêncio ou de ruído ele pode continuar com um texto comum no seu treino: uma legenda como "[música]",
uma despedida, uma frase repetida. Um estudo do Whisper achou frases inventadas em cerca de 1% das gravações, mais
onde as pessoas faziam mais pausas.

### Exemplo resolvido

A gravação diz "sem pressa". "Sem" e "cem" soam iguais, e a rede dá, com números inventados:

| Primeiro token | Probabilidade | Segundo token | Probabilidade | Produto |
|---|---|---|---|---|
| cem | 0,55 | pressa | 0,20 | 0,11 |
| sem | 0,45 | pressa | 0,80 | **0,36** |

O decodificador guloso escreve "cem pressa": no primeiro passo 0,55 ganha de 0,45, e ele nunca volta atrás. Uma
**busca em feixe** guarda os dois começos por mais um passo e acha o outro. Ela custa mais tempo, porque roda o
decodificador uma vez para cada começo que guarda.

### Custo

O codificador faz o mesmo trabalho para uma janela de 30 segundos, seja qual for o conteúdo. Uma gravação de 3
segundos custa ao codificador o mesmo que uma de 30, e por isso gravações curtas parecem lentas.

A velocidade é dada pelo **fator de tempo real**: o tempo que o reconhecimento levou, dividido pela duração do
áudio. Em 0,1, dez segundos de fala levam um segundo. Abaixo de 1, o reconhecedor consegue acompanhar alguém
falando. O número pertence a uma máquina, a uma quantidade de threads e a um tamanho de gravação, e diz pouco sem
eles.

### No código

`recognition/recognisers.py`, `Whisper`: o whisper.cpp pelo `pywhispercpp`, com a língua fixa em português e
`no_context=True`, para que o texto de uma gravação não guie a seguinte.

## A taxa de erro de palavras

Comparar a transcrição com o que foi dito posição por posição não funciona: uma palavra perdida desloca todas as
outras. Primeiro os dois textos são **alinhados**, e depois os erros são contados.

### Como funciona

Cada palavra da referência é acertada, **substituída** ou **apagada**, e cada palavra da transcrição que não
corresponde a nenhuma palavra da referência é **inserida**. Com $N$ palavras na referência:

```math
\mathrm{WER} = \frac{S + D + I}{N}
```

WER é a sigla em inglês (*word error rate*); $S$, $D$ e $I$ são as substituições, os apagamentos (*deletions*) e as
inserções. O alinhamento é o que tem menos erros, achado pelo algoritmo da distância de edição. Seja $d_{ij}$ o
menor número de erros entre as primeiras $i$ palavras da referência e as primeiras $j$ da transcrição:

```math
d_{i0} = i, \qquad d_{0j} = j, \qquad
d_{ij} = \min \begin{cases}
d_{i-1,\,j-1} + [r_i \ne h_j] & \text{acerto ou substituição} \cr
d_{i-1,\,j} + 1 & \text{apagamento} \cr
d_{i,\,j-1} + 1 & \text{inserção}
\end{cases}
```

Voltar da última célula até a primeira, pelas escolhas que deram cada mínimo, devolve o alinhamento.

### Exemplo resolvido

Dito: "a capivara atrasou o ônibus". Escrito: "capivara atrasou um ônibus hoje".

| | | capivara | atrasou | um | ônibus | hoje |
|---|---|---|---|---|---|---|
| | **0** | 1 | 2 | 3 | 4 | 5 |
| **a** | **1** | 1 | 2 | 3 | 4 | 5 |
| **capivara** | 2 | **1** | 2 | 3 | 4 | 5 |
| **atrasou** | 3 | 2 | **1** | 2 | 3 | 4 |
| **o** | 4 | 3 | 2 | **2** | 3 | 4 |
| **ônibus** | 5 | 4 | 3 | 3 | **2** | **3** |

O caminho em negrito desce uma vez (um apagamento), depois anda na diagonal (dois acertos, uma substituição e um
acerto), depois vai uma vez para a direita (uma inserção):

```text
ref: a capivara atrasou o  ônibus *
hyp: * capivara atrasou um ônibus hoje
     D                  S         I
```

$S = D = I = 1$ e $N = 5$: a taxa é $3/5$, ou 60%.

### O que a taxa diz e o que não diz

- **Ela pode passar de 100%.** As inserções não têm limite. Se ninguém escreve mais do que foi dito, o pior caso é
  100%, e um reconhecedor que inventa uma frase depois de três palavras pode chegar a 300%.
- **Uma referência vazia não tem taxa.** Dividir por zero palavras não é definido. Sem inserções, o código a chama
  de 0, e com inserções, de infinita. Numa coleção a pergunta some: os erros entram na soma.
- **O total é fixo, as partes não.** "a b" contra "b a" pode ser duas substituições, ou um apagamento, um acerto e
  uma inserção: dois erros nos dois casos. Entre os alinhamentos com menos erros, o código fica com o que tem mais
  acertos.
- **A taxa de uma coleção não é a média das taxas.** Some os erros e divida pela soma das palavras. Três frases
  com 0 erros em 10 palavras, 1 em 10 e 5 em 5 dão $6/25$, ou 24%; a média das taxas é 36,7%, porque deixa a mais
  curta pesar tanto quanto as outras.
- **Todas as palavras pesam igual.** Perder "a" custa o mesmo que perder "não", que inverte a frase.

### Custo

A tabela tem $(N + 1)(M + 1)$ células, em que $M$ é o tamanho da transcrição: tempo e memória $O(NM)$, que não são
nada para frases.

### No código

`recognition/wer.py`, `align`. Cada célula guarda dois números, os erros e os acertos com sinal de menos, e o
Python compara esses pares nessa ordem, o que resolve os empates:

```python
diagonal = (edits, hits - 1) if same else (edits + 1, hits)
up = (best[i - 1][j][0] + 1, best[i - 1][j][1])
left = (best[i][j - 1][0] + 1, best[i][j - 1][1])
best[i][j] = min(diagonal, up, left)
```

## Normalização

"Quinze" e "15" são a mesma palavra dita e duas palavras diferentes escritas. Um reconhecedor escreve maiúsculas,
vírgulas e algarismos, e outro não escreve nenhum deles. Comparados como estão, o primeiro é punido por uma
grafia que a referência pode ter ou não.

### Como funciona

Os dois textos passam pela mesma função antes do alinhamento. Os níveis de `recognition/normalise.py` acrescentam
uma regra por vez: `raw` não muda nada, `plain` tira maiúsculas e pontuação, `numbers` também escreve por extenso
números, dinheiro, porcentagens e unidades, e `accents` também tira os acentos.

### Exemplo resolvido

A referência é "Dona Zuleica comprou 2 galinhas.", e a transcrição é "dona zuleica comprou duas galinhas":

| Nível | Referência | Transcrição | Erros |
|---|---|---|---|
| `raw` | Dona Zuleica comprou 2 galinhas. | dona zuleica comprou duas galinhas | 4 de 5 |
| `plain` | dona zuleica comprou 2 galinhas | dona zuleica comprou duas galinhas | 1 de 5 |
| `numbers` | dona zuleica comprou dois galinhas | dona zuleica comprou dois galinhas | 0 de 5 |

O algarismo não diz o seu gênero. Por isso "duas" é escrito como "dois" nos dois lados, o que dá "dois galinhas":
português errado, e a comparação certa.

Toda regra perdoa alguma coisa. `accents` faz de "avó" e "avô" a mesma palavra, e quem confundiu as duas pessoas
passa a estar certo. É por isso que uma taxa precisa do nome da sua normalização ao lado, e que a taxa sem ela
também deve aparecer.

## Quanto o número vale

Uma taxa medida em algumas frases é uma estimativa. Outras frases, ou outras pessoas lendo as mesmas, dariam outra.

### Como funciona

As palavras não podem ser tratadas como sorteios independentes: os erros de uma frase vêm juntos, porque a mesma
voz, o mesmo ruído e o mesmo nome desconhecido a estragam. O que se sorteia é a **frase**. O bootstrap por
percentis:

1. sorteia tantas frases quantas existem, com reposição: algumas vêm duas vezes e algumas não vêm;
2. calcula a taxa daquele sorteio, total de erros sobre total de palavras;
3. repete isso milhares de vezes, e fica com os 95% do meio das taxas.

Para comparar dois reconhecedores que ouviram as mesmas frases, os dois são medidos nos **mesmos sorteios**, e o
intervalo é o da diferença. Uma frase difícil é difícil para os dois, e a diferença não sente isso. Dois intervalos
que se sobrepõem ainda podem ser de reconhecedores com uma diferença clara.

### Exemplo resolvido

Dez frases de dez palavras. O reconhecedor $A$ comete 0, 0, 1, 1, 2, 2, 3, 3, 4 e 4 erros, e $B$ comete um a mais
em cada uma. As taxas são 20% e 30%. Nos sorteios as duas variam uns 9 pontos para cima e para baixo, então os
intervalos se sobrepõem. A diferença é de 10 pontos em todos os sorteios, e o intervalo dela não tem largura
nenhuma.

### O que o intervalo não cobre

O intervalo responde por outras frases como estas, lidas por pessoas como estas. Ele não sabe de outros sotaques,
de outro microfone, de uma cozinha com o rádio ligado nem de uma conversa. Quando uma coleção tem poucas pessoas
falando, ou não diz quantas, as frases são menos independentes do que o bootstrap acredita, e a incerteza real é
maior.

### No código

`recognition/evaluate.py`, `interval` e `difference`: a mesma semente dá aos dois reconhecedores os mesmos
sorteios.

## Erros comuns

- Tomar a média das taxas das frases pela taxa da coleção.
- Comparar duas taxas com normalizações diferentes, ou uma taxa com outra medida em outras gravações.
- Normalizar só a transcrição, ou escrever as regras olhando para os erros de um reconhecedor.
- Concluir que um reconhecedor "tem 92% de acerto" de uma taxa de 8%: com inserções, $1 - \mathrm{WER}$ não é uma
  parte de nada, e pode ser negativo.
- Comparar a velocidade de um reconhecedor com uma thread com a de outro com quatro, ou incluir num deles o tempo
  de carregar o modelo.
- Confiar numa transcrição porque ela se lê bem. O decodificador que inventa também pontua.

## Confira o que aprendeu

1. A referência tem 4 palavras, e a transcrição está vazia. Qual é a taxa? E se a transcrição tiver as 4 palavras
   certas e mais 6? (Resposta: 100%, quatro apagamentos; e 150%, seis inserções.)
2. Por que o decodificador guloso do exemplo escreve "cem"? O que um feixe de dois começos escreveria? (Resposta:
   ele só compara 0,55 com 0,45; o feixe compara 0,11 com 0,36 e escreve "sem".)
3. Rode `./run self-study/speech/recognition run wer "o pato comeu o bolo" "o gato comeu bolo e fugiu"` e, antes de
   olhar, conte os erros à mão.
4. Passe os mesmos textos por `--level raw`, com uma maiúscula e uma vírgula a mais num deles, e veja quanto elas
   custam.

## Referências

- JURAFSKY, D.; MARTIN, J. H. Speech and Language Processing. 2. ed. Prentice Hall, 2009. O reconhecimento por
  busca: o canal ruidoso, o modelo acústico e o decodificador, e a taxa de erro de palavras.
- RABINER, L. R. A tutorial on hidden Markov models and selected applications in speech recognition. Proceedings
  of the IEEE, 77(2), 257–286, 1989. Palavras como modelos ocultos de Markov.
- MOHRI, M.; PEREIRA, F.; RILEY, M. Weighted finite-state transducers in speech recognition. Computer Speech &
  Language, 16(1), 69–88, 2002. O grafo da busca, e como as partes dele são compostas.
- RADFORD, A. et al. Robust Speech Recognition via Large-Scale Weak Supervision. arXiv, 2022. O Whisper: as
  janelas, os tokens e a decodificação.
- KOENECKE, A. et al. Careless Whisper: Speech-to-Text Hallucination Harms. The 2024 ACM Conference on Fairness,
  Accountability, and Transparency, 1672–1681, 2024. O texto que ninguém disse.
- WAGNER, R. A.; FISCHER, M. J. The String-to-String Correction Problem. Journal of the ACM, 21(1), 168–173, 1974.
  A distância de edição por programação dinâmica.
- BISANI, M.; NEY, H. Bootstrap estimates for confidence intervals in ASR performance evaluation. ICASSP, 2004. O
  bootstrap sobre frases, e a comparação de dois sistemas nos mesmos sorteios.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
