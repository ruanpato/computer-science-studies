[English](README.md) · **Português**

# Assembly RISC-V

Oito programas RV32I curtos para o simulador RARS: o mínimo de um vetor, uma troca e uma ordenação por
seleção feita das duas, fatorial e Fibonacci recursivos, multiplicação por deslocamentos e somas, uma
tabuada e o triângulo de Floyd. Eles mostram como se chega a um vetor na memória, como as rotinas chamam
umas às outras pela convenção de chamada, e como a pilha guarda os quadros de uma recursão. Cada execução
pode ser gravada como um traço de memória para o simulador de cache desta área.

| | |
|---|---|
| Área | [Organização de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | assembly RISC-V (RV32I), RARS 1.6 |
| Roda em | `riscv` |

O RV32I é a base que todo processador RISC-V implementa, então os programas não usam nenhuma extensão, nem
a M, de multiplicação; as [versões em C](c-versions/README.pt-BR.md) dos mesmos programas dão a saída com
que comparar, como no [trabalho de MIPS](../mips/README.pt-BR.md).

## O que pede

Um conjunto de exercícios curtos de assembly sobre acesso à memória e rotinas recursivas:

- Rotinas sobre um vetor de palavras: o índice e o valor do menor elemento; a troca de duas posições; e
  uma ordenação que usa só essas duas.
- Fatorial e Fibonacci como rotinas recursivas que seguem a convenção de chamada, cada uma com uma versão
  em C que dá os mesmos resultados.
- Programas curtos com laços: uma multiplicação, uma tabuada e um triângulo de números.
- Todo programa roda no simulador sem a janela dele, com entradas gravadas, contra saídas esperadas.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [lib/array.s](lib/array.s) | `read_values`, `print_array`, `min_index`, `swap` e `selection_sort` |
| [lib/recursion.s](lib/recursion.s) | `factorial` e `fibonacci` recursivos; `fibonacci` conta as suas chamadas em `fib_calls` |
| [lib/arithmetic.s](lib/arithmetic.s) | `multiply`, por deslocamentos e somas |
| [lib/io.s](lib/io.s) | `read_int_between`, que recusa um número fora da faixa, `digit_count` e `print_padded`; os [triângulos de Stirling](../stirling-triangles/README.pt-BR.md) também leem a entrada com ele |
| [programs/](programs/) | um programa por exercício: `minimum`, `swap`, `sort`, `factorial`, `fibonacci`, `multiply`, `times_table`, `triangle` |
| [run-program.sh](run-program.sh) | roda um programa com as rotinas de `lib/`, ou lista os programas |
| [traces.sh](traces.sh) | grava o traço de memória de cada exemplo e a tabela de contagens |
| [demo.sh](demo.sh) | a sessão roteirizada |
| [tests/](tests/) | `cases.txt`, as entradas e as saídas esperadas, `unit_tests.s` e o script que os roda |
| [c-versions/](c-versions/README.pt-BR.md) | os mesmos programas em C, um trabalho à parte |

Cada rotina tem um cabeçalho com os registradores que lê, devolve e muda, e a pilha que usa.

## Como rodar

### Em um contêiner

Na raiz do repositório (veja o [guia de execução](../../docs/running.md) para a primeira configuração):

```sh
./run computer-organization/riscv test             # testes de unidade, cada caso gravado e as contagens
./run computer-organization/riscv run              # lista os programas
./run computer-organization/riscv run sort         # roda um, lendo a entrada do teclado
./run computer-organization/riscv demo             # toca uma sessão roteirizada, sem entrada
./run computer-organization/riscv build            # grava os traços em build/traces/
./run computer-organization/riscv shell            # abre um shell na imagem riscv
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. Um programa pede a entrada na primeira
linha, um inteiro por linha; `printf '5\n' | ./run computer-organization/riscv run factorial` a passa por um
pipe.

### Nativamente

O RARS é um programa Java: instale um Java e baixe o `rars1_6.jar` das
[versões do RARS](https://github.com/TheThirdOne/rars/releases/tag/v1.6). Depois, nesta pasta, liste o
programa primeiro e os quatro arquivos de `lib/` depois dele:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | um Java do gerenciador de pacotes | `java -jar rars1_6.jar nc programs/sort.s lib/arithmetic.s lib/array.s lib/io.s lib/recursion.s` |
| macOS | um Java | o comando do Linux |
| Windows | um Java | o comando do Linux, no PowerShell ou no prompt de comando |

O `nc` deixa de fora a linha de copyright que o RARS imprime primeiro. `java -jar rars1_6.jar`, sem
argumentos, abre a janela dele, onde um programa pode ser rodado passo a passo, com os registradores e a
memória à vista. Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema.

### Exemplo

```text
$ printf '12\n7\n3\n9\n5\n3\n8\n6\n0\n9\n4\n2\n7\n' | ./run computer-organization/riscv run sort
Selection sort. Type how many values (0 to 32), then the values, one per line.
before: 7 3 9 5 3 8 6 0 9 4 2 7
after:  0 2 3 3 4 5 6 7 7 8 9 9

$ printf '13\n' | ./run computer-organization/riscv run factorial
Recursive factorial. Type n (0 to 12).
Expected a number from 0 to 12, got 13.
```

A segunda execução termina com status de saída 1.

## Conceitos

- **Vetores na memória.** O elemento $i$ de um vetor de palavras fica em $\text{base} + 4i$; o código
  calcula $4i$ com `slli` e chega ao elemento com `lw` e `sw`, as únicas instruções que tocam a memória.
- **Ordenação por seleção.** A posição $i$ recebe o menor das posições $i$ a $n - 1$, achado por
  `min_index` e movido por `swap`: $n(n-1)/2$ comparações e no máximo $n - 1$ trocas.
- **A convenção de chamada.** Argumentos em `a0` a `a7`, resultados em `a0` e `a1`; `s0` a `s11` e `sp`
  voltam sem mudança; uma rotina que chama outra salva `ra` no seu quadro na pilha.
- **Recursão.** Cada chamada tem o seu quadro de 16 bytes, então a pilha cresce $16n$ bytes para $n!$. O
  Fibonacci com recursão dupla faz $`2\,\text{fib}(n+1) - 1`$ chamadas, mas guarda só $n - 1$ quadros por vez.
- **Multiplicação no RV32I.** Sem a extensão M, $a \times b$ é a soma de $a \ll k$ sobre os bits $k$ de $b$
  que valem 1, módulo $2^{32}$.

A explicação completa está em [RISC-V: acesso à memória, recursão e a pilha](../notes/riscv-memory-and-recursion.pt-BR.md).
[Conjuntos de instruções](../instruction-sets/README.pt-BR.md) tem uma rotina neste conjunto e em MIPS, lado a lado.

## Testes

`tests/run-tests.sh` roda tudo no RARS, sem a janela dele, e compara com `tests/expected/`:

- `rv32i`: nenhum arquivo usa `mul`, `div`, `rem` nem outra instrução fora do RV32I;
- `unit-tests`: `tests/unit_tests.s` chama cada rotina de `lib/` em casos fixos (produtos que dão a volta,
  $0!$ a $12!$, fib(0) a fib(24) e as suas contagens de chamadas, vetores com valores repetidos e extremos)
  por meio de `call_checked`, que também reprova um grupo quando uma rotina não devolve `s0` a `s11` e `sp`;
- uma verificação por linha de [`tests/cases.txt`](tests/cases.txt), que dá o nome do caso e diz numa
  frase o que ele demonstra: o programa lê `tests/input/<caso>.in`, e a saída dele, com o status de saída
  quando não é 0, tem de ser igual a `tests/expected/<caso>.txt`. As versões em C são conferidas com os
  mesmos arquivos;
- `counts`: a tabela que `traces.sh` tira dos traços dos exemplos.

`sh tests/run-tests.sh --record`, no shell da imagem, escreve de novo os arquivos esperados depois de uma
mudança intencional. Uma falha imprime o diff abaixo do nome da verificação.

## Limitações

- Um número é lido com a chamada de sistema ReadInt, que quer um inteiro por linha; qualquer outra coisa
  faz o RARS parar com um erro de execução, e o programa não imprime mensagem própria.
- `read_int_between` confere os tamanhos e as posições, mas `read_values` e `multiply` aceitam qualquer
  valor de 32 bits, e produtos e somas dão a volta módulo $2^{32}$ sem aviso.
- Os vetores guardam no máximo 32 valores; o fatorial para em 12 e o Fibonacci em 24, onde a versão com
  recursão dupla já leva 150049 chamadas.
- O RARS começa `sp` em `0x7fffeffc`, que não é múltiplo de 16; os quadros mantêm os tamanhos múltiplos de
  16 assim mesmo.
- O traço é de uma execução com uma entrada; as contagens mudam com a entrada.
- O RARS da imagem também tem a extensão M; só a verificação `rv32i` impede os programas de usá-la.

## Além do trabalho

- **Traços de memória para o simulador de cache.** `./run computer-organization/riscv build` escreve
  `build/traces/<programa>.trace`, cada busca de instrução, leitura e escrita da execução de exemplo, no
  formato do `rars-trace` que o [simulador de cache](../cache-simulator/README.pt-BR.md) repete.
- **Ciclos num pipeline.** O [simulador de pipeline](../pipeline-simulator/README.pt-BR.md) roda os oito programas e diz
  para onde vão os ciclos deles: `./run computer-organization/pipeline-simulator run run sort`.
- **Contagem de instruções por programa**, tirada dos traços, com a profundidade da pilha:

  | Programa | Entrada de exemplo | Instruções | Leituras de dados | Escritas de dados | Bytes de pilha |
  |---|---|---:|---:|---:|---:|
  | `factorial` | 5 | 182 | 55 | 10 | 80 |
  | `fibonacci` | 10 | 2782 | 515 | 441 | 144 |
  | `minimum` | seis valores | 191 | 141 | 6 | 0 |
  | `multiply` | 13 e 11 | 179 | 210 | 0 | 0 |
  | `sort` | doze valores | 1078 | 219 | 32 | 16 |
  | `swap` | cinco valores, posições 0 e 4 | 206 | 122 | 7 | 0 |
  | `times_table` | 7 | 1221 | 215 | 60 | 16 |
  | `triangle` | 5 linhas | 762 | 122 | 45 | 16 |

  "Bytes de pilha" é o quanto `sp` desceu abaixo do seu primeiro valor, em quadros de 16 bytes. A contagem
  de instruções dá uma a mais que a da opção `ic` do RARS, já que o traço também tem o último `ecall`.
- **Uma verificação da convenção de chamada.** `call_checked`, nos testes de unidade, pega uma rotina que
  muda um registrador `s` ou `sp` mesmo quando o resultado dela está certo.
- **Uma demonstração roteirizada**, `./run computer-organization/riscv demo`, com concursos de bolo de
  vilarejo, pombos de corrida e uma liga de galinhas, que toca dez execuções, diz o que cada uma mostra e
  para se uma terminar de outro jeito que o esperado. `--no-color` ou `NO_COLOR` desliga as cores.
- **Programas que se explicam.** `multiply` imprime cada soma com o bit de $b$ que a causou, e `fibonacci`
  imprime quantas chamadas levou.

## Referências

- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware
  software interface. 2nd ed. Morgan Kaufmann/Elsevier, 2021.
- RISC-V International. The RISC-V unprivileged ISA, versão 20260120.
- RISC-V International. RISC-V ELF psABI, "RISC-V Calling Conventions".
- RARS 1.6, o RISC-V Assembler and Runtime Simulator.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
