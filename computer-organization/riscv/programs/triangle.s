# Reads a number of rows and prints Floyd's triangle: row r holds the next r counting numbers, so the
# rows read 1, then 2 3, then 4 5 6, and so on. The numbers are padded to the width of the last one.
#   input: the number of rows, from 1 to 20

        .data
intro:  .asciz  "Floyd's triangle. Type the number of rows (1 to 20).\n"

        .text
        .globl  main
# main: s0 = rows, s1 = the width of a number, s2 = r, s3 = c, s4 = the next number
main:
        la      a0, intro
        li      a7, 4                   # PrintString
        ecall
        li      a0, 1
        li      a1, 20
        jal     read_int_between
        mv      s0, a0

        li      t0, 0                   # t0 = 1 + 2 + ... + rows, the last number
        li      t1, 1
sum_loop:
        bgt     t1, s0, sum_done
        add     t0, t0, t1
        addi    t1, t1, 1
        j       sum_loop
sum_done:
        mv      a0, t0
        jal     digit_count
        mv      s1, a0

        li      s4, 1
        li      s2, 1
row_loop:
        bgt     s2, s0, done
        li      s3, 1
column_loop:
        bgt     s3, s2, row_end
        li      t0, 1
        beq     s3, t0, number          # no space before the first number of a row
        li      a0, 32                  # a space
        li      a7, 11                  # PrintChar
        ecall
number:
        mv      a0, s4
        mv      a1, s1
        jal     print_padded
        addi    s4, s4, 1
        addi    s3, s3, 1
        j       column_loop
row_end:
        li      a0, 10                  # a newline
        li      a7, 11
        ecall
        addi    s2, s2, 1
        j       row_loop
done:
        li      a7, 10                  # Exit
        ecall
