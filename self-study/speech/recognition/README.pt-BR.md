[English](README.md) · **Português**

# Reconhecimento de fala sem internet: Vosk e Whisper

Dois reconhecedores de fala em português que rodam sem rede, um que procura as palavras mais prováveis (o Vosk, feito
sobre o Kaldi) e um que escreve o texto com uma rede neural (o Whisper, pelo whisper.cpp). Os dois recebem o mesmo
áudio e devolvem o mesmo tipo de transcrição, e são comparados por uma taxa de erro de palavras escrita aqui,
conferida no papel e contra uma biblioteca, com a normalização do texto, a incerteza e a velocidade ao lado de cada
número.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), fala (TTS e STT) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy e SciPy; Vosk 0.3.45; whisper.cpp pelo pywhispercpp 1.5.1; JiWER 4.0.0 como referência da taxa de erro; ruff; unittest |
| Roda em | `python`, com modelos e gravações buscados por `tools/fetch_dataset.py` |

O Python tem um pacote para cada reconhecedor, e lê os arquivos WAV com o leitor do
[processamento de sinais de fala](../signal-processing/README.pt-BR.md).

## O que pede

Um estudo que responde qual dos dois reconhecedores erra menos em português, quão rápido cada um é e quanto se pode
confiar na resposta.

- conferir a licença das gravações e de cada modelo, e buscá-los por um script que confere a soma de verificação;
- um caminho com o Vosk e um com o Whisper, com a mesma entrada e a mesma saída;
- a taxa de erro de palavras por distância de edição, e uma normalização dos textos;
- os dois nas mesmas gravações, com a taxa de erro e o fator de tempo real;
- tudo sem rede depois que os arquivos estão em `data/`.

## Como rodar

### Num contêiner

Da raiz do repositório (veja o [guia de execução](../../../docs/running.pt-BR.md) para a primeira vez):

```sh
./run self-study/speech/recognition test                     # o ruff e os 58 testes
./run self-study/speech/recognition demo                     # cinco cenas, cada uma conferida
./run self-study/speech/recognition run list                 # os reconhecedores, e o que está em data/
./run self-study/speech/recognition run wer "o pato comeu o bolo" "o gato comeu bolo e fugiu"   # alinhamento e taxa
./run self-study/speech/recognition run normalise "Custa R$ 3,50, ou 2% de 175."                # um texto em cada nível
./run self-study/speech/recognition run transcribe fleurs:1  # a primeira frase do FLEURS, pelos três modelos
./run self-study/speech/recognition run transcribe recording.wav --model whisper-base --json    # qualquer WAV desta pasta
./run self-study/speech/recognition run compare --sentences 10                  # a comparação, em dez frases
./run self-study/speech/recognition run score build/compare.json --worst 3      # medir de novo, com as piores frases
./run self-study/speech/recognition run score samples/invented.json --level raw # uma comparação inventada, sem modelos
./run self-study/speech/recognition shell                    # um shell na imagem python
```

No PowerShell do Windows, use `.\run.ps1` com os mesmos argumentos. `--threads` define as threads do Whisper (4 por
padrão), `--repeat` ouve tudo mais de uma vez, e `--no-color` (antes do comando) ou a variável `NO_COLOR` desliga as
cores; `python -m recognition --help` lista os comandos.

Os modelos e as gravações estão registrados em [`datasets.toml`](../../../datasets.toml) e descritos, com as suas
licenças, em [os datasets](../../../docs/datasets.md). Busque-os uma vez, da raiz, fora do contêiner (372 MB; os três
primeiros bastam para usar `transcribe` num arquivo):

```sh
uv run tools/fetch_dataset.py vosk-small-pt whisper-tiny whisper-base fleurs-pt-br-dev-text fleurs-pt-br-dev-audio
```

Depois disso nada usa a rede, que os contêineres do `./run` não têm. Sem os arquivos, os testes dos modelos de verdade
e as duas últimas cenas da demo são pulados, e dizem o que buscar.

### Nativamente

