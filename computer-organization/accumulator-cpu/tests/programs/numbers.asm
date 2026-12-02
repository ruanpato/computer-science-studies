; print_number on the numbers where a decimal conversion goes wrong first.
start:          LOAD (next)
                SUB #end_mark
                JZERO done
                LOAD (next)
                CALL print_number
                CALL print_line
                LOAD next
                ADD #1
                STORE next
                JUMP start
done:           HALT

.equ end_mark 123
next:           .word numbers
numbers:        .word 0, 7, 10, -1, -10, 1009, 32767, -32767, -32768, 99, end_mark

.include "../../programs/lib.asm"
