[English](README.md) · **Português**

# Copiar, inverter e somar: o que um transformer pequeno aprende

O [transformer desta área](../transformer/README.pt-BR.md), com cem mil parâmetros, aprende três tarefas com uma resposta certa
cada: escrever uma palavra de novo, escrevê-la de trás para a frente e somar dois números algarismo por algarismo. Cada uma leva
menos de um minuto, e é medida em entradas que nunca foram mostradas, em entradas mais longas que todo o treino, sem posições e ao
lado de uma rede recorrente. Como se sabe para onde o modelo precisa olhar, os mapas de atenção são medidos, e não só desenhados.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), processamento de linguagem natural |
| Linguagem e ferramentas | Python 3.12 ou mais novo com PyTorch e NumPy; o modelo, o treino e os mapas do [transformer](../transformer/README.pt-BR.md); ruff; unittest |
| Roda em | `python` |

Está escrito em Python porque treina, em Python, o modelo de outro trabalho.

## O que pede

Um estudo do que um transformer faz com problemas cujas respostas são conhecidas.

- gerar os dados das três tarefas a partir de uma semente, com entradas que só os testes têm;
- treinar o modelo do transformer em cada uma, em minutos, num processador;
- medir as respostas certas nos tamanhos do treino e em tamanhos maiores;
- desenhar a atenção de uma entrada de cada tarefa enquanto o programa roda, e dizer até onde o mapa merece confiança;
- tirar as posições e ver o que cada tarefa perde;
- tocar uma demo que treina as três e falha quando uma delas não é aprendida;
- dizer o que cada tarefa pede do modelo.

## As três tarefas

```text
copiar    p a t o > p a t o .
inverter  p a t o > o t a p .
somar     7 3 8 + 8 4 5 = 3 8 5 1 .      738 + 845 = 1583, a partir das unidades
```

| Tarefa | Treino | Testes mais longos | O que o modelo precisa aprender |
|---|---|---|---|
| `copy`, copiar | palavras de 2 a 8 letras | 9 a 12 | descobrir que símbolo da resposta está escrevendo e buscar a letra desse número: uma posição, sempre tantos lugares atrás quantas são as letras da palavra |
| `reverse`, inverter | palavras de 2 a 8 letras | 9 a 12 | o mesmo, com um lugar para olhar que anda para a esquerda enquanto a resposta anda para a direita |
| `add`, somar | números de 1 a 3 algarismos | 4 e 5 | buscar dois algarismos em dois lugares diferentes, saber a soma deles de cor e descobrir pelo passado se vai um |

As letras são sorteadas, então não há nada a aprender sobre quais palavras são prováveis. A perda conta só a resposta. Uma entrada
em cada oito, escolhida por um *hash* das suas letras, nunca aparece num treino, e só elas estão nos testes. A soma é escrita a
partir das unidades porque essa é a ordem em que os vai-uns aparecem; o [texto de
conceitos](../../notes/three-small-tasks.pt-BR.md#a-soma) diz por quê.

## Como rodar

### Num contêiner

A partir da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a preparação da primeira vez):

```sh
./run self-study/nlp/sequence-tasks test                        # o ruff e os 32 testes
./run self-study/nlp/sequence-tasks demo                        # seis cenas, cada uma conferida, em um minuto
./run self-study/nlp/sequence-tasks run                         # um prompt para `copy pato`, `reverse pato` e `38 + 45`
./run self-study/nlp/sequence-tasks run train                   # as três tarefas, cerca de dois minutos
./run self-study/nlp/sequence-tasks run lengths                 # respostas certas por tamanho, de quatro modelos por tarefa
./run self-study/nlp/sequence-tasks run maps                    # um mapa de cada tarefa, e o que cada cabeça faz
./run self-study/nlp/sequence-tasks run maps "copy marrecos"    # o mapa de uma entrada
./run self-study/nlp/sequence-tasks run watch "copy pato"       # o mapa enquanto o modelo aprende, como animação
./run self-study/nlp/sequence-tasks shell                       # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. Não há nada para baixar. Um comando que precisa de um modelo
que não está em `build/` o treina antes, então o primeiro `lengths` leva uns oito minutos. `train` e o prompt aceitam
`--kind learned`, `sinusoidal`, `none` ou `recurrent`, `train` aceita `--seed`, e todo comando menos `demo` aceita `--threads`.
`--no-color` (antes do comando) ou a variável `NO_COLOR` desligam as cores, e `python -m seqtasks --help` lista os comandos.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo e `pip install numpy torch`; o ruff para as verificações de formato e lint; o repositório inteiro, porque o modelo está em outra pasta | `python3 -m seqtasks`, `python3 -m seqtasks demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou o `uv` | `uv run --no-project --with numpy --with torch python -m seqtasks demo` e `uv run --no-project --with numpy --with torch python -m unittest discover -s tests -v` |

