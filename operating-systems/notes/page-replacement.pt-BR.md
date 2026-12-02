[English](page-replacement.md) · **Português**

# Memória virtual e substituição de páginas

A memória virtual deixa um processo usar endereços sem saber onde eles estão, e deixa a memória de todos os
processos juntos ser maior do que a da máquina. O preço é que uma página pode não estar lá quando é precisa, e
que outra tem de sair para abrir espaço. Este texto explica a paginação, quanto custa uma falta de página, as
formas clássicas de escolher a página que sai, e por que um processo só precisa de algumas das suas páginas
por vez.

**Antes de ler:** números binários e hexadecimais, e o que é um processo. O texto sobre
[memória cache](../../computer-organization/notes/cache-memory.pt-BR.md) conta a mesma história um nível
acima, com blocos no lugar das páginas.
**Neste repositório:** o [simulador de substituição de páginas](../page-replacement/README.pt-BR.md), que
imprime todas as tabelas deste texto.

## Páginas e quadros

Os endereços que um processo usa são **virtuais**. Eles são divididos em **páginas** do mesmo tamanho, uma
potência de dois como 4096 bytes, e a memória física é dividida em **quadros** (*frames*) desse tamanho.
Qualquer página pode ficar em qualquer quadro, e a **tabela de páginas** do processo diz onde cada uma está.

### Como um endereço é traduzido

Com páginas de $2^k$ bytes, os $k$ bits mais baixos de um endereço são o **deslocamento** dentro da página, e
os outros são o número da página. A tradução troca o número da página pelo número de um quadro e mantém o
deslocamento:

```mermaid
flowchart LR
    V["endereço virtual<br/>página | deslocamento"] -->|página| T[tabela de páginas]
    T -->|"presente: quadro"| P["endereço físico<br/>quadro | deslocamento"]
    V -->|deslocamento| P
    T -->|ausente| F[falta de página]
```

### Exemplo resolvido

Com páginas de 256 bytes, $k = 8$ e o deslocamento tem dois dígitos hexadecimais. O endereço `0x10010140` está
na página `0x100101`, no deslocamento `0x40`. Se a tabela diz que essa página está no quadro 5, o endereço
físico é `0x540`. O endereço `0x10010144`, quatro bytes adiante, está na mesma página e não precisa de outra
consulta à tabela.

## Paginação por demanda

Uma página não precisa estar na memória antes de alguém usá-la. Na **paginação por demanda**, a entrada de
cada página na tabela tem um bit que diz se a página está presente, e usar uma que não está causa uma **falta
de página** (*page fault*):

1. O processador para a instrução e passa o controle ao sistema operacional.
2. O sistema procura um quadro livre. Se não há nenhum, escolhe uma página para sair, e antes a escreve no
   disco se ela mudou desde que veio.
3. Ele lê do disco para o quadro a página que falta, enquanto outros processos rodam.
4. Ele atualiza a tabela de páginas e começa a instrução de novo, que agora encontra a página.

O primeiro uso de cada página sempre é uma falta. O que dá para evitar são as faltas que trazem de volta uma
página que tinha saído, e o número delas depende de quantos quadros existem e do passo 2: a **política de
substituição**.

### Quanto custa uma falta

Se um acesso à memória leva $t_m$, uma falta leva $t_f$, e uma fração $p$ das referências são faltas, uma
referência leva em média

```math
t = (1 - p)\,t_m + p\,t_f
```

Com $t_m = 100$ ns e $t_f = 8$ ms, uma falta em mil referências dá
$`t = 0{,}999 \cdot 100 + 0{,}001 \cdot 8\,000\,000 = 8099{,}9`$ ns: a memória parece 81 vezes mais lenta. Como
um disco é tão mais lento do que a memória, uma política que evita algumas faltas paga por muito raciocínio.

## Qual página sai

Uma **sequência de referências** (*reference string*) é a lista das páginas que um processo usa, na ordem. É
tudo o que uma política de substituição vê. Os exemplos abaixo usam esta, com três quadros: alguém cozinha uma
receita espalhada por um livro, num suporte que segura três páginas abertas, e a página 1 é o índice.

```text
3 1 4 1 2 1 5 1 3 2 5 2
```

As três primeiras faltas enchem os quadros livres em todas as políticas. Elas diferem a partir da quinta
referência.

### O primeiro a entrar é o primeiro a sair

A **FIFO** joga fora a página que está na memória há mais tempo.

