# Arithmetic and text of unsigned 64-bit numbers on a 32-bit processor. A number takes two registers: the
# low word first and then the high word, as the calling convention pairs them. The M extension gives the
# two halves of a 32 x 32 product, `mul` and `mulhu`, and the unsigned division, `divu` and `remu`.

        .text
        .globl  mul_add
        .globl  format_grouped

# mul_add: x * m + y modulo 2^64, the step of both recurrences. The high word of x only reaches the high
# word of the product, and a sum carried when it ended below one of its terms.
#   reads:   a0, a1 = x, a2 = m, 32 bits without a sign, a3, a4 = y
#   returns: a0, a1 = x * m + y
#   changes: t0
mul_add:
        mulhu   t0, a0, a2              # t0 = the high word of (low word of x) * m
        mul     a1, a1, a2
        add     a1, a1, t0              # a1 = the high word of x * m
        mul     a0, a0, a2              # a0 = the low word of x * m
        add     a0, a0, a3
        sltu    t0, a0, a3              # t0 = 1 when the low words carried
        add     a1, a1, a4
        add     a1, a1, t0
        ret

# format_grouped: writes a number in decimal, with a comma between groups of three digits, as the last
# characters of a buffer, and a zero byte after them. The digits come from the last to the first, as the
# remainders of divisions by ten. Each division takes the number in three parts, the high word and the two
# halves of the low word, because `divu` divides 32 bits: a remainder is below 10, so it fits with the next
# 16 bits in one register.
#   reads:   a0, a1 = the number, a2 = the address after the end of the buffer, of 27 bytes or more
#   returns: a0 = the address of the first character, a1 = how many characters, without the zero byte
#   changes: a2, t0 to t6
format_grouped:
        addi    a2, a2, -1              # a2 = the place of the character written last
        sb      zero, 0(a2)
        mv      t6, a2                  # t6 = the end of the text
        li      t5, 10
        li      t4, 3                   # t4 = digits that still fit in this group
fg_digit:
        bnez    t4, fg_divide
        addi    a2, a2, -1
        li      t0, 44                  # a comma
        sb      t0, 0(a2)
        li      t4, 3
fg_divide:
        remu    t0, a1, t5              # t0 = the remainder so far
        divu    a1, a1, t5              # the high word of the quotient
        slli    t0, t0, 16
        srli    t1, a0, 16
        or      t0, t0, t1              # the remainder and the upper half of the low word
        divu    t1, t0, t5              # t1 = 16 more bits of the quotient
        remu    t0, t0, t5
        slli    t0, t0, 16
        slli    t2, a0, 16
        srli    t2, t2, 16
        or      t0, t0, t2              # the remainder and the lower half of the low word
        divu    t2, t0, t5              # t2 = the last 16 bits of the quotient
        remu    t0, t0, t5              # t0 = the digit
        slli    t1, t1, 16
        or      a0, t1, t2
        addi    t0, t0, 48              # the character of the digit
        addi    a2, a2, -1
        sb      t0, 0(a2)
        addi    t4, t4, -1
        or      t0, a0, a1
        bnez    t0, fg_digit            # the quotient is not 0 yet
        sub     a1, t6, a2
        mv      a0, a2
        ret
