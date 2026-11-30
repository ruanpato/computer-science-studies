# Multiplication by shifts and adds. RV32I, the base integer instruction set, has no multiply
# instruction: `mul` belongs to the M extension, which these programs do not use.

        .text
        .globl  multiply

# multiply: the product of two integers modulo 2^32, which is also the low word of the signed product.
# For each bit k of b that is 1, it adds a shifted left by k bits.
#   reads:   a0 = a, a1 = b
#   returns: a0 = a x b
#   changes: a1, t0, t1
multiply:
        li      t0, 0                   # t0 = the product so far
mul_loop:
        beqz    a1, mul_done            # no bit of b left
        andi    t1, a1, 1
        beqz    t1, mul_shift
        add     t0, t0, a0              # this bit is 1: add a << k
mul_shift:
        slli    a0, a0, 1               # a << (k + 1)
        srli    a1, a1, 1               # the next bit of b, with zeros coming in from the left
        j       mul_loop
mul_done:
        mv      a0, t0
        ret
