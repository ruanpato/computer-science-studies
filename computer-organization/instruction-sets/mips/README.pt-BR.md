[English](README.md) · **Português**

# O maior elemento em MIPS

A versão MIPS da rotina de [conjuntos de instruções](../README.pt-BR.md): o maior elemento de um vetor, escrita passo a
passo como a RISC-V. Os testes dela conferem o código MIPS que os textos [RISC e CISC](../../notes/risc-and-cisc.pt-BR.md) e
[um computador em níveis](../../notes/multilevel-machine.pt-BR.md) citam.

| | |
|---|---|
| Área | [Organização de computadores](../../README.pt-BR.md) |
| Linguagem e ferramentas | assembly MIPS, MARS 4.5, Perl |
| Roda em | `mips` |

## O que pede

- `largest`, que recebe o endereço de um vetor e o número de elementos dele, e devolve o maior, com os passos da
  [versão RISC-V](../largest.s).
- Código MIPS nos dois textos que esteja num arquivo do repositório e que o MARS monte.

## Como rodar

### Em um contêiner

Na raiz do repositório (veja o [guia de execução](../../../docs/running.md) para a primeira configuração):

```sh
./run computer-organization/instruction-sets/mips test     # confere os textos, com o código MIPS no MARS
./run computer-organization/instruction-sets/mips run      # roda a rotina: imprime 240
./run computer-organization/instruction-sets/mips shell    # abre um shell na imagem mips
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos.

### Nativamente

O MARS é um programa Java: instale o Java 8 ou mais novo e baixe o `Mars4_5.jar`, como no
[trabalho de MIPS](../../mips/README.pt-BR.md). Depois, nesta pasta:

| Sistema | Requisitos | Rodar |
|---|---|---|
| Linux | um Java do gerenciador de pacotes | `java -jar Mars4_5.jar nc ic largest.s` |
| macOS | um Java | o comando do Linux |
| Windows | um Java | o comando do Linux, no PowerShell ou no prompt de comando |

Os comandos foram conferidos dentro do contêiner, e não nativamente em nenhum sistema.

### Exemplo

No shell da imagem; o segundo número é quantas instruções rodaram:

```text
$ mars ic largest.s
240

60
```

## Conceitos

- **Os mesmos passos, uma instrução a mais.** Os desvios do MIPS usados aqui só testam se dois registradores são iguais,
  então "este não é maior" é um `slt` e um `beq`, onde o RISC-V tem o `bge`. O laço dá sete voltas, e roda sete instruções a
  mais.
- **O resultado tem um registrador próprio.** O MIPS o devolve em `$v0`, e o RISC-V em `a0`, por onde veio o primeiro
  argumento.

A explicação completa está em [RISC e CISC](../../notes/risc-and-cisc.pt-BR.md), e a convenção está em
[assembly MIPS e a convenção de chamada](../../notes/mips-calling-convention.pt-BR.md).

## Testes

`check_notes.pl`, na pasta de cima, com o MARS: o [README daquela pasta](../README.pt-BR.md#testes) diz o que ele confere.

```sh
./run computer-organization/instruction-sets/mips test
```

## Limitações

- `largest` quer pelo menos um elemento, e não confere isso.
- O MARS roda o programa sem o espaço de atraso (delay slot) dos desvios, como faz ao abrir; com essa opção ligada, o
  programa precisaria de uma instrução depois de cada desvio.

## Referências

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Rio de Janeiro: Campus, 2005.
- SANDERSON, Pete; VOLLMAR, Kenneth. MARS 4.5, August 2014.

Veja as [referências de organização de computadores](../../../docs/references/computer-organization.md).
