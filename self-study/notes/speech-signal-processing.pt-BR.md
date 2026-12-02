[English](speech-signal-processing.md) · **Português**

# Processamento de sinais de fala

Um microfone dá uma lista longa de números, milhares por segundo. Um reconhecedor de fala não consegue
usá-los como estão: a mesma palavra dita duas vezes dá duas listas que não têm quase nenhum número em comum.
O que se mantém é como a energia se espalha pelas frequências, quadro a quadro, enquanto o trato vocal muda
de forma. Este texto segue o caminho das amostras de um arquivo WAV até essa descrição, os coeficientes
cepstrais em frequência mel (MFCC), e acrescenta os dois companheiros que a maioria dos sistemas usa com eles,
os deltas e o pitch.

**Antes de ler:** números complexos na forma $e^{i\theta} = \cos\theta + i\sin\theta$, somatórios e
logaritmos; uma senoide $A\sin(2\pi f t)$ e o que é a sua frequência.
**Neste repositório:** [processamento de sinais de fala do zero](../speech/signal-processing/README.pt-BR.md),
cujo pacote `speech_signal` tem um módulo para cada seção abaixo.

```mermaid
flowchart LR
    A[arquivo WAV] --> B[amostras x n]
    B --> C[pré-ênfase]
    C --> D[quadros e janela]
    D --> E[FFT]
    E --> F["potência |X|^2"]
    F --> G[banco de filtros mel]
    G --> H[log]
    H --> I[DCT]
    I --> J[MFCC]
    J --> K[deltas]
    D --> L[autocorrelação]
    L --> M[pitch]
```

## Amostras e arquivos WAV

Som é pressão que muda no tempo. A amostragem a mede a cada $1/f_s$ segundos, onde $f_s$ é a **taxa de
amostragem**: $x[n] = x(n / f_s)$. Uma taxa $f_s$ representa frequências até $f_s / 2$, a **frequência de
Nyquist**; a fala de telefone usa 8000 Hz (até 4 kHz), a fala de banda larga 16000 Hz (até 8 kHz). Cada
amostra é guardada como um inteiro de poucos bits: 16 bits dão os valores de $-32768$ a $32767$, lidos como
$s / 32768$, em $[-1, 1)$.

### Como funciona

Um arquivo WAV é um contêiner RIFF: os bytes `RIFF`, um tamanho de 4 bytes e `WAVE`, depois **blocos**
(chunks). Cada bloco é um nome de 4 bytes, um tamanho de 4 bytes little-endian e um corpo completado até um
tamanho par. O leitor percorre os blocos, pula os que não conhece, e precisa de dois:

- `fmt `: a etiqueta de formato (1 para PCM inteiro, 3 para float IEEE), o número de canais, a taxa de
  amostragem, os bytes por quadro e os bits por amostra;
- `data`: as amostras, intercaladas por canal, $L_0 R_0 L_1 R_1 \ldots$

### Exemplo resolvido

O pacote grava duas amostras, $0{,}5$ e $-0{,}25$, a 16000 Hz. Os 48 bytes, em hexadecimal:

```text
52 49 46 46  28 00 00 00  57 41 56 45                       "RIFF", seguem 40 bytes, "WAVE"
66 6d 74 20  10 00 00 00                                    "fmt ", 16 bytes de corpo
01 00  01 00  80 3e 00 00  00 7d 00 00  02 00  10 00        PCM, 1 canal, 16000 Hz, 32000 bytes/s, 2 bytes/quadro, 16 bits
64 61 74 61  04 00 00 00                                    "data", 4 bytes de amostras
00 40  00 e0                                                0x4000 = 16384, 0xe000 = -8192
```

$16384 / 32768 = 0{,}5$ e $-8192 / 32768 = -0{,}25$. `3e80` é 16000 lido em little-endian.

### No código

