[English](mips-calling-convention.md) · **Português**

# Assembly MIPS e a convenção de chamada

O MIPS é um conjunto de instruções RISC: toda instrução é uma palavra de 32 bits, a aritmética só trabalha
com registradores, e a memória só é acessada por instruções de leitura e escrita (loads e stores). As suas
regras para chamar uma rotina são uma convenção, e não algo que o hardware impõe: quais registradores levam
os argumentos e os resultados, quais uma rotina precisa devolver sem mudança, e como a pilha é usada.
Programas escritos por pessoas diferentes só conseguem chamar uns aos outros quando os dois a seguem.

**Antes de ler:** números binários e hexadecimais, e o que são uma chamada de função e uma pilha em C.
**Neste repositório:** [assembly MIPS](../mips/README.pt-BR.md), os exercícios e o jogo de campo minado, que
rodam no simulador MARS. [RISC e CISC](risc-and-cisc.pt-BR.md) põe as instruções do MIPS e do RISC-V lado a lado.

## Formatos de instrução

Todas as instruções têm 32 bits e vêm em três formatos. Os primeiros 6 bits, `op`, dizem qual é o formato
e, na maioria das vezes, qual é a instrução.

| Formato | Campos, em bits | Usado por |
|---|---|---|
| R | `op` 6, `rs` 5, `rt` 5, `rd` 5, `shamt` 5, `funct` 6 | operações com registradores: `op` é 0 e `funct` escolhe a operação |
| I | `op` 6, `rs` 5, `rt` 5, `imm` 16 | um operando imediato, leituras e escritas na memória, e desvios condicionais |
| J | `op` 6, `addr` 26 | os saltos `j` e `jal` |

Um campo de registrador tem 5 bits porque há 32 registradores. Numa instrução R o resultado vai para `rd`;
numa instrução I ele vai para `rt`, e `imm` é uma constante de 16 bits que é estendida para 32 bits com o
seu sinal (ou com zeros, nos lógicos `andi` e `ori`).

### Exemplo resolvido

`add $s1, $s2, $s3` põe $s2 + $s3 em $s1. Os registradores são numerados $s1 = 17, $s2 = 18 e
$s3 = 19, e `add` é uma instrução R com `funct` 32:

| `op` | `rs` ($s2) | `rt` ($s3) | `rd` ($s1) | `shamt` | `funct` |
|---|---|---|---|---|---|
| 000000 | 10010 | 10011 | 10001 | 00000 | 100000 |

Lido em grupos de quatro bits, `0000 0010 0101 0011 1000 1000 0010 0000` é `0x02538820`, a palavra que o
MARS escreve para essa linha.

Um desvio conta em instruções a partir da que vem depois dele: `beq $s1, $s2, skip` com `skip` três
instruções mais abaixo tem `imm` = 2, já que o processador soma $4 \cdot \text{imm}$ ao endereço da próxima
instrução. Um salto guarda os 26 bits do endereço de destino depois de descartar os dois últimos bits dele,
que são sempre 0, já que as instruções são alinhadas em palavras.

### As instruções deste repositório

Estas são as instruções que os programas usam, com os códigos que
[`tests/encodings.s`](../mips/tests/encodings.s) confere contra o MARS toda vez que os testes rodam. Os
exemplos usam $s1 = 17, $s2 = 18 e $s3 = 19.

