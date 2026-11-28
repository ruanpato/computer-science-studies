[English](README.md) · **Português**

# Organização de computadores

Circuitos combinacionais em VHDL, e programas em assembly MIPS: conversores de código entre binário e
código Gray e somadores que calculam os seus vai-uns antecipadamente, simulados com o GHDL; e um laço sobre
dois vetores, um menu, um som MIDI e um jogo de campo minado, rodados no simulador MARS, com versões em C de
dois deles. Cada pasta abaixo é um trabalho, com o seu README e os seus testes.

| Trabalho | O que mostra | Roda em |
|---|---|---|
| [digital-systems](digital-systems/README.pt-BR.md) | conversores de código Gray, um somador de quatro bits com antecipação de vai-um (carry lookahead) e um somador de oito bits feito de dois blocos com antecipação de vai-um, com testbenches que se conferem | `vhdl` |
| [mips](mips/README.pt-BR.md) | programas MIPS rodados no MARS sem a janela dele: os exercícios e o jogo de campo minado, com partidas gravadas e o código de máquina de cada tipo de instrução | `mips` |
| [mips/c-versions](mips/c-versions/README.pt-BR.md) | o exercício de vetor e o jogo de campo minado em C, compilados com os avisos como verificações e rodados no Valgrind | `c-cpp` |

Na raiz do repositório:

```sh
./run computer-organization/digital-systems test    # simula cada testbench e compara as formas de onda
./run computer-organization/mips test               # roda cada programa no MARS e compara a saída dele
./run computer-organization/mips shell              # abre um shell onde mars minesweeper/main.s joga o jogo
```

No Windows PowerShell, use `.\run.ps1` com os mesmos argumentos. O README de cada trabalho dá os comandos
nativos.

## Conceitos

| Texto | O que explica |
|---|---|
| [Circuitos combinacionais](notes/combinational-circuits.pt-BR.md) | funções booleanas e XOR, o código Gray e a conversão nos dois sentidos, o meio somador e o somador completo, e por que um somador com propagação de vai-um (ripple-carry) é lento |
| [Antecipação de vai-um](notes/carry-lookahead.pt-BR.md) | os sinais gera e propaga, as equações do vai-um de um bloco de 4 bits, os sinais de grupo, e os dois jeitos de juntar blocos |
| [Assembly MIPS e a convenção de chamada](notes/mips-calling-convention.pt-BR.md) | os formatos de instrução e o código de máquina deles, os registradores, `jal` e `jr`, o quadro (frame) da pilha e as chamadas de sistema do MARS, com os pontos em que o jogo foge da convenção |

Os livros e manuais estão nas
[referências de organização de computadores](../docs/references/computer-organization.md).
