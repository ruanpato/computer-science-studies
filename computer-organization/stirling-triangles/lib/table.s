# The table of a triangle, and the two methods that use it to compute each value once: the recursion that
# remembers its results, and the loops that take each row from the one above it.
#
# Value (n, k) takes the 8 bytes at triangle + 256 n + 8 k, the low word first: a row has room for 32
# values, which makes the address two shifts and two sums.

        .data
        .align 3
        .globl  triangle
triangle:
        .space  6912                    # rows 0 to 26

        .text
        .globl  cell_address
        .globl  stirling_memo
        .globl  fill_iterative
        .globl  fill_triangle

# cell_address: where the table keeps the value of row n and column k.
#   reads:   a0 = n, a1 = k
#   returns: a0 = the address
#   changes: t0
cell_address:
        slli    a0, a0, 8               # 256 n
        slli    t0, a1, 3               # 8 k
        add     a0, a0, t0
        la      t0, triangle
        add     a0, a0, t0
        ret

# stirling_memo: c(n, k) or S(n, k) by the recurrences of recursive.s, with every result kept in the table.
# The numbers computed here are never 0, so a cell that holds 0 is one that was not computed yet. Each call
# adds 1 to the word stirling_calls.
#   reads:   a0 = n, a1 = k, both from 0, a2 = the kind, 1 or 2
#   returns: a0, a1 = the value, low word and high word
#   changes: a2 to a4, t0, t1
#   stack:   32 bytes per call with 0 < k < n, for ra and s0 to s5; none for the others
stirling_memo:
        la      t0, stirling_calls
        lw      t1, 0(t0)
        addi    t1, t1, 1
        sw      t1, 0(t0)               # count this call
        beq     a0, a1, sm_one
        blez    a1, sm_zero
        blt     a0, a1, sm_zero
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        sw      s1, 20(sp)
        sw      s2, 16(sp)
        sw      s3, 12(sp)
        sw      s4, 8(sp)
        sw      s5, 4(sp)
        addi    s0, a0, -1              # s0 = n - 1
        mv      s1, a1                  # s1 = k
        mv      s2, a2                  # s2 = the kind
        jal     cell_address
        mv      s3, a0                  # s3 = the address of the cell
        lw      a0, 0(s3)
        lw      a1, 4(s3)
        or      t0, a0, a1
        bnez    t0, sm_return           # computed before
        mv      a0, s0
        mv      a1, s1
        mv      a2, s2
        jal     stirling_memo
        mv      s4, a0
        mv      s5, a1                  # s4, s5 = the value of (n - 1, k)
        mv      a0, s0
        addi    a1, s1, -1
        mv      a2, s2
        jal     stirling_memo
        mv      a3, a0
        mv      a4, a1                  # a3, a4 = the value of (n - 1, k - 1)
        mv      a0, s4
        mv      a1, s5
        mv      a2, s1                  # the second kind multiplies by k
        li      t0, 2
        beq     s2, t0, sm_combine
        mv      a2, s0                  # the first kind, by n - 1
sm_combine:
        jal     mul_add
        sw      a0, 0(s3)
        sw      a1, 4(s3)               # remember it
sm_return:
        lw      s5, 4(sp)
        lw      s4, 8(sp)
        lw      s3, 12(sp)
        lw      s2, 16(sp)
        lw      s1, 20(sp)
        lw      s0, 24(sp)
        lw      ra, 28(sp)
        addi    sp, sp, 32
        ret
sm_one:
        li      a0, 1
        li      a1, 0
        ret
sm_zero:
        li      a0, 0
        li      a1, 0
        ret

