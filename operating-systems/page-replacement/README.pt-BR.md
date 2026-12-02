[English](README.md) · **Português**

# Simulador de substituição de páginas

Um simulador de paginação por demanda: ele reproduz as páginas a que um processo se refere, numa memória com
um número fixo de quadros, e conta as faltas de página com as substituições FIFO, LRU, ótima e do relógio.
Mostra os quadros depois de cada referência, compara a taxa de faltas de todas as políticas para cada número
de quadros, aponta onde mais quadros são mais faltas, e também lê os traços de memória do
[simulador de cache](../../computer-organization/cache-simulator/README.pt-BR.md).

| | |
|---|---|
| Área | [Sistemas operacionais](../README.pt-BR.md) |
| Linguagem e ferramentas | C (C11), GCC, Make, AddressSanitizer, clang-format |
| Roda em | `c-cpp` |

## O que pede

Simular a memória virtual com paginação sobre sequências de referências a páginas:

- sequências lidas de um arquivo, e geradas a partir de uma semente com um modelo de localidade;
- as substituições FIFO, LRU, ótima e do relógio, escolhidas por parâmetro;
- as faltas de página e a taxa de faltas, para cada política e número de quadros;
- o conteúdo dos quadros depois de cada referência, num modo detalhado;
- uma tabela da taxa de faltas contra o número de quadros, para todas as políticas;
- a anomalia de Belady na FIFO, com uma sequência que a mostra.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [references.h](references.h), [references.c](references.c) | lê números de página e traços, e gera sequências com localidade |
| [memory.h](memory.h), [memory.c](memory.c) | a tabela de políticas, o laço da paginação e o conjunto de trabalho |
| [report.h](report.h), [report.c](report.c) | os quadros depois de cada referência, as tabelas e o gráfico |
| [main.c](main.c) | a linha de comando |
| [strings/](strings/) | três sequências de exemplo, cada uma com um comentário sobre o que mostra |
| [tests/](tests/) | testes de unidade, segundas versões dos algoritmos para comparar, e sessões com as saídas esperadas |
| [demo.sh](demo.sh) | a sessão roteirizada do `./run ... demo` |

Os números aleatórios, as cores e a leitura das opções vêm do
[simulador de escalonamento da CPU](../cpu-scheduling/README.pt-BR.md), na pasta ao lado desta.

## Como rodar

### Em container

Na raiz do repositório (veja o [guia de execução](../../docs/running.pt-BR.md) para a primeira configuração):

```sh
./run operating-systems/page-replacement test     # compila, confere o formato, roda os testes de unidade e as sessões
./run operating-systems/page-replacement run run strings/cookbook.txt --policy clock --verbose
./run operating-systems/page-replacement run table strings/belady.txt
./run operating-systems/page-replacement demo     # uma sessão roteirizada, sem entrada
./run operating-systems/page-replacement shell    # um shell onde build/paging roda
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O `./run <pasta> run` inicia `build/paging` e
acrescenta os próprios argumentos, daí os dois `run` acima; os caminhos são relativos a esta pasta.

### Nativo

| Sistema | Requisitos | Compilar e rodar |
|---|---|---|
| Linux | `gcc` e `make`; `clang-format` e `script` (util-linux) para os testes | `make && build/paging help`, e `make test` |
| macOS | as ferramentas de linha de comando do Xcode | `make && build/paging help` |
| Windows | WSL, com os requisitos do Linux | os comandos do Linux |

Os comandos foram conferidos no Linux, dentro do contêiner, e não no macOS nem no Windows. Não se espera que o
`make test` passe no macOS, cujo `script` recebe outras opções.

### Comandos

| Comando | O que faz |
|---|---|
| `run SEQUÊNCIA` | conta as faltas de uma política com um número de quadros |
| `table SEQUÊNCIA` | as faltas e a taxa de faltas de todas as políticas, uma linha para cada número de quadros |
| `plot SEQUÊNCIA` | as mesmas taxas num gráfico |
| `working-set SEQUÊNCIA` | uma memória que guarda as páginas das últimas referências, para janelas de 1, 2, 4 e assim por diante |
| `generate` | escreve uma sequência aleatória na saída padrão |
| `help` | os comandos, as políticas e as opções |

`SEQUÊNCIA` é um arquivo, ou `-` para a entrada padrão.

| Opção | Comandos | Significado | Padrão |
|---|---|---|---|
| `--policy NOME` | `run` | `fifo`, `lru`, `optimal` ou `clock` | `lru` |
| `--frames N` | `run` | o número de quadros, até 1024 | 3 |
| `--verbose` | `run` | o conteúdo dos quadros depois de cada referência, para até 16 quadros | desligado |
| `--min-frames N`, `--max-frames N` | `table`, `plot` | o primeiro e o último número de quadros | 1, e um para cada página até 64 |
| `--step N` | `table`, `plot` | de um número de quadros para o seguinte | o que dá umas 16 linhas |
| `--page-size N` | todos menos `generate` | o arquivo é um traço de acessos à memória, e uma página tem N bytes, uma potência de dois a partir de 16 | desligado |
| `--seed N`, `--count N` | `generate` | a semente e o número de referências | 1, 200 |
| `--pages N`, `--locality N` | `generate` | as páginas do processo, e quantas vizinhas ele usa por vez | 20, 4 |
| `--stay N`, `--strays N` | `generate` | o número médio de referências até ele passar para outras páginas, e a porcentagem de referências a qualquer página | 40, 5 |
| `--no-color` | todos | sem cores; a variável `NO_COLOR` faz o mesmo | cores num terminal |

### Os arquivos

Uma sequência de referências é um arquivo de números de página, de 0 a 999.999.999, separados por espaços,
tabulações ou fins de linha. `#` começa um comentário que vai até o fim da linha. Com `--page-size`, o arquivo
é um traço no
[formato do simulador de cache](../../computer-organization/cache-simulator/traces/README.pt-BR.md): um acesso
por linha, com o tipo, o endereço e o tamanho. O programa divide cada endereço pelo tamanho da página, e um
acesso que passa do fim de uma página se refere às duas. Os dois tipos de arquivo têm até 1.000.000 de
referências.