`speech_signal/wav.py`: `parse` percorre os blocos, `_decode` transforma inteiros de 8 bits (sem sinal,
centrados em 128), 16, 24 e 32 bits e floats de 32 ou 64 bits num só vetor, e `encode` grava PCM de 16 bits.

## A transformada discreta de Fourier e a FFT

A **transformada discreta de Fourier** (DFT) de $N$ amostras mede quanto de cada frequência $k f_s / N$ elas
contêm:

```math
X[k] = \sum_{n=0}^{N-1} x[n]\, e^{-2\pi i k n / N}, \qquad k = 0, 1, \ldots, N - 1.
```

$|X[k]|$ é a amplitude no **bin** $k$ e $\arg X[k]$ a sua fase. Para um sinal real,
$X[N - k] = \overline{X[k]}$, então os bins de $0$ a $N/2$ dizem tudo.

### Exemplo resolvido

$x = (1, 0, -1, 0)$, um ciclo de cosseno em quatro amostras. Com $e^{-2\pi i k n / 4} = (-i)^{kn}$:

$$
X[k] = 1 \cdot 1 + (-1)\cdot(-i)^{2k} = 1 - (-1)^k = (0, 2, 0, 2).
$$

A energia está no bin 1, um ciclo por quadro, e no seu espelho, o bin 3.

### Como funciona: Cooley-Tukey radix 2

Calculada pela definição, a DFT custa $N^2$ produtos. Quando $N$ é potência de dois, divida a soma entre os
$n$ pares e ímpares:

```math
X[k] = \underbrace{\sum_{m} x[2m]\, e^{-2\pi i k m / (N/2)}}_{E[k]}
     + e^{-2\pi i k / N} \underbrace{\sum_{m} x[2m+1]\, e^{-2\pi i k m / (N/2)}}_{O[k]}.
```

$E$ e $O$ são DFTs de metade do tamanho e, como se repetem a cada $N/2$,
$X[k + N/2] = E[k] - e^{-2\pi i k / N} O[k]$. Essa **borboleta** monta duas saídas a partir de duas entradas.
A versão iterativa põe a entrada na ordem de bits invertidos e junta blocos de tamanho 1, 2, 4, ... até $N$.

```math
T(N) = 2\,T(N/2) + \Theta(N) \;\Rightarrow\; T(N) = \Theta(N \log N).
```

### O algoritmo de Bluestein para os outros tamanhos

Quadros de 400 amostras (25 ms a 16 kHz) são comuns em fala, e 400 não é potência de dois. Bluestein
reescreve $kn = \tfrac12\big(k^2 + n^2 - (k - n)^2\big)$, de modo que, com $c[m] = e^{-\pi i m^2 / N}$,

```math
X[k] = c[k] \sum_{n} \big(x[n]\, c[n]\big)\, \overline{c[k - n]},
```

uma convolução, que FFTs de potência de dois de tamanho $M \ge 2N - 1$ calculam em $O(N \log N)$.

### No código

`speech_signal/fourier.py`: `fft` escolhe o radix 2, a definição (`dft`, para $N \le 64$) ou `bluestein`;
`rfft` guarda os bins de $0$ a $N/2$; `ifft` é o conjugado da transformada direta do conjugado, dividido por
$N$.

## Janelas e a transformada de Fourier de tempo curto

A fala muda a cada poucas dezenas de milissegundos, então é analisada em **quadros**: $N$ amostras tomadas
a cada $H$ amostras (o **salto**, hop). Recortar um quadro com bordas abruptas põe energia em todas as
frequências (**vazamento**, leakage); multiplicá-lo por uma **janela** que cai a zero nas bordas reduz isso.
A janela de Hann periódica é

$$
w[n] = \tfrac12 - \tfrac12 \cos\frac{2\pi n}{N}, \qquad n = 0, \ldots, N - 1.
$$

A **transformada de Fourier de tempo curto** (STFT) do quadro $t$ é

