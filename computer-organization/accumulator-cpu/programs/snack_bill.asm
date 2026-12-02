; What each raccoon pays for the midnight snacks: the snacks times the price, shared, minus a coupon.
;   share = (snacks * 3) / raccoons - 2
; The numbers in the instructions are constants; the others are in memory.
start:          LOAD snacks
                MUL #3
                DIV raccoons
                SUB #2
                STORE share
                LOAD message
                CALL print_text
                LOAD share
                CALL print_number
                CALL print_line
                LOAD share
                HALT

snacks:         .word 42
raccoons:       .word 5
share:          .word 0
message:        .word message_text
message_text:   .string "Each raccoon pays "

.include "lib.asm"