### Exemplo

```text
$ build/paging run strings/cookbook.txt --policy clock --verbose
References: strings/cookbook.txt, 12 to 5 pages
Policy: clock, or second chance (clock), 3 frames

Reference by reference (' a page used since the hand last passed, > where the hand is)
    #  page    0   1   2
    1     3   >3'  -   -   fault: a free frame
    2     1   >3'  1'  -   fault: a free frame
    3     4   >3'  1'  4'  fault: a free frame
    4     1   >3'  1'  4'  hit
    5     2    2' >1   4   fault: 3 leaves, not used since the hand last passed
    6     1    2' >1'  4   hit
    7     5   >2'  1   5'  fault: 4 leaves, not used since the hand last passed
    8     1   >2'  1'  5'  hit
    9     3    3' >1   5   fault: 2 leaves, not used since the hand last passed
   10     2    3'  2' >5   fault: 1 leaves, not used since the hand last passed
   11     5    3'  2' >5'  hit
   12     2    3'  2' >5'  hit

Page faults
7 of 12 references, a fault rate of 58.33 %
5 at the first use of a page, and 2 to bring back a page that had left
```

## A anomalia de Belady

Mais memória pode ser mais faltas de página. As referências `1 2 3 4 1 2 5 1 2 3 4 5`, em
[strings/belady.txt](strings/belady.txt), mostram isso com a FIFO, e com o relógio também:

```text
$ build/paging table strings/belady.txt
References: strings/belady.txt, 12 to 5 pages

        page faults                              fault rate
frames     fifo       lru   optimal     clock         fifo        lru    optimal      clock
     1       12        12        12        12     100.00 %   100.00 %   100.00 %   100.00 %
     2       12        12         9        12     100.00 %   100.00 %    75.00 %   100.00 %
     3        9        10         7         9      75.00 %    83.33 %    58.33 %    75.00 %
     4       10!        8         6        10!     83.33 %    66.67 %    50.00 %    83.33 %
     5        5         5         5         5      41.67 %    41.67 %    41.67 %    41.67 %

Belady's anomaly: fifo has 9 faults with 3 frames and 10 with 4.
Belady's anomaly: clock has 9 faults with 3 frames and 10 with 4.
With one frame for each of the 5 pages, a page faults only at its first use: 41.67 %.
```