| Tipo | Instrução | Formato | `op` | `funct` | Significado | Código de máquina |
|---|---|---|---|---|---|---|
| Aritmética | `add $s1, $s2, $s3` | R | 0 | 32 | $s1 = $s2 + $s3, com uma exceção em caso de overflow | `0x02538820` |
| | `sub $s1, $s2, $s3` | R | 0 | 34 | $s1 = $s2 − $s3, com uma exceção em caso de overflow | `0x02538822` |
| | `addi $s1, $s2, 10` | I | 8 | | $s1 = $s2 + 10, com uma exceção em caso de overflow | `0x2251000a` |
| | `addu $s1, $s2, $s3` | R | 0 | 33 | $s1 = $s2 + $s3, sem a verificação de overflow | `0x02538821` |
| | `addiu $s1, $s2, 10` | I | 9 | | $s1 = $s2 + 10, sem a verificação de overflow | `0x2651000a` |
| | `mult $s2, $s3` | R | 0 | 24 | Hi, Lo = o produto de 64 bits $s2 × $s3 | `0x02530018` |
| | `div $s2, $s3` | R | 0 | 26 | Lo = $s2 / $s3, Hi = $s2 mod $s3 | `0x0253001a` |
| | `mfhi $s1` | R | 0 | 16 | $s1 = Hi | `0x00008810` |
| | `mflo $s1` | R | 0 | 18 | $s1 = Lo | `0x00008812` |
| Lógica | `and $s1, $s2, $s3` | R | 0 | 36 | AND bit a bit | `0x02538824` |
| | `or $s1, $s2, $s3` | R | 0 | 37 | OR bit a bit | `0x02538825` |
| | `andi $s1, $s2, 10` | I | 12 | | AND bit a bit com uma constante | `0x3251000a` |
| | `ori $s1, $s2, 10` | I | 13 | | OR bit a bit com uma constante | `0x3651000a` |
| | `sll $s1, $s2, 2` | R | 0 | 0 | $s1 = $s2 deslocado para a esquerda em `shamt` = 2 bits, isto é, × 4 | `0x00128880` |
| | `srl $s1, $s2, 2` | R | 0 | 2 | $s1 = $s2 deslocado para a direita em 2 bits, com zeros | `0x00128882` |
| Memória | `lw $s1, 100($s2)` | I | 35 | | $s1 = a palavra no endereço $s2 + 100 | `0x8e510064` |
| | `sw $s1, 100($s2)` | I | 43 | | a palavra no endereço $s2 + 100 = $s1 | `0xae510064` |
| | `lui $s1, 100` | I | 15 | | $s1 = 100 × 2¹⁶ | `0x3c110064` |
| Comparação | `slt $s1, $s2, $s3` | R | 0 | 42 | $s1 = 1 se $s2 < $s3, senão 0 | `0x0253882a` |
| | `slti $s1, $s2, 10` | I | 10 | | $s1 = 1 se $s2 < 10, senão 0 | `0x2a51000a` |
| Desvio | `beq $s1, $s2, skip` | I | 4 | | vai para `skip` se $s1 = $s2 | `0x12320002` |
| | `bne $s1, $s2, skip` | I | 5 | | vai para `skip` se $s1 ≠ $s2 | `0x16320001` |
| Salto | `j start` | J | 2 | | vai para `start` | `0x08100000` |
| | `jal start` | J | 3 | | $ra = o endereço da próxima instrução, depois vai para `start` | `0x0c100000` |
| | `jr $ra` | R | 0 | 8 | vai para o endereço em $ra | `0x03e00008` |
| Sistema | `syscall` | R | 0 | 12 | pede ao simulador o serviço cujo número está em $v0 | `0x0000000c` |

Algumas linhas dos programas são pseudoinstruções, que o MARS transforma em uma ou mais das instruções
acima: `li $v0, 4` carrega uma constante e `la $a0, msg` um endereço, com `lui` e `ori` ou `addiu`; `move`
copia um registrador; `sge`, no jogo, põe 1 num registrador quando um valor é maior ou igual a outro.

## Registradores

| Nome | Número | Uso | Preservado numa chamada |
|---|---|---|---|
| $zero | 0 | sempre 0 | ele nunca muda |
| $at | 1 | reservado para o montador, que o usa em pseudoinstruções | não |
| $v0, $v1 | 2, 3 | resultados de uma rotina; $v0 também guarda o número de uma `syscall` | não |
| $a0 a $a3 | 4 a 7 | os quatro primeiros argumentos | não |
| $t0 a $t7 | 8 a 15 | temporários | não |
| $s0 a $s7 | 16 a 23 | salvos: uma rotina que muda um deles precisa devolvê-lo | sim |
| $t8, $t9 | 24, 25 | mais temporários | não |
| $k0, $k1 | 26, 27 | reservados para o sistema operacional | não |
| $gp | 28 | ponteiro global, para os dados estáticos | sim |
| $sp | 29 | ponteiro da pilha, o topo da pilha | sim |
| $fp | 30 | ponteiro do quadro (frame pointer) | sim |
| $ra | 31 | endereço de retorno, escrito pelo `jal` | veja abaixo |