```math
X[k, t] = \sum_{n=0}^{N-1} w[n]\, x[tH + n]\, e^{-2\pi i k n / N},
```

e o **espectrograma** é $|X[k, t]|^2$, desenhado em decibéis, $10 \log_{10} |X|^2$, com o tempo na horizontal
e a frequência na vertical. Com `center=True` o sinal ganha $N/2$ zeros em cada ponta, para que o quadro $t$
fique centrado na amostra $tH$.

### Exemplo resolvido

A chaleira da Dona Zuleica apita em 2000 Hz, amostrada a 16000 Hz, em quadros de $N = 512$. Um bin tem
$16000 / 512 = 31{,}25$ Hz de largura, e $2000 / 31{,}25 = 64$: todo quadro tem pico no bin 64. Um quadro dura
$512 / 16000 = 32$ ms; com $H = 128$ há $16000 / 128 + 1 = 126$ quadros em um segundo. Um quadro mais longo
dá bins mais estreitos e borra o tempo: as resoluções em frequência e em tempo se trocam uma pela outra.

A janela de Hann de $N = 8$ é $(0;\ 0{,}146;\ 0{,}5;\ 0{,}854;\ 1;\ 0{,}854;\ 0{,}5;\ 0{,}146)$. Quatro cópias
deslocadas de $N/4 = 2$ somam $2$ em toda amostra: a propriedade de **sobreposição e soma constante**.

### A inversa

Cada quadro volta para o tempo, é multiplicado de novo pela janela e somado no seu lugar; a soma é dividida
pela soma das janelas ao quadrado,

```math
y[n] = \frac{\sum_t w[n - tH]\, x_t[n - tH]}{\sum_t w^2[n - tH]},
```

o que devolve o sinal exatamente quando a STFT não foi mudada, e o sinal mais próximo por mínimos quadrados
quando foi (Griffin e Lim).

### No código

`speech_signal/spectral.py`: `window`, `frame` (uma visão com passos, sem cópia), `stft`, `istft` e
`power_to_db`, que limita os valores a `top_db` (80 dB) abaixo do maior.

## Pré-ênfase e filtros simples

Um filtro linear calcula cada saída a partir das entradas e das saídas anteriores:

```math
a_0\, y[n] = \sum_{k} b_k\, x[n - k] - \sum_{k \ge 1} a_k\, y[n - k], \qquad
H(e^{i\omega}) = \frac{\sum_k b_k e^{-i\omega k}}{\sum_k a_k e^{-i\omega k}},
```

onde $\omega = 2\pi f / f_s$ vai de 0 a $\pi$ (a frequência de Nyquist) e $|H|$ é o ganho.

- **Pré-ênfase**, $`y[n] = x[n] - 0{,}97\,x[n-1]`$, tem $`|H| = |1 - 0{,}97\,e^{-i\omega}|`$: $0{,}03$ ($-30{,}5$
  dB) em 0 Hz e $1{,}97$ ($+5{,}9$ dB) na frequência de Nyquist. A fala vozeada perde cerca de 6 dB por oitava;
  a pré-ênfase devolve isso antes da análise.
- **Passa-baixa RC**, $`y[n] = y[n-1] + \alpha\,(x[n] - y[n-1])`$ com $\alpha = \Delta t / (RC + \Delta t)$ e
  $RC = 1 / (2\pi f_c)$. Com $f_c = 1000$ Hz e $f_s = 16000$ Hz, $\alpha = 0{,}282$; o ganho em 1000 Hz é
  $-3{,}76$ dB, perto dos $-3$ dB do circuito analógico. O **passa-alta RC** é
  $`y[n] = \beta\,(y[n-1] + x[n] - x[n-1])`$, $\beta = RC / (RC + \Delta t)$.
