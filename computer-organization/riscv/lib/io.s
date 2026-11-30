# Input and output routines shared by the programs: reading an integer within a range, and printing an
# integer padded with spaces to a width. Every routine follows the RISC-V calling convention.

        .data
        .align 2
powers_of_ten:
        .word   10, 100, 1000, 10000, 100000, 1000000, 10000000, 100000000
        .word   0x3b9aca00              # 10^9
range_expected: .asciz "Expected a number from "
range_to:       .asciz " to "
range_got:      .asciz ", got "
range_end:      .asciz ".\n"

        .text
        .globl  read_int_between
        .globl  digit_count
        .globl  print_padded

# read_int_between: reads one integer from standard input. When it is outside [low, high], it prints the
# range it expected and ends the program with exit status 1.
#   reads:   a0 = low, a1 = high
#   returns: a0 = the integer
#   changes: a7, t0 to t2
read_int_between:
        mv      t0, a0                  # t0 = low
        mv      t1, a1                  # t1 = high
        li      a7, 5                   # ReadInt
        ecall
        blt     a0, t0, rib_out_of_range
        bgt     a0, t1, rib_out_of_range
        ret
rib_out_of_range:
        mv      t2, a0                  # t2 = the number that was read
        la      a0, range_expected
        li      a7, 4                   # PrintString
        ecall
        mv      a0, t0
        li      a7, 1                   # PrintInt
        ecall
        la      a0, range_to
        li      a7, 4
        ecall
        mv      a0, t1
        li      a7, 1
        ecall
        la      a0, range_got
        li      a7, 4
        ecall
        mv      a0, t2
        li      a7, 1
        ecall
        la      a0, range_end
        li      a7, 4
        ecall
        li      a0, 1
        li      a7, 93                  # Exit2, with the status in a0
        ecall

# digit_count: the number of characters of an integer written in decimal, with its minus sign.
#   reads:   a0 = the integer
#   returns: a0 = the number of characters, from 1 to 11
#   changes: t0 to t3
digit_count:
        li      t0, 1                   # t0 = characters so far
        bgez    a0, dc_magnitude
        addi    t0, t0, 1               # the minus sign
        neg     a0, a0                  # -2^31 stays 2^31, which bltu below reads as unsigned
dc_magnitude:
        la      t1, powers_of_ten       # t1 = the next power of ten
        addi    t2, t1, 36              # t2 = the end of the table, 9 words further
dc_loop:
        beq     t1, t2, dc_done
        lw      t3, 0(t1)
        bltu    a0, t3, dc_done         # the value is below this power: no more digits
        addi    t0, t0, 1
        addi    t1, t1, 4
        j       dc_loop
dc_done:
        mv      a0, t0
        ret

# print_padded: prints an integer with spaces before it, so that it takes at least `width` characters.
#   reads:   a0 = the integer, a1 = the width
#   changes: a0, a7, t0 to t3
#   stack:   16 bytes for ra, s0 and s1
print_padded:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        sw      s1, 4(sp)
        mv      s0, a0                  # s0 = the integer
        mv      s1, a1                  # s1 = the width
        jal     digit_count             # a0 = the characters of the integer
        sub     s1, s1, a0              # s1 = the spaces to print
pp_space:
        blez    s1, pp_value
        li      a0, 32                  # a space
        li      a7, 11                  # PrintChar
        ecall
        addi    s1, s1, -1
        j       pp_space
pp_value:
        mv      a0, s0
        li      a7, 1                   # PrintInt
        ecall
        lw      s1, 4(sp)
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
