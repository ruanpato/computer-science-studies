[English](README.md) · **Português**

# Triângulos de números de Stirling

Programas que imprimem os triângulos dos números de Stirling de primeiro e de segundo tipo, em assembly RISC-V
para o simulador RARS e em C. Os números são inteiros de 64 bits sem sinal, calculados por uma recursão que
guarda os seus quadros na pilha, pela mesma recursão com os resultados lembrados, e por laços. Para a mesma
entrada, o assembly e o C imprimem os mesmos bytes.

| | |
|---|---|
| Área | [Organização de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | assembly RISC-V (RV32IM), RARS 1.6; C11 na [outra versão](c-version/README.pt-BR.md) |
| Roda em | `riscv`; a versão em C, em `c-cpp` |

Os programas usam a extensão M, por `mul`, `mulhu`, `divu` e `remu`; o compilador deste repositório também gera
código para RV32IM ([back end](../../compilers/back-end/README.pt-BR.md)), e
[um dos trabalhos dele](../../compilers/tatu-language/README.pt-BR.md#compilado-e-escrito-à-mão) mede os números de
Stirling compilados contra `lib/words.s`.

## O que pede

Os dois tipos contam maneiras de separar $n$ coisas diferentes em $k$ grupos, nenhum deles vazio:

- $S(n, k)$, o segundo tipo, quando os grupos são simples: cinco meias sem par em duas gavetas iguais, 15
  maneiras;
- $c(n, k)$, o primeiro tipo sem sinal, quando cada grupo é um ciclo: cinco capivaras em duas mesas redondas, 50
  maneiras.

Cada número vem de dois da linha de cima. Para $n \ge 1$ e $k \ge 1$,

```math
S(n, k) = k\,S(n-1, k) + S(n-1, k-1), \qquad c(n, k) = (n-1)\,c(n-1, k) + c(n-1, k-1),
```

com $S(0, 0) = c(0, 0) = 1$ e 0 sempre que só um entre $n$ e $k$ é 0. O trabalho pede:

- os dois triângulos em C, por recursão e por laços;
- os dois triângulos em assembly RISC-V, com rotinas recursivas que seguem a convenção de chamada e guardam na
  pilha o que precisam depois de uma chamada;
- resultados de 64 bits sem sinal, e uma entrada que é conferida antes de ser usada;
- o mesmo texto nos dois programas, e um script que os roda e compara os dois em vários tamanhos.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [lib/recursive.s](lib/recursive.s) | `stirling1` e `stirling2`, as recorrências em 64 bits, e a contagem de chamadas |
| [lib/table.s](lib/table.s) | a tabela de um triângulo, `stirling_memo`, `fill_iterative` e `fill_triangle`, que escolhe o método |
| [lib/wide.s](lib/wide.s) | números de 64 bits em pares de registradores: `mul_add` e `format_grouped` |
| [lib/words.s](lib/words.s) | `stirling1_word` e `stirling2_word`, as mesmas recorrências em 32 bits e nada mais |
| [lib/output.s](lib/output.s) | `print_triangle`, com as colunas alinhadas |
| [programs/](programs/) | `triangle`, que pede o tipo, o método e as linhas; `words`, que imprime só os valores |
| [run-program.sh](run-program.sh) | roda um programa com as rotinas de `lib/` |
| [traces.sh](traces.sh) | grava os traços de memória e a tabela de contagens |
| [compare.sh](compare.sh) | roda os programas em C e em assembly e os compara linha a linha |
| [demo.sh](demo.sh) | a sessão roteirizada |
| [tests/](tests/) | `cases.txt`, as entradas e as saídas esperadas, as linhas publicadas, `unit_tests.s` e os scripts |
| [c-version/](c-version/README.pt-BR.md) | os mesmos programas em C, um trabalho à parte |

Os números da entrada são lidos e conferidos por `read_int_between`, dos
[exercícios de assembly RISC-V](../riscv/README.pt-BR.md) ([lib/io.s](../riscv/lib/io.s)).

## Como rodar

### Em um contêiner

Na raiz do repositório (veja o [guia de execução](../../docs/running.md) para a primeira configuração):

```sh
./run computer-organization/stirling-triangles test         # testes de unidade, cada caso gravado e as contagens
./run computer-organization/stirling-triangles run          # o triângulo, lendo a entrada do teclado
./run computer-organization/stirling-triangles run words    # só os valores, um por linha
./run computer-organization/stirling-triangles demo         # toca uma sessão roteirizada, sem entrada
./run computer-organization/stirling-triangles shell        # abre um shell na imagem riscv
sh computer-organization/stirling-triangles/compare.sh      # o C e o assembly, comparados linha a linha
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos; o `compare.sh` precisa de um shell POSIX, como
o Git Bash ou o WSL. A entrada tem um inteiro por linha: o tipo, o método e as linhas para `triangle`, o tipo e
as linhas para `words`.

### Nativamente

O RARS é um programa Java: instale um Java e baixe o `rars1_6.jar` das
[versões do RARS](https://github.com/TheThirdOne/rars/releases/tag/v1.6). Depois, nesta pasta, liste o programa
primeiro e as rotinas depois dele:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | um Java do gerenciador de pacotes | `java -jar rars1_6.jar nc programs/triangle.s lib/output.s lib/recursive.s lib/table.s lib/wide.s lib/words.s ../riscv/lib/io.s` |
| macOS | um Java | o comando do Linux |
| Windows | um Java | o comando do Linux, no PowerShell ou no prompt de comando |

O `nc` deixa de fora a linha de copyright que o RARS imprime primeiro. Os comandos foram conferidos dentro do
contêiner, e não nativamente em nenhum sistema.

### Na janela do RARS

`java -jar rars1_6.jar`, sem argumentos, abre a janela, onde um programa roda passo a passo, com os
registradores e a pilha à vista. Abra o programa e os seis arquivos do comando acima, marque *Settings →
Assemble all files currently open* e *Initialize Program Counter to global 'main' if defined*, e monte com o
programa na frente. Os nomes das opções foram lidos no jar; a janela não foi aberta para este trabalho.

O [Ripes](https://github.com/mortbopet/Ripes) desenha o caminho de dados do processador, mas a
[lista de chamadas de sistema](https://github.com/mortbopet/Ripes/blob/master/docs/ecalls.md) da versão 2.0
dele não tem nenhuma que leia um inteiro, então os programas não rodam lá como estão. As rotinas de `lib/` usam
só chamadas dessa lista: 1, 4 e 11. Os programas não foram rodados no Ripes.

### Exemplo

```text
$ printf '1\n2\n6\n' | ./run computer-organization/stirling-triangles run
Kind: 1 (first) or 2 (second)
Method: 1 (recursive), 2 (memoised) or 3 (iterative)
Rows: 1 to 21

Stirling numbers of the first kind, memoised: row n holds k = 1 to n
 1 |   1
 2 |   1   1
 3 |   2   3   1
 4 |   6  11   6  1
 5 |  24  50  35 10  1
 6 | 120 274 225 85 15 1
Recursive calls: 51

$ printf '1\n3\n22\n' | ./run computer-organization/stirling-triangles run
Kind: 1 (first) or 2 (second)
Method: 1 (recursive), 2 (memoised) or 3 (iterative)
Rows: 1 to 21
Expected a number from 1 to 21, got 22.
```

A segunda execução termina com status de saída 1.

## Conceitos

- **Recursão na pilha.** `stirling1` e `stirling2` chamam a si mesmas duas vezes. Entre as chamadas, $n - 1$,
  $k$ e o primeiro resultado esperam em registradores `s`, cujos valores antigos estão no quadro da chamada. Um
  valor leva $2\binom{n}{k} - 1$ chamadas, mas há no máximo $n - 1$ quadros na pilha por vez.
- **Memoização.** Um triângulo de $N$ linhas tem $N(N+1)/2$ valores. Com uma tabela, cada um é calculado uma
  vez, e o triângulo inteiro leva $N(3N-1)/2$ chamadas em vez de $2^{N+2} - 4 - 2N - N(N+1)/2$.
- **64 bits em dois registradores.** A palavra baixa fica no registrador de número menor do par. O produto usa
  `mul` e `mulhu`, e o vai-um de uma soma se acha com `sltu`.
- **O texto decimal de um número de 64 bits.** Cada dígito é o resto de uma divisão por 10, feita em três
  pedaços que cabem nos 32 bits do `divu`.

A explicação completa está em
[Números de Stirling: recursão e inteiros de 64 bits](../notes/stirling-recursion-and-wide-integers.pt-BR.md),
depois de [RISC-V: acesso à memória, recursão e a pilha](../notes/riscv-memory-and-recursion.pt-BR.md).

## Testes

`tests/run-tests.sh` roda tudo no RARS, sem a janela dele, e compara com `tests/expected/`:

- `unit-tests`: `tests/unit_tests.s` chama as rotinas de `lib/` em casos fixos: produtos e somas com vai-um,
  textos de 0 a $2^{64} - 1$, as linhas 0 a 6 dos dois tipos, o número de chamadas contra as duas fórmulas, e as
  tabelas dos três métodos, até 21 e 26 linhas. Toda chamada passa por `call_checked`, que também reprova um
  grupo quando uma rotina não devolve `s0` a `s11` e `sp`;
- uma verificação por linha de [`tests/cases.txt`](tests/cases.txt), que dá o nome do caso e diz numa frase o
  que ele demonstra: o programa lê `tests/input/<caso>.in`, e a saída dele, com o status de saída quando não é
  0, tem de ser igual a `tests/expected/<caso>.txt`. Os programas em C são conferidos com os mesmos arquivos;
- `known-rows`: as seis primeiras linhas que cada programa e método imprimiu são as publicadas, em
  [`tests/known-rows.txt`](tests/known-rows.txt);
- `methods`: os três métodos imprimem os mesmos números;
- `counts`: a tabela que `traces.sh` tira dos traços de memória.

O `compare.sh` roda os testes dos programas em C e estes, cada um no seu contêiner, e depois compara o que os
dois acabaram de imprimir em cada caso. Ele termina com uma linha como
`20 cases print the same 461 lines, 0 differ.`, ou com as diferenças e o status de saída 1.

`sh tests/run-tests.sh --record`, no shell da imagem, escreve de novo os arquivos esperados depois de uma
mudança intencional. Uma falha imprime o diff abaixo do nome da verificação.

## Limitações

- Os triângulos param em 21 linhas do primeiro tipo e 26 do segundo, as últimas que cabem em 64 bits sem sinal.
  A recursão simples para em 16 linhas, que levam 261972 chamadas. As linhas seguintes estão em
  [matemática discreta](../../mathematics-for-computing/discrete-mathematics/README.pt-BR.md), em Python, com as formas fechadas.
- `words` para em 13 e 15 linhas, as últimas que cabem numa palavra com sinal.
- Um número é lido com a chamada de sistema ReadInt, que quer um inteiro por linha; qualquer outra coisa faz o
  RARS parar com um erro de execução, e o programa não imprime mensagem própria.
- O primeiro tipo é impresso sem sinal; $(-1)^{n-k}$ dá o sinal da outra definição.
- `fill_triangle` espera uma tabela de zeros, como ela está quando um programa começa. Um programa que a enche
  duas vezes tem de limpá-la entre uma e outra, como fazem os testes de unidade.
- O RARS começa `sp` em `0x7fffeffc`, que não é múltiplo de 16; os quadros mantêm os tamanhos múltiplos de 16
  assim mesmo.
- Triângulos largos têm linhas longas: a última das 26 linhas do segundo tipo tem 480 caracteres.
- O `compare.sh` roda no host, porque nenhuma imagem tem um compilador C e o RARS juntos; em um contêiner, cada
  versão é comparada com os mesmos arquivos esperados.

## Além do enunciado

- **Uma versão memoizada e uma com laços, também em assembly.** Peça a `triangle` o método 2 ou 3: os números
  são os mesmos, e a última linha diz quantas chamadas levou.
- **Instruções e pilha por tamanho.** `traces.sh`, que os testes e a demonstração rodam, tira esta tabela dos
  traços de memória. As instruções incluem a leitura da entrada e a impressão:

  | Programa | Linhas | Instruções | Leituras de dados | Escritas de dados | Bytes de pilha | Chamadas |
  |---|---:|---:|---:|---:|---:|---:|
  | `triangle`, recursivo | 4 | 2322 | 394 | 184 | 128 | 42 |
  | `triangle`, recursivo | 8 | 30816 | 3750 | 3521 | 256 | 968 |
  | `triangle`, recursivo | 12 | 455278 | 57604 | 57363 | 384 | 16278 |
  | `triangle`, memoizado | 4 | 2120 | 401 | 180 | 128 | 22 |
  | `triangle`, memoizado | 8 | 8972 | 1173 | 861 | 256 | 92 |
  | `triangle`, memoizado | 12 | 22544 | 2619 | 2159 | 384 | 210 |
  | `triangle`, iterativo | 4 | 1398 | 314 | 65 | 32 | 0 |
  | `triangle`, iterativo | 8 | 5182 | 598 | 226 | 32 | 0 |
  | `triangle`, iterativo | 12 | 13286 | 1140 | 588 | 32 | 0 |
  | `words` | 4 | 619 | 64 | 64 | 48 | não conta |
  | `words` | 8 | 12939 | 1864 | 1864 | 112 | não conta |
  | `words` | 12 | 215867 | 32400 | 32400 | 176 | não conta |

  Todas são do segundo tipo. "Bytes de pilha" é o quanto `sp` desceu abaixo do seu primeiro valor, em quadros de
  16 bytes: $32(N-1)$ na recursão em 64 bits, e mais 32 de `fill_triangle`; $16(N-1)$ em `words`.
- **Traços de memória para o simulador de cache.** Os traços ficam em `build/traces/`, no formato que o
  [simulador de cache](../cache-simulator/README.pt-BR.md) repete:
  `./run computer-organization/cache-simulator run run ../stirling-triangles/build/traces/words-second-8.trace`.
- **Ciclos num pipeline.** O [simulador de pipeline](../pipeline-simulator/README.pt-BR.md) roda `words` e `triangle`, e
  ao lado deles os mesmos números compilados de Tatu: `./run computer-organization/pipeline-simulator run forwarding stirling-words tatu-stirling-second`.
- **Uma forma para comparar com um compilador.** `words` tem só a recursão: inteiros de 32 bits, 27 instruções
  por rotina, sem contagem de chamadas, e um valor por linha. Um programa em qualquer linguagem que imprima um
  número por linha pode ser comparado com ele: a saída, com `tests/expected/words.first.txt` e
  `words.second.txt` (8 linhas do triângulo), e o custo, com os traços `words-<tipo>-<linhas>.trace`, de 4, 8 e
  12 linhas.
- **Vírgulas.** Os números, de até 20 dígitos, são impressos em grupos de três dígitos, com a vírgula do
  inglês.
- **Uma demonstração roteirizada**, `./run computer-organization/stirling-triangles demo`, com meias sem par e
  capivaras. Ela para se um passo terminar de outro jeito que o esperado. `--no-color` ou `NO_COLOR` desliga as
  cores.

## Referências

- GRAHAM, Ronald L.; KNUTH, Donald E.; PATASHNIK, Oren. Concrete mathematics: a foundation for computer
  science. 2nd ed. Reading: Addison-Wesley, 1994.
- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware
  software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021.
- RISC-V International. The RISC-V unprivileged ISA, versão 20260120.
- RISC-V International. RISC-V ELF psABI, "RISC-V Calling Conventions".
- RARS 1.6, o RISC-V Assembler and Runtime Simulator.
- OEIS Foundation. The On-Line Encyclopedia of Integer Sequences, A132393 e A008277.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
