[English](speech-synthesis.md) · **Português**

# Síntese de fala: do texto ao som

Um sintetizador recebe um texto e devolve um som que o diz. Este texto segue as duas metades do caminho, primeiro até
uma lista de sons e depois até as amostras, em duas versões de cada metade: regras que uma pessoa escreveu, e uma rede
neural que aprendeu com gravações. A última seção é sobre como dizer que uma voz é melhor que outra.

**Antes de ler:** [processamento de sinais de fala](speech-signal-processing.pt-BR.md), para o espectrograma e os filtros;
[reconhecimento de fala e a taxa de erro](speech-recognition.pt-BR.md), para a taxa de erro de palavras e o seu
intervalo.
**Neste repositório:** [síntese de fala](../speech/synthesis/README.pt-BR.md), com um sintetizador de formantes escrito do
zero, duas vozes neurais e a comparação.

## Do texto aos fones

As letras não são os sons. "Casa" tem um "z", "queijo" não tem "u", e "R$ 4,50" não tem nenhuma letra de "reais". A
primeira metade de um sintetizador, o **front end**, transforma o texto em **fones**, os sons que quem fala distingue.

```mermaid
flowchart LR
    A["custa R$ 4,50"] -->|normalizar| B["custa quatro reais<br/>e cinquenta centavos"]
    B -->|letras em fones| C["k 'u s t a ..."]
    C -->|back end| D[amostras]
```

### Como funciona

1. **A normalização** escreve em palavras o que não está em palavras: números, dinheiro, porcentagens, abreviações.
2. **Letras em fones.** Um dicionário tem a pronúncia de cada palavra, regras a deduzem da escrita, e muitos sistemas usam
   os dois. A escrita do português é regular o bastante para as regras irem longe:
   - os dígrafos são um som só: "ch", "lh", "nh", "rr", "ss", "qu" antes de "e";
   - uma letra muda com as vizinhas: "c" e "g" antes de "e" e "i", "s" entre vogais, "t" e "d" antes do som de "i" na
     maior parte do Brasil;
   - "m" e "n" no fim da sílaba deixam a vogal nasal.
3. **O acento tônico.** O acento escrito diz onde ele está. Sem ele, as palavras que terminam em "a", "e" ou "o", com ou
   sem "s", em "am" ou em "em" têm a penúltima sílaba forte, e as outras, a última.
4. **Entre palavras.** O fim de uma palavra escuta a seguinte: "mais" termina em "s", e "mais alto" tem um "z" ali.

Algumas coisas não estão na escrita. "Sogra" tem o "o" aberto de "avó", e "bolo" tem o fechado de "avô", e nada escrito
diz isso. As regras chutam, e o dicionário sabe.

### Exemplo resolvido

"O queijo", com as regras do trabalho:

| Letras | Regra | Fones até aqui |
|---|---|---|
| `o` | palavra curta sem acento: a vogal fecha | `u` |
| `qu` | antes de "e", o "u" não soa | `u`, `k` |
| `ei` | o "i" depois de uma vogal é semivogal; a sílaba é a penúltima | `u`, `k 'e j` |
| `j` | sempre o som de "já" | `u`, `k 'e j zh` |
| `o` | no fim e sem acento: fecha | `u`, `k 'e j zh u` |

Agora "custa R$ 4,50". O normalizador deste repositório conhece dinheiro, e dá "custa quatro reais e cinquenta
centavos". O eSpeak NG, o front end dentro do Piper, lê os símbolos um por um e dá os fones de "custa real quatro vírgula
cinquenta". A voz então pronuncia com perfeição as palavras erradas: nenhum back end conserta o front end.

### Custo

Uma passada pelas letras, olhando só perto de cada uma: $O(n)$. Um dicionário soma uma consulta por palavra.

### No código

`synthesis/phones.py`: `word_phones` aplica as regras a uma palavra, `transcribe` a um texto, e `_linked` junta as
palavras. Rode `./run self-study/speech/synthesis run phones "O queijo custa R$ 4,50."` para ver.

## Som a partir de formantes

As pregas vocais dão um zumbido, e a boca e a garganta lhe dão forma. O modelo **fonte-filtro** separa as duas coisas: a
fonte é um trem de pulsos na altura da voz, ou ruído onde o ar passa por um lugar estreito, e o filtro é o trato vocal,
cujas ressonâncias são os **formantes**. As vogais diferem pelos formantes: o primeiro é alto quando a boca está aberta, e
o segundo é alto quando a língua está na frente.

### Como funciona

Um formante é um ressonador de dois polos. Com a frequência central $F$, a largura de banda $B$ e a taxa de amostragem
$f_s$:

```math
y_n = A\,x_n + 2 r \cos\theta\; y_{n-1} - r^2\, y_{n-2},
\qquad r = e^{-\pi B / f_s}, \quad \theta = 2\pi F / f_s
```

A constante $`A = 1 - 2 r \cos\theta + r^2`$ faz o ganho ser 1 em 0 Hz. Numa **cascata**, cada ressonador filtra a saída
do anterior, um para cada formante, e a força relativa dos formantes sai certa sozinha.

