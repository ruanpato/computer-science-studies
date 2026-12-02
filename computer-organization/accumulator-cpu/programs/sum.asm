; Adds the numbers from 1 to LAST, one per turn of a loop: the sum that a datapath and a control unit are
; usually built for first.
.equ LAST 100

start:          LOAD #LAST
                STORE number
add_next:       LOAD total
                ADD number
                STORE total
                LOAD number
                SUB #1
                STORE number
                JZERO done
                JUMP add_next
done:           LOAD total
                CALL print_number
                CALL print_line
                LOAD total
                HALT

number:         .word 0
total:          .word 0

.include "lib.asm"
