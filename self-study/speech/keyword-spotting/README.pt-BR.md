[English](README.md) · **Português**

# Detecção de palavras-chave com MFCC e uma rede pequena

Entra um segundo de som e sai uma de doze respostas: "yes", "no", "up", "down", "left", "right", "on", "off", "stop",
"go", outra palavra, ou ninguém falando. O som vira MFCC com o código do
[processamento de sinais](../signal-processing/README.pt-BR.md), e a resposta vem da rede das
[redes neurais do zero](../../../artificial-intelligence/neural-networks/README.pt-BR.md). A acurácia é medida com
pessoas que o treino nunca ouviu, e uma rede convolucional no PyTorch aprende com os mesmos trechos. Para quem não buscou
as gravações, um robô de cozinha chamado Bip-Bop aprende quatro comandos assobiados.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), fala (TTS e STT) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy e SciPy; PyTorch 2.15.0 para a rede convolucional; scikit-learn 1.9.1 e librosa 1.0.1 como referências dos testes; ruff; unittest |
| Roda em | `python`, com gravações buscadas por `tools/fetch_dataset.py` |

Python é a linguagem dos dois trabalhos que este junta, e assim os dois são importados como pacotes.

## O que pede

Um estudo que responde quão bem uma rede pequena, escrita do zero, entende uma lista curta de comandos ditos por
desconhecidos.

- conferir a licença de um conjunto de dados de comandos, e buscá-lo por um script que confere a soma de verificação;
- extrair os MFCC com o código dos estudos de fala;
- treinar a rede feita do zero em algumas palavras, com uma categoria para as outras;
- medir a acurácia e a matriz de confusão com pessoas que não estão no treino, a partir de uma semente, acima da linha de
  base da classe mais frequente;
- um comando que classifica um arquivo WAV;
- a comparação com uma biblioteca de referência nos mesmos dados.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira vez):

```sh
./run self-study/speech/keyword-spotting test                       # o ruff e os 60 testes
./run self-study/speech/keyword-spotting demo                       # sete cenas, cada uma conferida
./run self-study/speech/keyword-spotting run list                   # os comandos, e o que está em data/ e em build/
./run self-study/speech/keyword-spotting run train whistles         # treinar, testar e gravar: cerca de 20 s
./run self-study/speech/keyword-spotting run classify whistle:coffee:47                    # o vizinho 47 quer café
./run self-study/speech/keyword-spotting run train speech           # o mesmo com pessoas: 2 a 3 minutos
./run self-study/speech/keyword-spotting run classify recording.wav # um arquivo WAV desta pasta
./run self-study/speech/keyword-spotting run classify speech:stop:12 --json                # uma gravação de teste, em JSON
./run self-study/speech/keyword-spotting run save speech:go speech:marvin speech:stop --pause 1   # em build/sound.wav
./run self-study/speech/keyword-spotting run listen build/sound.wav # os comandos de um som mais longo, com os instantes
./run self-study/speech/keyword-spotting run evaluate --model speech --stream 1000         # uma fila longa de trechos de teste
./run self-study/speech/keyword-spotting run new-words speech       # palavras desconhecidas que o treino nunca ouviu
./run self-study/speech/keyword-spotting run compare speech --threads 2                    # ao lado da convolucional
./run self-study/speech/keyword-spotting shell                      # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--no-color` (antes do comando) ou a variável
`NO_COLOR` desliga as cores, e `python -m keyword_spotting --help` lista os comandos. As opções de `train` são `--hidden`,
`--epochs`, `--learning-rate`, `--copies` e `--seed`. Os modelos vão para `build/`, que o Git ignora.

As gravações estão registradas em [`datasets.toml`](../../../datasets.toml) e descritas, com a sua licença, em
[os datasets](../../../docs/datasets.md). Busque-as uma vez, da raiz, fora do contêiner (342 MB):

```sh
uv run tools/fetch_dataset.py speech-commands-validation speech-commands-test
```

Depois disso nada usa a rede, que os contêineres do `./run` não têm. Sem os arquivos, dois testes e a última cena da demo
são pulados, e os comandos que precisam deles dizem o que buscar.

### Um microfone

Um contêiner não tem microfone. O `listen -` lê da entrada padrão amostras cruas de 16 bits, mono, a 16 kHz, então
qualquer programa que grave pode ser o ouvido dele. No Linux, desta pasta, fora do contêiner:

