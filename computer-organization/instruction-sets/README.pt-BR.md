[English](README.md) · **Português**

# Conjuntos de instruções e os níveis de um computador

Dois textos de conceito com código dentro, e o programa que confere esse código: [RISC e CISC](../notes/risc-and-cisc.pt-BR.md)
compara jeitos de fazer um conjunto de instruções, e [um computador em níveis](../notes/multilevel-machine.pt-BR.md) segue
uma linha de C até as portas lógicas. Os dois citam MIPS, RISC-V, VHDL, C e Python que moram neste repositório. Uma rotina, o
maior elemento de um vetor, é escrita em RV32I e em MIPS, para que os dois conjuntos possam ser lidos lado a lado com as
palavras que os montadores fazem.

| | |
|---|---|
| Área | [Organização de computadores](../README.pt-BR.md) |
| Linguagem e ferramentas | assembly RISC-V (RV32I), RARS 1.6, Perl; assembly MIPS e MARS 4.5 na [outra versão](mips/README.pt-BR.md) |
| Roda em | `riscv`; a versão MIPS em `mips` |

## O que pede

Quanto uma instrução deve fazer, e como deve ser escrita em bits? E o que há entre um programa e um circuito?

- Um texto sobre RISC e CISC, com os formatos de instrução, os modos de endereçamento, a separação de leitura e escrita
  (load-store) e o custo de decodificar, cada um mostrado em MIPS e em RISC-V.
- Um texto sobre os níveis de um computador, da lógica digital a uma linguagem de alto nível, que diz onde mora cada projeto
  do repositório.
- Os dois em inglês e em português, com todo pedaço de código tirado de um arquivo do repositório, e com o assembly aceito
  pelos simuladores.

## Conteúdo

| Arquivo | O que contém |
|---|---|
| [largest.s](largest.s) | o maior de oito cochilos, em RV32I |
| [mips/largest.s](mips/largest.s) | o mesmo em MIPS, em [um trabalho à parte](mips/README.pt-BR.md) |
| [check_notes.pl](check_notes.pl) | a conferência dos dois textos, que roda nas duas imagens |

O processador com acumulador tem a mesma rotina num terceiro conjunto de instruções:
[largest.asm](../accumulator-cpu/programs/largest.asm).

## Como rodar

### Em um contêiner

Na raiz do repositório (veja o [guia de execução](../../docs/running.md) para a primeira configuração):

