# The recursive factorial with the multiply instruction of the M extension, which the compiler uses too.

        .text
        .globl  factorial

# factorial: n! modulo 2^32, with 0! = 1! = 1. The result fits in a signed word up to n = 12.
#   reads:   a0 = n
#   returns: a0 = n!
#   changes: t0
#   stack:   16 bytes per call with n > 1, for ra and s0; none for the others
factorial:
        li      t0, 1
        ble     a0, t0, fact_one
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        mv      s0, a0                  # s0 = n
        addi    a0, a0, -1
        jal     factorial               # a0 = (n - 1)!
        mul     a0, s0, a0
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
fact_one:
        li      a0, 1
        ret