```sh
arecord -t raw -f S16_LE -r 16000 -c 1 | python3 -m keyword_spotting listen - --model speech
```

Num terminal, uma linha mostra a resposta de cada décimo de segundo, e um comando anunciado fica na tela. Os testes dão a
este comando amostras de um arquivo; **ele não foi experimentado com um microfone**.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scipy`; `torch` para o `compare`; `scikit-learn` e `librosa` para os testes que comparam com eles; ruff para as checagens de formato e de lint | `python3 -m keyword_spotting demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou o uv | `uv run --no-project --with numpy --with scipy python -m keyword_spotting demo` e `uv run --no-project --with numpy --with scipy python -m unittest discover -s tests` |

O teste inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, PyTorch 2.15.0, scikit-learn 1.9.1,
librosa 1.0.1, ruff 0.17.6), com as gravações e sem elas. No Windows, com Python 3.12.15, NumPy e SciPy e sem os outros
pacotes, 56 testes passaram e 4 foram pulados, e a demo passou com as suas sete cenas. O `compare` não rodou fora do
contêiner, e nada rodou no Linux nem no macOS fora dele.

### Exemplo

```text
$ ./run self-study/speech/keyword-spotting run classify speech:stop:12 speech:stop:3
stop/135c6841_nohash_1.wav: stop
  stop    100.0%  ##############################
  off       0.0%
  unknown   0.0%
  on        0.0%
  go        0.0%

stop/0c40e715_nohash_1.wav: off
  off      61.7%  ###################
  stop     21.6%  ######
  up       16.6%  #####
  on        0.0%
  unknown   0.0%

model: speech.json, trained on speech
```

A segunda é um erro. As próximas seções os contam.

## Do som à decisão

```mermaid
flowchart LR
    A["arquivo WAV<br/>qualquer taxa e canais"] --> B["mono, 16 kHz,<br/>um segundo"]
    B --> C["13 MFCC<br/>em 51 quadros"]
    C --> D["663 números,<br/>padronizados"]
    D --> E["128 unidades ReLU"]
    E --> F["softmax sobre<br/>12 classes"]
    F --> G["classify:<br/>a mais provável"]
    F --> H["listen: média de 3 janelas,<br/>limiar, descanso"]
```

1. **Um segundo a 16 kHz.** Um arquivo vira mono pela média dos canais e é convertido. Um som curto fica centrado entre
   zeros, e um longo fica com o seu segundo mais forte.
2. **MFCC.** Quadros de 512 amostras (32 ms) a cada 320 (20 ms), 40 filtros mel a partir de 20 Hz, e os 13 primeiros
   coeficientes, por `speech_signal.features`.
3. **Padronização** de cada um dos 663 números, com a média e o desvio do conjunto de treino.
4. **A rede**, `neuralnet.Network([663, 128, 12])`: 86540 pesos, entropia cruzada, lotes de 64, uma taxa de aprendizado de
   0,01 com momento de 0,9, e 20 épocas. Fica a época que é melhor nos falantes de validação.
5. **Cópias alteradas.** O conjunto de treino é usado uma vez como é, e quatro vezes com cada palavra deslocada em até
   0,1 s e misturada com ruído a 0 a 20 dB.
6. **Um som que continua** recebe uma resposta a cada décimo de segundo. O `listen` tira a média de três delas, anuncia um
   comando cuja média chega a 0,7, e descansa por um segundo.

## As pessoas

O [Speech Commands](../../../docs/datasets.md), versão 0.02, tem gravações de um segundo de 35 palavras em inglês, sob a
CC BY 4.0. Este trabalho usa dois dos três arquivos dele, e nenhum falante está em duas das partes abaixo:

| Parte | Vem de | Trechos | Pessoas |
|---|---|---:|---:|
| treino | o arquivo de validação | 4111 | 209 |
| validação, que escolhe a época | o arquivo de validação, 15% dos falantes dele | 712 | 37 |
| teste | o arquivo de teste, inteiro | 4890 | 239 |

- Os comandos são dez palavras. As outras 25 são a classe `unknown` (desconhecida), que tem cerca do dobro dos trechos de
  treino de um comando, com a mesma quantidade de cada palavra até onde dá.
- Os trechos de `silence` (silêncio) do treino são segundos de ruído em níveis sorteados: a gravação de uma torneira que
  vem no arquivo, e nove ruídos sintéticos, do branco ao marrom. No teste são os 408 trechos do arquivo de teste.