```text
    #  page    0   1   2
    1     3    3   -   -   fault: a free frame
    2     1    3   1   -   fault: a free frame
    3     4    3   1   4   fault: a free frame
    4     1    3   1   4   hit
    5     2    2   1   4   fault: 3 leaves, in memory since reference 1
    6     1    2   1   4   hit
    7     5    2   5   4   fault: 1 leaves, in memory since reference 2
    8     1    2   5   1   fault: 4 leaves, in memory since reference 3
    9     3    3   5   1   fault: 2 leaves, in memory since reference 5
   10     2    3   2   1   fault: 5 leaves, in memory since reference 7
   11     5    3   2   5   fault: 1 leaves, in memory since reference 8
   12     2    3   2   5   hit
```

Nove faltas. Em 7 ela joga fora a página 1, que acabou de ser lida e é precisa de novo logo em seguida: a
idade não diz nada sobre o uso.

### A política ótima

Se o futuro fosse conhecido, a melhor página para jogar fora seria a que tem o próximo uso mais distante. Em
5, a página 1 é precisa em 6, a 3 em 9, e a 4 nunca mais, então sai a 4.

```text
    5     2    3   1   2   fault: 4 leaves, never used again
    6     1    3   1   2   hit
    7     5    3   1   5   fault: 2 leaves, not used again until reference 10
    8     1    3   1   5   hit
    9     3    3   1   5   hit
   10     2    2   1   5   fault: 3 leaves, never used again
   11     5    2   1   5   hit
   12     2    2   1   5   hit
```

Seis faltas, e nenhuma escolha de páginas tem menos. A ideia da demonstração é uma troca: pegue qualquer outro
jeito de escolher, e o primeiro momento em que ele joga fora uma página $x$ quando $y$ só é precisa depois de
$x$. Jogar fora $y$ no lugar só pode adiar a próxima falta, e dali em diante dá para não ter mais faltas do
que o original. Mudar todos os momentos assim dá a política ótima, e o número de faltas nunca subiu.

Nenhum sistema operacional pode usar essa política, porque ninguém conhece o futuro. Ela é uma régua: diz a
que distância do melhor está uma política de verdade. Os testes do simulador a comparam com uma busca que
tenta todas as páginas em cada falta.

### A usada há mais tempo

A **LRU** (*least recently used*) aposta que o futuro próximo se parece com o passado próximo: joga fora a
página que não é usada há mais tempo. Em 7, a página 1 foi usada em 6, a 2 em 5 e a 4 em 3, então sai a 4 e o
índice fica.

```text
    5     2    2   1   4   fault: 3 leaves, last used at reference 1
    6     1    2   1   4   hit
    7     5    2   1   5   fault: 4 leaves, last used at reference 3
    8     1    2   1   5   hit
    9     3    3   1   5   fault: 2 leaves, last used at reference 5
   10     2    3   1   2   fault: 5 leaves, last used at reference 7
   11     5    3   5   2   fault: 1 leaves, last used at reference 8
   12     2    3   5   2   hit
```

Oito faltas. É difícil usar a LRU como ela é: algo teria de anotar a hora de cada referência, o que acontece
no hardware e não para à espera do sistema operacional.

### O relógio

O que o hardware oferece é um **bit de referência** por página, ligado a cada uso. O **relógio** (*clock*), ou
segunda chance, põe os quadros num círculo com um ponteiro. Quando uma página tem de sair, o ponteiro olha
para a página em que está: se o bit está ligado, ele o desliga e anda, e se está desligado, essa página sai.
Uma página usada entre duas passagens do ponteiro sempre tem o bit ligado quando ele chega.

Na tabela, `'` é um bit ligado e `>` é o ponteiro:

```text
    4     1   >3'  1'  4'  hit
    5     2    2' >1   4   fault: 3 leaves, not used since the hand last passed
    6     1    2' >1'  4   hit
    7     5   >2'  1   5'  fault: 4 leaves, not used since the hand last passed
    8     1   >2'  1'  5'  hit
    9     3    3' >1   5   fault: 2 leaves, not used since the hand last passed
   10     2    3'  2' >5   fault: 1 leaves, not used since the hand last passed
   11     5    3'  2' >5'  hit
   12     2    3'  2' >5'  hit
```

Em 5 todos os bits estão ligados, então o ponteiro dá a volta inteira desligando-os, e sai a página 3: quando
todas foram usadas, o relógio é a FIFO. Em 7 o ponteiro encontra a página 1 usada, dá a ela uma segunda chance
e para na 4. Sete faltas, aqui até menos do que a LRU; em sequências mais longas, o relógio costuma ficar
entre a FIFO e a LRU.