| Sistema | Requisitos | Comandos, desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scipy`; `vosk==0.3.45` e `pywhispercpp==1.5.1` para os reconhecedores; `jiwer==4.0.0` para a comparação da taxa; ruff para as checagens de formato e de lint | `python3 -m recognition demo`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | os mesmos | os mesmos |
| Windows | os mesmos, no PowerShell, ou o uv | `uv run --no-project --with numpy --with scipy python -m recognition demo` e `uv run --no-project --with numpy --with scipy python -m unittest discover -s tests`; acrescente `--with vosk --with pywhispercpp` para os reconhecedores |

O teste inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, vosk 0.3.45, pywhispercpp 1.5.1, jiwer
4.0.0, ruff 0.17.6), com os arquivos em `data/` e sem eles. No Windows, com Python 3.12.15, NumPy 2.5.5 e SciPy 1.18.1
e sem os outros três pacotes, os testes que não precisam deles passaram e os demais foram pulados, e a demo passou com
três cenas. Os reconhecedores não rodaram fora do contêiner, e nada rodou no Linux nem no macOS fora dele.

### Exemplo

```text
$ ./run self-study/speech/recognition run wer "Dona Zuleica comprou 2 galinhas" "dona zuleica comprou duas galinhas brancas" --level raw
ref: Dona Zuleica comprou 2    galinhas *
hyp: dona zuleica comprou duas galinhas brancas
     S    S               S             I

