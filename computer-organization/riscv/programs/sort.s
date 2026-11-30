# Reads an array, sorts it with the selection sort of lib/array.s and prints it before and after.
#   input: n, from 0 to 32, then n integers, one per line

        .data
        .align 2
values: .space  128                     # up to 32 words
intro:  .asciz  "Selection sort. Type how many values (0 to 32), then the values, one per line.\n"
before_text:    .asciz "before: "
after_text:     .asciz "after:  "

        .text
        .globl  main
# main: s0 = n
main:
        la      a0, intro
        li      a7, 4                   # PrintString
        ecall
        li      a0, 0
        li      a1, 32
        jal     read_int_between
        mv      s0, a0
        la      a0, values
        mv      a1, s0
        jal     read_values

        la      a0, before_text
        li      a7, 4
        ecall
        la      a0, values
        mv      a1, s0
        jal     print_array

        la      a0, values
        mv      a1, s0
        jal     selection_sort

        la      a0, after_text
        li      a7, 4
        ecall
        la      a0, values
        mv      a1, s0
        jal     print_array
        li      a7, 10                  # Exit
        ecall