- O teste tem cerca de 400 trechos de cada classe, então dar sempre a mesma resposta acerta **8,3%**.

## O resultado

`train speech` e `evaluate`, com a semente 1: uma acurácia de **60,4%**, com um intervalo de 95% de 57,9% a 63,1% por um
bootstrap sobre os falantes, em 4890 trechos de pessoas que o treino nunca ouviu.

```text
real \ said  yes   no   up  down  left  right   on  off  stop   go  unknown  silence  recall  precision
yes          327   16    2     .    22      3    .    1     2    5       40        1   78.0%      84.9%
no             3  188   13    43    10      3    9    4     1   81       49        1   46.4%      53.3%
up             .   12  211    22    14      4   20   56    27   22       35        2   49.6%      49.3%
down           1   32    9   210    10      2   24    2    13   34       68        1   51.7%      54.7%
left          28   11   29     6   238     20    3    6     5    9       56        1   57.8%      66.3%
right          5    4    8     6    22    247    7    4     4   11       78        .   62.4%      73.5%
on             .    2   12    18     .      4  261   20     3   12       61        3   65.9%      68.3%
off            3    4   44     3    15      6   18  252     9    7       40        1   62.7%      66.0%
stop           4    9   21    12     7      3    4   15   289   15       29        3   70.3%      75.5%
go             .   61   14    32     5      4   10    6     1  230       38        1   57.2%      48.1%
unknown       11   12   16    30     9     27   20   10    11   37      223        2   54.7%      30.8%
silence        3    2   49     2     7     13    6    6    18   15        7      280   68.6%      94.6%
```

As linhas são o que foi dito, as colunas o que a rede respondeu, `recall` é a revocação e `precision` a precisão.

- "yes" é o comando mais fácil. "no" é tomado por "go" em 81 trechos e "go" por "no" em 61: as duas palavras têm a mesma
  vogal, e só diferem numa consoante curta.
- "up" e "off", duas palavras curtas com um ruído no fim, são trocadas em 100 trechos.
- 45% dos trechos de outras palavras não são chamados de `unknown`, e quase todos são tomados por um comando. "wow" é
  tomado quase sempre por "no", e "four" por "go".
- Quase nada do que foi dito é chamado de silêncio. O contrário acontece: 49 dos 408 trechos de silêncio são chamados de
  "up".

O autor do conjunto de dados dá 88,2% para uma rede convolucional treinada na versão 2 inteira, que tem cerca de vinte
vezes as gravações deste treino.

### Ao lado de uma rede convolucional

`compare speech` treina duas redes nas mesmas matrizes, com as mesmas sementes, com e sem as cópias alteradas: a feita do
zero e uma convolucional no PyTorch, com 16 e 32 filtros de 3 por 5. Os trechos de teste também são deslocados em até 0,1 s
e 0,2 s, e misturados com os ruídos do arquivo de teste.

| Rede e treino | Pesos | Como são | Deslocados 0,1 s | Deslocados 0,2 s | Ruído a 10 dB | Ruído a 0 dB |
|---|---:|---:|---:|---:|---:|---:|
| do zero, sem cópias | 86540 | 55,0% | 52,6% | 47,8% | 21,9% | 10,8% |
| convolucional, sem cópias | 21804 | 67,8% | 66,5% | 63,5% | 39,6% | 20,5% |
| do zero, quatro cópias | 86540 | 60,7% | 60,6% | 57,7% | 56,0% | 40,1% |
| convolucional, quatro cópias | 21804 | **70,5%** | **70,4%** | **67,9%** | **69,1%** | **54,2%** |

Cada número é a média de três sementes, que diferem em no máximo 2,9 pontos.

- A rede convolucional está 10 pontos à frente nos trechos como são, com um quarto dos pesos.
- As cópias dão 6 pontos à rede feita do zero e 3 à outra. No ruído elas valem muito mais: a 10 dB, 34,1 pontos e 29,5.
- Depois das cópias, as palavras deslocadas em até 0,1 s, como no treino, não custam nada. Com 0,2 s as duas redes perdem
  de 2 a 3 pontos.

