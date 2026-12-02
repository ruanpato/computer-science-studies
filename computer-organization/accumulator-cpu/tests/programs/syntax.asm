; What the assembler accepts, one thing per line; the test compares the words it makes.
.equ TEN 10
.equ TWENTY TEN + TEN
start:  load #TWENTY-1      ; instructions in lower case
        LOAD #'a'
        LOAD #'\n'
        LOAD #';'           ; not a comment
        LOAD #0x1FF
        LOAD #-512
        ADD start+3
        ADD ( pointer )
alone:
        JUMP alone
pointer: .word start
        .word 0xFFFF, -1, 65535, -32768, '\\', ',', TWENTY + 'A' - 1
        .string "a;\"b\"\n"
        .space 2
        halt