"Preservado numa chamada" é uma promessa que a rotina chamada faz a quem a chama. Depois de uma chamada,
quem chama pode contar com $s0 a $s7, $sp e $fp guardando o que guardavam antes; qualquer registrador $t,
$a ou $v pode ter mudado, então quem chama e ainda precisa de um deles o salva antes. O $ra é sobrescrito
pelo próprio `jal` da chamada, então uma rotina que chama outra precisa salvar o seu próprio $ra antes.

## Chamar uma rotina

`jal label` escreve em $ra o endereço da instrução seguinte e salta para `label`; a rotina volta com
`jr $ra`. Uma rotina que não chama nenhuma outra, uma **rotina folha**, pode deixar o $ra como está.
Qualquer outra precisa guardar o seu próprio $ra em algum lugar antes do seu primeiro `jal`, e esse lugar é
a pilha.

### Como funciona

A pilha fica no topo da memória e cresce em direção aos endereços menores; o $sp aponta para a palavra do
topo. No MARS, o $sp começa em `0x7fffeffc`. Uma rotina que precisa salvar registradores abre espaço
subtraindo de $sp, salva-os, e faz o contrário antes de voltar:

```text
routine:
    addi $sp, $sp, -8      # espaço para duas palavras
    sw   $ra, 4($sp)       # salva o endereço de retorno
    sw   $s0, 0($sp)       # salva um registrador salvo que a rotina vai mudar
    ...                    # o corpo, que pode chamar outras rotinas com jal
    lw   $s0, 0($sp)       # devolve o $s0
    lw   $ra, 4($sp)
    addi $sp, $sp, 8       # libera o espaço
    jr   $ra
```

As palavras entre o $sp antigo e o novo formam o **quadro (frame) da pilha** da rotina. Toda rotina deixa
o $sp como o encontrou, então os quadros se aninham do mesmo jeito que as chamadas.

### Chamadas de sistema

`syscall` passa o controle ao MARS, que lê o número do serviço em $v0 e os argumentos dele de $a0 a $a3.
Os programas daqui usam estes, como a ajuda do MARS 4.5 os lista:

| $v0 | Serviço | Argumentos e resultado |
|---|---|---|
| 1 | imprimir um inteiro | $a0 = o inteiro |
| 4 | imprimir uma string | $a0 = o endereço de uma string que termina com um byte zero |
| 5 | ler um inteiro | o inteiro volta em $v0 |
| 8 | ler uma string | $a0 = o endereço de um buffer, $a1 = o máximo de caracteres a ler |
| 10 | encerrar o programa | |
| 11 | imprimir um caractere | $a0 = o caractere |
| 12 | ler um caractere | o caractere volta em $v0 |
| 31 | tocar um som MIDI | $a0 = altura, $a1 = duração em ms, $a2 = instrumento, $a3 = volume |

### Exemplo resolvido

[`for_loop.s`](../mips/assembly-exercises/for_loop.s) traduz `A[x] = B[x] + x` para `x` de 0 a 9. O
endereço de `B[x]` é o endereço de `B` mais $4x$, já que cada elemento é uma palavra de 4 bytes:

```text
loop_test:
    slti $t0, $s2, 10      # $t0 = 1 enquanto x < 10
    beq  $t0, $zero, end
    sll  $t1, $s2, 2       # $t1 = 4x
    add  $t3, $s1, $t1     # $t3 = o endereço de B[x]
    lw   $t2, 0($t3)       # $t2 = B[x]
    add  $t2, $t2, $s2     # $t2 = B[x] + x
    add  $t3, $s0, $t1     # $t3 = o endereço de A[x]
    sw   $t2, 0($t3)       # A[x] = $t2
    addi $s2, $s2, 1       # x = x + 1
    j    loop_test
```

