# The value of a load leaves the memory stage one cycle after execute, so the add right after it waits one
# cycle even with forwarding.
#   with forwarding:    5 + 4 + 1 = 10 cycles
#   without forwarding: lw waits 2 cycles for t0 and add 2 for t1: 5 + 4 + 4 = 13 cycles

        .data
snacks: .word   21                      # at 0x10010000

        .text
main:
        li      a7, 10                  # Exit
        lui     t0, 0x10010             # t0 = the address of snacks
        lw      t1, 0(t0)
        add     t2, t1, t1              # 42
        ecall