2 hits, 3 substitutions, 0 deletions, 1 insertion, 5 reference words
WER: 80.0%
```

Os mesmos dois textos no nível padrão, `numbers`, têm um erro, as galinhas brancas: 20%.

## A comparação

As gravações são a parte de desenvolvimento do [FLEURS](https://huggingface.co/datasets/google/fleurs) em português do
Brasil: frases de notícias, lidas em voz alta. Cada uma das 147 frases conta uma vez, com a primeira leitura. Elas têm
3.323 palavras depois da normalização e duram 29,9 minutos. O dataset não diz quantas pessoas leram, e marca todas as
leituras como masculinas.

```sh
./run self-study/speech/recognition run compare --repeat 3                         # uns 25 minutos, a maior parte do Vosk
./run self-study/speech/recognition run compare --repeat 3 --model whisper-tiny --threads 1 --out build/tiny-1.json
./run self-study/speech/recognition run compare --repeat 3 --model whisper-base --threads 1 --out build/base-1.json
```

### Erros

| Reconhecedor | Tamanho | Acertos | Substituídas | Apagadas | Inseridas | WER | Intervalo de 95% |
|---|---:|---:|---:|---:|---:|---:|---|
| `vosk-small` | 32 MB | 2.582 | 462 | 279 | 54 | 23,9% | 20,9% a 27,1% |
| `whisper-tiny` | 32 MB | 2.609 | 635 | 79 | 192 | 27,3% | 24,5% a 30,1% |
| `whisper-base` | 60 MB | 2.910 | 376 | 37 | 80 | **14,8%** | 13,0% a 16,6% |

- O `whisper-base` é o melhor dos três, por 9,1 pontos sobre o `vosk-small` (6,6 a 11,5) e 12,4 sobre o `whisper-tiny`
  (10,5 a 14,5). Ele escreveu 23 das 147 frases sem nenhum erro, contra 12 e 5.
- Com arquivos do mesmo tamanho, o `vosk-small` errou menos que o `whisper-tiny`, por 3,3 pontos (0,8 a 5,9).
- Eles erram de jeitos diferentes. O Vosk perde palavras: 279 apagamentos, mais de um terço dos seus erros. O Whisper
  escreve alguma coisa no lugar do que não entendeu: substituições e inserções.
- Os nomes estrangeiros de lugares e de pessoas estão entre as piores frases dos três.

### O que a normalização faz

As mesmas transcrições, medidas em cada nível:

| Reconhecedor | `raw` | `plain` | `numbers` | `accents` |
|---|---:|---:|---:|---:|
| `vosk-small` | 41,8% | 26,7% | **23,9%** | 23,7% |
| `whisper-tiny` | 34,5% | 28,0% | **27,3%** | 26,5% |
| `whisper-base` | 21,3% | 15,5% | **14,8%** | 14,3% |

- `raw` compara os textos como estão escritos; `plain` tira maiúsculas e pontuação; `numbers` também escreve por extenso
  números, ordinais, dinheiro, porcentagens e algumas unidades; `accents` também tira os acentos.
- Em `raw`, o `whisper-tiny` ganha do `vosk-small`, e em `plain` não. O Vosk não escreve maiúsculas nem vírgulas, e as
  referências têm as duas. A ordem dos dois depende de a grafia contar ou não, então o nível faz sempre parte do
  resultado. `numbers` é o usado acima.

### Velocidade

Fator de tempo real, o tempo de reconhecimento dividido pelos 29,9 minutos de áudio; cada tempo é a mediana de três
rodadas.

| Reconhecedor | 1 thread | 4 threads | Carregar o modelo |
|---|---:|---:|---:|
| `vosk-small` | 0,157 | ele usa uma | 0,84 s |
| `whisper-tiny` | 0,093 | 0,028 | 0,18 s |
| `whisper-base` | 0,206 | 0,062 | 0,22 s |

Medido no contêiner, num Intel Core i7-13620H de 13ª geração com 16 processadores lógicos, no Windows, com pouca coisa
rodando ao lado. Com uma thread, o `whisper-tiny` é mais rápido que o Vosk e o `whisper-base` é mais lento. Os três são
várias vezes mais rápidos que a fala. O Whisper faz o mesmo trabalho para uma janela de 30 segundos, seja qual for o
conteúdo, e as frases duram 12 segundos em média, então gravações mais longas dariam a ele um fator menor; isso não foi
medido.

### Texto que ninguém disse

| Som | `vosk-small` | `whisper-tiny` | `whisper-base` |
|---|---|---|---|
| 3 s de silêncio | nada | `[MÚSICA]` | `[MÚSICA DE FUNDO]` |
| 3 s de ruído | nada | `[música]` | `[música]` |
| uma chaleira apitando em 2000 Hz | nada | `[MÚSICA]` | `[MÚSICA DE FUNDO]` |

O Whisper descreveu música nos três sons, e nenhum tinha. Nas 147 frases, em que sempre há alguém falando, nenhuma
transcrição ficou vazia e nenhuma frase longa foi inventada: a transcrição mais comprida tem 22% mais palavras que a sua
frase.

### O que os números não mostram

- Um só tipo de fala: frases preparadas, lidas em voz alta. Uma conversa, uma rua ou uma criança dariam outras taxas, e
  talvez outra ordem.
- Um número desconhecido de pessoas lendo, todas marcadas como masculinas. Os intervalos tratam as frases como
  independentes, então com poucas pessoas eles são mais estreitos do que deviam.
- Dois modelos pequenos do Whisper e o pequeno do Vosk. Existem modelos maiores dos dois, que não rodaram.
- O Vosk soma ruído aleatório às amostras, e pode mudar uma palavra quando ouve a mesma gravação de novo. As três rodadas
  deram 23,9%, 24,0% e 24,0%. O Whisper se repetiu nas três rodadas, mas uma thread e quatro não escreveram exatamente o
  mesmo: o `whisper-base` tem 15,0% com uma.

## Conceitos

- **Reconhecimento por busca.** As palavras que maximizam $`P(X \mid W)\,P(W)`$: um modelo acústico pontua os sons, um
  modelo de linguagem pontua a frase, e uma busca em feixe acha o melhor caminho num grafo que junta os dois com um
  dicionário de pronúncia. O Vosk funciona assim.
- **Reconhecimento por escrita.** Um codificador lê um espectrograma log-mel, e um decodificador escreve um pedaço de
  palavra depois do outro, olhando para o som e para o que já escreveu. O Whisper funciona assim.
- **Taxa de erro de palavras** (WER, *word error rate*). O menor número de substituições, apagamentos e inserções que
  transformam a referência na transcrição, dividido pelas palavras da referência, por programação dinâmica em $O(NM)$.
  Ela pode passar de 100%.
- **Bootstrap por percentis.** As frases são sorteadas de novo, com reposição, 5.000 vezes; o intervalo são os 95% do
  meio das taxas. Dois reconhecedores são comparados nos mesmos sorteios.
- **Fator de tempo real.** O tempo do reconhecimento dividido pela duração do áudio.

A explicação completa, com exemplos resolvidos, está em
[Reconhecimento de fala e a taxa de erro](../../notes/speech-recognition.pt-BR.md).

### Para os próximos trabalhos

Desta pasta, ou com ela no caminho do Python:

- `recognition.audio.read(path)` dá qualquer arquivo WAV em mono, 16 kHz e 16 bits;
- `recognition.recognisers.load(name).transcribe(audio)` dá uma transcrição com os segmentos e o tempo;
- `recognition.wer.compare(reference, hypothesis)` conta os erros, e `recognition.normalise.normalise(text)` prepara os
  dois textos;
- `recognition.evaluate.run` e `score` fazem a comparação inteira;
- `recognition.data.recordings()` e `data.load` dão as gravações com o que foi lido.

A [síntese de fala](../synthesis/README.pt-BR.md) usa os quatro primeiros para medir o quanto as suas vozes são
entendidas.

## Testes

`tests/run-tests.sh` roda três checagens: `ruff format --check`, `ruff check` com as regras do `ruff.toml`, e os 58 testes
de `tests/` com o unittest:

- `test_wer.py`: alinhamentos contados no papel, com referência vazia, transcrição vazia e taxas acima de 100%; o
  alinhamento contra a definição da distância de edição e contra todos os alinhamentos de sequências curtas; 300 pares
  aleatórios contra o JiWER (pulado sem ele);
- `test_normalise.py`: cada regra, e todos os números até 9.999 lidos de volta por um leitor escrito à parte;
- `test_audio.py`: senoides nas taxas usuais, com um e dois canais, que mantêm a frequência e a duração, e o que o filtro
  remove;
- `test_data.py`: a tabela, o arquivo e a descompactação, em arquivos feitos pelo teste;
- `test_evaluate.py`: a comparação com reconhecedores que recitam um roteiro, as contagens da comparação inventada feitas
  à mão, e a largura do intervalo contra a fórmula de uma proporção;
- `test_recognisers.py`: os modelos de verdade no silêncio e em três gravações fixas, cujas transcrições não podem ser
  vazias e têm que acertar a maioria das palavras (pulado sem os modelos, as gravações ou os pacotes);
- `test_cli.py`: os relatórios contra `tests/expected/`, as mensagens para entradas erradas, e a demo do começo ao fim.

```sh
./run self-study/speech/recognition test
```

Uma checagem que falha imprime o que o comando dela escreveu, e cada teste de `test_cli.py` diz numa frase o que mostra.

## Limitações

- Só arquivos WAV são lidos, dos tipos que o leitor do [processamento de sinais](../signal-processing/README.pt-BR.md)
  conhece. Sem MP3 e sem microfone: nada aqui grava ninguém.
- Só gravações inteiras. O Vosk consegue dar resultados parciais enquanto alguém fala, e o trabalho não os usa.
- A normalização conhece o português do Brasil e algumas unidades. Ela não escreve por extenso horas, datas, algarismos
  romanos nem abreviações, e uma letra dita pelo nome ("pê") não é a letra.
- Os números femininos são escritos como masculinos nos dois lados, então confundir "duas" com "dois" não custa nada.
- A velocidade foi medida numa máquina só, num contêiner. A ordem pode mudar em outra.
- O dataset tem frases de notícias com nomes de pessoas reais, então o repositório não tem nenhuma gravação nem
  transcrição dele, só contagens e taxas. `score --worst` mostra as frases na sua máquina.

## Além do enunciado

- **Erros por tipo.** Substituições, apagamentos e inserções de cada reconhecedor, e o alinhamento das piores frases:
  `run score build/compare.json --worst 5`.
- **Dois tamanhos do Whisper**, com o ganho e o custo do maior.
- **Intervalos.** Um intervalo por bootstrap para cada taxa e para cada diferença, nos mesmos sorteios.
- **O efeito da normalização** numa tabela, e uma comparação salva que pode ser medida de novo em outro nível sem os
  modelos: `run score build/compare.json --level accents`.
- **Sons sem fala**: a cena 4 da demo toca silêncio, ruído e a chaleira da Dona Zuleica para os três modelos.

## Referências

- WAGNER, R. A.; FISCHER, M. J. The String-to-String Correction Problem. Journal of the ACM, 21(1), 168–173, 1974.
- BISANI, M.; NEY, H. Bootstrap estimates for confidence intervals in ASR performance evaluation. ICASSP, 2004.
- RADFORD, A. et al. Robust Speech Recognition via Large-Scale Weak Supervision. arXiv, 2022.
- CONNEAU, A. et al. FLEURS: Few-shot Learning Evaluation of Universal Representations of Speech. SLT, 798–805, 2023.

Cada entrada, com o DOI e onde foi conferida, está nas
[referências de estudo por conta própria](../../../docs/references/self-study.md), com a documentação do Vosk, do
whisper.cpp e do JiWER.