Os testes e todos os comandos deste README rodaram no contêiner (Python 3.14.10, NumPy 2.5.5, PyTorch 2.15.0 para o processador,
ruff 0.17.6). Nada rodou direto na máquina: o Windows deste trabalho só tem Python pelo `uv`, sem PyTorch.

### Exemplo

```text
$ ./run self-study/nlp/sequence-tasks run
copy pato      writes the word again
reverse pato   writes it backwards
38 + 45        adds, from the units on
An empty line ends.
> copy pato
pato> pato.  right
> reverse marreca
marreca> acerram.  right
> 38 + 45
38+45= 380.  right   (380 read from the units is 83)
```

## Resultados

Duas camadas de quatro cabeças, 64 números por posição, cerca de 101 mil parâmetros, lotes de 64, com a semente 0 e duas threads.
Copiar e inverter levam 1.500 passos, e a soma, 3.000: 27, 28 e 40 segundos num notebook com um Intel i7 de 13ª geração que também
fazia outras coisas.

### Por tamanho, com e sem posições

Uma resposta está certa quando todos os símbolos estão. Cada número vem de 500 entradas de teste, e à direita da barra estão os
tamanhos que o treino não teve:

```text
$ ./run self-study/nlp/sequence-tasks run lengths
copy, length                        2    3    4    5    6    7    8  |    9   10   11   12
transformer, learned positions   100% 100% 100% 100% 100% 100% 100%  |   0%   0%   0%   0%
transformer, sines and cosines   100% 100% 100% 100% 100% 100% 100%  |   0%   0%   0%   0%
transformer, no positions        100% 100% 100%  98%  97%  86%  66%  |  28%   4%   0%   0%
recurrent network (GRU)          100% 100%  99%  93%  89%  67%  30%  |   8%   0%   0%   0%

reverse, length                     2    3    4    5    6    7    8  |    9   10   11   12
transformer, learned positions   100% 100% 100% 100% 100% 100% 100%  |   0%   0%   0%   0%
transformer, sines and cosines   100% 100% 100% 100% 100% 100% 100%  |   0%   0%   0%   0%
transformer, no positions        100%  99%  96%  87%  69%  38%  15%  |   4%   0%   0%   0%
recurrent network (GRU)          100% 100%  99%  92%  84%  58%  31%  |   6%   1%   0%   0%

add, length                         1    2    3  |    4    5
transformer, learned positions   100% 100% 100%  |   0%   0%
transformer, sines and cosines    91%   9%   1%  |   0%   0%
transformer, no positions         93%  12%   0%  |   0%   0%
recurrent network (GRU)           83%  16%   1%  |   0%   0%
```

- **As tarefas são aprendidas, e a regra não.** Toda entrada de teste com um tamanho do treino está certa, e nenhuma com um
  símbolo a mais está. Os últimos lugares nunca foram treinados, e o modelo não tem motivo para tratá-los como os outros.
- **Sem posições, as palavras curtas sobrevivem.** A máscara causal ainda entrega a ordem, porque cada posição vê um símbolo a
  mais que a anterior. O que se perde cresce com o tamanho, e inverter, em que o lugar para olhar anda, perde mais que copiar.
  Este também é o modelo que vai melhor logo depois do treino: 28% das cópias de nove letras.
- **A soma é a que mais precisa das posições.** Sem elas, dois algarismos já se perdem. Os senos precisam dividir os mesmos
  números com os algarismos desde o começo e não chegam a três algarismos nestes passos, e a tabela aprendida chega.
- **A rede recorrente carrega a palavra inteira na memória,** e perde as longas. Ela tem metade dos parâmetros e o mesmo número de
  passos; mais passos não foram tentados, então esse é o resultado deste treino, e não um limite da rede.

A tabela é de uma semente, a 0. Estes são o menor e o maior de cinco, para o maior tamanho do treino:

| | `copy`, 8 letras | `reverse`, 8 letras | `add`, 3 algarismos |
|---|---:|---:|---:|
| posições aprendidas | 100% | 100% | 99,6% a 100% |
| senos e cossenos | 99,8% a 100% | 98,6% a 100% | 1% a 11% |
| sem posições | 42% a 68% | 11% a 17% | 0% a 2% |
| rede recorrente | 30% a 38% | 23% a 31% | 1% a 2% |

Nos dez treinos de cada tarefa com posições de um dos dois tipos, o tamanho seguinte ficou em 0%, a não ser por um exemplo de 500
em um deles.

### Para onde ele olha

