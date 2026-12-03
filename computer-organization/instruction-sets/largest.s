# The largest of eight naps, in minutes, in RV32I. mips/largest.s is the same program in MIPS, instruction by
# instruction where the two sets allow it, and accumulator-cpu/programs/largest.asm does the same work with
# an accumulator.

        .data
naps:   .word   -20, 35, 90, 15, 240, 5, 239, 60        # the first one was owed

        .text
        .globl  main
main:
        la      a0, naps
        li      a1, 8
        jal     largest
        li      a7, 1                   # PrintInt
        ecall
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        li      a7, 10                  # Exit
        ecall

# largest: the largest element of an array of words.
#   reads:   a0 = the address of the array, a1 = how many elements, at least 1
#   returns: a0 = the largest
#   changes: t0 to t2
largest:
        lw      t0, 0(a0)               # t0 = the largest so far
        slli    t1, a1, 2
        add     t1, a0, t1              # t1 = the address after the last element
next:
        addi    a0, a0, 4
        beq     a0, t1, done
        lw      t2, 0(a0)
        bge     t0, t2, next            # this one is not larger
        addi    t0, t2, 0
        jal     zero, next
done:
        addi    a0, t0, 0
        jalr    zero, 0(ra)