- **Sinc janelado.** O passa-baixa ideal tem a resposta ao impulso infinita
  $`h[m] = 2f\,\mathrm{sinc}(2fm)`$, $f = f_c / f_s$. Corte-a em $L$ coeficientes em volta de $m = 0$,
  multiplique por uma janela e escale para ganho 1 em 0 Hz; o passa-alta é
  $`\mathrm{sinc}(m) - 2f\,\mathrm{sinc}(2fm)`$, escalado para ganho 1 na frequência de Nyquist. Mais
  coeficientes dão uma borda mais íngreme.

### Exemplo resolvido

O Geladão, a geladeira velha, zumbe em 60 Hz embaixo de um rádio em 440 Hz. Um passa-alta de sinc janelado
em 200 Hz com 201 coeficientes baixa o zumbido em 65 dB na demo e muda o rádio em 0,02 dB.

### No código

`speech_signal/filters.py`: `lfilter` (uma convolução para a parte $b$, depois a realimentação amostra por
amostra), `pre_emphasis` e `de_emphasis`, `one_pole_low_pass` e `one_pole_high_pass`, `fir`, e
`frequency_response`, que avalia $B / A$ como duas DFTs com zeros acrescentados.

## A escala mel e o banco de filtros

A audição distingue bem as frequências baixas e mal as altas: 100 Hz e 200 Hz soam muito diferentes,
7000 Hz e 7100 Hz quase iguais. A **escala mel** espaça as frequências como elas são ouvidas. Duas formas
estão em uso:

```math
m_\text{HTK}(f) = 2595 \log_{10}\!\left(1 + \frac{f}{700}\right), \qquad
m_\text{Slaney}(f) = \begin{cases} 3f / 200 & f < 1000 \\ 15 + 27\,\dfrac{\ln(f / 1000)}{\ln 6{,}4} & f \ge 1000. \end{cases}
```

O **banco de filtros** tem $M$ filtros triangulares com $M + 2$ bordas $f_0 < f_1 < \cdots < f_{M+1}$
igualmente espaçadas em mels. O filtro $m$ sobe de 0 em $f_{m-1}$ até 1 em $f_m$ e desce de volta a 0 em
$f_{m+1}$; com a normalização de Slaney ele é dividido por $(f_{m+1} - f_{m-1}) / 2$, para que todo filtro
tenha área 1 e os filtros largos das frequências altas não juntem mais energia. As energias mel são
$`E_m[t] = \sum_k H_m[k]\, |X[k, t]|^2`$.

### Exemplo resolvido

40 filtros de 0 a 8000 Hz na escala de Slaney. $m(8000) = 15 + 27 \ln 8 / \ln 6{,}4 = 45{,}25$ mels, então as
42 bordas ficam a $45{,}25 / 41 = 1{,}10$ mel uma da outra. Abaixo de 1000 Hz um mel vale $200/3$ Hz, então as
primeiras bordas são 0; 73,6; 147,1 e 220,7 Hz, a 73,6 Hz uma da outra; as três últimas são 6873,7; 7415,5 e
8000 Hz, de 540 a 585 Hz uma da outra. O primeiro filtro é multiplicado por $2 / 147{,}1 = 0{,}0136$ e o último
por $2 / 1126{,}3 = 0{,}0018$. Sem a normalização, os triângulos somam exatamente 1 em todo bin entre $f_1$ e
$f_M$.

### No código

`speech_signal/mel.py`: `hz_to_mel`, `mel_to_hz`, `mel_frequencies` e `mel_filter_bank`, uma linha por filtro.

## MFCC: o log e a transformada do cosseno

O log das energias mel, $L_m = 10 \log_{10} E_m$, transforma um ganho numa soma: uma voz duas vezes mais
alta soma 6 dB em todas as bandas. Bandas vizinhas são muito correlacionadas, então o último passo é a
**DCT-II** ortonormal, que descreve a forma do espectro em log com poucos números:

```math
c_k = s_k \sum_{m=0}^{M-1} L_m \cos\frac{\pi k (2m + 1)}{2M}, \qquad s_0 = \sqrt{1/M},\; s_k = \sqrt{2/M}.
```

