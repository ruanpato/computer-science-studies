# One branch, not taken: all 6 instructions run.
#   guessed not taken: 6 + 4 = 10 cycles
#   guessed taken:     6 + 4 + 2 = 12 cycles; the slot after the branch was already lost in decode, and the
#                      target, fetched next, is thrown away

        .text
main:
        li      a7, 10                  # Exit
        bne     zero, zero, over
        li      t0, 1
        li      t1, 2
over:
        li      t2, 3
        ecall
