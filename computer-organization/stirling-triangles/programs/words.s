# Reads a kind and a number of rows, and prints the values of the triangle, one per line and row by row,
# computed by the plain 32-bit recursion of lib/words.s. It prints nothing else, so a program in any language
# that prints one number per line can be compared with it.
#   input: the kind, 1 or 2; the rows, from 1 to 13 (first kind) or 15 (second kind), the last rows that fit
#          in a signed word

        .text
        .globl  main
# main: s0 = the rows, s1 = n, s2 = k, s3 = the address of the routine
main:
        li      a0, 1
        li      a1, 2
        jal     read_int_between
        la      s3, stirling1_word
        li      a1, 13
        li      t0, 1
        beq     a0, t0, read_rows
        la      s3, stirling2_word
        li      a1, 15
read_rows:
        li      a0, 1
        jal     read_int_between
        mv      s0, a0

        li      s1, 1
row_loop:
        bgt     s1, s0, done
        li      s2, 1
column_loop:
        bgt     s2, s1, row_end
        mv      a0, s1
        mv      a1, s2
        jalr    s3                      # a0 = the value of (n, k)
        li      a7, 1                   # PrintInt
        ecall
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        addi    s2, s2, 1
        j       column_loop
row_end:
        addi    s1, s1, 1
        j       row_loop
done:
        li      a7, 10                  # Exit
        ecall
