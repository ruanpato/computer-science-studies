# Stirling numbers by their recurrences, without remembering results, in 64 bits. Each value adds the two
# of the row above it, so each call calls itself twice and keeps on the stack what it needs afterwards:
#
#   c(n, k) = (n - 1) c(n - 1, k) + c(n - 1, k - 1)        the first kind, without signs
#   S(n, k) =       k S(n - 1, k) + S(n - 1, k - 1)        the second kind
#
# with 1 when n = k and 0 when k = 0 or k > n. Each call adds 1 to the word stirling_calls.

        .data
        .align 2
        .globl  stirling_calls
stirling_calls:
        .word   0                       # how many times stirling1, stirling2 and stirling_memo were called

        .text
        .globl  stirling1
        .globl  stirling2

# stirling1: c(n, k), the ways to seat n guests at k round tables, none of them empty.
#   reads:   a0 = n, a1 = k, both from 0
#   returns: a0, a1 = c(n, k), low word and high word
#   changes: a2 to a4, t0, t1
#   stack:   32 bytes per call with 0 < k < n, for ra and s0 to s3; none for the others
stirling1:
        la      t0, stirling_calls
        lw      t1, 0(t0)
        addi    t1, t1, 1
        sw      t1, 0(t0)               # count this call
        beq     a0, a1, s1_one
        blez    a1, s1_zero
        blt     a0, a1, s1_zero
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        sw      s1, 20(sp)
        sw      s2, 16(sp)
        sw      s3, 12(sp)
        addi    s0, a0, -1              # s0 = n - 1
        mv      s1, a1                  # s1 = k
        mv      a0, s0
        jal     stirling1
        mv      s2, a0
        mv      s3, a1                  # s2, s3 = c(n - 1, k)
        mv      a0, s0
        addi    a1, s1, -1
        jal     stirling1
        mv      a3, a0
        mv      a4, a1                  # a3, a4 = c(n - 1, k - 1)
        mv      a0, s2
        mv      a1, s3
        mv      a2, s0
        jal     mul_add                 # a0, a1 = c(n - 1, k) * (n - 1) + c(n - 1, k - 1)
        lw      s3, 12(sp)
        lw      s2, 16(sp)
        lw      s1, 20(sp)
        lw      s0, 24(sp)
        lw      ra, 28(sp)
        addi    sp, sp, 32
        ret
s1_one:
        li      a0, 1
        li      a1, 0
        ret
s1_zero:
        li      a0, 0
        li      a1, 0
        ret

# stirling2: S(n, k), the ways to put n socks in k equal drawers, none of them empty.
#   reads:   a0 = n, a1 = k, both from 0
#   returns: a0, a1 = S(n, k), low word and high word
#   changes: a2 to a4, t0, t1
#   stack:   32 bytes per call with 0 < k < n, for ra and s0 to s3; none for the others
stirling2:
        la      t0, stirling_calls
        lw      t1, 0(t0)
        addi    t1, t1, 1
        sw      t1, 0(t0)               # count this call
        beq     a0, a1, s2_one
        blez    a1, s2_zero
        blt     a0, a1, s2_zero
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        sw      s1, 20(sp)
        sw      s2, 16(sp)
        sw      s3, 12(sp)
        addi    s0, a0, -1              # s0 = n - 1
        mv      s1, a1                  # s1 = k
        mv      a0, s0
        jal     stirling2
        mv      s2, a0
        mv      s3, a1                  # s2, s3 = S(n - 1, k)
        mv      a0, s0
        addi    a1, s1, -1
        jal     stirling2
        mv      a3, a0
        mv      a4, a1                  # a3, a4 = S(n - 1, k - 1)
        mv      a0, s2
        mv      a1, s3
        mv      a2, s1
        jal     mul_add                 # a0, a1 = S(n - 1, k) * k + S(n - 1, k - 1)
        lw      s3, 12(sp)
        lw      s2, 16(sp)
        lw      s1, 20(sp)
        lw      s0, 24(sp)
        lw      ra, 28(sp)
        addi    sp, sp, 32
        ret
s2_one:
        li      a0, 1
        li      a1, 0
        ret
s2_zero:
        li      a0, 0
        li      a1, 0
        ret
