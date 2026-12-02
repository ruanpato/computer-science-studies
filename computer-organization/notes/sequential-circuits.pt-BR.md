[English](sequential-circuits.md) · **Português**

# Circuitos sequenciais e máquinas de estados

Um circuito sequencial tem memória: as suas saídas dependem das entradas de agora e do que aconteceu antes.
Flip-flops guardam essa memória, um clock diz quando ela pode mudar, e uma máquina de estados finitos é o
jeito de decidir para o que ela muda. Registradores, contadores e a unidade de controle de um processador
são construídos assim.

**Antes de ler:** [circuitos combinacionais](combinational-circuits.pt-BR.md).
**Neste repositório:** [circuitos sequenciais](../sequential-circuits/README.pt-BR.md), os registradores e as
máquinas de estados em VHDL; [autômatos finitos](../../theory-of-computation/notes/finite-automata.pt-BR.md),
as mesmas máquinas vistas como leitoras de palavras.

## O flip-flop D

Um flip-flop D guarda um bit. Ele tem uma entrada de dado $d$, um clock e uma saída $q$. Na **borda de
subida** do clock, o instante em que ele vai de 0 para 1, $q$ recebe o valor de $d$; em qualquer outro
instante $q$ fica com o que tinha, faça $d$ o que fizer. Escrevendo $q^+$ para o valor depois da borda:

$$
q^+ = d
$$

Duas outras entradas são comuns:

- `clear` põe $q$ em 0. Ele é **assíncrono** quando age na hora, sem esperar uma borda, e ganha do clock. É
  ele que dá a um circuito um primeiro estado conhecido.
- `enable` diz se a borda vale. Com `enable = 0` o flip-flop mantém o seu bit:
  $q^+ = e \cdot d + \overline{e} \cdot q$.

### No código

[`d_flip_flop.vhd`](../sequential-circuits/registers/d_flip_flop.vhd) é um processo que acorda quando o clock
ou o `clear` mudam:

```vhdl
if clear = '1' then
    q <= '0' after delay;
elsif rising_edge(clock) then
    if enable = '1' then
        q <= d after delay;
    end if;
end if;
```

Nenhum ramo diz o que acontece nos outros casos, e isso é a memória: um sinal que não recebe valor fica com
o que tinha. A ordem dos testes deixa o `clear` independente do clock.

## Um clock só: o registrador de deslocamento

Num circuito **síncrono** todos os flip-flops têm o mesmo clock, então todos olham para as suas entradas no
mesmo instante. Num registrador de deslocamento a entrada de cada flip-flop é a saída do anterior:

```mermaid
flowchart LR
    S[serial_in] --> Q3[q3] --> Q2[q2] --> Q1[q1] --> Q0[q0]
```

Na borda, cada flip-flop guarda o valor que o vizinho tinha **antes** da borda. Se visse o novo, um bit
atravessaria o registrador inteiro num clock só.

### Exemplo resolvido

Os bits 1, 0, 1, 1 entram um por borda, o da esquerda primeiro, num registrador que começa em `0000`:

| Borda | `serial_in` | $q_3 q_2 q_1 q_0$ depois dela |
|---|---|---|
| 1 | 1 | 1000 |
| 2 | 0 | 0100 |
| 3 | 1 | 1010 |
| 4 | 1 | 1101 |

Depois de quatro bordas o registrador tem os quatro bits, o mais antigo em $q_0$: ele transformou uma série
de bits numa palavra paralela. Lendo uma palavra como número, um deslocamento para a direita é uma divisão
por dois, e um para a esquerda é uma multiplicação por dois, e é por isso que um multiplicador contém
registradores de deslocamento.

## Muitos clocks: o contador assíncrono

Um flip-flop cuja entrada é o seu próprio complemento **alterna**: ele muda em toda borda que vê. Na contagem
em binário, o bit 0 muda a cada passo, e o bit $i$ muda exatamente quando o bit $i - 1$ vai de 1 para 0, que
é o vai-um. Então um contador não precisa de somador: o primeiro flip-flop recebe o clock, e cada um dos
outros recebe como clock o complemento do anterior, que sobe quando aquele bit cai.

```mermaid
flowchart LR
    C[clock] -->|borda| Q0["q0: alterna"]
    Q0 -->|"not q0 sobe quando q0 cai"| Q1["q1: alterna"]
    Q1 -->|"not q1 sobe quando q1 cai"| Q2["q2: alterna"]
```

Esse é um contador **assíncrono**, também chamado de ripple counter: não há um clock comum.

### Exemplo resolvido

Um flip-flop leva algum tempo, depois da sua borda, para mostrar o valor novo; chame esse tempo de $t$. De 3
para 4 os três bits mudam, um depois do outro:

