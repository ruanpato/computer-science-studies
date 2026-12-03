[English](cache-memory.md) · **Português**

# Memória cache

A memória principal é grande e lenta perto do processador; uma cache é uma memória pequena e rápida
que guarda cópias dos blocos usados há pouco, para que a maior parte dos acessos nunca chegue à memória
principal. Para onde um bloco pode ir, qual bloco sai quando a cache está cheia e quando uma escrita
chega à memória decidem com que frequência isso funciona. Este texto acompanha essas três escolhas em
traços pequenos, resolvidos à mão.

**Antes de ler:** números binários e hexadecimais, e como um programa lê e escreve na memória, como em
[assembly MIPS e a convenção de chamada](mips-calling-convention.pt-BR.md).
**Neste repositório:** o [simulador de cache](../cache-simulator/README.pt-BR.md) e os
[traços](../cache-simulator/traces/README.pt-BR.md) de programas RISC-V que ele reproduz. O que uma falta faz com as
instruções em volta está em [o pipeline de cinco estágios](pipelining.pt-BR.md).

## Localidade e a hierarquia de memória

Os programas não tocam a memória ao acaso. Eles voltam ao que usaram há um instante (**localidade
temporal**: as instruções de um laço, um contador) e usam o que fica ao lado disso (**localidade
espacial**: o próximo elemento de um vetor). Uma hierarquia de memória se apoia nas duas: alguns níveis
rápidos perto do processador, cada um com uma parte do nível maior e mais lento abaixo dele.

```mermaid
flowchart LR
    P[processador] <--> C[cache: pequena, rápida]
    C <--> M[memória principal: grande, mais lenta]
    M <--> D[disco: a maior, a mais lenta]
```

Os dados passam entre a cache e a memória em **blocos** de $B$ bytes, nunca um byte por vez: uma falta
traz o bloco inteiro, e os vizinhos do byte pedido vêm junto, que é o que a localidade espacial
aproveita.

## Para onde vai um bloco: o endereço e o mapeamento

A cache tem $L$ **linhas**, cada uma com um bloco, agrupadas em $S$ **conjuntos** de $W$ linhas (as
**vias**), então $L = S \cdot W$. Um bloco pode ir para qualquer linha de um conjunto, e só daquele
conjunto. Um endereço de $A$ bits se divide em três campos:

```math
\underbrace{\text{tag}}_{A - \log_2 S - \log_2 B \text{ bits}}
\;\Big|\;
\underbrace{\text{índice}}_{\log_2 S \text{ bits}}
\;\Big|\;
\underbrace{\text{deslocamento}}_{\log_2 B \text{ bits}}
```

O deslocamento escolhe o byte dentro do bloco, o índice escolhe o conjunto, e a tag fica guardada na
linha para dizer qual dos muitos blocos que dividem o conjunto está lá. Cada linha guarda também um
**bit de validade** (se tem algum bloco) e, com write-back, um **bit de sujeira** (se o bloco mudou).

- O **mapeamento direto** é $W = 1$: $S = L$, e cada bloco tem exatamente uma linha possível.
- O **totalmente associativo** é $W = L$: um conjunto, nenhum bit de índice, e um bloco pode ir para
  qualquer linha.
- O **associativo por conjunto de $W$ vias** fica no meio.

### Como funciona um acesso

```mermaid
flowchart TD
    A[endereço] --> F[divide em tag, índice, deslocamento]
    F --> S[olha as W linhas do conjunto índice]
    S --> Q{uma linha válida com esta tag?}
    Q -- sim --> H[acerto: lê ou escreve a linha]
    Q -- não --> I{uma linha inválida no conjunto?}
    I -- sim --> L[carrega o bloco nela]
    I -- não --> V[a política escolhe uma vítima; se suja, escreve de volta]
    V --> L
    L --> H
```

### Exemplo resolvido: a divisão

Uma cache de 1 KiB com blocos de $B = 32$ bytes e $W = 2$ vias tem $L = 1024 / 32 = 32$ linhas e
$S = 16$ conjuntos. Com endereços de 32 bits, o deslocamento tem $\log_2 32 = 5$ bits, o índice
$\log_2 16 = 4$ e a tag $32 - 4 - 5 = 23$. Para o endereço `0x10010044`:

