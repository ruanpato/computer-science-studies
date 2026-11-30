# Recursive factorial and Fibonacci. Each call that calls again keeps its return address and the values
# it still needs in a frame of its own on the stack, as the RISC-V calling convention asks.

        .data
        .align 2
        .globl  fib_calls
fib_calls:
        .word   0                       # how many times fibonacci was called

        .text
        .globl  factorial
        .globl  fibonacci

# factorial: n! = n x (n - 1)!, with 0! = 1! = 1. The result fits in 32 bits up to n = 12.
#   reads:   a0 = n
#   returns: a0 = n!
#   changes: a1, t0, t1
#   stack:   16 bytes per call, for ra and s0
factorial:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        mv      s0, a0                  # s0 = n, kept across the calls below
        li      t0, 1
        bgt     s0, t0, fact_recurse
        li      a0, 1                   # 0! = 1! = 1
        j       fact_return
fact_recurse:
        addi    a0, s0, -1
        jal     factorial               # a0 = (n - 1)!
        mv      a1, s0
        jal     multiply                # a0 = (n - 1)! x n
fact_return:
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret

# fibonacci: fib(n) = fib(n - 1) + fib(n - 2), with fib(0) = 0 and fib(1) = 1, computed by the two
# recursive calls, without remembering results. Each call adds 1 to the word fib_calls.
#   reads:   a0 = n, from 0
#   returns: a0 = fib(n)
#   changes: t0, t1
#   stack:   16 bytes per call with n >= 2, for ra, s0 and s1; none for n < 2
fibonacci:
        la      t0, fib_calls
        lw      t1, 0(t0)
        addi    t1, t1, 1
        sw      t1, 0(t0)               # count this call
        li      t0, 2
        blt     a0, t0, fib_base        # fib(0) = 0 and fib(1) = 1: return n itself
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        sw      s1, 4(sp)
        mv      s0, a0                  # s0 = n
        addi    a0, s0, -1
        jal     fibonacci
        mv      s1, a0                  # s1 = fib(n - 1)
        addi    a0, s0, -2
        jal     fibonacci               # a0 = fib(n - 2)
        add     a0, s1, a0
        lw      s1, 4(sp)
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
fib_base:
        ret