| Tempo depois da borda | $q_2 q_1 q_0$ | Contagem | O que aconteceu |
|---|---|---|---|
| 0 | 011 | 3 | o clock subiu |
| $t$ | 010 | 2 | $q_0$ caiu, então $q_1$ vê uma borda |
| $2t$ | 000 | 0 | $q_1$ caiu, então $q_2$ vê uma borda |
| $3t$ | 100 | 4 | $q_2$ subiu |

Entre 3 e 4 o contador mostra 2 e 0. Um circuito que leia a contagem no instante errado recebe um número que
nunca foi contado.

### Custo

Com $n$ bits, o último se estabiliza $n t$ depois da borda, então o período do clock não pode ser menor do
que isso:

```math
T_{\text{ripple}} \ge n \, t
```

Num contador síncrono todos os bits mudam $t$ depois da borda, juntos, ao preço de um circuito combinacional
que calcula a próxima contagem. Essa é a regra da maioria dos projetos: um clock para tudo, e portas só entre
um registrador e o seguinte.

## Máquinas de estados finitos

Uma máquina de estados finitos tem um conjunto de estados $S$, um primeiro estado $s_0$, entradas $X$, saídas
$Y$, uma função de transição $\delta: S \times X \to S$, que dá o próximo estado, e uma função de saída. O
estado fica em flip-flops e muda a cada borda do clock; as duas funções são combinacionais. Há dois tipos de
função de saída:

$$
\text{Moore: } y = \lambda(s) \qquad\qquad \text{Mealy: } y = \lambda(s, x)
$$

Uma saída de **Moore** olha só para o estado. Uma saída de **Mealy** olha para o estado e para a entrada.

```mermaid
flowchart LR
    X[entrada] --> D[próximo estado]
    R[registrador de estado] --> D --> R
    R --> O[saída]
    X -. só Mealy .-> O
```

### Exemplo resolvido

Um armário de lanches abre com a batida secreta 1101: em cada tempo do clock há uma batida (1) ou uma pausa
(0). A máquina tem de abrir sempre que os últimos quatro tempos foram 1101, mesmo quando duas aberturas
dividem um tempo.

A pergunta que dá os estados é: os tempos ouvidos até agora podem ser o começo de quanto da batida? De nada,
de `1`, de `11`, de `110` ou de `1101` inteira. Para cada estado e entrada, o próximo estado é o maior começo
de 1101 com que os tempos agora terminam. Depois de `11`, mais um 1 dá `111`, que ainda termina com `11`,
então a máquina fica onde está. Depois de `1101`, um 1 dá `11011`, que termina com `11`.

| Estado | Ouvido | próximo com 0 | próximo com 1 |
|---|---|---|---|
| `nothing` | | `nothing` | `one_knock` |
| `one_knock` | 1 | `nothing` | `two_knocks` |
| `two_knocks` | 11 | `rest` | `two_knocks` |
| `rest` | 110 | `nothing` | `whole_knock` |
| `whole_knock` | 1101 | `nothing` | `two_knocks` |

Como máquina de Moore, a saída é do estado, e só `whole_knock` tem saída 1. Como máquina de Mealy, a saída é
da transição: a que sai de `rest` com um 1. Então nada precisa lembrar que a porta acabou de abrir, e, como
`one_knock` e `whole_knock` têm a mesma linha na tabela, eles viram um estado só. A máquina de Mealy tem
quatro estados, que cabem em dois flip-flops; a de Moore tem cinco e precisa de três.