A comparação diz quanto vale a convolução. Que a rede feita do zero calcula o que deve é mostrado por outra: `convnet.twin`
a copia para o PyTorch, peso por peso, e as duas treinam com os mesmos lotes. Um teste faz isso com 16 unidades e assobios:
depois de três épocas, as probabilidades e os pesos das duas diferem em menos de $10^{-8}$.

### Palavras que ninguém ensinou

`new-words speech` pergunta se `unknown` funciona para palavras que não estão no treino. As 25 palavras são divididas em
cinco grupos, e os trechos de teste de cada grupo vão para uma rede que treinou sem nenhuma das palavras dele.

| Os 408 trechos de teste de outras palavras | Chamados de `unknown` |
|---|---:|
| por uma rede que aprendeu as 25 palavras | 54,7% |
| por redes que nunca ouviram a palavra que julgam | 48,0% |

Sem ter ouvido a palavra, a taxa fica 6,7 pontos percentuais abaixo. Com os assobios os dois números são 99,5% e 50,0%: quatro outros assobios são
poucos para dizer o que um comando não é.

### Um som que continua

`evaluate --stream 1000` põe mil trechos de palavras do teste em fila, a um segundo um do outro: 921 comandos em 33,4
minutos.

| | Comandos | |
|---|---:|---:|
| anunciados certo | 568 | 61,7% |
| anunciados como outro comando | 161 | 17,5% |
| perdidos | 192 | 20,8% |
| anúncios de nada | 66 | 2,0 por minuto |

Dois anúncios falsos por minuto são demais para um aparelho de cozinha. O `--threshold` do `listen` troca esses anúncios
por comandos perdidos.

### Os assobios do Bip-Bop

Um assobio é uma melodia de poucos tons, desenhada pelo computador. Cada vizinho inventado tem uma altura, uma velocidade,
um sopro e uma cozinha. O `train whistles` aprende com 24 vizinhos e é testado com outros 24: 99,5% de 432 trechos, contra
44,4% da classe mais frequente. Os números são altos porque o problema é fácil. Eles mostram que o caminho funciona, e não
dizem nada sobre vozes.

| Rede e treino | Como são | Deslocados 0,1 s | Deslocados 0,2 s | Ruído a 10 dB | Ruído a 0 dB |
|---|---:|---:|---:|---:|---:|
| do zero, sem cópias | 96,4% | 89,0% | 77,8% | 47,8% | 31,2% |
| convolucional, sem cópias | 98,8% | 94,1% | 79,9% | 42,0% | 11,6% |
| do zero, quatro cópias | 99,6% | 98,2% | 90,4% | 99,3% | 96,9% |
| convolucional, quatro cópias | 100,0% | 99,1% | 96,1% | 99,9% | 99,5% |

São médias de três sementes, que diferem em até 24,5 pontos, no ruído.

## Conceitos

- **MFCC.** As energias de filtros mel, em decibéis, e a transformada de cosseno delas: treze números que descrevem a forma
  do espectro em cada quadro.
- **Um perceptron multicamadas**, treinado por retropropagação e descida do gradiente com momento. Uma resposta custa
  tantas multiplicações quantos são os pesos; com os MFCC, 3 ms na máquina abaixo.
- **As classes `unknown` e `silence`**, sem as quais o softmax dá um comando a um espirro.
- **Os falantes, e não os trechos, são divididos**, e sorteados pelo bootstrap.
- **Aumento de dados**: cópias com um deslocamento no tempo e ruído numa relação sinal-ruído dada.
- **Convolução e pooling**: pesos compartilhados no tempo, e por que eles perdoam uma palavra que começa tarde.

Os tempos são de um Intel Core i7-13620H de 13ª geração com 16 processadores lógicos, sob o Windows, num contêiner, com
outros rodando. A explicação completa, com exemplos resolvidos, está em
[Detecção de palavras-chave](../../notes/keyword-spotting.pt-BR.md).

### Para os próximos trabalhos

- `keyword_spotting.model.Spotter.load(path)` tem `probabilities(samples)` para um segundo de som;
- `keyword_spotting.stream.listen(spotter, pieces)` dá os comandos de um som que chega em pedaços de qualquer tamanho.

## Testes

