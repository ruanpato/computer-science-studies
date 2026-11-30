# Reads an array and prints its smallest value and the index where that value first appears.
#   input: n, from 1 to 32, then n integers, one per line

        .data
        .align 2
values: .space  128                     # up to 32 words
intro:  .asciz  "Minimum of an array. Type how many values (1 to 32), then the values, one per line.\n"
array_text:     .asciz "array:   "
minimum_text:   .asciz "minimum: "
index_text:     .asciz ", first found at index "

        .text
        .globl  main
# main: s0 = n, s1 = the index of the minimum, s2 = its value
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

        la      a0, array_text
        li      a7, 4
        ecall
        la      a0, values
        mv      a1, s0
        jal     print_array

        la      a0, values
        mv      a1, s0
        jal     min_index
        mv      s1, a0
        mv      s2, a1
        la      a0, minimum_text
        li      a7, 4
        ecall
        mv      a0, s2
        li      a7, 1                   # PrintInt
        ecall
        la      a0, index_text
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