```sh
./run computer-organization/instruction-sets test        # confere os textos, com o código RISC-V no RARS
./run computer-organization/instruction-sets/mips test   # confere os textos, com o código MIPS no MARS
./run computer-organization/instruction-sets run         # roda a rotina RISC-V: imprime 240
./run computer-organization/instruction-sets/mips run    # roda a MIPS
./run computer-organization/instruction-sets shell       # abre um shell na imagem riscv
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

O RARS é um programa Java: instale um Java e baixe o `rars1_6.jar` das
[versões do RARS](https://github.com/TheThirdOne/rars/releases/tag/v1.6). Depois, nesta pasta:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | um Java do gerenciador de pacotes | `java -jar rars1_6.jar nc ic largest.s` |
| macOS | um Java | o comando do Linux |
| Windows | um Java | o comando do Linux, no PowerShell ou no prompt de comando |

O `ic` também imprime quantas instruções rodaram. A conferência precisa do Perl, e de comandos chamados `rars`, `rars-trace`
e `mars`, que as imagens têm; nativamente, rode a conferência no contêiner. Os comandos foram conferidos dentro do
contêiner, e não nativamente em nenhum sistema.

### Exemplo

No shell da imagem, o RARS lista a rotina com as palavras dela:

```text
$ rars a dump .text SegmentWindow /tmp/largest.txt largest.s
$ tail -n 11 /tmp/largest.txt
0x0040002c  0x00052283  lw x5,0(x10)                 27           lw      t0, 0(a0)               # t0 = the largest so far
0x00400030  0x00259313  slli x6,x11,2                28           slli    t1, a1, 2
0x00400034  0x00650333  add x6,x10,x6                29           add     t1, a0, t1              # t1 = the address after the last element
...
0x00400054  0x00008067  jalr x0,x1,0                 39           jalr    zero, 0(ra)
```

## Conceitos

- **RISC e CISC.** Um conjunto reduzido mantém pequeno o trabalho de cada instrução e poucas as formas delas, e um complexo
  deixa uma instrução fazer várias coisas. O tempo de um programa é o número de instruções, vezes os ciclos de cada uma,
  vezes a duração de um ciclo, e cada projeto aposta num fator diferente.
- **Load-store.** No MIPS e no RISC-V só leituras e escritas tocam a memória. Um processador com acumulador soma direto da
  memória, porque tem um registrador para trabalhar.
- **Níveis.** Uma linguagem de alto nível, o assembly, o sistema operacional, o conjunto de instruções, a microarquitetura e
  a lógica digital: cada nível é uma máquina feita com a de baixo, por tradução ou por interpretação.

As explicações completas estão em [RISC e CISC](../notes/risc-and-cisc.pt-BR.md) e em
[um computador em níveis](../notes/multilevel-machine.pt-BR.md).

## Testes

`check_notes.pl` lê os quatro arquivos dos textos. Comentários que o GitHub não desenha dizem de onde é o código abaixo
deles:

| Comentário | O que é conferido |
|---|---|
| `<!-- from: FILE -->` | as linhas do bloco estão no arquivo, na mesma ordem; uma linha `...` está no lugar de linhas que não aparecem |
| `<!-- words: FILE -->` | cada instrução da tabela está no arquivo, e o montador faz dela a palavra que está ao lado |
| `<!-- routine: FILE -->` | o mesmo, e a tabela tem a rotina inteira, em ordem e até o fim do arquivo |

Um bloco de código sem comentário reprova, e também um texto em português que não cite tanto quanto o inglês. Depois a
conferência monta cada arquivo que os textos citam no seu conjunto, e roda o `largest.s`: o RARS roda 52 instruções e o MARS
60, e os dois imprimem 240. A imagem `riscv` confere as palavras RISC-V e a imagem `mips` as MIPS, então uma mudança nos
textos precisa das duas:

```sh
./run computer-organization/instruction-sets test
./run computer-organization/instruction-sets/mips test
```

Uma falha dá a linha do comentário e o que está diferente, por exemplo
`line 198: not in computer-organization/instruction-sets/largest.s: lw t0, 0(a0) = 0x00052284`.

## Limitações

- A conferência é do código, e não das frases: os números que o texto tira dele, como os limites das constantes e o exemplo
  resolvido, foram calculados à mão.
- As instruções dentro de um parágrafo, e na tabela dos modos de endereçamento, não são conferidas.
- Os blocos de VHDL, C e Python só são comparados com os seus arquivos. Os trabalhos que os guardam os compilam e testam.
- O que os textos dizem sobre x86 vem de duas páginas de documentação e não roda aqui: o repositório não tem código x86.
- A rotina é um exemplo. Ela não diz nada sobre o tamanho nem a velocidade dos programas em geral.

## Além do enunciado

- A mesma rotina nos dois conjuntos, lado a lado com as codificações e com o número de instruções que cada uma roda:
  [a mesma rotina nos dois conjuntos](../notes/risc-and-cisc.pt-BR.md#a-mesma-rotina-nos-dois-conjuntos).
- Uma linha de C seguida pelos seis níveis, até os vai-uns de um somador de quatro bits:
  [uma linha, de cima até embaixo](../notes/multilevel-machine.pt-BR.md#uma-linha-de-cima-até-embaixo).

## Referências

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005.
- PATTERSON, David A.; HENNESSY, John L. Computer organization and design RISC-V edition: the hardware software interface.
  2nd ed. Morgan Kaufmann/Elsevier, 2021.
- TANENBAUM, Andrew S. Organização estruturada de computadores. 5. ed. São Paulo: Pearson Prentice Hall, 2007.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