`run maps` desenha a cabeça que mais olha para o que cada resposta precisa, com a posição necessária e a parte dela ao lado de
cada linha que responde:

```text
$ ./run self-study/nlp/sequence-tasks run maps "copy marrecos"
Each row shares 100% among the columns: ░ from 5%, ▒ from 20%, ▓ from 40%, █ from 70%.

marrecos> marrecos.  right
layer 1, head 2, the one that looks the most at what each answer needs: 69% on average over 100 other inputs of length 8

     0         5         10        15
  0 m██
  1 a  ██
  2 r░░▓▓▒▒
  3 r  ██▒▒
  4 e  ██
  5 c  ██
  6 o  ██
  7 s  ██
  8 >██                                    97% on m (0)
  9 m  ██                                  98% on a (1)
 10 a                ██                     0% on r (2)
 11 r      ██                             100% on r (3)
 12 r                ██                     0% on e (4)
 13 e          ██                          97% on c (5)
 14 c          ░░▓▓░░░░                    61% on o (6)
 15 o              ██                      99% on s (7)
 16 s                ██

inputs of length 8: what each symbol of the answer takes, in each head, from the positions that it needs, and
the right answers with that head switched off (100% with all of them)
  symbol               1    2    3    4    5    6    7    8   without it
  layer 1, head 1    53%   0%   0%  42%  98%  80%  70%   1%         100%
  layer 1, head 2    97%  97%   0% 100%   0%  96%  62%  99%           1%
  layer 1, head 3    98%   0%   0%   5%  11%  95%   7%  37%           0%
  layer 1, head 4    67%  17%  96%   0%  93%  39%  51%  94%           1%
  layer 2, head 1    24%  88%   0%   1%   0%   0%   0%   6%         100%
  layer 2, head 2    22%  89%   0%   1%   0%   0%   0%   5%         100%
  layer 2, head 3    20%  88%   0%   1%   0%   0%   0%   9%         100%
  layer 2, head 4    22%  88%   0%   0%   0%   0%   0%   7%         100%
```

A diagonal da cópia está lá, com buracos. A tabela os preenche: cada cabeça da primeira camada olha para a letra a escrever em
alguns símbolos da resposta e olha para o sinal `>` em outros, e para todo símbolo alguma cabeça tem pelo menos 70%. Em `reverse`
a diagonal vai para o outro lado, com o mesmo tipo de divisão. Em `add` a primeira camada olha para os dois algarismos das
unidades e das dezenas, e duas cabeças da segunda olham para os das centenas.

**O que o mapa não diz.** A última coluna é outra medida: as respostas certas depois de desligar uma cabeça, num modelo que fora
isso continua o mesmo.

- A cabeça 1 tira 98% da quinta letra, e sem ela todas as respostas continuam certas, porque a cabeça 4 tira a mesma letra.
- A cabeça 3 olha para o lugar certo em dois símbolos só, e sem ela nenhuma resposta está certa. Uma cabeça que aponta para o
  lugar errado pode estar dizendo em que lugar a resposta está, e o mapa não distingue isso de ruído.
- Nenhuma cabeça da segunda camada faz falta sozinha. Elas fazem quase a mesma coisa, e uma pode se perder.

Um mapa mostra para onde foram os pesos neste modelo e nesta entrada. Ele não mostra por que a resposta saiu, e outra semente
divide o mesmo trabalho de outro jeito: em cinco treinos com outras sementes, a parte da melhor cabeça da cópia foi de 41% a 85%.

### Com que frequência a demo falharia por azar

A demo treina versões menores (palavras de 2 a 5 letras, números de 1 e 2 algarismos, 400, 600 e 1.000 passos) em menos de um
minuto e falha quando o acerto médio de uma tarefa fica abaixo de 80%. O limite foi escolhido depois de 30 treinos de cada uma com
outras sementes:

| | menor | maior | abaixo de 80% |
|---|---:|---:|---:|
| `copy` | 93,1% | 100% | 0 de 30 |
| `reverse` | 100% | 100% | 0 de 30 |
| `add` | 91,4% | 100% | 0 de 30 |

Zero falhas em 30 dizem que a chance de uma está abaixo de cerca de 10%, e não que é zero. A demo usa uma semente fixa, então numa
mesma máquina ela sempre dá o mesmo resultado, e a folga existe para os processadores que arredondam de outro jeito. Com 400
passos em vez de 600, duas sementes das 30 acertaram 79% e 84% das inversões, e por isso são 600.

A soma do tamanho normal para em três algarismos pela mesma razão. Com quatro, 3 de 5 sementes acertaram 10% ou menos das contas
mais longas depois de 3.000 passos, e as outras duas, quase todas, e mais passos, um modelo mais largo ou uma terceira camada
também falharam com alguma semente.