# fill_iterative: rows 1 to `rows` of a triangle, each row from the one above it. Row 0 is 1 followed by
# zeros, and the places after the end of a row hold 0, so every value is the same sum.
#   reads:   a0 = the kind, 1 or 2, a1 = rows, from 1 to 21 or 26; the table holds zeros
#   changes: a0 to a4, t0
#   stack:   32 bytes for ra and s0 to s5
fill_iterative:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        sw      s1, 20(sp)
        sw      s2, 16(sp)
        sw      s3, 12(sp)
        sw      s4, 8(sp)
        sw      s5, 4(sp)
        mv      s0, a0                  # s0 = the kind
        mv      s1, a1                  # s1 = rows
        la      s5, triangle            # s5 = the address of row n - 1
        li      t0, 1
        sw      t0, 0(s5)               # the value of (0, 0)
        li      s2, 1                   # s2 = n
fi_row:
        bgt     s2, s1, fi_done
        li      s3, 1                   # s3 = k
        addi    s4, s5, 8               # s4 = the address of (n - 1, k)
fi_column:
        bgt     s3, s2, fi_next_row
        lw      a0, 0(s4)
        lw      a1, 4(s4)               # a0, a1 = the value of (n - 1, k)
        lw      a3, -8(s4)
        lw      a4, -4(s4)              # a3, a4 = the value of (n - 1, k - 1)
        mv      a2, s3                  # the second kind multiplies by k
        li      t0, 2
        beq     s0, t0, fi_combine
        addi    a2, s2, -1              # the first kind, by n - 1
fi_combine:
        jal     mul_add
        sw      a0, 256(s4)
        sw      a1, 260(s4)             # (n, k) is one row, 256 bytes, further
        addi    s4, s4, 8
        addi    s3, s3, 1
        j       fi_column
fi_next_row:
        addi    s5, s5, 256
        addi    s2, s2, 1
        j       fi_row
fi_done:
        lw      s5, 4(sp)
        lw      s4, 8(sp)
        lw      s3, 12(sp)
        lw      s2, 16(sp)
        lw      s1, 20(sp)
        lw      s0, 24(sp)
        lw      ra, 28(sp)
        addi    sp, sp, 32
        ret

# fill_triangle: rows 1 to `rows` of a triangle, by any of the three methods. The two recursive ones go from
# the last row up, so that the first call goes as deep as the triangle is tall.
#   reads:   a0 = the kind, 1 or 2, a1 = the method, 1 (recursive), 2 (memoised) or 3 (iterative),
#            a2 = rows, from 1 to 21 or 26; the table holds zeros
#   changes: a0 to a4, t0, t1
#   stack:   32 bytes for ra and s0 to s3, and what the method uses
fill_triangle:
        li      t0, 3
        bne     a1, t0, ft_recursive
        mv      a1, a2
        j       fill_iterative          # it returns to the caller of fill_triangle
ft_recursive:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        sw      s1, 20(sp)
        sw      s2, 16(sp)
        sw      s3, 12(sp)
        mv      s0, a0                  # s0 = the kind
        mv      s1, a2                  # s1 = n
        la      s3, stirling_memo       # s3 = the address of the routine that gives a value
        li      t0, 2
        beq     a1, t0, ft_row
        la      s3, stirling2
        beq     s0, t0, ft_row
        la      s3, stirling1
ft_row:
        beqz    s1, ft_done
        li      s2, 1                   # s2 = k
ft_column:
        bgt     s2, s1, ft_next_row
        mv      a0, s1
        mv      a1, s2
        mv      a2, s0
        jalr    s3                      # a0, a1 = the value of (n, k)
        mv      a3, a0
        mv      a4, a1
        mv      a0, s1
        mv      a1, s2
        jal     cell_address
        sw      a3, 0(a0)
        sw      a4, 4(a0)
        addi    s2, s2, 1
        j       ft_column
ft_next_row:
        addi    s1, s1, -1
        j       ft_row
ft_done:
        lw      s3, 12(sp)
        lw      s2, 16(sp)
        lw      s1, 20(sp)
        lw      s0, 24(sp)
        lw      ra, 28(sp)
        addi    sp, sp, 32
        ret
