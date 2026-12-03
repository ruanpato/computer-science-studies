# A call and a return. jal goes where it points from decode and loses 1 cycle; ret is a jalr, whose address
# comes from a register, so it goes from execute and loses 2.
#   5 + 4 + 1 + 2 = 12 cycles, with or without forwarding: ret needs the ra that jal writes, and the cycle
#   lost after jal gives it the time to reach the register file

        .text
main:
        li      a7, 10                  # Exit
        jal     ra, nap
        ecall
nap:
        li      t0, 1
        ret
