[English](README.md) · **Português**

# Tokenizador por codificação de pares de bytes

Um tokenizador que aprende o seu vocabulário num texto: começa com os 256 bytes e junta, uma vez após a outra, o par de
vizinhos que mais aparece, até que as palavras comuns sejam um token e as raras sejam alguns. Ele transforma qualquer
texto em UTF-8 numa lista de números e devolve o mesmo texto, caractere por caractere. É a peça que fica entre um texto
e um modelo de linguagem, e o programa mostra cada passo dela.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), processamento de linguagem natural |
| Linguagem e ferramentas | Python 3.12 ou mais novo, só com a biblioteca padrão; os resultados da biblioteca tokenizers, gravados; ruff; unittest |
| Roda em | `python` |

O Python deixa os dois treinos e o codificador curtos o bastante para serem lidos ao lado da explicação do algoritmo.

## O que pede

Um estudo da codificação de pares de bytes (BPE) num corpus público em português.

- aprender um vocabulário de tamanho escolhido contando os pares vizinhos e juntando o mais frequente, repetidas vezes;
- codificar um texto em ids e decodificar os ids, sem perder nada de nenhum texto em UTF-8;
- gravar as fusões num formato de texto documentado, e ler de volta;
- mostrar como o tamanho do vocabulário muda o número de tokens por palavra num texto que o treino não viu;
- comparar o resultado com uma biblioteca de referência treinada no mesmo corpus;
- explicar o algoritmo passo a passo, com uma cadeia curta resolvida à mão.

## Como rodar

### O corpus

