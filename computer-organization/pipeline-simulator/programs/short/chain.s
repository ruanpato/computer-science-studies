# Each of add, sub and xor needs the result of the instruction right before it.
#   with forwarding:    6 + 4 = 10 cycles, no stall
#   without forwarding: each of the three waits 2 cycles for the register file: 10 + 6 = 16 cycles

        .text
main:
        li      a7, 10                  # Exit
        li      t0, 5
        add     t1, t0, t0              # 10
        sub     t2, t1, t0              # 5
        xor     t3, t2, t1              # 15
        ecall