Os diagramas de estados e as formas de onda das duas estão no
[README do trabalho](../sequential-circuits/README.pt-BR.md#moore-e-mealy).

### O que muda nas saídas

- **Quando.** A saída de Mealy já é 1 durante o último tempo da batida, antes da borda, porque a entrada
  basta para saber. A saída de Moore vira 1 nessa borda, quando o estado muda, e fica por um período inteiro
  do clock.
- **Por quanto tempo.** A saída de Mealy dura enquanto o estado e a entrada disserem isso. Na simulação deste
  repositório a entrada muda meio período antes da borda, então a saída fica em 1 por meio período.
- **Ruído.** Se a entrada vai a 1 e volta entre duas bordas, nenhum flip-flop vê, mas uma saída de Mealy a
  acompanha. Uma saída de Moore não tem como: entre bordas o estado dela não muda.
- **Laços.** Quando a saída de uma máquina de Mealy é a entrada de outra e vice-versa, pode haver um caminho
  que dá a volta só por portas, sem nenhum flip-flop. Uma saída de Moore tem sempre o registrador de estado
  no meio.

Uma escolha comum é manter a forma de Moore para o que sai do circuito e usar Mealy onde um período de clock
conta.

### Em VHDL

Um tipo enumerado dá nome aos estados, e dois processos seguem o diagrama de cima: um é o registrador de
estado, e o outro, a função de transição.

```vhdl
type moore_state is (nothing, one_knock, two_knocks, rest, whole_knock);

when two_knocks => next_state <= two_knocks when knock = '1' else rest;

open_door <= '1' when state = whole_knock else '0';   -- Moore: sem a entrada aqui
```

A ferramenta escolhe quantos flip-flops guardam o estado e que código cada estado recebe. O `case` não tem um
ramo para outros valores, já que o tipo não os tem, e ele dá o próximo estado em todos os ramos. Um processo
combinacional que esquecesse um deles ficaria com o valor antigo ali, que é uma memória que ninguém pediu: um
latch.

## Qualquer padrão

A mesma pergunta, o maior começo do padrão com que os últimos bits terminam, responde cada casa da tabela
para qualquer padrão $p$ de $m$ bits. Com o estado $k$ significando que os primeiros $k$ bits casam:

```math
\delta(k, x) = \max \{\, j \le m : p_1 \dots p_j \text{ é o fim de } p_1 \dots p_k x \,\}
```

A tabela tem $m + 1$ linhas e duas colunas. Ela não depende da entrada que vem depois, então pode ser
calculada antes de o circuito existir: em VHDL, uma função que dá uma constante roda quando o projeto é
elaborado, e o que sobra em hardware é a tabela. A mesma tabela faz uma busca em texto que lê cada caractere
uma vez só, que é o algoritmo de Knuth, Morris e Pratt.

Um registrador de deslocamento com os últimos $m$ bits e um comparador acham o mesmo padrão com $m$
flip-flops. A máquina de estados precisa de $\lceil \log_2 (m + 1) \rceil$, porque lembra só quanto importa, e
não os bits.

### No código

[`pattern_progress.vhd`](../sequential-circuits/state-machines/pattern_progress.vhd) tem `next_count`, que é a
fórmula de cima, e `transition_table`. As duas entidades `sequence_detector` recebem o padrão como um generic.
O testbench delas constrói 62 detectores de cada tipo, um por padrão de um a cinco bits, e os compara com uma
janela dos últimos bits, que é o registrador de deslocamento de cima escrito como uma lista.

## Erros comuns

- **Usar um sinal logo depois de atribuir a ele.** Dentro de um processo, `state <= next_state;` vale quando
  o processo para. As linhas de baixo ainda veem o estado antigo.
- **Ler uma saída de Mealy depois da borda.** O estado já andou, e a saída com ele. Um testbench olha para
  ela antes da borda.
- **Escrever o padrão como se as ocorrências não pudessem se sobrepor.** Voltar ao primeiro estado depois de
  uma ocorrência perde a segunda abertura de 1101101.
- **Usar um sinal decodificado como clock.** No contador assíncrono os clocks são saídas de flip-flops, que
  mudam uma vez por borda. A saída de uma porta pode oscilar antes de se estabilizar, e cada oscilação é uma
  borda. Um `enable` faz o serviço com um clock só.

## Teste-se

1. No registrador de deslocamento, por que importa que os quatro flip-flops dividam um clock?
2. Que contagens um contador assíncrono de 3 bits mostra entre 7 e 0, e por quanto tempo?
3. Desenhe a máquina de Moore e a de Mealy para a batida 111. Quantos estados tem cada uma, e para onde cada
   uma vai depois de uma ocorrência inteira?
4. Mude a linha de `rest` de
   [`knock_detector_mealy.vhd`](../sequential-circuits/state-machines/knock_detector_mealy.vhd) para que um 1
   vá para `nothing`, e rode `./run computer-organization/sequential-circuits test`: para que música a primeira
   asserção falha?

## Referências

- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann/Elsevier, 2007.
  Para flip-flops, projeto síncrono e máquinas de estados, com as descrições delas em VHDL.
- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008. Para processos, atribuição a
  sinais e generics.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005. Para registradores e máquinas
  de estados em VHDL, em português.
- MEALY, George H. A method for synthesizing sequential circuits. The Bell System Technical Journal, v. 34,
  n. 5, 1955. A máquina cuja saída depende da entrada.
- MOORE, Edward F. Gedanken-experiments on sequential machines. In: Automata Studies. Princeton University
  Press, 1956. A máquina cuja saída depende do estado.
- KNUTH, Donald E.; MORRIS, James H.; PRATT, Vaughan R. Fast pattern matching in strings. SIAM Journal on
  Computing, v. 6, n. 2, 1977. A busca que o detector de qualquer padrão usa.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
