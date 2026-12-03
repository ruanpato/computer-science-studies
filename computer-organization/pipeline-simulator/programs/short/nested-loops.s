# A loop of three turns inside a loop of four. The inner branch goes taken, taken, not taken, four times;
# the outer one goes taken, taken, taken, not taken.
#   one-bit: the inner branch is guessed wrong twice in each turn of the outer loop, when it ends and when
#            it starts again: 8 of 12; the outer one at the start and at the end: 10 of 16 wrong
#   two-bit: the inner branch is wrong at the very start and at each end: 5 of 12; the outer one 2 of 4:
#            7 of 16 wrong

        .text
main:
        li      a7, 10                  # Exit
        li      t0, 4                   # turns of the outer loop
outer:
        li      t1, 3                   # turns of the inner loop
inner:
        addi    t1, t1, -1
        bnez    t1, inner
        addi    t0, t0, -1
        bnez    t0, outer
        ecall
