; Every instruction in every mode it has, each result stored in a word of its own.
start:          LOAD #-5                    ; immediate numbers
                STORE loaded
                ADD #12
                STORE added
                SUB #20
                STORE subtracted
                MUL #-7
                STORE multiplied
                DIV #-4
                STORE divided
                LOAD #-23
                REM #7
                STORE rest
                AND #0x1F0
                STORE anded
                OR #0x00A
                STORE ored
                XOR #-1
                STORE xored

                LOAD twelve                 ; words of memory
                ADD five
                SUB seven
                MUL twelve
                DIV seven
                REM twelve
                OR sixteen
                AND twenty
                XOR seven
                STORE direct_result

                LOAD (to_twelve)            ; words that a pointer finds
                ADD (to_five)
                SUB (to_seven)
                MUL (to_twelve)
                DIV (to_seven)
                REM (to_twelve)
                OR (to_sixteen)
                AND (to_twenty)
                XOR (to_seven)
                STORE (to_result)

                LOAD #0                     ; jumps, each one over an instruction that would spoil W
                JZERO zero_taken
                LOAD #99
zero_taken:     JNEG never
                JZERO (to_zero_again)
                LOAD #99
zero_again:     SUB #1
                JZERO never
                JNEG negative_taken
                LOAD #99
negative_taken: JNEG (to_negative)
                LOAD #99
negative_again: JUMP (to_calls)
never:          LOAD #77
                HALT

calls:          CALL add_ten
                CALL (to_add_ten)
                STORE called
                LOAD CONSOLE_OUT            ; a device that is only written reads as zero
                STORE silence
                LOAD RANDOM
                STORE random_1
                LOAD (to_random)
                STORE random_2
                LOAD CONSOLE_IN
                STORE (to_console)
                STORE typed
                LOAD (to_input)
                STORE CONSOLE_OUT
                LOAD CONSOLE_IN             ; the end of the line, and then of the input
                STORE line_end
                LOAD CONSOLE_IN
                STORE ended
                LOAD called
                HALT

add_ten:        .word 0
                ADD #10
                JUMP (add_ten)

twelve:         .word 12
five:           .word 5
seven:          .word 7
sixteen:        .word 16
twenty:         .word 20
to_twelve:      .word twelve
to_five:        .word five
to_seven:       .word seven
to_sixteen:     .word sixteen
to_twenty:      .word twenty
to_result:      .word indirect_result
to_zero_again:  .word zero_again
to_negative:    .word negative_again
to_calls:       .word calls
to_add_ten:     .word add_ten
to_random:      .word RANDOM
to_console:     .word CONSOLE_OUT
to_input:       .word CONSOLE_IN

loaded:         .space 1
added:          .space 1
subtracted:     .space 1
multiplied:     .space 1
divided:        .space 1
rest:           .space 1
anded:          .space 1
ored:           .space 1
xored:          .space 1
direct_result:  .space 1
indirect_result: .space 1
called:         .space 1
silence:        .space 1
random_1:       .space 1
random_2:       .space 1
typed:          .space 1
line_end:       .space 1
ended:          .space 1