### Custo

Com $n$ quadros, o simulador encontra a página que sai em $O(n)$ na FIFO, na LRU e na ótima, olhando todos os
quadros. Um sistema faz melhor: a FIFO só precisa de uma fila, e o relógio anda alguns quadros a cada falta.
Uma referência que acerta não custa nada à FIFO, custa um bit ao relógio e uma atualização da ordem à LRU.

## Mais quadros, mais faltas: a anomalia de Belady

Parece óbvio que uma memória maior nunca tem mais faltas. Com a FIFO, pode ter:

```text
1 2 3 4 1 2 5 1 2 3 4 5
```

| # | Página | Três quadros | | Quatro quadros | |
|---|---|---|---|---|---|
| 1 | 1 | 1 | falta | 1 | falta |
| 2 | 2 | 1 2 | falta | 1 2 | falta |
| 3 | 3 | 1 2 3 | falta | 1 2 3 | falta |
| 4 | 4 | 2 3 4 | falta | 1 2 3 4 | falta |
| 5 | 1 | 3 4 1 | falta | 1 2 3 4 | acerto |
| 6 | 2 | 4 1 2 | falta | 1 2 3 4 | acerto |
| 7 | 5 | 1 2 5 | falta | 2 3 4 5 | falta |
| 8 | 1 | 1 2 5 | acerto | 3 4 5 1 | falta |
| 9 | 2 | 1 2 5 | acerto | 4 5 1 2 | falta |
| 10 | 3 | 2 5 3 | falta | 5 1 2 3 | falta |
| 11 | 4 | 5 3 4 | falta | 1 2 3 4 | falta |
| 12 | 5 | 5 3 4 | acerto | 2 3 4 5 | falta |
| | | | **9 faltas** | | **10 faltas** |

As páginas estão na ordem em que chegaram, e a primeira é a próxima a sair. Os dois acertos em 5 e 6 parecem
um ganho, mas deixam as páginas 1 e 2 como as mais antigas, e de 7 em diante toda página sai logo antes de ser
precisa.

### Quem está a salvo dela

Em 7, a memória de quatro quadros tem 2, 3, 4 e 5, e a de três tem 1, 2 e 5: a memória maior não tem tudo o
que a menor tem. É isso que torna a anomalia possível.

Na LRU ela não acontece. Uma memória de $n$ quadros tem as $n$ páginas diferentes usadas por último, e uma de
$n + 1$ quadros tem essas e mais uma. O que é acerto na menor é acerto na maior. A política ótima tem a mesma
propriedade quando os empates dela são decididos do mesmo jeito para todos os tamanhos. Elas são chamadas
**algoritmos de pilha**, porque a memória de cada tamanho é uma parte da seguinte, como uma pilha de pratos
vista de cima. O relógio se parece com a LRU mas não é um deles: nesta sequência ele também tem 9 faltas com
três quadros e 10 com quatro.

## Localidade e o conjunto de trabalho

Um laço usa as mesmas páginas muitas vezes; uma função trabalha nos próprios dados antes de retornar. Em cada
momento um processo usa só algumas das suas páginas, a sua **localidade**, e de vez em quando passa para
outras. Por isso a taxa de faltas cai depressa enquanto os quadros são menos do que a localidade, e devagar
depois disso. Este é o gráfico do simulador para um processo que usa 4 páginas vizinhas de 60 por vez:

```text
 60.0 % |
        |   *
 54.0 % |
        |
 48.0 % |
        |
 42.0 % |   O
        |       *
 36.0 % |       L
        |
 30.0 % |
        |
 24.0 % |       O   F
        |           C
 18.0 % |           L   F
        |           O   C   *   F
 12.0 % |               *   *   *   *   *   *   *   *   *   *   F
        |                       O   O   O   O   O   O       C   *   *
  6.0 % |                                               O   O   O   O
        |
  0.0 % |
        +------------------------------------------------------------
   frames   2   3   4   5   6   7   8   9  10  11  12  13  14  15  16
```

Denning chamou de **conjunto de trabalho** (*working set*) as páginas que um processo usou nas suas últimas
$\tau$ referências, $W(t, \tau)$. Se elas estão na memória, o processo roda quase sem faltas; se não cabem,
ele passa o tempo trazendo de volta páginas que acabou de perder, e quando isso acontece com todos os
processos a máquina trabalha muito e não avança nada: é o **thrashing**. A resposta não é uma política de
substituição melhor, e sim menos processos por vez, até que os conjuntos de trabalho dos que ficam caibam na
memória.

### Exemplo resolvido

