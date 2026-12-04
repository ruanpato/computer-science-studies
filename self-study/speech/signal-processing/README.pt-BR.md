[English](README.md) · **Português**

# Processamento de sinais de fala do zero

O caminho de um arquivo WAV até as características que os reconhecedores de fala usam, cada etapa escrita
com NumPy e conferida contra uma referência nos mesmos dados: a leitura do arquivo, a divisão em quadros e
o janelamento, a FFT e a transformada de Fourier de tempo curto, a pré-ênfase e filtros simples, o banco de
filtros mel, as energias em log e a DCT que dão os MFCC e, além disso, os deltas e o pitch. As etapas formam
um pacote, `speech_signal`, que os próximos trabalhos da trilha de fala importam.

| | |
|---|---|
| Área | [Estudo por conta própria](../../README.pt-BR.md), fala (TTS e STT) |
| Linguagem e ferramentas | Python 3.12 ou mais novo com NumPy; SciPy para os testes de referência; matplotlib para os gráficos; librosa 1.0.1 como segunda referência; ruff; unittest |
| Roda em | `python` |

Python com NumPy deixa cada fórmula visível como código de vetores, e o SciPy e o librosa, as referências
com que os testes comparam, estão na imagem `python`.

## O que pede

Um estudo de processamento de sinais de fala, escrito a partir das fórmulas e comparado com uma biblioteca
de referência.

- ler arquivos WAV e desenhar a forma de onda;
- implementar a divisão em quadros, o janelamento e a transformada de Fourier de tempo curto, e desenhar o
  espectrograma;
- implementar a pré-ênfase e filtros passa-baixa e passa-alta simples;
- implementar o banco de filtros mel, as energias em log e a DCT que dão os MFCC;
- comparar cada etapa com uma biblioteca de referência nos mesmos sinais e relatar as diferenças;
- explicar cada passo com a sua fórmula ao lado do seu gráfico;
- usar sinais sintéticos, cujas respostas são conhecidas, e gravações públicas com a licença conferida,
  baixadas por um script que confere um checksum.

## Como rodar

### Num contêiner

Da raiz do repositório (o [guia de execução](../../../docs/running.pt-BR.md) explica a primeira configuração):