Com quatro quadros, a FIFO acerta as páginas 1 e 2 logo no começo da segunda volta, e por isso elas continuam
sendo as mais antigas: a página 5 toma o lugar da 1, a 1 o da 2, e cada página sai logo antes de ser precisa.
A LRU nunca faz isso, porque o que ela guarda numa memória pequena é sempre uma parte do que guarda numa
maior, e a política ótima também não. O
[texto de conceitos](../notes/page-replacement.pt-BR.md#mais-quadros-mais-faltas-a-anomalia-de-belady)
acompanha as duas memórias passo a passo.

## Conceitos

- **Paginação.** A memória virtual é dividida em páginas, e a física em quadros do mesmo tamanho. Usar uma
  página que não está em nenhum quadro é uma falta de página: o sistema operacional a traz do disco e, se não
  há quadro livre, outra página sai.
- **As políticas.** Quando uma página tem de sair, a FIFO escolhe a que chegou primeiro; a LRU, a que não é
  usada há mais tempo; a ótima, a que tem o próximo uso mais distante, o que só uma simulação pode saber; e o
  relógio dá a volta nos quadros, dá uma segunda chance às páginas usadas desde a última passagem e leva a
  primeira que não foi.
- **Políticas como parâmetros.** O laço da paginação é o mesmo para todas, e cada política é uma linha da
  tabela `policies` do [memory.c](memory.c) com a função que escolhe o quadro, como no
  [simulador de cache](../../computer-organization/cache-simulator/README.pt-BR.md) e no
  [simulador de escalonamento da CPU](../cpu-scheduling/README.pt-BR.md).
- **A taxa de faltas** é o número de faltas dividido pelo número de referências. O primeiro uso de cada página
  é sempre uma falta, então nenhuma política fica abaixo do número de páginas diferentes.
- **Localidade.** Um processo usa algumas páginas por vez e de vez em quando passa para outras. Além do
  tamanho da localidade, mais quadros ajudam pouco. O conjunto de trabalho, as páginas das últimas $\tau$
  referências, acompanha esse tamanho enquanto ele muda.

As escolhas que mudam os números: os quadros são ocupados em ordem enquanto há livres; o relógio liga o bit de
uma página quando a traz, e depois de uma substituição o ponteiro fica no quadro seguinte; e quando a política
ótima encontra várias páginas que não vão mais ser usadas, sai a do quadro de menor número, o que muda o
conteúdo mas não o número de faltas.

A explicação completa, com cada política resolvida à mão, está em
[memória virtual e substituição de páginas](../notes/page-replacement.pt-BR.md).

## Testes

O `tests/run-tests.sh`, que o `make test` roda depois de compilar, confere:

- o formato dos fontes, com o `.clang-format` do repositório;
- os testes de unidade de [tests/unit_tests.c](tests/unit_tests.c), duas vezes, a segunda com AddressSanitizer
  e UndefinedBehaviorSanitizer. Eles têm o livro de receitas resolvido à mão para cada política, com cada
  falta e cada página que sai, a anomalia de Belady e um laço;
- nos mesmos testes de unidade, a comparação com [tests/reference.c](tests/reference.c), que tem as quatro
  políticas com listas simples, a LRU a partir das distâncias entre usos e o conjunto de trabalho a partir da
  definição: eles têm de concordar em 2000 sequências aleatórias para cada número de quadros, e em 1000 para
  cada janela;
- a propriedade da política ótima: nessas sequências ela nunca tem mais faltas do que as outras, e em 500
  curtas ela tem tantas quanto a melhor de todas as escolhas possíveis de páginas, encontrada tentando todas;
- outras propriedades: mais quadros nunca são mais faltas na LRU e na ótima, e com um quadro ou com um para
  cada página todas as políticas são iguais;
- sessões da linha de comando, entre elas as erradas, cuja saída é comparada com `tests/expected/`; cada uma
  diz numa frase o que mostra;
- a demonstração, que tem de tocar até o fim.

```sh
./run operating-systems/page-replacement test
```

Uma sessão que falha imprime a diferença entre a saída esperada e a que veio. `sh tests/run-tests.sh --record`
escreve os arquivos esperados de novo depois de uma mudança intencional.

## Limitações

- Há um processo, e os quadros são só dele: processos não disputam a memória.
- Leituras e escritas são iguais, então não há página suja para escrever de volta no disco, e nenhuma política
  prefere uma limpa.
- Ele conta faltas, e não tempo: o custo de uma falta, o disco e a tradução de endereços (a tabela de páginas,
  a TLB) não são simulados.
- A LRU é exata. Um sistema de verdade a aproxima, como faz o relógio.
- A página que sai é encontrada olhando todos os quadros, o que é lento com centenas de quadros e um milhão de
  referências.
- Num traço, instruções e dados dividem os mesmos quadros.
- O modelo de localidade é simples: as localidades têm um só tamanho e são sequências de páginas vizinhas.
- `table` e `plot` só procuram a anomalia de Belady entre as linhas que mostram; `--step 1` mostra todas.

## Além do enunciado

- Um gráfico da taxa de faltas contra o número de quadros, no terminal:
  `build/paging generate --seed 88 --count 2000 --pages 60 | build/paging plot - --min-frames 2 --max-frames 16 --step 1`.
- O conjunto de trabalho de Denning, ao lado da LRU com o mesmo tanto de quadros:
  `build/paging working-set strings/karaoke.txt`.
- Os traços do simulador de cache como referências a páginas, como uma matriz lida por colunas:
  `build/paging table ../../computer-organization/cache-simulator/traces/matrix-columns.trace --page-size 256`.
- O motivo por que cada página sai, e os bits e o ponteiro do relógio, no modo detalhado.
- Cada caso da anomalia de Belady numa tabela é marcado e explicado.

## Referências

- SILBERSCHATZ, A.; GALVIN, P. B.; GAGNE, G. Fundamentos de sistemas operacionais. 8. ed. LTC, 2010.
- TANENBAUM, A. S. Sistemas operacionais modernos. 3. ed. Prentice-Hall do Brasil, 2010.
- BELADY, L. A. A study of replacement algorithms for a virtual-storage computer. IBM Systems Journal, 5(2),
  78–101, 1966.
- BELADY, L. A.; NELSON, R. A.; SHEDLER, G. S. An anomaly in space-time characteristics of certain programs
  running in a paging machine. Communications of the ACM, 12(6), 349–353, 1969.
- MATTSON, R. L.; GECSEI, J.; SLUTZ, D. R.; TRAIGER, I. L. Evaluation techniques for storage hierarchies. IBM
  Systems Journal, 9(2), 78–117, 1970.
- DENNING, P. J. The working set model for program behavior. Communications of the ACM, 11(5), 323–333, 1968.

Onde e quando cada entrada foi conferida está nas
[referências de sistemas operacionais](../../docs/references/operating-systems.md).