As páginas 1, 2, 3, 3, 3, 1, 2, com $\tau = 3$:

| Referência | Página | Últimas três referências | Conjunto de trabalho | Tamanho | |
|---|---|---|---|---|---|
| 1 | 1 | 1 | 1 | 1 | falta |
| 2 | 2 | 1 2 | 1 2 | 2 | falta |
| 3 | 3 | 1 2 3 | 1 2 3 | 3 | falta |
| 4 | 3 | 2 3 3 | 2 3 | 2 | acerto |
| 5 | 3 | 3 3 3 | 3 | 1 | acerto |
| 6 | 1 | 3 3 1 | 1 3 | 2 | falta |
| 7 | 2 | 3 1 2 | 1 2 3 | 3 | falta |

Enquanto o processo repete a página 3, ele devolve dois quadros que outro processo pode usar, e os pega de
novo quando precisa. O preço de uma janela curta está nas referências 6 e 7: as páginas tinham saído, e são
faltas.

## No código

O [memory.c](../page-replacement/memory.c) tem um único laço para todas as políticas. Cada quadro lembra
quando a sua página chegou, quando foi usada por último e o bit de referência, e uma política é uma linha da
tabela `policies` com uma função que escolhe um quadro. Elas estão a uma comparação de distância:

```c
// fifo                                                 the smallest goes
if (memory->frames[i].loaded < memory->frames[victim].loaded)
// lru                                                  the smallest goes
if (memory->frames[i].used < memory->frames[victim].used)
// optimal                                              the largest goes
if (next_use(memory, i) > next_use(memory, victim))
```

A política ótima conhece o futuro porque o programa lê a sequência uma vez do fim para o começo e anota, em
cada referência, onde está a próxima à mesma página. O conjunto de trabalho está em `follow_working_set`: a
cada referência uma página pode entrar na janela, e no máximo uma sai.

## Erros comuns

- **Contar só as substituições.** As faltas que enchem os quadros livres também contam. Com 12 referências a 5
  páginas, nenhuma política tem menos de 5 faltas.
- **Dar os acertos à FIFO.** Um acerto não muda a ordem da FIFO. Se mudasse, ela seria a LRU.
- **Achar que a política ótima olha para quantas vezes uma página vai ser usada.** Ela só olha para o próximo
  uso.
- **Desligar os bits de todas as páginas no relógio.** O ponteiro só desliga os bits por que passa, e na
  próxima falta começa de onde parou.
- **Comparar duas versões do relógio sem perguntar os detalhes.** Algumas começam uma página com o bit
  desligado, e os números de faltas mudam.

## Para conferir

1. Quantas faltas a LRU tem com a sequência da anomalia de Belady e três quadros? E com quatro? Confira com
   `./run operating-systems/page-replacement run table strings/belady.txt`.
2. Cinco páginas são usadas em círculo, sem parar, com quatro quadros. Quantas referências são faltas na LRU?
   Qual página a política ótima joga fora em cada falta?
3. Com um quadro, por que todas as políticas têm o mesmo número de faltas?
4. Com páginas de 4096 bytes, em que página está o endereço `0x10010140`, e em que deslocamento?
5. Encontre uma sequência sua em que a FIFO tenha menos faltas do que a LRU. (Um laço ajuda.)

## Referências

Os ISBNs e DOIs, e onde cada entrada foi conferida, estão nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010. Para a
  paginação por demanda, as políticas de substituição e o thrashing.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010. Para as tabelas de
  páginas, as políticas e o conjunto de trabalho.
- OLIVEIRA, R. S.; CARISSIMI, A. S.; TOSCANI, S. S. Sistemas operacionais. 4. ed. Bookman, 2010. Para os
  mesmos assuntos, num livro escrito em português.
- BELADY, L. A. A study of replacement algorithms for a virtual-storage computer. IBM Systems Journal, 5(2),
  78–101, 1966. Para a política ótima.
- BELADY, L. A.; NELSON, R. A.; SHEDLER, G. S. An anomaly in space-time characteristics of certain programs
  running in a paging machine. Communications of the ACM, 12(6), 349–353, 1969. Para a anomalia.
- MATTSON, R. L.; GECSEI, J.; SLUTZ, D. R.; TRAIGER, I. L. Evaluation techniques for storage hierarchies. IBM
  Systems Journal, 9(2), 78–117, 1970. Para os algoritmos de pilha.
- DENNING, P. J. The working set model for program behavior. Communications of the ACM, 11(5), 323–333, 1968.
  Para o conjunto de trabalho.