Com `B = 31, 5, -2, ...`, as primeiras palavras de `A` são 31, 6 e 0; o teste as despeja a partir de
`0x10010000`, o começo do segmento de dados no MARS, como `0x0000001f 0x00000006 0x00000000`.

### No código

Cada rotina de [`minesweeper/main.s`](../mips/minesweeper/main.s) tem um cabeçalho com o que ela lê, deixa
e altera, e com o modo como usa a pilha. `option_to_n` é uma rotina folha: ela volta com `jr $ra` e não
salva nada. `print_user_matrix` chama três rotinas, e salva o seu $ra em volta de cada chamada:

```text
addi    $sp, $sp, 4
sw      $ra, 0($sp)
jal     print_user_matrix_column_indices
lw      $ra, 0($sp)
addi    $sp, $sp, -4
```

O jogo guarda o seu estado em registradores salvos durante toda a execução, como $s0 = n e $s1 = n × n, e
passa a linha e a coluna para `check_move` em $t0 e $t1. As duas coisas funcionam porque todas as rotinas
do jogo foram escritas juntas, mas nenhuma delas segue a convenção, como diz a próxima seção.

## Erros comuns

- **Crescer a pilha para cima.** O jogo soma 4 ao $sp antes de guardar o $ra, então a pilha dele cresce em
  direção aos endereços maiores, acima de `0x7fffeffc`. Funciona porque todas as rotinas do jogo fazem o
  mesmo, mas escreve por cima das palavras que quem chama, seguindo a convenção, guarda acima do seu $sp.
- **Deixar uma palavra na pilha.** Uma rotina que sai por um salto sem desfazer o seu empilhamento muda o
  $sp de vez. No jogo, cada jogada inválida sai de `check_move` por `invalid_option` com o $ra empilhado
  por `menu_loop` ainda lá, então o $sp anda 4 bytes por jogada inválida.
- **Passar argumentos em temporários.** Uma rotina que espera os seus argumentos em $t0 e $t1, como
  `check_move`, não pode ser chamada por código que segue a convenção, que os põe em $a0 e $a1, e quem
  chama precisa lembrar que a chamada muda esses registradores.
- **Esquecer o fator 4.** Endereços contam bytes e uma palavra tem 4 deles, então o elemento $x$ de um
  vetor de palavras fica no deslocamento $4x$, e não $x$. `sll $t1, $s2, 2` o calcula com uma instrução.
- **Usar `add` em endereços ou contadores que podem dar a volta.** `add` e `addi` levantam uma exceção em
  overflow com sinal; `addu` e `addiu` fazem a mesma soma sem ela.

## Teste-se

1. Por que uma rotina que chama outra precisa salvar o $ra, e por que uma rotina folha pode pular isso?
2. Codifique `sub $t0, $t1, $t2` à mão ($t0 = 8, $t1 = 9, $t2 = 10), depois acrescente a linha a
   `tests/encodings.s` e rode `./run computer-organization/mips test`: o teste mostra no diff a palavra que
   o MARS escreve.
3. Suponha que só `print_user_matrix` salvasse o seu $ra do jeito convencional, com `addi $sp, $sp, -4`
   primeiro. Siga o $sp à mão de `game_menu` por `menu_loop` até `print_user_matrix`: qual palavra salva
   por outra rotina o empilhamento dela sobrescreve?

## Referências

- PATTERSON, David A.; HENNESSY, John L. Organização e projeto de computadores. 3. ed. Campus, 2005. Para
  as instruções do MIPS, os seus formatos, os registradores e a convenção de chamada.
- HENNESSY, John L.; PATTERSON, David A. Arquitetura de computadores: uma abordagem quantitativa. 5. ed.
  Elsevier, 2014. Para o conjunto de instruções do MIPS ao lado de outros conjuntos de instruções.
- SANDERSON, Pete; VOLLMAR, Kenneth. MARS 4.5, August 2014. A ajuda dele, no menu do simulador, lista as
  chamadas de sistema e as pseudoinstruções.

Veja as [referências de organização de computadores](../../docs/references/computer-organization.md).