O `tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras do `ruff.toml`, e os 60
testes de `tests/` com unittest. Eles levam cerca de 3 minutos com as gravações.

- `test_clips.py`: as classes, o segundo mais forte, e uma divisão que nunca parte uma pessoa;
- `test_mfccs.py`: os MFCC contra o librosa, a padronização, os deslocamentos, a relação sinal-ruído pedida e a inclinação
  dos ruídos coloridos;
- `test_speech.py`: arquivos pequenos com a organização do Speech Commands, em que as pessoas assobiam, a regra oficial que
  dá cada pessoa a uma parte, e as gravações de verdade, sem ninguém dos dois lados (pulados sem elas);
- `test_model.py`: o caminho inteiro em assobios, acima da linha de base e igual a partir da mesma semente, a gêmea no
  PyTorch, e a matriz e as taxas contra o scikit-learn;
- `test_experiments.py`: cada palavra desconhecida é julgada por uma rede que nunca a ouviu, e cada comando de um som longo
  é certo, errado ou perdido;
- `test_stream.py`: pedaços de qualquer tamanho, o limiar, o descanso, a contagem feita à mão, e um minuto com ruído;
- `test_cli.py`: arquivos em outras taxas, o que é recusado e o conselho dado, a entrada padrão, e a demo.

```sh
./run self-study/speech/keyword-spotting test
```

Uma checagem que falha mostra o que o comando dela escreveu, e cada teste diz no nome o que mostra.

## Limitações

- Quatro em cada dez trechos são mal entendidos. É um estudo do caminho, e não algo para abrir uma porta.
- O treino é pequeno. O arquivo de treino do Speech Commands não foi usado; o conjunto inteiro tem 2,4 GB.
- **O teste foi visto uma vez antes da última mudança no treino.** Com a torneira como único ruído, a acurácia era de 58,5% e
  a revocação do silêncio, de 40%. Os ruídos sintéticos vieram depois desse resultado, então o número do silêncio é um pouco
  otimista. As outras escolhas (13 coeficientes, 128 unidades, quatro cópias, 20 épocas) foram feitas nos falantes de
  validação.
- A acurácia nos falantes de validação, 68,5%, é mais alta que a do teste: eles escolheram a época e as configurações, e o
  silêncio deles tem os mesmos ruídos do treino.
- O arquivo de teste não diz de que gravações os trechos de silêncio foram cortados, então alguns podem ser da mesma
  torneira.
- Os comandos são palavras em inglês, ditas por voluntários que se gravaram num navegador. Os sotaques e os microfones são os
  deles, e a acurácia para cada tipo de pessoa não é conhecida.
- Um segundo é fixo. Um comando dito devagar é cortado, e dois comandos num segundo são uma resposta só.
- A rede totalmente conectada depende de onde a palavra está. As cópias ajudam até o 0,1 s que elas cobrem.
- `unknown` é uma lista de 25 palavras, e uma probabilidade perto de 100% não garante nada: um trombone pode ser "music".
- O nível do som não é normalizado. Uma gravação muito baixa pode ser tomada por silêncio.
- O som contínuo é feito de trechos com pausas quietas, e não de uma conversa.
- Nenhum microfone foi usado, e nada aqui toca som.
- Os resultados vêm de uma máquina. Com a mesma semente, outro processador ou outra versão do NumPy pode mudar os últimos
  dígitos dos pesos, e com eles algumas respostas.

## Além do enunciado

- **Cópias alteradas**, deslocadas e com ruído, e o efeito delas em cinco versões do teste: `run compare speech`.
- **Uma visão ao vivo** no terminal, com uma decisão suavizada: `run listen <arquivo>`, ou `--all` para cada décimo de
  segundo.
- **Uma rede convolucional** ao lado da feita do zero, e a gêmea que mostra que esta calcula o mesmo que o PyTorch.
- **Palavras desconhecidas que ninguém ensinou**: `run new-words speech`.
- **Anúncios falsos por minuto** num som longo: `run evaluate --stream 1000`.
- **Uma língua de assobios**, para que tudo funcione sem as gravações.

## Referências

- WARDEN, P. Speech Commands: A Dataset for Limited-Vocabulary Speech Recognition. arXiv, 2018.
- CHEN, G.; PARADA, C.; HEIGOLD, G. Small-footprint keyword spotting using deep neural networks. ICASSP, 4087–4091, 2014.
- SAINATH, T. N.; PARADA, C. Convolutional neural networks for small-footprint keyword spotting. Interspeech, 1478–1482,
  2015\.

Cada entrada, com o DOI e onde foi conferida, está nas
[referências de estudo por conta própria](../../../docs/references/self-study.md), com as páginas do PyTorch.
