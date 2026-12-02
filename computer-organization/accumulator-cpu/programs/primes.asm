; The prime numbers up to LAST, by the sieve of Eratosthenes: one word per number, 1 when a smaller number
; divides it.
.equ LAST 120

start:          LOAD #2
                STORE number
next_number:    LOAD number
                ADD sieve
                STORE place
                LOAD (place)
                JZERO prime
                JUMP advance

prime:          LOAD number
                CALL print_number
                LOAD #' '
                STORE CONSOLE_OUT
                LOAD found
                ADD #1
                STORE found
cross_out:      LOAD place                  ; every multiple, from the second one
                ADD number
                STORE place
                LOAD sieve_end
                SUB place
                JNEG advance
                LOAD #1
                STORE (place)
                JUMP cross_out

advance:        LOAD number
                ADD #1
                STORE number
                LOAD #LAST
                SUB number
                JNEG done
                JUMP next_number

done:           CALL print_line
                LOAD found
                HALT

number:         .word 0
place:          .word 0
found:          .word 0
sieve:          .word sieve_words           ; the word of the number 0
sieve_end:      .word sieve_words+LAST

.include "lib.asm"

sieve_words:    .space LAST+1
