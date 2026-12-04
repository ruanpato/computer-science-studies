[English](README.md) · **Português**

# Organização de computadores

Circuitos combinacionais e sequenciais em portas e em VHDL, programas em assembly MIPS e RISC-V, e simuladores de uma
cache e de um pipeline:
dois decodificadores, de ASCII para braille e de quatro bits para um display de sete segmentos, levados da tabela
verdade a um circuito do Logisim Evolution e a VHDL;
conversores de código entre binário e código Gray, somadores, registradores, máquinas de estados e um
processador com acumulador que roda um jogo, simulados com o GHDL; um laço sobre dois vetores, um menu, um som
MIDI e um jogo de campo minado, rodados no simulador MARS, com versões em C de dois deles; exercícios sobre
vetores, recursão e laços em RV32I, rodados no RARS com os seus traços de memória, cada um com uma versão em
C; os triângulos dos números de Stirling em RV32IM e em C, comparados linha a linha; uma cache cujo
mapeamento e cujas políticas são parâmetros, que reproduz os acessos à memória de programas RISC-V gravados no
RARS; e um pipeline de cinco estágios que roda esses programas, escritos à mão e compilados, e diz para onde vão os
ciclos deles. Dois textos comparam os conjuntos de instruções e põem tudo nos níveis de um computador, com o código
conferido pelos simuladores. Cada pasta abaixo é um trabalho, com o seu README e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [logic-circuits](logic-circuits/README.pt-BR.md) | um conversor de ASCII para braille e um decodificador para um display de sete segmentos, da tabela verdade, pelos mapas de Karnaugh, a circuitos de portas para o Logisim Evolution, com um minimizador que os desenha e uma simulação de todas as linhas | `java` |
| [logic-circuits/vhdl](logic-circuits/vhdl/README.pt-BR.md) | os mesmos dois decodificadores em VHDL, conferidos contra os mesmos vetores de teste | `vhdl` |
| [digital-systems](digital-systems/README.pt-BR.md) | conversores de código Gray, um somador de quatro bits com antecipação de vai-um (carry lookahead) e um somador de oito bits feito de dois blocos com antecipação de vai-um, com testbenches que se conferem | `vhdl` |
| [sequential-circuits](sequential-circuits/README.pt-BR.md) | um somador de 6 bits em complemento de dois, um registrador de deslocamento e um contador assíncrono feitos de flip-flops D, e um detector de sequência como máquina de Moore e como máquina de Mealy, com testbenches exaustivos e formas de onda desenhadas no terminal | `vhdl` |
| [accumulator-cpu](accumulator-cpu/README.pt-BR.md) | um processador multiciclo de 16 bits com acumulador, o caminho de dados e a unidade de controle dele, uma memória e um console, com um montador, programas que vão até um jogo, uma vista dos registradores ciclo a ciclo, e um modelo com que toda execução é comparada | `vhdl` |
| [mips](mips/README.pt-BR.md) | programas MIPS rodados no MARS sem a janela dele: os exercícios e o jogo de campo minado, com partidas gravadas e o código de máquina de cada tipo de instrução | `mips` |
| [mips/c-versions](mips/c-versions/README.pt-BR.md) | o exercício de vetor e o jogo de campo minado em C, compilados com os avisos como verificações e rodados no Valgrind | `c-cpp` |
| [riscv](riscv/README.pt-BR.md) | programas RV32I rodados no RARS: o mínimo, uma troca e uma ordenação por seleção de um vetor, fatorial e Fibonacci recursivos, multiplicação por deslocamentos e somas, uma tabuada e o triângulo de Floyd, com testes de unidade que conferem a convenção de chamada e o traço de memória de cada execução | `riscv` |
| [riscv/c-versions](riscv/c-versions/README.pt-BR.md) | os mesmos oito programas em C, que imprimem os mesmos bytes que os RISC-V em cada caso gravado, com testes de unidade contra referências | `c-cpp` |
| [instruction-sets](instruction-sets/README.pt-BR.md) | o maior elemento de um vetor em RV32I, e a conferência do código que os textos sobre RISC e CISC e sobre os níveis de um computador citam: todo bloco está no seu arquivo, toda palavra RISC-V é a que o RARS faz | `riscv` |
| [instruction-sets/mips](instruction-sets/mips/README.pt-BR.md) | a mesma rotina em MIPS, e a mesma conferência dos textos com as palavras MIPS do MARS | `mips` |
| [stirling-triangles](stirling-triangles/README.pt-BR.md) | os triângulos dos números de Stirling dos dois tipos em RV32IM: recursão com os quadros na pilha, a mesma com uma tabela, e laços, em números de 64 bits guardados em pares de registradores, com as instruções e a pilha contadas por tamanho | `riscv` |
| [stirling-triangles/c-version](stirling-triangles/c-version/README.pt-BR.md) | os mesmos programas em C, que imprimem os mesmos bytes, com testes de unidade que listam as permutações e as partições que os números contam | `c-cpp` |
| [cache-simulator](cache-simulator/README.pt-BR.md) | uma cache com mapeamento direto, associativo por conjunto e totalmente associativo, cinco políticas de substituição e duas de escrita, que reproduz traços de memória e mostra acertos, faltas, as causas delas e as linhas de cada conjunto | `python` |
| [cache-simulator/traces](cache-simulator/traces/README.pt-BR.md) | o formato dos traços, e dois programas RISC-V que percorrem uma matriz por linhas e por colunas, gravados pelo RARS como traços | `riscv` |
| [pipeline-simulator](pipeline-simulator/README.pt-BR.md) | um pipeline RISC-V de cinco estágios com e sem adiantamento, cinco preditores de desvio, um buffer de destinos de desvio e as caches do simulador de cache, com diagramas dos estágios por ciclo, um modo passo a passo e a causa de cada ciclo perdido | `python` |
| [pipeline-simulator/programs](pipeline-simulator/programs/README.pt-BR.md) | o código de máquina dos 29 programas do simulador de pipeline, montado pelo RARS, e como cada um rodou lá | `riscv` |

