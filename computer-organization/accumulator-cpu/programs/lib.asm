; Routines that the programs share. CALL leaves the return address in the word of the label, so every routine
; starts with a word of its own, and goes back by jumping through it.

; Writes the number in W, in decimal, with its sign.
print_number:   .word 0
                JNEG print_negative
print_positive: STORE number_left
                LOAD number_end             ; the digits are written from the last one to the first
                STORE number_digit
next_digit:     LOAD number_digit
                SUB #1
                STORE number_digit
                LOAD number_left
                REM #10
                JNEG digit_negative         ; only -32768 is still negative here
digit_ready:    ADD #'0'
                STORE (number_digit)
                LOAD number_left
                DIV #10
                JNEG flip_rest
rest_ready:     STORE number_left
                JZERO write_digits
                JUMP next_digit
write_digits:   LOAD number_digit
                CALL print_text
                JUMP (print_number)
print_negative: STORE number_left
                LOAD #'-'
                STORE CONSOLE_OUT
                LOAD #0
                SUB number_left             ; -32768 has no positive number in 16 bits and stays as it is
                JUMP print_positive
digit_negative: STORE number_minus
                LOAD #0
                SUB number_minus
                JUMP digit_ready
flip_rest:      STORE number_minus
                LOAD #0
                SUB number_minus
                JUMP rest_ready
number_left:    .word 0
number_minus:   .word 0
number_digit:   .word 0
                .space 5
number_stop:    .word 0                     ; ends the text of the digits
number_end:     .word number_stop

; Writes the text whose address is in W, one character per word, up to a zero.
print_text:     .word 0
                STORE text_next
next_letter:    LOAD (text_next)
                JZERO text_done
                STORE CONSOLE_OUT
                LOAD text_next
                ADD #1
                STORE text_next
                JUMP next_letter
text_done:      JUMP (print_text)
text_next:      .word 0

; Starts a new line.
print_line:     .word 0
                LOAD #'\n'
                STORE CONSOLE_OUT
                JUMP (print_line)
