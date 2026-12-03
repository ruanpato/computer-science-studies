# The load of load-use.s with an instruction between it and the add: the pipeline has something to do
# while the value arrives.
#   with forwarding:    6 + 4 = 10 cycles, no stall
#   without forwarding: lw waits 2 cycles for t0 and add only 1 for t1: 10 + 3 = 13 cycles

        .data
snacks: .word   21                      # at 0x10010000

        .text
main:
        li      a7, 10                  # Exit
        lui     t0, 0x10010             # t0 = the address of snacks
        lw      t1, 0(t0)
        li      t3, 7                   # needs nothing from the load
        add     t2, t1, t1              # 42
        ecall