| Campo | Bits | Valor |
|---|---|---|
| deslocamento | os 5 de baixo | `0x44` mod 32 = 4 |
| índice | os 4 seguintes | `0x10010044` >> 5 = `0x800802`, cujos 4 bits de baixo são 2 |
| tag | os 23 de cima | `0x10010044` >> 9 = `0x80080` |

Então o byte está no deslocamento 4 do bloco `0x10010040`–`0x1001005f`, que pode ir para qualquer uma
das duas linhas do conjunto 2. `python -m cachesim explain 0x10010044 --cache-size 1KiB --block-size 32
--ways 2` imprime o mesmo.

### Exemplo resolvido: direto contra duas vias

Uma cache de 64 bytes em blocos de 16 tem 4 linhas. Considere as leituras dos endereços `0x00`, `0x04`,
`0x10`, `0x40`, `0x00`, `0x44`, `0x14`, `0x80`, `0x0c`. Com blocos de 16 bytes, o bloco de um endereço é
o endereço sem o último dígito hexadecimal: blocos 0, 0, 1, 4, 0, 4, 1, 8, 0.

| # | bloco | direto: conjunto = bloco mod 4 | 2 vias, LRU: conjunto = bloco mod 2 |
|---|---|---|---|
| 1 | 0 | falta; o conjunto 0 guarda 0 | falta; conjunto 0: [0] |
| 2 | 0 | acerto | acerto |
| 3 | 1 | falta; o conjunto 1 guarda 1 | falta; conjunto 1: [1] |
| 4 | 4 | falta; 4 substitui 0 no conjunto 0 | falta; conjunto 0: [0 4] |
| 5 | 0 | falta; 0 substitui 4 | acerto; [4 0] |
| 6 | 4 | falta; 4 substitui 0 | acerto; [0 4] |
| 7 | 1 | acerto | acerto |
| 8 | 8 | falta; 8 substitui 4 | falta; 0 foi usado há mais tempo: [4 8] |
| 9 | 0 | falta; 0 substitui 8 | falta; 4 sai: [8 0] |
| | | **2 acertos, 7 faltas** | **4 acertos, 5 faltas** |

Os blocos 0 e 4 disputam o conjunto 0 da cache de mapeamento direto enquanto três das quatro linhas dela
ficam quase sem uso. Duas vias deixam os dois conviverem.

## Qual bloco sai: políticas de substituição

Numa cache de mapeamento direto não há escolha. Com $W > 1$ vias e um conjunto cheio, uma **política de
substituição** escolhe a vítima:

| Política | Despeja | Guarda por linha |
|---|---|---|
| LRU, a usada há mais tempo | a linha usada há mais tempo | o momento do último uso |
| FIFO, primeiro a entrar, primeiro a sair | a linha que entrou primeiro | o momento em que entrou |
| MRU, a usada mais recentemente | a linha usada por último | o momento do último uso |
| LFU, a usada com menos frequência | a linha com menos usos desde que entrou (empate: LRU) | uma contagem de usos |
| aleatória | qualquer linha | nada |

A LRU aposta na localidade temporal. A MRU aposta contra ela, o que ganha quando um laço percorre mais
dados do que cabem na cache: o bloco recém-usado é o que vai ser preciso mais tarde.

### Exemplo resolvido: quatro políticas num conjunto

Uma cache totalmente associativa de 2 linhas e os blocos 0, 1, 0, 2, 0, 1, 1, 2, 0:

| # | bloco | LRU | FIFO | MRU | LFU |
|---|---|---|---|---|---|
| 1 | 0 | falta | falta | falta | falta |
| 2 | 1 | falta | falta | falta | falta |
| 3 | 0 | acerto | acerto | acerto | acerto (0 tem 2 usos) |
| 4 | 2 | falta, despeja 1 | falta, despeja 0 | falta, despeja 0 | falta, despeja 1 (1 uso) |
| 5 | 0 | acerto | falta, despeja 1 | falta, despeja 2 | acerto |
| 6 | 1 | falta, despeja 2 | falta, despeja 2 | acerto | falta, despeja 2 |
| 7 | 1 | acerto | acerto | acerto | acerto |
| 8 | 2 | falta, despeja 0 | falta, despeja 0 | falta, despeja 1 | falta, despeja 1 (2 usos contra 3) |
| 9 | 0 | falta, despeja 1 | falta, despeja 1 | acerto | acerto |
| | | **3 acertos** | **2 acertos** | **4 acertos** | **4 acertos** |

