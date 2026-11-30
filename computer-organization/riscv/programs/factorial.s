# Reads n and prints n!, computed by the recursive factorial of lib/recursion.s.
#   input: n, from 0 to 12, the largest whose factorial fits in 32 bits

        .data
intro:  .asciz  "Recursive factorial. Type n (0 to 12).\n"
equals_text:    .asciz "! = "

        .text
        .globl  main
# main: s0 = n, s1 = n!
main:
        la      a0, intro
        li      a7, 4                   # PrintString
        ecall
        li      a0, 0
        li      a1, 12
        jal     read_int_between
        mv      s0, a0
        jal     factorial
        mv      s1, a0
        mv      a0, s0
        li      a7, 1                   # PrintInt
        ecall
        la      a0, equals_text
        li      a7, 4
        ecall
        mv      a0, s1
        li      a7, 1
        ecall
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        li      a7, 10                  # Exit
        ecall
