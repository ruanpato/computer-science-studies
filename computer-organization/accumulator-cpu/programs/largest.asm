; The largest number of a list, and its position counting from 0: the pointer is a word of memory, and (pointer) is the word it
; points at.
.equ COUNT 8

start:          LOAD (pointer)              ; the first one is the largest so far
                STORE largest
                LOAD #0
                STORE position
                STORE index
compare:        LOAD index
                SUB #COUNT
                JZERO done
                LOAD largest
                SUB (pointer)               ; negative when this one is larger
                JNEG new_largest
advance:        LOAD pointer
                ADD #1
                STORE pointer
                LOAD index
                ADD #1
                STORE index
                JUMP compare
new_largest:    LOAD (pointer)
                STORE largest
                LOAD index
                STORE position
                JUMP advance

done:           LOAD message_1
                CALL print_text
                LOAD largest
                CALL print_number
                LOAD message_2
                CALL print_text
                LOAD position
                CALL print_number
                CALL print_line
                LOAD largest
                HALT

pointer:        .word naps
index:          .word 0
largest:        .word 0
position:       .word 0
naps:           .word -20, 35, 90, 15, 240, 5, 239, 60   ; minutes of each nap; the first one was owed
message_1:      .word text_1
message_2:      .word text_2
text_1:         .string "The longest nap took "
text_2:         .string " minutes, in position "

.include "lib.asm"
