# A branch on the value of the load right before it: it waits for the value, and then it is taken. The two
# costs add up. 6 instructions run.
#   with forwarding, guessed not taken:    6 + 4 + 1 + 2 = 13 cycles
#   with forwarding, guessed taken:        6 + 4 + 1 + 1 = 12 cycles
#   without forwarding, guessed not taken: lw waits 2 and beqz 2: 6 + 4 + 4 + 2 = 16 cycles

        .data
crumbs: .word   0                       # at 0x10010000

        .text
main:
        li      a7, 10                  # Exit
        lui     t0, 0x10010             # t0 = the address of crumbs
        lw      t1, 0(t0)
        beqz    t1, over                # no crumbs: skip the cleaning
        li      t2, 1                   # skipped
        li      t3, 2                   # skipped
over:
        li      t4, 3
        ecall
