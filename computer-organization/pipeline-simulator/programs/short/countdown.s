# A loop that goes round four times: the branch is taken three times and then not. 11 instructions run.
#   guessed not taken:             11 + 4 + 3 x 2 = 21 cycles
#   guessed taken, or backward:    11 + 4 + 3 x 1 + 2 = 20 cycles
#   two-bit counter, from 1:       wrong, right, right, wrong: 11 + 4 + 2 + 1 + 1 + 2 = 21 cycles
#   the same with a target buffer: a right guess of taken costs nothing: 11 + 4 + 2 + 2 = 19 cycles
#   without forwarding, guessed not taken: the first addi waits 2 cycles and each bnez 2: 21 + 10 = 31 cycles

        .text
main:
        li      a7, 10                  # Exit
        li      t0, 4
loop:
        addi    t0, t0, -1
        bnez    t0, loop
        ecall
