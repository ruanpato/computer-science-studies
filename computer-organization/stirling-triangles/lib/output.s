# The text of a triangle: one line per row, with the numbers in aligned columns.

        .data
widths: .space  27                      # the characters of each column, 1 to 26; place 0 is not used
number_text:
        .space  27                      # 20 digits, 6 commas and the zero byte
number_end:
bar_text:       .asciz " |"

        .text
        .globl  print_triangle

# print_spaces: prints `count` spaces; none when count is 0 or less.
#   reads:   a0 = count
#   changes: a0, a7, t0
print_spaces:
        mv      t0, a0
        li      a0, 32                  # a space
        li      a7, 11                  # PrintChar
ps_space:
        blez    t0, ps_done
        ecall
        addi    t0, t0, -1
        j       ps_space
ps_done:
        ret

# print_triangle: prints rows 1 to `rows` of the table. Each column is as wide as its value in the last row,
# which is the largest of the column.
#   reads:   a0 = rows, from 1 to 26
#   changes: a0 to a2, a7, t0 to t6
#   stack:   32 bytes for ra and s0 to s3
print_triangle:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        sw      s1, 20(sp)
        sw      s2, 16(sp)
        sw      s3, 12(sp)
        mv      s0, a0                  # s0 = rows
        li      s2, 1                   # s2 = k
pt_width:
        bgt     s2, s0, pt_rows
        mv      a0, s0
        mv      a1, s2
        jal     cell_address
        lw      a1, 4(a0)
        lw      a0, 0(a0)
        la      a2, number_end
        jal     format_grouped          # a1 = the characters of the value in the last row
        la      t0, widths
        add     t0, t0, s2
        sb      a1, 0(t0)
        addi    s2, s2, 1
        j       pt_width
pt_rows:
        li      s1, 1                   # s1 = n
pt_row:
        bgt     s1, s0, pt_done
        slti    a0, s1, 10              # a space before a row number of one digit
        jal     print_spaces
        mv      a0, s1
        li      a7, 1                   # PrintInt
        ecall
        la      a0, bar_text
        li      a7, 4                   # PrintString
        ecall
        li      s2, 1                   # s2 = k
pt_column:
        bgt     s2, s1, pt_row_end
        mv      a0, s1
        mv      a1, s2
        jal     cell_address
        lw      a1, 4(a0)
        lw      a0, 0(a0)
        la      a2, number_end
        jal     format_grouped
        mv      s3, a0                  # s3 = the text of the number
        la      t0, widths
        add     t0, t0, s2
        lb      t0, 0(t0)
        sub     a0, t0, a1
        addi    a0, a0, 1               # one space between columns, and the padding of this one
        jal     print_spaces
        mv      a0, s3
        li      a7, 4
        ecall
        addi    s2, s2, 1
        j       pt_column
pt_row_end:
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        addi    s1, s1, 1
        j       pt_row
pt_done:
        lw      s3, 12(sp)
        lw      s2, 16(sp)
        lw      s1, 20(sp)
        lw      s0, 24(sp)
        lw      ra, 28(sp)
        addi    sp, sp, 32
        ret
