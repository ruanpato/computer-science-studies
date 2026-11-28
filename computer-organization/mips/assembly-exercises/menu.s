#
# Preserved registers                  | Registers not preserved
#     Saved: $s0~$s7                   |     Temporaries: $t0~$t7
#     Stack pointer: $sp               |     Arguments: $a0~$a3
#     Return address: $ra              |     Return values: $v0~$v1
# Stack above the stack pointer        | Stack below the stack pointer
#
.data
    msg_select_field_size:  .asciiz "Select the size of the field:\na) 5x5\nb) 7x7\nc) 9x9\n-> "
    msg_select_position:    .asciiz "Select a position of the minefield:\n-> "
    field_option:           .byte
.text
# main: calls menu, then ends the program with syscall 10.
#   changes: $v0, $ra
main:                                           # "main function"
        jal     menu                            # "Calls the menu function"

        # Tells the system that the program ended, "like return 0; at the end of a main function in C".
        li      $v0, 10
        syscall

# menu: shows the field sizes, reads the option into field_option with syscall 8 and prints it.
#   in: nothing; out: field_option
#   changes: $v0, $a0, $a1, $t0; returns with jr $ra
menu:                                           # "Menu function"
        # Shows the message to choose the size
        li      $v0, 4
        la      $a0, msg_select_field_size
        syscall                                 # Prints the message

        # Reads the character of the selected size
        li      $v0, 8
        la      $a0, field_option
        li      $a1, 1
        syscall
        move    $t0, $v0

        # Shows the choice
        li      $v0, 4
        la      $a0, field_option
        syscall

        # Condition
        #
        # slt     $t3, $s5, $zero               # Tests whether k($s5) == 0($zero)
        # bne     $t3, $zero, k_is_zero         # If k == 0, goes to k_is_zero
        #

        jr      $ra