### Mais linhas, mais faltas: a FIFO

Parece óbvio que uma cache maior nunca tem mais faltas. Para a LRU é verdade: uma cache LRU de $n + 1$
linhas sempre guarda o que uma de $n$ linhas guarda, então um acerto na pequena é um acerto na grande.
A FIFO não tem essa propriedade. Os blocos 1, 2, 3, 4, 1, 2, 5, 1, 2, 3, 4, 5 numa cache FIFO
totalmente associativa:

- com 3 linhas: 1, 2, 3, 4, 1, 2 e 5 faltam; 1 e 2 acertam; 3 e 4 faltam; 5 acerta: **9 faltas**;
- com 4 linhas: 1, 2, 3 e 4 faltam; 1 e 2 acertam; depois 5, 1, 2, 3, 4 e 5 faltam todos: **10 faltas**.

Isso é conhecido como anomalia de Belady; o mesmo traço com LRU dá 10 faltas com 3 linhas e 8 com 4.

## Quando uma escrita chega à memória: políticas de escrita

- **Write-through**: cada escrita vai para a cache e para a memória. A memória está sempre em dia, e
  cada escrita custa tráfego com a memória.
- **Write-back**: uma escrita muda só a linha e liga o bit de sujeira; o bloco vai para a memória quando
  a linha é despejada (ou descarregada). Várias escritas num bloco custam um write-back.

Numa **falta de escrita**, a **alocação na escrita** (write-allocate) traz o bloco antes e então escreve
nele, e a **não alocação** (no-write-allocate) manda a escrita para a memória e deixa a cache como
estava. O write-back costuma vir com alocação, e o write-through sem.

### Exemplo resolvido

Uma cache de mapeamento direto com 2 linhas de 16 bytes (conjunto = bloco mod 2) e os acessos
`W 0x00`, `W 0x04`, `R 0x10`, `W 0x20`, `R 0x00`, `W 0x14` (blocos 0, 0, 1, 2, 0, 1):

| | write-back, com alocação | write-through, sem alocação |
|---|---|---|
| `W 0x00` | falta: carrega 0, sujo | falta: escreve na memória |
| `W 0x04` | acerto, sujo | falta: escreve na memória |
| `R 0x10` | falta: carrega 1 no conjunto 1 | falta: carrega 1 |
| `W 0x20` | falta: 0 está sujo, escreve de volta; carrega 2, sujo | falta: escreve na memória |
| `R 0x00` | falta: 2 está sujo, escreve de volta; carrega 0 | falta: carrega 0 no conjunto 0 vazio |
| `W 0x14` | acerto, 1 sujo | acerto: escreve na memória também |
| acertos | 2 | 1 |
| blocos lidos / escritos de volta | 4 / 2 | 2 / 0 |
| palavras escritas na memória | 0 | 4 |
| linhas sujas no fim | 1 | 0 |

## Medindo uma cache

A **taxa de acerto** é acertos sobre acessos, e a **taxa de falta** $m$ é o complemento dela. Com o tempo
de um acerto $t_{\text{acerto}}$ e o tempo extra de uma falta $t_{\text{penalidade}}$, o **tempo médio de
acesso à memória** é

$$
T = t_{\text{acerto}} + m \cdot t_{\text{penalidade}}
$$

As faltas são de três tipos, os "três Cs":

- **compulsória**: o primeiro acesso a um bloco; nenhuma cache de nenhum tamanho a evita;
- **de capacidade**: o bloco esteve na cache, mas a cache é pequena demais para o que o programa usa;
  contada como as faltas que uma cache LRU totalmente associativa do mesmo tamanho também teria;
- **de conflito**: as faltas que sobram, causadas por blocos que dividem um conjunto enquanto outros
  conjuntos têm espaço.

Mais vias tiram faltas de conflito, uma cache maior tira faltas de capacidade e blocos maiores tiram
faltas compulsórias, enquanto a localidade espacial vale.

### Exemplo resolvido: linhas contra colunas

Os [traços](../cache-simulator/traces/README.pt-BR.md) de dois programas RISC-V preenchem uma matriz
16 x 16 de palavras (1 KiB) e a somam, um por linhas e outro por colunas. Os 524 acessos a dados deles
numa cache de mapeamento direto de 256 bytes com blocos de 16 bytes:

