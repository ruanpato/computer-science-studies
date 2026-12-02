# The plain recursion of recursive.s on 32-bit integers, with nothing else: one register per value, `mul`
# for the product and no count of calls. It is the code a compiler for a language with 32-bit integers
# would be asked for, so the two can be compared instruction by instruction.

        .text
        .globl  stirling1_word
        .globl  stirling2_word

# stirling1_word: c(n, k) modulo 2^32; the rows up to 13 fit in a signed word.
#   reads:   a0 = n, a1 = k, both from 0
#   returns: a0 = c(n, k)
#   changes: a1
#   stack:   16 bytes per call with 0 < k < n, for ra and s0 to s2; none for the others
stirling1_word:
        beq     a0, a1, w1_one
        blez    a1, w1_zero
        blt     a0, a1, w1_zero
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        sw      s1, 4(sp)
        sw      s2, 0(sp)
        addi    s0, a0, -1              # s0 = n - 1
        mv      s1, a1                  # s1 = k
        mv      a0, s0
        jal     stirling1_word
        mul     s2, a0, s0              # s2 = (n - 1) c(n - 1, k)
        mv      a0, s0
        addi    a1, s1, -1
        jal     stirling1_word          # a0 = c(n - 1, k - 1)
        add     a0, s2, a0
        lw      s2, 0(sp)
        lw      s1, 4(sp)
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
w1_one:
        li      a0, 1
        ret
w1_zero:
        li      a0, 0
        ret

# stirling2_word: S(n, k) modulo 2^32; the rows up to 15 fit in a signed word.
#   reads:   a0 = n, a1 = k, both from 0
#   returns: a0 = S(n, k)
#   changes: a1
#   stack:   16 bytes per call with 0 < k < n, for ra and s0 to s2; none for the others
stirling2_word:
        beq     a0, a1, w2_one
        blez    a1, w2_zero
        blt     a0, a1, w2_zero
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        sw      s1, 4(sp)
        sw      s2, 0(sp)
        addi    s0, a0, -1              # s0 = n - 1
        mv      s1, a1                  # s1 = k
        mv      a0, s0
        jal     stirling2_word
        mul     s2, a0, s1              # s2 = k S(n - 1, k)
        mv      a0, s0
        addi    a1, s1, -1
        jal     stirling2_word          # a0 = S(n - 1, k - 1)
        add     a0, s2, a0
        lw      s2, 0(sp)
        lw      s1, 4(sp)
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
w2_one:
        li      a0, 1
        ret
w2_zero:
        li      a0, 0
        ret