```sh
./run self-study/speech/signal-processing test                            # ruff e os 82 testes
./run self-study/speech/signal-processing demo                            # oito cenas, cada uma conferida
./run self-study/speech/signal-processing run list                        # os sinais sintéticos e as gravações
./run self-study/speech/signal-processing run info fsdd:9                 # formato, nível e forma de onda
./run self-study/speech/signal-processing run spectrogram synth:slide-whistle   # o espectrograma em ASCII
./run self-study/speech/signal-processing run mfcc synth:robot --deltas   # 13 MFCC com deltas
./run self-study/speech/signal-processing run pitch synth:robot-question  # a trilha de pitch
./run self-study/speech/signal-processing run filter synth:fridge --kind high --cutoff 200 --taps 201 --out build/fridge.wav
./run self-study/speech/signal-processing run compare                     # cada etapa contra a sua referência
./run self-study/speech/signal-processing run plot fsdd:0                 # seis gráficos SVG e index.md em build/plots
./run self-study/speech/signal-processing shell                           # um shell na imagem python
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Uma entrada é um arquivo WAV,
`synth:<nome>` ou `fsdd:<dígito>`; `--n-fft` e `--hop` mudam os quadros; `--no-color` (antes do comando) ou a
variável `NO_COLOR` desliga as cores; `python -m speech_signal --help` lista os comandos.

As entradas `fsdd:<dígito>` são seis gravações do Free Spoken Digit Dataset, registradas no
[`datasets.toml`](../../../datasets.toml) e descritas em [os datasets](../../../docs/datasets.md). Baixe-as uma
vez, da raiz, fora do contêiner:

```sh
uv run tools/fetch_dataset.py fsdd-digit-0 fsdd-digit-2 fsdd-digit-3 fsdd-digit-5 fsdd-digit-7 fsdd-digit-9
```

Os testes usam só sinais sintéticos; a demo toca as gravações quando estão em `data/` e diz como baixá-las
quando não estão.

### Nativamente

| Sistema | Requisitos | Comandos, a partir desta pasta |
|---|---|---|
| Linux | Python 3.12 ou mais novo; `pip install numpy scipy`, e `matplotlib` para o `plot`; ruff para as verificações de formato e lint | `python3 -m speech_signal demo`, `python3 -m speech_signal info fsdd:9`, `python3 -m unittest discover -s tests -v`, `sh tests/run-tests.sh` |
| macOS | o mesmo | o mesmo |
| Windows | o mesmo, no PowerShell, ou o uv | `uv run --no-project --with numpy --with scipy python -m speech_signal demo` e `uv run --no-project --with numpy --with scipy python -m unittest discover -s tests` |

O teste inteiro rodou no contêiner (Python 3.14.10, NumPy 2.5.5, SciPy 1.18.1, matplotlib 3.11.2, librosa
1.0.1, ruff 0.17.6), com as gravações em `data/` e sem elas, e não pulou nenhum teste. No Windows, com Python 3.12.15, NumPy 2.5.5 e SciPy 1.18.1 e
sem matplotlib, os 82 testes rodaram com dois pulados (os gráficos e o librosa), as saídas de
`tests/expected/` saíram iguais, e a demo passou com a cena dos gráficos pulada. Nada rodou em Linux nem em
macOS fora do contêiner.

### Exemplo

```text
$ ./run self-study/speech/signal-processing run spectrogram fsdd:9 --n-fft 256 --hop 64
fsdd-digit-9: spectrogram, n_fft 256, hop 64, hann window
  67 frames of 256 samples (32 ms), 129 bins of 31.25 Hz
  strongest peaks over the whole signal: k = 15 (468.75 Hz), k = 50 (1562.5 Hz), k = 20 (625 Hz)

  4000 | .:--=-:-=+-==++++-==-==--:--------::--:.. ..                 ::
       | .:---=+=+***##########**#******+**+++==----...  ..           :-
       |  ::----==+**##########*******+***#***+++++=:::.......        :-
       |  ..:-:--==+************++++++++******++===-:..::..  .. .     :-
       |.:-======+=+*************+++++++*++**+*+++=--::::....         :-
       |..--=++=++==++++++====+*++==++******+**+==-------::......:.   .:
       | .:---======+++=+++++==-=====+++**++====---::--::::... ....   ..
  2000 |.-==++++**##%%##########%%######%%##*+++==----:-:-:.::..::.:..::
       |.--=++==++##%%%%%%#############%##**++=-----===--:.:.:..::.  .:-
       |.:=+++*++*@@@@@@@@@@@@@@@@@@@%%##***++====-====--==---::--:...:=
       |..:-==++=+#%%%@@@@@@@@%%%%####**++=======--::.::::::.:.::..:..:-
       |.:-=====+=**#####%%%########****++==--==------::::--:...:. ...::
       |.:--=====+###%%%%%%%%%%%%%%%###**+***++======------:::...:....::
       | :+******#@@@@@@@@@@@@%%%%%%#####%%%%%%#**##*+=+==++==-:------:-
       |-+*###%%%%@@@@@@@%%%%%%%%%@@@@@@@@@@@@@%#%%%%#**#####*****++====
     0 |+#%%%%###%%#%%%##%####################################++++==-::-
    Hz  0 s                                                     0.54 s
        shades from ' ' (60 dB below the loudest) to '@' (the loudest)
