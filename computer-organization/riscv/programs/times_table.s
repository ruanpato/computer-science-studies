# Reads n and prints its times table from 1 to 10, with the columns aligned. The products come from the
# multiply routine of lib/arithmetic.s.
#   input: n, from -999 to 999

        .data
intro:  .asciz  "Times table. Type a number (-999 to 999).\n"
times_text:     .asciz " x "
equals_text:    .asciz " = "

        .text
        .globl  main
# main: s0 = n, s1 = the width of the product column, s2 = i
main:
        la      a0, intro
        li      a7, 4                   # PrintString
        ecall
        li      a0, -999
        li      a1, 999
        jal     read_int_between
        mv      s0, a0
        li      a1, 10
        jal     multiply                # a0 = 10n, the widest product
        jal     digit_count
        mv      s1, a0
        li      s2, 1
loop:
        li      t0, 10
        bgt     s2, t0, done
        mv      a0, s0
        li      a7, 1                   # PrintInt
        ecall
        la      a0, times_text
        li      a7, 4
        ecall
        mv      a0, s2
        li      a1, 2
        jal     print_padded
        la      a0, equals_text
        li      a7, 4
        ecall
        mv      a0, s0
        mv      a1, s2
        jal     multiply                # a0 = n x i
        mv      a1, s1
        jal     print_padded
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        addi    s2, s2, 1
        j       loop
done:
        li      a7, 10                  # Exit
        ecall