$`c_0 = \sqrt{M}\,\overline{L}`$ é o nível geral; $c_1$ é a inclinação das bandas baixas para as altas; os
coeficientes mais altos descrevem ondulações mais finas, como os formantes. Guardar 13 de 40 mantém o
envelope e joga fora o detalhe fino dos harmônicos. As linhas da DCT ortonormal são ortonormais, então a sua
transposta leva os 40 coeficientes de volta às 40 energias em log.

### Exemplo resolvido

O Bip-Bop diz "aah" duas vezes, a segunda 4 vezes mais alto. Toda energia em log sobe
$20 \log_{10} 4 = 12{,}04$ dB, uma constante, e uma constante só chega ao $c_0$: o $c_0$ sobe
$12{,}04 \sqrt{40} = 76{,}16$ e $c_1, \ldots, c_{12}$ não mudam. Por isso muitos sistemas descartam o $c_0$ ou o
normalizam.

### No código

`speech_signal/features.py`: `dct_matrix`, `dct`, `extract` (todas as etapas, num registro `Features`) e
`mfcc`.

## Deltas

Como os coeficientes mudam também carrega informação, como o movimento entre duas vogais. O delta do quadro
$t$ é a inclinação por mínimos quadrados em $2N + 1$ quadros,

```math
d_t = \frac{\sum_{n=1}^{N} n\,(c_{t+n} - c_{t-n})}{2 \sum_{n=1}^{N} n^2},
```

com o primeiro e o último quadros repetidos além das pontas. Com $N = 2$ o denominador é $2(1 + 4) = 10$.
Para uma reta $`c_t = 2{,}5\,t`$: $d_t = \big(1 \cdot 5 + 2 \cdot 10\big) / 10 = 2{,}5$, a inclinação. Os deltas
dos deltas são os **delta-deltas**, a aceleração. `features.delta` calcula os dois; a inclinação é a
primeira derivada de um filtro de Savitzky-Golay de grau 1, que os testes usam como referência.

## Pitch por autocorrelação

Um som vozeado se repete a cada $T_0 = 1 / f_0$ segundos. A **autocorrelação**

```math
r[\tau] = \sum_n x[n]\, x[n + \tau]
```

é máxima em $\tau = 0$ e tem picos de novo em $\tau = T_0 f_s$ e nos seus múltiplos. O estimador procura o
primeiro pico, entre os atrasos de 400 Hz e de 60 Hz, que chega a 90% do mais alto, refina-o com uma parábola
pelos dois vizinhos, e chama o quadro de **vozeado** quando $r[\tau^\ast] / r[0] \ge 0{,}45$. A própria
autocorrelação é a DFT inversa de $|X|^2$, com o quadro completado até o dobro do tamanho, para que a
correlação circular da DFT seja igual à linear.

### Exemplo resolvido

Uma senoide em 200 Hz, amostrada a 16000 Hz, se repete a cada 80 amostras: $r$ tem pico em $\tau = 80$ e
$f_0 = 16000 / 80 = 200$ Hz. O Bip-Bop em 120 Hz se repete a cada $133{,}3$ amostras; a maior amostra fica em
133 e a parábola a leva a 133,3. O pico em $2 \times 133{,}3$ é quase da mesma altura: ficar com o pico mais
alto em vez do primeiro daria 60 Hz, um **erro de oitava**.

## Erros comuns

- **Tomar o bin $k$ por $k$ Hz.** O bin $k$ vale $k f_s / N$ Hz: o bin 64 de 512 a 16 kHz é 2000 Hz.
- **Uma janela simétrica na STFT.** A janela de Hann simétrica ($N - 1$ no denominador) não soma uma
  constante quando deslocada de $N/4$, então a simples sobreposição e soma dos quadros ondula; a janela
  periódica é a da análise, a simétrica é a do projeto de filtros.
