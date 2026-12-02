# Reads a number, last, and prints 0! to last!, one per line, as samples/factorial.tatu does. The factorial
# is the routine of another file: computer-organization/riscv/lib/recursion.s, which multiplies by shifts
# and adds, or factorial_mul.s.
#   input: last, from 0 to 12, the largest whose factorial fits in an int

        .text
        .globl  main
# main: s0 = last, s1 = n
main:
        li      a7, 5                   # ReadInt
        ecall
        mv      s0, a0
        li      s1, 0
loop:
        bgt     s1, s0, done
        mv      a0, s1
        jal     factorial               # a0 = n!
        li      a7, 1                   # PrintInt
        ecall
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        addi    s1, s1, 1
        j       loop
done:
        li      a7, 10                  # Exit
        ecall
