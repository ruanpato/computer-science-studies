; One mistake per line; the test compares the messages.
start:  FETCH #1
        LOAD
        LOAD #512
        LOAD #-513
        LOAD nowhere
        LOAD 1024
        STORE #5
        HALT 3
start:  LOAD #1
ADD:    LOAD #1
        LOAD #3 4
        LOAD #'ab'
        .word 65536
        .word 1,,2
        .string hello
        .space 0
        .equ
        .align 4
        .include "missing.asm"