Na raiz do repositório:

```sh
./run computer-organization/logic-circuits test     # simula os circuitos de portas e confere os circuitos, os mapas e as contagens
./run computer-organization/logic-circuits demo     # uma sessão com roteiro, com uma palavra em braille e um preço no display
./run computer-organization/logic-circuits/vhdl test  # confere os mesmos dois decodificadores em VHDL
./run computer-organization/digital-systems test    # simula cada testbench e compara as formas de onda
./run computer-organization/sequential-circuits test  # sintetiza os registradores e as máquinas de estados e roda os testbenches
./run computer-organization/sequential-circuits demo  # uma sessão roteirizada, com as formas de onda no terminal
./run computer-organization/accumulator-cpu test    # testa os blocos do processador e roda os programas nele
./run computer-organization/accumulator-cpu run run pantry   # joga um jogo no processador
./run computer-organization/mips test               # roda cada programa no MARS e compara a saída dele
./run computer-organization/mips shell              # abre um shell onde mars minesweeper/main.s joga o jogo
./run computer-organization/riscv test              # roda cada programa RISC-V no RARS e compara a saída dele
./run computer-organization/riscv demo              # toca a sessão roteirizada dos programas RISC-V
./run computer-organization/instruction-sets test       # confere o código de dois textos, com o RARS
./run computer-organization/instruction-sets/mips test  # confere o código de dois textos, com o MARS
./run computer-organization/stirling-triangles test   # roda os triângulos de Stirling no RARS e compara a saída deles
./run computer-organization/stirling-triangles demo   # uma sessão roteirizada dos triângulos de Stirling
./run computer-organization/cache-simulator test    # testes de unidade, de comparação e de ponta a ponta do simulador
./run computer-organization/cache-simulator demo    # uma sessão roteirizada do simulador
./run computer-organization/pipeline-simulator test   # estado contra o RARS, ciclos à mão e por fórmulas, e testes de ponta a ponta
./run computer-organization/pipeline-simulator demo   # uma sessão roteirizada do simulador de pipeline
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Circuitos combinacionais](notes/combinational-circuits.pt-BR.md) | funções booleanas e XOR, o código Gray e a conversão nos dois sentidos, somas de produtos, mapas de Karnaugh e linhas que não importam, o método de Quine e McCluskey, o meio somador e o somador completo, por que um somador com propagação de vai-um (ripple-carry) é lento, e o complemento de dois com o seu overflow |
| [Circuitos sequenciais e máquinas de estados](notes/sequential-circuits.pt-BR.md) | o flip-flop D, o registrador de deslocamento e o contador assíncrono, as máquinas de Moore e de Mealy e o que muda nas saídas delas, e o detector de qualquer padrão |
| [Um processador em vários ciclos](notes/multicycle-processor.pt-BR.md) | o acumulador e os modos de endereçamento, o caminho de dados, a unidade de controle com os seus estados, os ciclos por instrução, a multiplicação e a divisão em passos, as rotinas sem pilha, e os dispositivos mapeados em memória |
| [Antecipação de vai-um](notes/carry-lookahead.pt-BR.md) | os sinais gera e propaga, as equações do vai-um de um bloco de 4 bits, os sinais de grupo, e os dois jeitos de juntar blocos |
| [Memória cache](notes/cache-memory.pt-BR.md) | localidade, a divisão de um endereço em tag, índice e deslocamento, os três mapeamentos, as políticas de substituição e de escrita, os três tipos de falta e o tempo médio de acesso, com traços resolvidos à mão |
| [O pipeline de cinco estágios](notes/pipelining.pt-BR.md) | os estágios e os registradores entre eles, o ganho ideal, conflitos de dados, espera e adiantamento, a leitura e o seu uso, os desvios e os descartes, preditores de um e de dois bits, o buffer de destinos de desvio, e o que custa uma falta na cache, com os ciclos desenhados pelo simulador |
| [Assembly MIPS e a convenção de chamada](notes/mips-calling-convention.pt-BR.md) | os formatos de instrução e o código de máquina deles, os registradores, `jal` e `jr`, o quadro (frame) da pilha e as chamadas de sistema do MARS, com os pontos em que o jogo foge da convenção |
| [RISC-V: acesso à memória, recursão e a pilha](notes/riscv-memory-and-recursion.pt-BR.md) | os registradores e formatos do RV32I, o endereço de um elemento de vetor, a ordenação por seleção, a convenção de chamada, os quadros de uma recursão, as chamadas de Fibonacci, a multiplicação por deslocamentos e somas, e como ler um traço de memória |
| [RISC e CISC](notes/risc-and-cisc.pt-BR.md) | os formatos de instrução e os campos deles, os limites de um tamanho fixo, os modos de endereçamento, a separação de leitura e escrita (load-store), o custo de decodificar, e uma rotina em MIPS e em RISC-V com as codificações lado a lado |
| [Um computador em níveis](notes/multilevel-machine.pt-BR.md) | os seis níveis da lógica digital a uma linguagem de alto nível, a tradução e a interpretação, onde mora cada projeto do repositório, e uma linha de C seguida até os vai-uns de um somador |
| [Números de Stirling: recursão e inteiros de 64 bits](notes/stirling-recursion-and-wide-integers.pt-BR.md) | as duas recorrências e o que elas contam, uma rotina que chama a si mesma duas vezes e o seu número de chamadas, memoização, produtos, somas e texto decimal de 64 bits no RV32IM, com cada passo resolvido à mão |

Os livros e manuais estão nas
[referências de organização de computadores](../docs/references/computer-organization.md).