Um fone é um **alvo**: os seus formantes, quanto zumbido, quanto ruído e quanto tempo. O som é feito em quadros de 5 ms, e
transições curtas ligam os alvos. As transições importam tanto quanto os alvos. Um "p" é um silêncio e um estouro
minúsculo, e é reconhecido pelo modo como os formantes entram na vogal seguinte.

```mermaid
flowchart LR
    P[pulsos na altura da voz] --> R1[F1] --> R2[F2] --> R3[F3] --> R4[F4] --> S((+))
    N[ruído] --> H[um ressonador] --> S
    S --> O[amostras]
```

### Exemplo resolvido

O primeiro formante do "a" em 750 Hz, com 70 Hz de largura, a 22.050 amostras por segundo:

```math
r = e^{-\pi \cdot 70 / 22050} = 0{,}9901, \quad \theta = 0{,}2137, \quad
y_n = 0{,}0451\,x_n + 1{,}9351\,y_{n-1} - 0{,}9803\,y_{n-2}
```

Um único pulso, $x = 1, 0, 0, \ldots$, sai como 0,045, 0,087, 0,125, 0,156, 0,179 e assim por diante: uma onda que
balança a 750 Hz e morre devagar. O que ele faz com cada frequência:

| Frequência | 0 Hz | 300 Hz | 750 Hz | 1500 Hz | 3000 Hz |
|---|---:|---:|---:|---:|---:|
| Ganho | 1,00 | 1,19 | 10,78 | 0,34 | 0,07 |

### Custo

Um número fixo de operações por amostra: $O(T)$ para $T$ amostras, sem modelo nem dados. Foi isso que deixou máquinas
falantes funcionarem em computadores pequenos, há muito tempo.

### No código

`synthesis/formants.py`: `TARGETS` tem os fones, `_targets` as durações e a altura, `_tracks` as transições e `synthesise`
os filtros. O ressonador é o de `speech_signal/synth.py`, do
[trabalho de processamento de sinais](../speech/signal-processing/README.pt-BR.md).

## Som a partir de uma rede

As regras param onde ninguém sabe escrevê-las: por que este "a" é mais curto que aquele, e como uma voz respira. Uma voz
neural aprende isso com horas de gravações e os seus textos. As duas vozes neurais do trabalho são modelos **VITS**, em
que uma rede só vai dos símbolos às amostras.

### Como funciona

Enquanto fala, o modelo faz quatro coisas:

1. um **codificador de texto** lê os símbolos, fones ou letras, e dá a cada um uma distribuição de valores ocultos;
2. um **preditor de durações** diz quantos quadros cada símbolo dura, e os símbolos são repetidos esse número de vezes;
3. um **fluxo**, uma rede invertível, transforma um sorteio dessas distribuições nos valores ocultos de uma voz;
4. um **decodificador** faz cada quadro crescer até 256 amostras.

```mermaid
flowchart LR
    T[símbolos] --> E[codificador de texto]
    T --> D[durações]
    E --> X[repetir cada símbolo<br/>pelos seus quadros]
    D --> X
    X -->|sortear, com ruído| F[fluxo]
    F --> G[decodificador]
    G --> W[amostras]
```

Enquanto aprende, há mais uma rede, que lê a gravação real $x$ e dá os valores ocultos $z$ de que o decodificador precisa
para dizê-la de novo. O modelo é um autocodificador variacional condicional: com $c$ para o texto, ele aumenta um limite
inferior da probabilidade da gravação,

```math
\log p(x \mid c) \;\ge\; \mathbb{E}_{q(z \mid x)}\big[\log p(x \mid z)\big] - D_{KL}\big(q(z \mid x) \,\Vert\, p(z \mid c)\big)
```

O primeiro termo pede ao decodificador a gravação de volta. O segundo aproxima o que a gravação dá do que o texto sozinho
consegue dar, porque o texto é tudo o que existe quando o modelo fala. Uma segunda rede tenta distinguir sons reais de
sons feitos, e o decodificador aprende a enganá-la, o que tira o zumbido que a média de muitos sons possíveis teria.
Ninguém marca onde está cada fone na gravação: o treino acha o melhor alinhamento que nunca volta atrás, por programação
dinâmica.

Três números mudam a voz sem treinar de novo: a quantidade de ruído no sorteio, a quantidade de ruído nas durações, e um
fator em todas as durações.

### Exemplo resolvido

O Piper diz "A capivara atrasou o ônibus das sete." com 58.112 amostras a 22.050 Hz. São 2,64 s, e
$58112 / 256 = 227$ quadros de 11,6 ms. Suponha dois símbolos cujas durações são 3,4 e 5,1 quadros. Arredondadas para cima,
viram 4 e 6 quadros, e o decodificador recebe 10 colunas e dá 2.560 amostras, 116 ms. Com um fator de duração de 1,5 elas
durariam 5,1 e 7,65, ou seja, 6 e 8 quadros: fala mais lenta na mesma altura.

