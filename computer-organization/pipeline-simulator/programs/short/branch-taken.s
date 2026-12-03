# One branch, taken, which skips two instructions: 4 instructions run.
#   guessed not taken: 4 + 4 + 2 = 10 cycles; execute finds out, and two fetched instructions are thrown away
#   guessed taken:     4 + 4 + 1 = 9 cycles; decode sends the fetch to the target, one cycle late

        .text
main:
        li      a7, 10                  # Exit
        beq     zero, zero, over
        li      t0, 1                   # skipped
        li      t1, 2                   # skipped
over:
        li      t2, 3
        ecall
