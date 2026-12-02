# Reads a kind, a method and a number of rows, and prints the triangle of Stirling numbers of that kind,
# computed by that method, and how many calls the recursion took.
#   input: the kind, 1 or 2; the method, 1 to 3; the rows, from 1 to 16 for the plain recursion and, for the
#          other two methods, to 21 (first kind) or 26 (second kind), the last rows that fit in 64 bits

        .data
kind_text:      .asciz "Kind: 1 (first) or 2 (second)\n"
method_text:    .asciz "Method: 1 (recursive), 2 (memoised) or 3 (iterative)\n"
rows_text:      .asciz "Rows: 1 to "
title_text:     .asciz "\nStirling numbers of the "
first_text:     .asciz "first kind, "
second_text:    .asciz "second kind, "
recursive_text: .asciz "recursive"
memoised_text:  .asciz "memoised"
iterative_text: .asciz "iterative"
title_end:      .asciz ": row n holds k = 1 to n\n"
calls_text:     .asciz "Recursive calls: "

        .text
        .globl  main
# main: s0 = the kind, s1 = the method, s2 = the rows
main:
        la      a0, kind_text
        li      a7, 4                   # PrintString
        ecall
        li      a0, 1
        li      a1, 2
        jal     read_int_between
        mv      s0, a0
        la      a0, method_text
        li      a7, 4
        ecall
        li      a0, 1
        li      a1, 3
        jal     read_int_between
        mv      s1, a0

        li      s2, 16                  # the most rows of the plain recursion
        li      t0, 1
        beq     s1, t0, read_rows
        li      s2, 21                  # row 22 of the first kind does not fit in 64 bits
        beq     s0, t0, read_rows
        li      s2, 26                  # nor does row 27 of the second kind
read_rows:
        la      a0, rows_text
        li      a7, 4
        ecall
        mv      a0, s2
        li      a7, 1                   # PrintInt
        ecall
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        li      a0, 1
        mv      a1, s2
        jal     read_int_between
        mv      s2, a0

        mv      a0, s0
        mv      a1, s1
        mv      a2, s2
        jal     fill_triangle

        la      a0, title_text
        li      a7, 4
        ecall
        la      a0, first_text
        li      t0, 1
        beq     s0, t0, print_kind
        la      a0, second_text
print_kind:
        ecall
        la      a0, recursive_text
        beq     s1, t0, print_method
        la      a0, memoised_text
        li      t0, 2
        beq     s1, t0, print_method
        la      a0, iterative_text
print_method:
        ecall
        la      a0, title_end
        ecall
        mv      a0, s2
        jal     print_triangle
        la      a0, calls_text
        li      a7, 4
        ecall
        la      t0, stirling_calls
        lw      a0, 0(t0)
        li      a7, 1
        ecall
        li      a0, 10
        li      a7, 11
        ecall
        li      a7, 10                  # Exit
        ecall