### Custo

O trabalho cresce com o número de quadros, quase todo no decodificador, e o codificador olha todos os pares de símbolos.
Todas as amostras de uma frase saem de uma vez, então o processador pode dividir o trabalho entre os seus núcleos.

### No código

`synthesis/engines.py`: `Piper` dá ao modelo os fones do eSpeak NG, e `Coqui` lhe dá letras, com um símbolo vazio entre
elas. Um modelo que lê letras teve que aprender também a escrita do português.

## Qual voz é melhor

Não há erro por amostra para calcular. Duas pessoas leem a mesma frase de modos diferentes, e as duas estão certas. É
preciso fazer três perguntas separadas.

### Como funciona

- **Dá para entender?** Um reconhecedor escreve o que ouve, e a taxa de erro de palavras compara isso com o texto dado à
  voz. O reconhecedor tem erros próprios, então a taxa é do par. As vozes podem ser comparadas quando o mesmo
  reconhecedor ouviu todas dizerem as mesmas frases.
- **Parece uma pessoa?** Só pessoas respondem. Num teste de escuta, elas dão a cada frase de 1 a 5 pontos, e a média é o
  *mean opinion score* (MOS). O teste vale pouco se quem ouve sabe quem está falando: os arquivos são numerados, tocados
  em ordem sorteada e no mesmo nível, e todas as vozes dizem as mesmas frases.
- **É rápida?** O fator de tempo real é o tempo da síntese dividido pela duração do som.

### Exemplo resolvido

Uma pessoa ouve quatro frases por duas vozes. A primeira recebe 4, 5, 4 e 3 pontos, e a segunda, 3, 4, 3 e 2. As médias são
4 e 3. O desvio-padrão de cada uma é $`\sqrt{2/3} = 0{,}82`$, e o erro-padrão da média, $`0{,}82/\sqrt{4} = 0{,}41`$, então as
duas médias parecem próximas. Mas, frase a frase, a diferença é sempre 1: a quarta frase foi ruim nas duas vozes. Comparar
pares, como se faz com dois reconhecedores nas mesmas gravações, tira a frase da comparação. Ainda é uma pessoa só, e
outra pode discordar.

### No código

`synthesis/compare.py` roda os reconhecedores, e `synthesis/listening.py` prepara uma sessão às cegas e conta os pontos.

## Erros comuns

- Tomar uma taxa de erro baixa por uma voz natural. Um reconhecedor pode entender um robô, e tropeçar numa voz de que as
  pessoas gostam.
- Comparar a taxa de erro de uma voz com a que o reconhecedor tem em outras frases.
- Testar o front end só com palavras limpas. Dinheiro, porcentagens e abreviações são onde ele falha.
- Comparar a velocidade de uma voz com o tempo de carregar o modelo incluído e a de outra sem ele.
- Julgar vozes em níveis diferentes: a mais alta costuma soar melhor.
- Usar uma voz gravada ou clonada sem a permissão de quem é dono dela. A licença do código, a do modelo e a das gravações
  por trás dele são três coisas diferentes.

## Confira se entendeu

1. Que regra dá o "z" de "as uvas", e por que "as peras" não o tem? (Resposta: o "s" final antes de um som sonoro fica
   sonoro; o "p" não é.)
2. Um ressonador tem $r = 1$. O que ele faz depois de um pulso? (Resposta: não para nunca. A largura de banda é 0.)
3. De quantas amostras precisa um decodificador que faz 256 por quadro para um segundo a 22.050 Hz, e de quantos quadros?
   (Resposta: 22.050 amostras, uns 86 quadros.)
4. Rode `./run self-study/speech/synthesis run phones "A sogra comeu a torta."`, ache as duas vogais que as pessoas
   abririam, e explique por que nenhuma regra de escrita conseguiria.

## Referências

- TAYLOR, P. Text-to-Speech Synthesis. Cambridge University Press, 2009. O caminho inteiro, da normalização do texto ao
  sinal.
- KLATT, D. H. Software for a cascade/parallel formant synthesizer. The Journal of the Acoustical Society of America,
  67(3), 971–995, 1980. Os ressonadores, a fonte e os parâmetros de cada som.
- KLATT, D. H. Review of text-to-speech conversion for English. The Journal of the Acoustical Society of America, 82(3),
  737–793, 1987. A história dos sistemas por regras.
- ESCUDERO, P. et al. A cross-dialect acoustic description of vowels: Brazilian and European Portuguese. The Journal of the
  Acoustical Society of America, 126(3), 1379–1393, 2009. Formantes medidos das vogais do português.
- KIM, J.; KONG, J.; SON, J. Conditional Variational Autoencoder with Adversarial Learning for End-to-End Text-to-Speech.
  arXiv, 2021. O VITS.
- ITU-T. Recommendation P.800: Methods for subjective determination of transmission quality. 1996. Testes de escuta.

Onde e quando cada entrada foi conferida está nas
[referências de estudo por conta própria](../../docs/references/self-study.md).