- **Misturar as duas escalas mel.** As escalas de Slaney e do HTK dão bancos de filtros diferentes; dois
  programas só concordam quando usam a mesma escala, a mesma normalização e os mesmos $f_\text{min}$ e
  $f_\text{max}$.
- **O log de zero.** O silêncio tem energia zero; `power_to_db` usa $\max(10^{-10}, E)$ e limita a 80 dB abaixo
  do pico.
- **Um passa-alta FIR par.** Com um número par de coeficientes a resposta é zero na frequência de Nyquist,
  então um passa-alta precisa de um número ímpar.

## Confira

1. A 8000 Hz com quadros de 256 amostras, qual é a largura de um bin, e qual bin contém 1000 Hz?
2. Por que a pré-ênfase vem antes da janela e da FFT, e não depois do banco de filtros mel?
3. Mostre que uma constante somada a todos os $L_m$ muda só o $c_0$. O que acontece com o $c_0$ quando o sinal
   cai pela metade?
4. Rode `./run self-study/speech/signal-processing run pitch synth:robot-question` e leia quando o pitch
   passa de 150 Hz; compare com $`110 + 70\,t / 1{,}2`$.
5. Rode `./run self-study/speech/signal-processing run spectrogram synth:slide-whistle --window rectangular`
   e depois com `--window hann`: para onde vai o vazamento? Por que a chaleira em 2000 Hz, rodada do mesmo
   jeito, quase não vaza?

## Referências

- RABINER, L. R.; SCHAFER, R. W. Theory and Applications of Digital Speech Processing. Pearson, 2011. O
  caminho inteiro deste texto, da amostragem aos cepstros e ao pitch, escrito para fala.
- OPPENHEIM, A. V.; SCHAFER, R. W. Discrete-Time Signal Processing. 3. ed. Pearson, 2010. A DFT, a FFT, as
  janelas e o projeto de filtros FIR por janelamento.
- GOLD, B.; MORGAN, N.; ELLIS, D. Speech and Audio Signal Processing. 2. ed. Wiley, 2011. A audição, a escala
  mel e as características dos reconhecedores.
- COOLEY, J. W.; TUKEY, J. W. An algorithm for the machine calculation of complex Fourier series.
  Mathematics of Computation, 19(90), 297–301, 1965. A FFT radix 2.
- BLUESTEIN, L. A linear filtering approach to the computation of discrete Fourier transform. IEEE
  Transactions on Audio and Electroacoustics, 18(4), 451–455, 1970. A DFT de qualquer tamanho como
  convolução.
- GRIFFIN, D.; LIM, J. Signal estimation from modified short-time Fourier transform. IEEE Transactions on
  Acoustics, Speech, and Signal Processing, 32(2), 236–243, 1984. A STFT inversa por sobreposição e soma
  ponderada.
- STEVENS, S. S.; VOLKMANN, J.; NEWMAN, E. B. A scale for the measurement of the psychological magnitude
  pitch. The Journal of the Acoustical Society of America, 8(3), 185–190, 1937. Os experimentos por trás da
  escala mel.
- DAVIS, S.; MERMELSTEIN, P. Comparison of parametric representations for monosyllabic word recognition in
  continuously spoken sentences. IEEE Transactions on Acoustics, Speech, and Signal Processing, 28(4),
  357–366, 1980. Os MFCC, comparados com outras características para reconhecimento.
- RABINER, L. On the use of autocorrelation analysis for pitch detection. IEEE Transactions on Acoustics,
  Speech, and Signal Processing, 25(1), 24–33, 1977. Pitch por autocorrelação e os seus erros.
- McFEE, B. et al. librosa: Audio and Music Signal Analysis in Python. Proceedings of the Python in Science
  Conference, 18–24, 2015. A biblioteca cujas convenções a comparação segue.

Onde e quando cada entrada foi conferida está nas [referências de estudo por conta própria](../../docs/references/self-study.md).
