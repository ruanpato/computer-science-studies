# Every instruction of RV32IM on edge values. For each pair of operands, it runs the instructions on two
# registers and the six branches, then the instructions with a constant, and stores each result in the next
# word of `results`. Then it stores and loads bytes and half words of both signs.

        .data
pairs:
        .word   0, 0
        .word   1, -1
        .word   -1, 1
        .word   7, 0
        .word   -7, 0
        .word   0x80000000, -1
        .word   0x7fffffff, 0x80000000
        .word   -7, 2
        .word   7, -2
        .word   0x12345678, 13
        .word   0x80000000, 0x80000000
        .word   -1, -1
        .word   0x87654321, 35
pairs_end:
letters:
        .word   0x80ff7f01
scratch:
        .space  16
results:
        .space  2048

# Runs one instruction on t0 and t1 and stores what it gives.
        .macro try (%op)
        %op     t2, t0, t1
        sw      t2, 0(s2)
        addi    s2, s2, 4
        .end_macro

# The same for an instruction with a constant.
        .macro with (%op, %constant)
        %op     t2, t0, %constant
        sw      t2, 0(s2)
        addi    s2, s2, 4
        .end_macro

# Stores 1 when a branch on t0 and t1 is taken, and 0 when it is not.
        .macro branch (%op)
        li      t2, 1
        %op     t0, t1, taken
        li      t2, 0
taken:
        sw      t2, 0(s2)
        addi    s2, s2, 4
        .end_macro

# Loads from `letters` and stores what came.
        .macro load (%op, %offset)
        %op     t2, %offset(s3)
        sw      t2, 0(s2)
        addi    s2, s2, 4
        .end_macro

        .text
# main: s0 = the next pair, s1 = the end of the pairs, s2 = the next result, s3 = letters, s4 = scratch
main:
        la      s0, pairs
        la      s1, pairs_end
        la      s2, results
next_pair:
        lw      t0, 0(s0)
        lw      t1, 4(s0)
        try     (add)
        try     (sub)
        try     (sll)
        try     (slt)
        try     (sltu)
        try     (xor)
        try     (srl)
        try     (sra)
        try     (or)
        try     (and)
        try     (mul)
        try     (mulh)
        try     (mulhsu)
        try     (mulhu)
        try     (div)
        try     (divu)
        try     (rem)
        try     (remu)
        branch  (beq)
        branch  (bne)
        branch  (blt)
        branch  (bge)
        branch  (bltu)
        branch  (bgeu)
        with    (addi, -2048)
        with    (slti, -7)
        with    (sltiu, -7)
        with    (xori, 2047)
        with    (ori, -2048)
        with    (andi, 255)
        with    (slli, 31)
        with    (srli, 31)
        with    (srai, 31)
        addi    s0, s0, 8
        bltu    s0, s1, next_pair

        la      s3, letters
        load    (lb, 0)
        load    (lb, 1)
        load    (lb, 2)
        load    (lb, 3)
        load    (lbu, 2)
        load    (lbu, 3)
        load    (lh, 0)
        load    (lh, 2)
        load    (lhu, 2)
        load    (lw, 0)
        la      s4, scratch
        li      t0, 0x12345678
        sb      t0, 1(s4)               # one byte of a word, and its neighbours stay
        sh      t0, 6(s4)
        sw      t0, 8(s4)
        sb      t0, 11(s4)
        lui     t3, 0xfffff             # the largest constant of lui
        auipc   t4, 1
        la      t5, near
        jalr    t6, 4(t5)               # to a register plus an offset; t6 keeps the return address
near:
        li      t3, 0                   # skipped
        jal     s5, last                # s5 keeps the return address
        li      t4, 0                   # skipped
last:
        li      a7, 10                  # Exit
        ecall