```

A palavra "nine" do dataset: as faixas mais fortes (`@`) ficam na vogal, nos dois primeiros terços, e a
energia cai quando a palavra se fecha. Os sinais sintéticos são de uma casa inventada: a chaleira da Dona
Zuleica apitando em 2000 Hz, o apito de êmbolo do Tio Juca subindo de 300 a 3000 Hz, o Geladão, a geladeira
velha, zumbindo em 60 Hz embaixo de um rádio, e o Bip-Bop, o robô da cozinha, dizendo "aah" em 120 Hz e
depois perguntando "aah?" com o pitch subindo.

## Conceitos

- **Arquivos WAV.** Um contêiner RIFF de blocos (chunks); o bloco `fmt ` dá a codificação, e o bloco `data`
  as amostras intercaladas, escaladas aqui para $[-1, 1)$: uma amostra $s$ de 16 bits vira $s / 32768$.
- **A FFT.** $`X[k] = \sum_n x[n]\, e^{-2\pi i k n / N}`$; para uma potência de dois, o algoritmo radix-2 de
  Cooley-Tukey em $O(N \log N)$; para qualquer outro tamanho, o algoritmo de Bluestein, que transforma a DFT
  numa convolução feita com FFTs de potência de dois.
- **A STFT.** Quadros de $N$ amostras a cada $H$ amostras, cada um multiplicado por uma janela de Hann
  periódica e transformado; o espectrograma é $|X[k, t]|^2$, mostrado em dB. A sobreposição e soma ponderada
  inverte a STFT exatamente.
- **Pré-ênfase e filtros.** $`y[n] = x[n] - 0{,}97\,x[n-1]`$; filtros RC passa-baixa e passa-alta de primeira
  ordem; filtros FIR de sinc janelado; a resposta $H(e^{i\omega}) = B(e^{i\omega}) / A(e^{i\omega})$.
- **O banco de filtros mel.** Triângulos com bordas igualmente espaçadas na escala mel de Slaney ou do HTK,
  cada um dividido pela metade da sua base, se pedido.
- **MFCC.** A DCT-II ortonormal das energias mel em log, $c_k = s_k \sum_m L_m \cos\frac{\pi k (2m+1)}{2M}$,
  e os seus deltas por mínimos quadrados.
- **Pitch.** O primeiro pico alto da autocorrelação entre os atrasos de 400 e 60 Hz, refinado por uma
  parábola.

A explicação completa, com as fórmulas em LaTeX, exemplos resolvidos e o fluxo em Mermaid, está em
[processamento de sinais de fala](../../notes/speech-signal-processing.pt-BR.md).

### Para os próximos trabalhos

`speech_signal.features.mfcc(signal, rate, n_mfcc=13, n_fft=512, hop=128, n_mels=40)` devolve os
coeficientes, uma coluna por quadro; `features.extract` devolve todas as etapas (STFT, potência, energias mel,
energias mel em log, MFCC); `features.delta` dá os deltas; `wav.read` lê um arquivo e `inputs.load` lê
qualquer entrada. `python -m speech_signal mfcc <entrada> --csv <arquivo>` grava os coeficientes para um
programa em outra linguagem.

O [reconhecimento de fala sem internet](../recognition/README.pt-BR.md) lê as suas gravações com `wav` e toca a
chaleira de `synth` para os seus reconhecedores. A [detecção de palavras-chave](../keyword-spotting/README.pt-BR.md)
dá os MFCC de `features` a uma rede pequena.

## Testes

O `tests/run-tests.sh` roda três verificações: `ruff format --check`, `ruff check` com as regras do
`ruff.toml`, e os 82 testes de `tests/` com unittest, cada um com o nome do que mostra:

- `test_wav.py`: arquivos de 8, 16, 24 e 32 bits gravados pelo módulo `wave` da biblioteca padrão, arquivos
  float e de 24 bits do SciPy, estéreo, blocos antes do `fmt ` com tamanhos ímpares, o formato extensível,
  arquivos que não são WAV, e o gravador lido de volta pelo `wave` e pelo SciPy;
- `test_fourier.py`: a FFT contra o NumPy para tamanhos que são e que não são potências de dois, Bluestein
  contra a definição, uma senoide com ciclos inteiros acendendo um só bin, Parseval, linearidade, o teorema
  do deslocamento e as inversas;
- `test_spectral.py`: as janelas, a propriedade de sobreposição e soma da janela de Hann, a divisão em
  quadros, senoides em bins inteiros sorteados com pico no seu bin em todo quadro, e a STFT inversa para cada
  janela e salto;
- `test_filters.py`: a equação de diferenças contra o `scipy.signal.lfilter`, a pré-ênfase e a sua inversa,
  os ganhos dos filtros RC em valores fechados, os filtros FIR contra o `firwin`, e as respostas contra o
  `freqz`;
- `test_mel.py`: as escalas mel em valores fechados, as suas inversas, triângulos que somam 1, a
  normalização de Slaney;
- `test_features.py`: a DCT contra o `scipy.fft.dct`, os MFCC como a composição das etapas, um sinal mais
  alto mudando só o $c_0$, e os deltas contra o `savgol_filter`;
- `test_pitch.py`: senoides de 70 a 390 Hz com erro abaixo de 0,5%, uma vogal que não é confundida com a sua
  oitava, ruído e silêncio sem vozeamento;
- `test_reference.py`: cada linha da tabela de comparação em três sinais e dois tamanhos de quadro, e as
  linhas do librosa quando o librosa está instalado (puladas se não estiver);
- `test_cli.py`: os relatórios contra `tests/expected/`, os arquivos WAV, CSV e SVG gravados, as mensagens
  para entradas erradas, e a demo do começo ao fim.

```sh
./run self-study/speech/signal-processing test
```

### As diferenças para o librosa

`./run self-study/speech/signal-processing run compare` no "aah" do Bip-Bop, com $N = 512$, $H = 128$ e 40
bandas mel, contra o librosa 1.0.1 com os mesmos parâmetros:

| Etapa | librosa | Maior diferença | Maior valor |
|---|---|---|---|
| STFT | `librosa.stft` | $9{,}6 \times 10^{-15}$ | 19,7 |
| espectrograma de potência | o módulo ao quadrado de `librosa.stft` | $2{,}8 \times 10^{-13}$ | 389 |
| escalas mel de Slaney e do HTK | `librosa.hz_to_mel` | 0 | 45,2 e 2840 |
| banco de filtros mel, Slaney | `librosa.filters.mel` | $6{,}7 \times 10^{-10}$ | 0,0132 |
| banco de filtros mel, HTK, sem normalização | `librosa.filters.mel(htk=True, norm=None)` | $3{,}0 \times 10^{-8}$ | 0,995 |
| energias mel | `librosa.feature.melspectrogram` | $1{,}2 \times 10^{-7}$ | 5,84 |
| energias mel em log (dB) | `librosa.power_to_db` | $2{,}6 \times 10^{-7}$ | 72,3 |
| MFCC | `librosa.feature.mfcc` | $2{,}4 \times 10^{-7}$ | 201 |
| autocorrelação | `librosa.autocorrelate` | $3{,}6 \times 10^{-15}$ | 16 |

A STFT concorda até os últimos dígitos de um double. Do banco de filtros mel em diante, as diferenças são as
da precisão simples: o librosa monta o banco de filtros em `float32` por padrão, e este pacote em `float64`.
As gravações dão o mesmo quadro: a maior diferença nos MFCC é $2{,}5 \times 10^{-7}$ em `fsdd:0` e
$3{,}3 \times 10^{-7}$ em `fsdd:9`.

## Limitações

- Do banco de filtros mel em diante, a concordância com o librosa fica em torno de $10^{-7}$, a precisão do
  banco de filtros `float32` do librosa, e não a de um double. Nativamente, sem o librosa, as suas dez linhas
  ficam de fora e o teste delas é pulado.
- Só arquivos WAV PCM e float IEEE são lidos: nada de A-law, µ-law ou formatos comprimidos, e nada de
  reamostragem, então cada sinal fica na sua taxa.
- O `lfilter` roda a parte recursiva amostra por amostra em Python, o que é lento para sinais longos com
  filtros recursivos; os filtros FIR são convoluções e continuam rápidos.
- O estimador de pitch erra a oitava em fala real: na gravação de "zero", alguns quadros dão 255 Hz onde o
  falante está perto de 110 Hz. Ele não sabe nada de vozeamento além de um limiar.
- Não há microfone ao vivo: os contêineres não têm dispositivo de áudio, e os gráficos são arquivos, não uma
  janela.
- Seis gravações de um dataset, todas em inglês e a 8 kHz: o bastante para rodar cada etapa em fala real,
  não para dizer algo sobre falantes ou palavras.

## Além do enunciado

- **O algoritmo de Bluestein**, para que qualquer tamanho de quadro tenha uma transformada em
  $O(N \log N)$: `./run ... run spectrogram synth:robot --n-fft 400 --hop 160`.
- **Deltas e delta-deltas**, conferidos contra a derivada de Savitzky-Golay do SciPy:
  `./run ... run mfcc synth:robot --deltas`.
- **Estimativa de pitch por autocorrelação**, com uma trilha de pitch no terminal:
  `./run ... run pitch synth:robot-question`.
- **Um espectrograma no terminal**, em tons ASCII, para qualquer entrada: `./run ... run spectrogram fsdd:9`.
- **Uma página de fórmulas ao lado dos gráficos**, `build/plots/index.md`, com o LaTeX de cada etapa junto
  do seu gráfico SVG: `./run ... run plot fsdd:0`.
- **Uma vogal de fonte e filtro**, pulsos passando por ressonadores de formantes, usada para testar o pitch e
  os MFCC num som cujas respostas são conhecidas.
- **Uma demo roteirizada**, oito cenas, cada uma conferida: `./run self-study/speech/signal-processing demo`.

## Referências

- RABINER, L. R.; SCHAFER, R. W. Theory and Applications of Digital Speech Processing. Pearson, 2011.
- OPPENHEIM, A. V.; SCHAFER, R. W. Discrete-Time Signal Processing. 3. ed. Pearson, 2010.
- GOLD, B.; MORGAN, N.; ELLIS, D. Speech and Audio Signal Processing. 2. ed. Wiley, 2011.
- DAVIS, S.; MERMELSTEIN, P. Comparison of parametric representations for monosyllabic word recognition in
  continuously spoken sentences. IEEE Transactions on Acoustics, Speech, and Signal Processing, 28(4),
  357–366, 1980.
- COOLEY, J. W.; TUKEY, J. W. An algorithm for the machine calculation of complex Fourier series.
  Mathematics of Computation, 19(90), 297–301, 1965.
- BLUESTEIN, L. A linear filtering approach to the computation of discrete Fourier transform. IEEE
  Transactions on Audio and Electroacoustics, 18(4), 451–455, 1970.
- GRIFFIN, D.; LIM, J. Signal estimation from modified short-time Fourier transform. IEEE Transactions on
  Acoustics, Speech, and Signal Processing, 32(2), 236–243, 1984.
- RABINER, L. On the use of autocorrelation analysis for pitch detection. IEEE Transactions on Acoustics,
  Speech, and Signal Processing, 25(1), 24–33, 1977.
- STEVENS, S. S.; VOLKMANN, J.; NEWMAN, E. B. A scale for the measurement of the psychological magnitude
  pitch. The Journal of the Acoustical Society of America, 8(3), 185–190, 1937.
- McFEE, B. et al. librosa: Audio and Music Signal Analysis in Python. Proceedings of the Python in Science
  Conference, 18–24, 2015.
- SciPy 1.18, `scipy.signal` e `scipy.fft`; documentação do librosa 1.0.1.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../../docs/references/self-study.md).
