; Writes a letter and then reaches a word that is not an instruction.
start:          LOAD #'A'
                STORE CONSOLE_OUT
                .word 0xF123
                LOAD #0
                HALT