O corpus é o [treebank Bosque do português](https://github.com/UniversalDependencies/UD_Portuguese-Bosque) do Universal
Dependencies, versão r2.19, sob a licença CC BY-SA 4.0, o mesmo dos
[modelos de linguagem de n-gramas](../ngram-models/README.pt-BR.md). As fusões são aprendidas no arquivo de treino dele
(7.018 frases, 858.875 bytes de texto) e medidas no arquivo de teste (1.167 frases, 139.020 bytes). Nenhum dos dois está
no repositório: baixe uma vez, a partir da raiz, com o script que confere o SHA-256 (veja
[datasets](../../../docs/datasets.md)):

```sh
uv run tools/fetch_dataset.py ud-portuguese-bosque ud-portuguese-bosque-test    # ou: python3 tools/fetch_dataset.py ...
```

O programa lê só a linha `# text = ...` de cada frase. Sem o corpus, `--sample` aprende no
[texto de exemplo](samples/vila-marreca-train.txt) do trabalho, 40 frases inventadas da rádio de uma vila de patos, e
mede em [outras 8](samples/vila-marreca-test.txt). A demo faz isso sozinha.

### Em contêiner

A partir da raiz do repositório (veja o [guia de execução](../../../docs/running.md) para a primeira configuração):

```sh
./run self-study/nlp/bpe-tokenizer test                                  # ruff e os 69 testes
./run self-study/nlp/bpe-tokenizer demo                                  # oito cenas, cada uma conferida
./run self-study/nlp/bpe-tokenizer run                                   # um prompt que colore os tokens de cada linha
./run self-study/nlp/bpe-tokenizer run show 'O pato desentortou o guarda-chuva.'
./run self-study/nlp/bpe-tokenizer run explain 'papa pata pato'          # o treino de um texto curto, passo a passo
./run self-study/nlp/bpe-tokenizer run sizes                             # tokens por palavra, por tamanho de vocabulário
./run self-study/nlp/bpe-tokenizer run units                             # ao lado de bytes, caracteres e palavras
./run self-study/nlp/bpe-tokenizer run reference                         # ao lado da biblioteca tokenizers
./run self-study/nlp/bpe-tokenizer run time                              # treino e codificação com o corpus crescendo
./run self-study/nlp/bpe-tokenizer run train --size 4096 --out build/bosque.bpe
./run self-study/nlp/bpe-tokenizer run encode --model build/bosque.bpe 'O pato nada.'
./run self-study/nlp/bpe-tokenizer run decode --model build/bosque.bpe 79 504 326
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Os comandos que precisam de um vocabulário o aprendem ao
começar, em cerca de um segundo, a não ser que `--model` indique um arquivo do `train`; `--size` é o número de ids (4.096
por padrão) e `--sample` troca o corpus. `encode` e `decode` sem argumentos leem a entrada padrão como ela é, e por isso
`encode < texto.txt | decode` devolve os mesmos bytes. `train --corpus` lê outros arquivos `.conllu` ou de texto puro.
`--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as cores, e então uma barra separa os tokens.
`python -m bpe --help` lista os comandos, e `python -m bpe <comando> --help`, as opções de cada um.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; ruff para as checagens de formato e de lint | `python3 -m bpe demo`, `python3 -m unittest discover -s tests`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | Python 3.12 ou mais novo, ou `uv`, no PowerShell | `uv run --no-project python -m bpe demo` e `uv run --no-project python -m unittest discover -s tests` |

Os testes, a demo e todos os comandos deste README rodaram no contêiner (Python 3.14.10, ruff 0.17.6). No Windows 11, a
demo e os 69 testes também rodaram nativamente, com o Python 3.12.15. O Linux e o macOS não foram testados nativamente.

### Exemplo

`show`, com um vocabulário de 4.096 ids aprendido no corpus. Num terminal, cada token tem um fundo próprio:

```text
$ ./run self-study/nlp/bpe-tokenizer run show 'A impermeabilização do guarda-chuva não funcionou.'
A|␣im|per|me|ab|il|ização|␣do|␣gu|arda|-|ch|u|va|␣não|␣funcion|ou|.
65 478 667 613 463 320 688 297 1189 2276 45 1126 117 434 371 1516 341 46
18 tokens for 6 words, 50 characters and 53 bytes, 3.00 per word
```

Os jornais do corpus escrevem *não* e *do* o tempo todo, e por isso eles são um token; *impermeabilização* não está nas
frases de treino, e sai em partes que estão: `ização` termina muitas outras palavras.

## O algoritmo numa cadeia curta

`explain 'papa pata pato'` imprime o que segue. `␣` é um espaço.

1. **Corte o texto em pedaços.** Uma palavra leva o espaço que vem antes dela: `papa`, `␣pata` e `␣pato`. Nenhum token vai
   passar de um pedaço para o seguinte.
2. **Comece com os bytes** de cada pedaço, e conte os pares de vizinhos em todos eles:

   | Par | Onde | Contagem |
   |---|---|---|
   | p a | duas vezes em `papa`, uma em `␣pata`, uma em `␣pato` | **4** |
   | ␣ p | `␣pata`, `␣pato` | 2 |
   | a t | `␣pata`, `␣pato` | 2 |
   | a p | `papa` | 1 |
   | t a | `␣pata` | 1 |
   | t o | `␣pato` | 1 |

3. **Junte o par mais frequente.** `pa` vira o token 256, o primeiro número depois dos bytes. Os pedaços agora são
   `pa|pa`, `␣|pa|t|a` e `␣|pa|t|o`.
4. **Conte de novo.** ␣ `pa` e `pa` t aparecem duas vezes cada um: um **empate**. Vence o par de ids mais baixos, primeiro
   pelo token da esquerda e depois pelo da direita. O espaço é o byte 32 e `pa` é 256, então `␣pa` vira o token 257.
5. **Conte de novo.** `␣pa` t aparece duas vezes e vira `␣pat`, o token 258.
6. **Pare.** Os pedaços são `pa|pa`, `␣pat|a` e `␣pat|o`, e nenhum par aparece duas vezes. Com um texto maior, o treino
   para no tamanho de vocabulário pedido.

Para **codificar** um texto novo, corte em pedaços e junte, em cada um, o par que foi *aprendido primeiro*, até que nenhum
par de vizinhos tenha sido aprendido. `pata papai` tem os pedaços `pata` e `␣papai`:

| Pedaço | Passos | Ids |
|---|---|---|
| `pata` | p a t a → `pa` t a; não há espaço, então `␣pa` não se aplica | 256 116 97 |
| `␣papai` | ␣ p a p a i → ␣ `pa` `pa` i → `␣pa` `pa` i | 257 256 105 |

Para **decodificar**, ponha os bytes dos ids lado a lado e leia como UTF-8. Como todo pedaço começou como os bytes dele e
juntar só muda as fronteiras, nada se perde, nem num texto com letras que o treino nunca viu.

## Resultados

### Tokens por palavra

`sizes`: as mesmas fusões, cortadas em seis tamanhos, nas frases de teste. Palavras são o que os espaços separam, e
*whole words* é a fração das palavras, sem a pontuação delas, que são um token só.

```text
Text: the Bosque treebank
  training   7,018 sentences   136,759 words     858,875 bytes
  test       1,167 sentences    22,072 words     139,020 bytes

vocabulary    tokens  per word  bytes each  whole words
       257   139,020     6.298        1.00         1.5%
       512    67,957     3.079        2.05        35.4%
     1,024    54,617     2.474        2.55        44.8%
     2,048    46,092     2.088        3.02        53.7%
     4,096    39,894     1.807        3.48        64.1%
     8,192    35,301     1.599        3.94        73.9%
```

As primeiras 255 fusões reduzem a sequência à metade, e cada vez que o vocabulário dobra depois disso economiza menos:
20%, 16%, 13% e 12%. Um modelo paga por um vocabulário com um vetor por id, e por uma sequência com tempo, então o tamanho
é um equilíbrio entre os dois.

### Ao lado de outras unidades

`units`, com 4.096 ids:

```text
unit        vocabulary    tokens  per word  not in vocabulary
bytes              256   139,020     6.298              0.00%
characters         114   134,491     6.093              0.00%
BPE tokens       4,096    39,894     1.807              0.00%
words           32,791    22,072     1.000             17.27%
```

As palavras dão a sequência mais curta, mas o vocabulário delas é oito vezes maior e ainda não tem 17% das palavras do
texto novo. Aos bytes não falta nada, e a sequência é seis vezes mais longa. Os tokens ficam no meio, e também não lhes
falta nada.

### Ao lado da biblioteca tokenizers

A referência é a [tokenizers](https://github.com/huggingface/tokenizers) 0.23.3, da Hugging Face, sob a licença Apache
2.0. Ela não está na imagem: o [reference/run_tokenizers.py](reference/run_tokenizers.py) rodou uma vez e gravou os
resultados dela em [reference/tokenizers.json](reference/tokenizers.json), e os testes calculam de novo as fusões deste
trabalho e as conferem com esse arquivo. As primeiras linhas do script têm o comando que o repete, que precisa da rede e
baixa um arquivo de 3,4 MB. `reference` imprime:

```text
tokenizers 0.23.3, results saved once
                                               ties in the order of the library             ties in the own order
learned from                           merges            merges and test tokens   merges shared       test tokens
the sample text of Vila Marreca           313                         all equal             275         217 / 216
the Bosque treebank                     7,935                         all equal           7,932   35,301 / 35,301
```

Duas coisas diferem entre os dois, e a comparação as separa:

- **A ordem dos bytes num empate.** Os dois dão o empate ao par de ids mais baixos, mas a biblioteca numera os bytes numa
  ordem dela, com o espaço e os caracteres de controle depois dos que se imprimem. `train` aceita essa ordem em
  `byte_order`, e então todas as fusões são iguais, na mesma ordem, e também os tokens das frases de teste e as fusões de
  500 corpora sorteados. Com a ordem deste trabalho, a primeira diferença no treebank é a fusão 23, em que `␣m` e `ar`
  aparecem 4.837 vezes cada um. A maioria dos empates só troca dois vizinhos na lista: 7.932 das 7.935 fusões são as mesmas
  no fim. Um texto pequeno tem muito mais empates entre pares raros, e o texto de exemplo termina com outras 38 fusões e um
  token a mais nas frases de teste.
- **O corte em pedaços.** A biblioteca recebeu os pedaços deste trabalho. O corte próprio dela separa as terminações do
  inglês `'s`, `'t`, `'d` e outras, e separa um acento combinante da letra dele; este não faz nenhuma das duas coisas. Nas
  1.167 frases de teste os dois cortes são iguais.

### Tempo

`time`, numa execução no contêiner, com o corpus dobrando. *Recounting* conta todos os pares do corpus de novo a cada
fusão, e *updating* muda as contagens só onde o par juntado estava; os dois aprendem as mesmas fusões.

```text
                    different    50 merges    50 merges    4,096 ids   encoding    encoded
  texts      bytes     pieces   recounting     updating     updating            per second
    877     87,050      5,331       0.71 s       0.12 s       0.29 s     0.10 s    0.88 MB
  1,754    177,671      8,914       1.48 s       0.16 s       0.56 s     0.26 s    0.69 MB
  3,509    370,313     14,555       3.36 s       0.36 s       1.00 s     0.30 s    1.24 MB
  7,018    858,875     25,076       4.03 s       0.41 s       1.19 s     0.45 s    1.91 MB
```

Atualizar aprende o vocabulário inteiro de 4.096 ids em menos tempo do que recontar leva para 50 fusões. Os pedaços são
contados uma vez e depois o treino usa a lista dos pedaços diferentes, que cresce mais devagar que o texto; o codificador
guarda os ids dos pedaços que já viu, e por isso fica mais rápido quando eles se repetem. Os números mudam de uma execução
para outra.

## O arquivo de um tokenizador

`train` grava um arquivo de texto. Para a cadeia curta acima, ele é:

```text
bpe 1
special <|endoftext|>
merges 3
p a
\s pa
\spa t
```

- UTF-8, com uma quebra de linha (LF) no fim de cada linha, inclusive da última.
- Linha 1: o nome e a versão do formato. A versão também fixa como um texto é cortado em pedaços.
- Uma linha `special` para cada token especial, se houver algum.
- `merges` e quantas linhas vêm depois, para que um arquivo truncado seja recusado.
- Uma fusão por linha, na ordem em que foram aprendidas: o token da esquerda, um espaço e o token da direita.

Um token é escrito como o texto dele. Um espaço é `\s`, uma quebra de linha é `\n`, uma barra invertida é `\\`, e um byte que
não faz parte de um caractere que se imprime é `\xNN`, de modo que qualquer sequência de bytes pode ser escrita:
`\xc3 \xa3` é a fusão que faz um `ã`. Os ids não são escritos, porque a ordem os dá:

| Ids | Token |
|---|---|
| 0 a 255 | os bytes |
| 256 a 255 + $m$ | as $m$ fusões, na ordem do arquivo |
| de 256 + $m$ em diante | os tokens especiais, na ordem do arquivo |

O token especial padrão é `<|endoftext|>`, que separa dois documentos numa sequência. O nome dele dentro de um texto é
texto como qualquer outro; só `encode(text, special=True)` o lê como o token, para que um documento não possa encerrar
outro.

Em Python, como um modelo de linguagem o usa, por exemplo o [transformer](../transformer/README.pt-BR.md):

```python
from pathlib import Path

from bpe import load

tokenizer = load(Path("build/bosque.bpe"))
ids = [*tokenizer.encode("O pato nada."), tokenizer.end_of_text]
tokenizer.size  # 4096: as linhas da tabela de embeddings
tokenizer.decode(ids)  # 'O pato nada.<|endoftext|>'
```

## Conceitos

- **Token de subpalavra.** Uma unidade entre o caractere e a palavra. Uma palavra frequente é um token; uma rara é vários, e
  por isso nenhuma palavra é desconhecida.
- **Codificação de pares de bytes.** Repita: conte os pares vizinhos, troque o mais frequente por um token novo. A lista das
  fusões, em ordem, é o modelo inteiro.
- **Bytes como começo.** O UTF-8 escreve `ã` em dois bytes e um emoji em quatro ou mais. Com os 256 bytes como primeiros
  tokens, todo texto pode ser codificado; um token pode então ser uma parte de um caractere.
- **Pedaços.** O texto é cortado antes do treino, e nenhuma fusão atravessa um corte. Cada pedaço diferente é contado uma vez
  e pesa quantas vezes aparece.
- **Recontar.** Com $P$ o comprimento total dos pedaços diferentes e $M$ o número de fusões, $O(P M)$ passos.
- **Atualizar.** Cada par sabe quais pedaços o têm, e um heap dá o mais frequente. As entradas desatualizadas do heap são
  percebidas quando saem, porque uma contagem só cai depois que o par entra no heap.
- **Codificar.** Junte o par que foi aprendido primeiro, até não haver nenhum. É o mesmo que repassar todas as fusões em
  ordem, sem olhar para as que não se aplicam.

A explicação completa, com os exemplos resolvidos à mão, está em
[Tokenização em subpalavras](../../notes/subword-tokenization.pt-BR.md).

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras de `ruff.toml`, e os 69 testes
de `tests/` com o unittest, cada um com o nome do que mostra. Quatro testes leem o corpus e são pulados quando ele não foi
baixado.

- `test_pieces.py`: o corte em pedaços, e 2.000 textos sorteados que são iguais aos seus pedaços lado a lado;
- `test_train.py`: os pares e as três fusões de `papa pata pato` calculados à mão, os empates, as sequências de uma letra só,
  e os dois treinos um contra o outro, no texto de exemplo até não sobrar par e em 1.500 corpora sorteados;
- `test_tokenizer.py`: os ids de palavras novas à mão, o codificador contra uma repetição de todas as fusões, a ida e volta
  de acentos, marcas combinantes, emoji unidos, espaços, quebras de linha, um texto vazio, uma palavra de 20.000 letras e
  cada um dos 1.112.064 caracteres que o UTF-8 sabe escrever, ids cortados dentro de um caractere, e os tokens especiais;
- `test_storage.py`: os escapes de todos os pares de bytes, o arquivo da cadeia curta, e arquivos danificados;
- `test_reference.py`: a comparação com os resultados gravados da biblioteca;
- `test_note.py`: os números do texto de conceitos que não estão nos outros testes;
- `test_treebank.py`: as tabelas deste README no corpus, e todas as frases de teste de volta depois de gravar e ler;
- `test_cli.py`: a interface de ponta a ponta, com um texto passando por `encode` e `decode` em dois processos, as tabelas
  contra `tests/expected/`, as cores, os erros e a demo.

```sh
./run self-study/nlp/bpe-tokenizer test
```

## Limitações

- O corpus é pequeno: 137 mil palavras de jornais do Brasil e de Portugal. As últimas fusões vêm de pares vistos de cinco a
  sete vezes, muitas delas nomes de pessoas, e um texto de outro tipo usa mais tokens.
- Os emoji dos exemplos usam quatro tokens ou mais, porque o corpus não tem nenhum.
- O texto não é normalizado. `ã` como um caractere e como `a` com um acento combinante têm a mesma aparência e recebem ids
  diferentes, que é o preço de devolver exatamente o que entrou. A segunda forma usa mais tokens.
- O corte em pedaços é feito para línguas que põem espaço entre as palavras. Uma frase em chinês ou em japonês é um pedaço
  só, e uma palavra no começo de um texto, sem espaço, é um token diferente da mesma palavra no meio.
- Um pedaço é codificado olhando para todos os pares dele a cada fusão. Uma palavra de milhares de letras diferentes seguidas
  seria lenta; um pedaço repetido é consultado.
- A biblioteca não roda nos testes. Os resultados dela foram calculados uma vez e gravados, então uma mudança nela não seria
  percebida. Os do treebank e dos corpora sorteados estão gravados como SHA-256: dizem se as fusões são iguais, e não onde
  deixam de ser.
- O programa foi escrito para ser lido, em Python e numa thread; a biblioteca da comparação é compilada.

## Além do enunciado

- **Uma visão que colore cada token**, com um prompt: `./run self-study/nlp/bpe-tokenizer run`.
- **O treino de qualquer texto curto, passo a passo**: `./run self-study/nlp/bpe-tokenizer run explain 'três tigres tristes'`.
- **Bytes, caracteres e palavras ao lado dos tokens**, pelo comprimento e pelo que falta no vocabulário: `run units`.
- **Dois treinos**, o da definição e um que atualiza as contagens, com os tempos deles conforme o corpus cresce: `run time`.
- **Tokens especiais** que um texto não consegue imitar, para as sequências de um modelo de linguagem:
  `run encode --special`.
- **Uma demo roteirizada** em oito cenas, cada uma conferida: `./run self-study/nlp/bpe-tokenizer demo`.

## Referências

- SENNRICH, R.; HADDOW, B.; BIRCH, A. Neural Machine Translation of Rare Words with Subword Units. ACL 2016, 1715–1725.
- WANG, C.; CHO, K.; GU, J. Neural Machine Translation with Byte-Level Subwords. Proceedings of the AAAI Conference on
  Artificial Intelligence, 34(05), 9154–9160, 2020.
- ZOUHAR, V. et al. A Formal Perspective on Byte-Pair Encoding. Findings of the ACL 2023, 598–614.
- YERGEAU, F. RFC 3629: UTF-8, a transformation format of ISO 10646. RFC Editor, 2003.
- HUGGING FACE. tokenizers 0.23.3.

Onde e quando cada item foi conferido está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
