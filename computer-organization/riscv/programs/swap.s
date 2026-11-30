# Reads an array and two positions, swaps the elements at those positions and prints the array before
# and after.
#   input: n, from 1 to 32, then n integers, then two positions from 0 to n - 1, one per line

        .data
        .align 2
values: .space  128                     # up to 32 words
intro:  .asciz  "Swap. Type how many values (1 to 32), the values, then two positions from 0, one per line.\n"
before_text:    .asciz "before: "
after_text:     .asciz "after:  "

        .text
        .globl  main
# main: s0 = n, s1 = the first position, s2 = the second position
main:
        la      a0, intro
        li      a7, 4                   # PrintString
        ecall
        li      a0, 1
        li      a1, 32
        jal     read_int_between
        mv      s0, a0
        la      a0, values
        mv      a1, s0
        jal     read_values
        li      a0, 0
        addi    a1, s0, -1
        jal     read_int_between
        mv      s1, a0
        li      a0, 0
        addi    a1, s0, -1
        jal     read_int_between
        mv      s2, a0

        la      a0, before_text
        li      a7, 4
        ecall
        la      a0, values
        mv      a1, s0
        jal     print_array

        la      a0, values
        mv      a1, s1
        mv      a2, s2
        jal     swap

        la      a0, after_text
        li      a7, 4
        ecall
        la      a0, values
        mv      a1, s0
        jal     print_array
        li      a7, 10                  # Exit
        ecall