## Conceitos

- **A tarefa como texto.** A pergunta, um sinal e a resposta são uma sequência só, e a perda conta só a resposta.
- **Para onde olhar.** Numa palavra de $n$ letras, o lugar $n + i$ precisa do lugar $i$ para copiar e do lugar $n - 1 - i$ para
  inverter. Uma atenção com os lugares numa circunferência faz as duas coisas com uma rotação e um espelho.
- **O vai-um.** Ele pode ser lido dos dois algarismos do lugar anterior, menos quando eles somam 9, e aí do algarismo que acabou
  de ser escrito.
- **Posições.** Sem elas, a máscara causal ainda diz a que distância está um símbolo, cada vez com menos nitidez.
- **Entradas mais longas.** Caber em todos os exemplos de 2 a 8 letras não é ter aprendido a copiar.
- **Mapa e ablação.** Para onde uma cabeça olha e o que se perde sem ela são duas medidas, e elas discordam.
- **Sorte.** Várias sementes, cada uma olhada, e o que zero falhas em $m$ tentativas dizem.

A explicação completa, com todos os números calculados, está em [Três tarefas pequenas](../../notes/three-small-tasks.pt-BR.md).

## Testes

`tests/run-tests.sh` roda três verificações: `ruff format --check`, `ruff check` com as regras de `ruff.toml` e os 32 testes de
`tests/` com unittest, cada um com o nome do que mostra:

- `test_tasks.py`: as respostas contra as do Python, um vai-um que atravessa o número inteiro, nenhuma entrada de teste no treino
  e alvos só na resposta;
- `test_learning.py`: cada tarefa aprendida num tamanho pequeno, acima do limite da demo; as palavras mais longas perdidas sem
  posições; um tamanho maior não respondido; o transformer contra um feito das camadas do PyTorch com os mesmos pesos; e uma
  passada contra escrever símbolo a símbolo;
- `test_maps.py`: o mapa da cópia concentrado na letra a escrever, e espalhado antes do treino; cada letra com uma cabeça que olha
  para ela; e uma cabeça desligada, que muda as pontuações e deixa o modelo como estava;
- `test_note.py`: cada número do texto de conceitos;
- `test_cli.py`: a interface de ponta a ponta, o prompt com linhas enviadas por um pipe, as mensagens e a demo.

```sh
./run self-study/nlp/sequence-tasks test
```

## Limitações

- Os modelos aprendem os tamanhos em que são treinados e nada além deles. Outros tipos de posição, que a literatura compara para
  entradas mais longas, não estão aqui.
- As tarefas são brinquedos: um programa de três linhas faz cada uma sem errar. Elas estão aqui para olhar dentro do modelo.
- A soma com um, dois e três algarismos tem um milhão e pouco de contas, e o treino lê 192.000 exemplos. Algumas das curtas
  aparecem muitas vezes, e só as entradas de teste são novas com certeza. Das cem contas de um algarismo, 13 são dos testes, então
  uma conta errada ali são 8%.
- Os senos, os modelos sem posições e a rede recorrente foram treinados com os ajustes escolhidos para as posições aprendidas. Com
  ajustes próprios, poderiam ir melhor.
- Desligar uma cabeça deixa as outras com números que nunca viram. Uma queda diz que este modelo usa a cabeça, e não como.
- Outro computador pode dar números um pouco diferentes com a mesma semente, porque as somas do PyTorch dependem do processador e
  do número de threads.

## Além do enunciado

- **O mapa enquanto o modelo aprende**, como animação no terminal: `run watch`.
- **As respostas certas por tamanho**, dos dois lados do último tamanho do treino: `run lengths`.
- **Uma rede recorrente nos mesmos dados**: `--kind recurrent`.
- **Para que cada cabeça é necessária**, com cada uma desligada: `run maps`.
- **Um prompt** para qualquer palavra ou soma: `run`.

## Referências

- VASWANI, A. et al. Attention Is All You Need. arXiv, 2017.
- HAVIV, A. et al. Transformer Language Models without Positional Encodings Still Learn Positional Information. Findings of EMNLP,
  1382–1390, 2022.
- KAZEMNEJAD, A. et al. The Impact of Positional Encoding on Length Generalization in Transformers. arXiv, 2023.
- LEE, N. et al. Teaching Arithmetic to Small Transformers. arXiv, 2023.
- MICHEL, P.; LEVY, O.; NEUBIG, G. Are Sixteen Heads Really Better than One? arXiv, 2019.
- CHO, K. et al. Learning Phrase Representations using RNN Encoder–Decoder for Statistical Machine Translation. EMNLP, 1724–1734,
  2014. A rede recorrente com portas.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta
própria](../../../docs/references/self-study.md).
