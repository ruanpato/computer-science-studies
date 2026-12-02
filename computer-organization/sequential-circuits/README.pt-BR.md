[English](README.md) · **Português**

# Circuitos sequenciais e máquinas de estados

Um somador de 6 bits para números negativos, um registrador de deslocamento, um contador cujos flip-flops dão
clock uns aos outros, e um armário de lanches que abre com uma batida secreta, escrito duas vezes: como máquina
de Moore e como máquina de Mealy. Cada projeto está em VHDL, com um testbench que se confere, e um script
desenha as formas de onda no terminal, onde a diferença entre as duas máquinas aparece.

| | |
|---|---|
| Área | [Organização de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | VHDL-2008 (`std_logic`), GHDL; shell POSIX e awk para os desenhos |
| Roda em | `vhdl` |

## O que pede

Dois exercícios de circuitos e um par de máquinas de estados:

- um somador de dois números de 6 bits em complemento de dois, feito de um módulo que soma um bit, usado seis
  vezes;
- dois registradores feitos de flip-flops D: um registrador de deslocamento de 4 bits, cujos flip-flops dividem
  um clock, e um contador assíncrono de 3 bits, com clear, cujos flip-flops não dividem;
- um comportamento escrito como máquina de Moore e como máquina de Mealy. Aqui ele é um detector dos tempos
  1101 numa sequência de batidas (1) e pausas (0), em que duas aberturas podem dividir tempos;
- um testbench para cada projeto, com uma asserção sobre cada saída.

## Conteúdo

Cada arquivo tem uma entidade ou um pacote e leva o nome dele.

### signed-adder

| Entidade | Portas | O que faz |
|---|---|---|
| `full_adder` | entrada `x`, `y`, `carry_in`; saída `sum`, `carry_out` | soma um bit de cada operando e o vai-um da direita |
| `signed_adder` | generic `width` (6); entrada `x`, `y`, `carry_in`; saída `sum`, `carry_out`, `overflow` | um `full_adder` por bit, cada um com o vai-um do anterior; `overflow` é 1 quando a soma verdadeira não cabe |

### registers

| Entidade | Portas | O que faz |
|---|---|---|
| `d_flip_flop` | generic `delay` (0 ns); entrada `clock`, `clear`, `enable`, `d`; saída `q` | guarda `d` na borda de subida quando `enable` é 1; o `clear` é assíncrono |
| `shift_register` | generic `width` (4); entrada `clock`, `clear`, `enable`, `serial_in`; saída `q` | uma cadeia de `d_flip_flop` com um clock: o bit entra no topo e sai em `q(0)` |
| `ripple_counter` | generics `width` (3), `delay` (0 ns); entrada `clock`, `clear`; saída `count` | cada `d_flip_flop` guarda o seu complemento, e o clock dele é a queda do anterior |

### state-machines

| Entidade ou pacote | Portas | O que faz |
|---|---|---|
| `knock_states` | | os nomes dos estados das duas máquinas abaixo |
| `knock_detector_moore`, `knock_detector_mealy` | entrada `clock`, `clear`, `knock`; saída `open_door` | abrem o armário com 1101, escritas estado por estado |
| `pattern_progress` | | a tabela de transições de um detector, calculada a partir do padrão dele |
| `sequence_detector_moore`, `sequence_detector_mealy` | generic `pattern` (1101); entrada `clock`, `clear`, `input_bit`; saída `found` | as mesmas duas máquinas para qualquer padrão de bits |

### O resto

| Arquivo | O que é |
|---|---|
| `*_tb.vhd` | o testbench do projeto que lhe dá nome, ao lado dele |
| [players/](players/) | entidades que rodam um projeto com a entrada da linha de comando, para o `show.sh` |
| [show.sh](show.sh), [waveform](waveform) | simulam um player e desenham os sinais dele |
| [test.sh](test.sh), [expected/](expected/) | os testes e o que o `show.sh` tem de imprimir |

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run computer-organization/sequential-circuits test                # analisa, sintetiza, roda os testbenches
./run computer-organization/sequential-circuits demo                # uma sessão roteirizada, sem entrada
./run computer-organization/sequential-circuits run knock 110^1101  # os seus tempos, nas duas máquinas
./run computer-organization/sequential-circuits run shift 10110000  # os seus bits, no registrador de deslocamento
./run computer-organization/sequential-circuits run counter         # o contador, com 2 ns por flip-flop
./run computer-organization/sequential-circuits run add 20 -7       # dois números de -32 a 31
./run computer-organization/sequential-circuits shell               # abre um shell na mesma imagem
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Nos tempos, `1` é uma batida, `0` uma pausa e
`^` uma batida que para antes da borda do clock.

### Nativo

Nesta pasta, com o GHDL instalado:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | `ghdl` do gerenciador de pacotes, awk, e o `vcd-table` de `containers/vhdl/` no `PATH` | `sh test.sh`, `sh show.sh knock 1101` |
| macOS | GHDL da página de versões dele, e o mesmo `vcd-table` | `sh test.sh`, `sh show.sh knock 1101` |
| Windows | WSL, com os requisitos do Linux | `sh test.sh`, `sh show.sh knock 1101` |

Os comandos foram conferidos dentro do container, e não de forma nativa em nenhum sistema.

### Exemplo

```text
$ ./run computer-organization/sequential-circuits run counter

clock  ____/~~~\___/~~~\___/~~~\___/~~~\___/~~~\___/~~~\___/~~~\___/~~~\___/~~~\
clear  ~~\______________________________________________________________________
q0     x\___/~~~~~~~\_______/~~~~~~~\_______/~~~~~~~\_______/~~~~~~~\_______/~~~
q1     x\____________/~~~~~~~~~~~~~~~\_______________/~~~~~~~~~~~~~~~\__________
q2     x\_____________________________/~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~~\_________
```

Uma coluna são 2 ns: `_` é 0, `~` é 1, `/` e `\` são as bordas, e `x` é um flip-flop antes do primeiro clear.
`q0` muda uma coluna depois do clock, `q1` uma coluna depois de `q0` cair, e `q2` uma depois de `q1`.

`run knock` e `run shift` desenham os deles do mesmo jeito. Os três também gravam `build/<nome>_player.vcd` e
`build/<nome>_player.ghw`; o segundo, aberto no GTKWave, tem também os estados das máquinas pelo nome.

## Moore e Mealy

A máquina de Moore tem a saída dentro do estado: só `whole_knock` abre a porta.

```mermaid
stateDiagram-v2
    direction LR
    state "nothing / 0" as n
    state "one_knock / 0" as a
    state "two_knocks / 0" as b
    state "rest / 0" as r
    state "whole_knock / 1" as w
    [*] --> n
    n --> n: 0
    n --> a: 1
    a --> n: 0
    a --> b: 1
    b --> b: 1
    b --> r: 0
    r --> n: 0
    r --> w: 1
    w --> n: 0
    w --> b: 1
```

A máquina de Mealy tem a saída na transição, escrita `entrada / saída`: a que sai de `rest` com uma batida abre
a porta. `whole_knock` não é preciso, já que depois da abertura a última batida vale tanto quanto `one_knock`.

```mermaid
stateDiagram-v2
    direction LR
    [*] --> nothing
    nothing --> nothing: 0 / 0
    nothing --> one_knock: 1 / 0
    one_knock --> nothing: 0 / 0
    one_knock --> two_knocks: 1 / 0
    two_knocks --> two_knocks: 1 / 0
    two_knocks --> rest: 0 / 0
    rest --> nothing: 0 / 0
    rest --> one_knock: 1 / 1
```

Os mesmos sete tempos, 1101101, nas duas. Eles têm duas aberturas, que dividem a batida do tempo 4:

```text
$ ./run computer-organization/sequential-circuits run knock 1101101
beat  knock  Mealy state  opens now  Moore state after the edge  open
   1  1      nothing      no         one_knock                   no
   2  1      one_knock    no         two_knocks                  no
   3  0      two_knocks   no         rest                        no
   4  1      rest         yes        whole_knock                 yes
   5  1      one_knock    no         two_knocks                  no
   6  0      two_knocks   no         rest                        no
   7  1      rest         yes        whole_knock                 yes

clock       ___/~~\__/~~\__/~~\__/~~\__/~~\__/~~\__/~~\
clear       ~\_________________________________________
knock       ~~~~~~~~~~~~\_____/~~~~~~~~~~~\_____/~~~~~~
mealy_open  __________________/~~\______________/~~\___
moore_open  _____________________/~~~~~\___________/~~~
```

- **Mealy responde primeiro.** `mealy_open` sobe junto com o quarto tempo, porque o estado `rest` e a entrada 1
  bastam para saber. `moore_open` sobe na borda do clock, 6 ns depois, quando o estado vira `whole_knock`.
- **Moore dura um período inteiro.** `moore_open` fica pelos 12 ns entre duas bordas. `mealy_open` termina na
  borda, quando o estado sai de `rest`.

E uma batida que para antes da borda, no tempo 4:

```text
$ ./run computer-organization/sequential-circuits run knock 110^01101
clock       ___/~~\__/~~\__/~~\__/~~\__/~~\__/~~\__/~~\__/~~\__/~~\
clear       ~\_____________________________________________________
knock       ~~~~~~~~~~~~\_____/~\_________/~~~~~~~~~~~\_____/~~~~~~
mealy_open  __________________/~\___________________________/~~\___
moore_open  ___________________________________________________/~~~
```

- **Mealy acompanha a entrada.** A porta da máquina de Mealy fica aberta pelos 4 ns da batida tímida, embora
  nenhuma borda a tenha visto e a máquina volte a `nothing`. O que abre com um nível deve vir da máquina de
  Moore; o que é lido na próxima borda do clock, dentro do mesmo circuito, pode vir de qualquer uma.

## Conceitos

- **Complemento de dois.** Em seis bits o bit mais alto pesa $-32$, então a faixa é de $-32$ a $31$, e um
  somador só serve a números com e sem sinal. A soma não cabe exatamente quando o vai-um que entra no bit mais
  alto difere do que sai dele: $\text{overflow} = c_6 \oplus c_5$.
- **Síncrono e assíncrono.** Os flip-flops do registrador de deslocamento olham para as suas entradas na mesma
  borda, então cada um pega o valor antigo do vizinho. No contador o vai-um anda de clock em clock: com $t$ por
  flip-flop, $n$ bits se estabilizam depois de $n t$, e de 3 para 4 a contagem passa por 2 e 0.
- **Máquinas de estados.** O estado é quanto do padrão os últimos tempos casam. Uma saída de Moore é uma função
  do estado, $\lambda(s)$, e uma de Mealy, do estado e da entrada, $\lambda(s, x)$.
- **Qualquer padrão.** De $k$ bits casados e um bit novo $x$, o próximo estado é o maior começo do padrão que
  termina $p_1 \dots p_k x$. O `pattern_progress` calcula essa tabela uma vez, quando o projeto é elaborado.

A explicação completa está em
[circuitos sequenciais e máquinas de estados](../notes/sequential-circuits.pt-BR.md), e o somador está em
[circuitos combinacionais](../notes/combinational-circuits.pt-BR.md).

## Testes

`test.sh` analisa todos os arquivos como VHDL-2008, com cada aviso tratado como erro, e depois:

- **sintetiza cada projeto** com `ghdl --synth`, que falha no que não tem hardware correspondente, como um latch
  deixado por um `case` incompleto;
- **roda os testbenches**, que param na primeira asserção que falha e dizem a entrada que a causou:

| Testbench | O que percorre | Com o que compara |
|---|---|---|
| `signed_adder_tb` | os 4096 pares de números de 6 bits, com e sem vai-um de entrada | somas inteiras, para `sum`, `carry_out` e `overflow` |
| `d_flip_flop_tb` | bordas, `enable` e `clear` em 11 situações | o valor que cada uma tem de deixar |
| `shift_register_tb` | as 256 sequências de oito bits, com uma borda desabilitada no meio | os últimos quatro bits enviados |
| `ripple_counter_tb` | 20 bordas, o passo de 3 para 4 visto a cada 2 ns, um clear a partir de 7 | a contagem, incluídas as de passagem |
| `knock_detector_tb` | as 1024 sequências de dez tempos, uma batida tímida, um clear no meio | uma janela com os últimos quatro tempos, antes e depois de cada borda |
| `sequence_detector_tb` | 600 bits enviados a 62 detectores de cada tipo, um por padrão de um a cinco bits | uma janela com os últimos bits; para 1101, também as máquinas escritas estado por estado |

- **compara o que o `show.sh` imprime** com `expected/`, incluídas as entradas recusadas, e toca a demo.

```sh
./run computer-organization/sequential-circuits test
```

`sh test.sh --record`, no shell da imagem, grava de novo os arquivos esperados depois de uma mudança
intencional.

## Limitações

- O único atraso é o dos flip-flops, no contador. As portas não têm nenhum, então a simulação não mostra o
  vai-um atravessando o somador.
- O `clear` termina sem esperar o clock. Um circuito real o soltaria longe de uma borda, por flip-flops
  próprios, e faria o mesmo com uma batida que viesse de um botão.
- A síntese para numa netlist: nenhum projeto foi posto numa placa FPGA, e nenhuma frequência de clock foi
  medida.
- Um detector trata uma entrada que não é 0 nem 1 como 0, então um valor desconhecido não se espalha na
  simulação.
- O `waveform` desenha só sinais de um bit, dois nanossegundos por coluna, e uma sequência longa faz uma linha
  longa.

## Além do enunciado

- Detectores para qualquer padrão, cujas transições são calculadas a partir de um generic:
  `sequence_detector_moore` e `sequence_detector_mealy`, conferidos em 62 padrões.
- Formas de onda desenhadas no terminal, com a sua própria entrada, e batidas que param entre duas bordas:
  `./run computer-organization/sequential-circuits run knock 110^1101`.
- As contagens de passagem do contador assíncrono, com um atraso por flip-flop, conferidas por asserções no
  testbench dele: `./run computer-organization/sequential-circuits run counter`.
- A síntese como teste, para todos os projetos.
- Larguras como generics: `signed_adder`, `shift_register` e `ripple_counter` funcionam com qualquer número de
  bits. A [CPU de acumulador](../accumulator-cpu/README.pt-BR.md) é construída com eles: os registradores dela são feitos de
  `d_flip_flop`, a ULA soma com um `signed_adder` de 16 bits, a fonte aleatória é um `shift_register` de 16 bits, e a
  unidade de controle é uma máquina de estados com saídas de Moore e de Mealy.

## Referências

- HARRIS, David M.; HARRIS, Sarah L. Digital design and computer architecture. Morgan Kaufmann/Elsevier, 2007.
- ASHENDEN, Peter J. The student's guide to VHDL. 2nd ed. Morgan Kaufmann, 2008.
- D'AMORE, Roberto. VHDL: descrição e síntese de circuitos digitais. LTC, 2005.
- KNUTH, Donald E.; MORRIS, James H.; PRATT, Vaughan R. Fast pattern matching in strings. SIAM Journal on
  Computing, v. 6, n. 2, 1977.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