| Percurso | Faltas | Compulsórias | De capacidade | De conflito | $T$ com $t_{\text{acerto}} = 1$, $t_{\text{penalidade}} = 50$ |
|---|---|---|---|---|---|
| linhas | 129 | 65 | 64 | 0 | 13,31 ciclos |
| colunas | 513 | 65 | 64 | 384 | 49,95 ciclos |

Por linhas, cada bloco de 16 bytes serve quatro palavras seguidas: uma falta e três acertos. Por
colunas, cada acesso fica 64 bytes depois do anterior, as 16 palavras de uma coluna caem em só 4 dos 16
conjuntos, e cada bloco já saiu quando a coluna seguinte volta para buscar o vizinho.

## No código

- [cachesim/config.py](../cache-simulator/cachesim/config.py): `CacheConfig.split` calcula os três
  campos com deslocamentos e máscaras, e `block_address` os junta de novo.
- [cachesim/cache.py](../cache-simulator/cachesim/cache.py): `Cache.access` segue o fluxograma acima;
  `_free_way` pega a primeira linha inválida ou pergunta à política; `_cause` dá o tipo de cada falta,
  com uma cache sombra LRU totalmente associativa guardada num `OrderedDict`.
- [cachesim/policies.py](../cache-simulator/cachesim/policies.py): cada política escolhe a vítima a
  partir dos momentos e contagens que a cache guarda em cada linha.
- [tests/test_cache.py](../cache-simulator/tests/test_cache.py): os exemplos resolvidos deste texto,
  conferidos acesso por acesso.

## Erros comuns

- Tirar o índice dos bits altos do endereço. O índice vem logo acima do deslocamento, para que blocos
  consecutivos caiam em conjuntos diferentes.
- Manter a tag do tamanho do endereço menos o deslocamento. Cada bit de índice é um bit de que a tag não
  precisa mais, já que todos os blocos de um conjunto concordam nele.
- Contar um write-back como parte da escrita que o causou. Ele acontece depois, quando a linha suja sai,
  e pode nunca acontecer se a linha nunca for despejada.
- Esperar que mais vias sempre ajudem. Com a FIFO, uma cache maior pode ter mais faltas; com qualquer
  política, mais vias numa cache do mesmo tamanho quer dizer menos conjuntos.

## Teste-se

1. Uma cache de 4 KiB com blocos de 64 bytes é associativa por conjunto de 4 vias, com endereços de 32
   bits. Quantos bits têm a tag, o índice e o deslocamento? Confira com `python -m cachesim explain 0
   --cache-size 4KiB --block-size 64 --ways 4`.
2. Refaça o exemplo das quatro políticas com 3 linhas em vez de 2. Quais acessos faltam agora, em cada
   política, e de que tipo são essas faltas? Escreva as nove leituras num arquivo de traço e confira com
   `python -m cachesim step <arquivo> --cache-size 48 --mapping fully-associative --policy fifo`.
3. Por que o traço ping-pong (`traces/ping-pong.trace`) tem falta em todos os acessos com
   `--cache-size 64 --mapping direct`, mas não com `--ways 2`? Que tipo de falta desaparece?

## Referências

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro:
  Campus, 2005. O capítulo sobre a hierarquia de memória: localidade, caches de mapeamento direto e
  associativas por conjunto, políticas de escrita e o efeito da cache no desempenho.
- STALLINGS, William. Arquitetura e organização de computadores. 8. ed. São Paulo: Pearson, 2010. O
  capítulo sobre memória cache: funções de mapeamento, algoritmos de substituição e políticas de
  escrita, com divisões de endereço resolvidas.
- HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed.
  Rio de Janeiro: Elsevier, 2014. A revisão da hierarquia de memória: o tempo médio de acesso e os três
  tipos de falta.
- MONTEIRO, Mario A. Introdução à organização de computadores. 5. ed. Rio de Janeiro: LTC, 2007. O
  subsistema de memória e a memória cache, em português.
- TANENBAUM, Andrew S. Organização estruturada de computadores. 5. ed. São Paulo: Pearson Prentice Hall,
  2007. A memória cache como parte da memória de um computador, entre o processador e a memória principal.
