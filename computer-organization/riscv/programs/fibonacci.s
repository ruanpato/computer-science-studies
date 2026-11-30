# Reads n and prints fib(n), computed by the recursive Fibonacci of lib/recursion.s, and how many calls
# it took.
#   input: n, from 0 to 24

        .data
intro:  .asciz  "Recursive Fibonacci. Type n (0 to 24).\n"
fib_text:       .asciz "fib("
equals_text:    .asciz ") = "
calls_text:     .asciz ", computed in "
calls_end:      .asciz " calls\n"

        .text
        .globl  main
# main: s0 = n, s1 = fib(n)
main:
        la      a0, intro
        li      a7, 4                   # PrintString
        ecall
        li      a0, 0
        li      a1, 24
        jal     read_int_between
        mv      s0, a0
        jal     fibonacci
        mv      s1, a0
        la      a0, fib_text
        li      a7, 4
        ecall
        mv      a0, s0
        li      a7, 1                   # PrintInt
        ecall
        la      a0, equals_text
        li      a7, 4
        ecall
        mv      a0, s1
        li      a7, 1
        ecall
        la      a0, calls_text
        li      a7, 4
        ecall
        la      t0, fib_calls
        lw      a0, 0(t0)
        li      a7, 1
        ecall
        la      a0, calls_end
        li      a7, 4
        ecall
        li      a7, 10                  # Exit
        ecall
