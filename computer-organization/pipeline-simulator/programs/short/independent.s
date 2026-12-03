# Five instructions that need nothing from each other. The exit call needs a7, which is in the register
# file by then.
#   5 instructions + 4 cycles to fill the pipeline = 9 cycles, with or without forwarding

        .text
main:
        li      a7, 10                  # Exit
        li      t0, 1
        li      t1, 2
        li      t2, 3
        ecall
