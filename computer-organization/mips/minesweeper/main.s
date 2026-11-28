# Header of the saved registers in use:
# $s0 = n
# $s1 = n*n
# $s2 = Number of valid moves
# $s3 = 
# $s4 = 
# $s5 = Bomb counter
# $s6 = system_matrix
# $s7 = user_matrix
.data
    # Função professor
    semente:		.asciiz		"\nEntre com a semente da funcao Rand: "
    espaco:			.asciiz		" "
    nova_linha:		.asciiz		"\n"
    posicao:		.asciiz		"\nPosicao: "
    salva_S0:		.word		0
    salva_ra:		.word		0
    salva_ra1:		.word		0
    # Função professor
    # Messages
    msg_bar_5:              .asciiz "\n  |---------|"
    msg_bar_7:              .asciiz "\n  |-------------|"
    msg_bar_9:              .asciiz "\n  |-----------------|"
    msg_test:               .asciiz "\n----TEST----\n"
    msg_test_end_main:      .asciiz "\n----END_MAIN----\n"
    msg_select_option:      .asciiz "\nEnter the size you want the matrix to have\na) 5x5\nb) 7x7\nc) 9x9\n-> "
    msg_play_again:         .asciiz "\nTo play again enter 1, or to end the program enter 0\n-> "
    msg_select_row:         .asciiz "\nEnter the row (1 to n):\n-> "
    msg_select_column:      .asciiz "\nEnter the column (1 to n):\n-> "
    msg_defeat:             .asciiz "\nYou lost!\nMoves before the bomb: "
    msg_invalid_option:     .asciiz "\nInvalid option!\n"
    msg_victory:            .asciiz "\nCongratulations, you won!\n"
    # Arrays (matrices)
    move_count:             .word       0
    i_pos:                  .word       0
    j_pos:                  .word       0
    user_matrix:            .word '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?', '?'              # Matrix the user sees
    system_matrix:          .word '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0', '0'              # Matrix that drives the game logic
.text
jal		main				                        # jump to main and save position to $ra

main:
        # Select option #
        la		$a0, msg_select_option                  # Load the address of the .asciiz array with the option selection message
        li		$v0, 4                                  # $v0 = 4 Argument to print an array (string) via syscall (MARS)
        syscall                                         # Print the option selection message
        # Read option
        li		$v0, 12                                 # $v0 = 12 Argument to read a character
        syscall
        add     $s0, $v0, $zero                         # Save the input in $s0
        
        addi    $s2, $zero, 0                           # $s2 is the number of valid moves
        jal     option_to_n                             # Go to the 'function' and link the return to this line

        la      $a0, system_matrix                      # $a0 = system_matrix
        add     $a1, $s0, $zero                         # $a1 = n
        jal     insere_bombas                           # Insert the bombs
        jal     calculate_bombs                         # Calculate bombs
        
        jal     game_menu                               # Game menu

        #jal     print_user_matrix
        #jal     print_system_matrix
        
        #j       select_play_again                      # Check whether the user wants to play again    
        #la		$a0, msg_test_end_main                  # Load the address of the .asciiz array with the option selection message
        #li		$v0, 4                                  # $v0 = 4 Argument to print an array (string) via syscall (MARS)
        #syscall                                        # Print the option selection message



exit:   li      $v0, 10                             # $v0 = 10 Argument to end execution via syscall (MARS)
        syscall                                     # End execution
 
option_to_n:                                        # Take the option (a character) and convert it to N: a=5, b=7, c=9
    # Select option #
    li      $t0, 'a'                                # Load in $t0 to compare
    beq		$s0, $t0, option_a                      # if $s0 == $t0 then option_a
    li      $t0, 'A'                                # Load in $t0 to compare
    beq		$s0, $t0, option_a                      # if $s0 == $t0 then option_a
    li      $t0, 'b'                                # Load in $t0 to compare
    beq		$s0, $t0, option_b                      # if $s0 == $t0 then option_b
    li      $t0, 'B'                                # Load in $t0 to compare
    beq		$s0, $t0, option_b                      # if $s0 == $t0 then option_b
    li      $t0, 'c'                                # Load in $t0 to compare
    beq		$s0, $t0, option_c                      # if $s0 == $t0 then option_c
    li      $t0, 'C'                                # Load in $t0 to compare
    beq		$s0, $t0, option_c                      # if $s0 == $t0 then option_c

    option_a:
        addi    $s0, $zero, 5                       # $s0 = 5
        addi    $s1, $zero, 25                      # $s1 = n*n+1
        jr      $ra

    option_b:
        addi    $s0, $zero, 7                       # $s0 = 7
        addi    $s1, $zero, 49                      # $s1 = n*n
        jr      $ra
    option_c:
        addi    $s0, $zero, 9                       # $s0 = 9
        addi    $s1, $zero, 81                      # $s1 = n*n
        jr      $ra                                 # Return to where it was called



select_play_again:
    la      $a0, msg_play_again                                             # load the message address into a0
    li      $v0, 4                                                          # Syscall to print a string
    syscall
    li      $v0, 5                                                          # Syscall to read an integer
    syscall
    beq     $v0, $zero, exit                                                # If the option is zero, call the function that ends execution
    j       main                                                            # Otherwise go to main

game_menu:
    addi        $t0, $zero, 0                                               # i = 0
    sw          $t0, i_pos                                                  # i_pos = 0
    sw          $t0, j_pos                                                  # j_pos = 0
    addi        $s3, $zero, 0                                               # $s3 = 0
    sub         $s4, $s1, $s5                                               # $s4 = n*n-$s5
    li          $t9, '9'                                                    # 
    la          $s6, user_matrix                                            # 
    la          $s7, system_matrix                                          # 
    
    addi        $sp, $sp, 4                                                 # Increment the stack pointer
    sw          $ra, 0($sp)                                                 # Save the return address at the stack pointer
    jal         menu_loop                                                   # Call menu_loop and link back to this line
    lw          $ra, 0($sp)                                                 # Take the address saved at the stack pointer and put it in $ra
    addi        $sp, $sp, -4                                                # Decrement the stack pointer
    
    jr          $ra                                                         # return to $ra
    
    menu_loop:
        lw          $s3, move_count                                         # Load the move count and check whether it equals total positions minus bombs
        beq         $s3, $s4, victory_end                                   # If every possible valid move was made

        addi        $sp, $sp, 4                                             # Increment the stack pointer
        sw          $ra, 0($sp)                                             # Save the return address at the stack pointer
        jal         print_user_matrix                                       # Call menu_loop and link back to this line
        lw          $ra, 0($sp)                                             # Take the address saved at the stack pointer and put it in $ra
        addi        $sp, $sp, -4                                            # Decrement the stack pointer
        lw          $s3, move_count                                         # Load again, since print used it

        la      $a0, msg_select_row                                         # Load the address of msg_select_row
        li      $v0, 4                                                      # Call to print a string
        syscall

        li      $v0, 5                                                      # Call to read an integer
        syscall

        addi    $t0, $v0, -1                                                # Load the value read into $t0

        la      $a0, msg_select_column                                      # Load the address of msg_select_column
        li      $v0, 4                                                      # Call to print a string
        syscall

        li      $v0, 5                                                      # Call to read an integer
        syscall

        addi    $t1, $v0, -1                                                # Load the value read into $v1

        # i == $v0, j == $v1
        addi        $sp, $sp, 4                                             # Increment the stack pointer
        sw          $ra, 0($sp)                                             # Save the return address at the stack pointer
        jal         check_move                                              # Call menu_loop and link back to this line
        lw          $ra, 0($sp)                                             # Take the address saved at the stack pointer and put it in $ra
        addi        $sp, $sp, -4                                            # Decrement the stack pointer

        j       menu_loop                                                   # Back to the loop
        
    check_move:
        sw      $t0, i_pos                                                  # Save i in i_pos
        sw      $t1, j_pos                                                  # Save i in j_pos
        mult    $t0, $s0                                                    # i*n
        mflo    $t0                                                         # $v0 = i*n
        add     $t0, $t0, $t1                                               # $t0 = i*n+j
        sll     $t0, $t0, 2                                                 # $t0 = (i*n+j)*4

        la      $s6, system_matrix                                          #
        add     $t1, $s6, $t0                                               # Address + offset (system)
        lw      $t3, 0($t1)                                                 # Load Word (system)

        la      $s6, user_matrix                                            #
        add     $t2, $s6, $t0                                               # Address + offset (user)
        lw      $t4, 0($t2)                                                 # Load Word (user)

        beq     $t3, $t9, bomb_ends_game                                    # Bomb

        lw      $v0, i_pos                                                  # $v0 = i
        lw      $v1, j_pos                                                  # $v0 = j
        
        add     $a1, $zero, 0                                               # Zero invalid-position errors

        slt     $a0, $s0, $v0                                               # if (n < i)
        add     $a1, $a1, $a0                                               # Add one if n < j
        slt     $a0, $v0, $zero                                             # if (i < 0)
        add     $a1, $a1, $a0                                               # Add one if n < i

        slt     $a0, $v1, $zero                                             # if (j < 0)
        add     $a1, $a1, $a0                                               # Add one if n < j
        slt     $a0, $s0, $v1                                               # if (n < j)
        add     $a1, $a1, $a0                                               # Add one if n < i

        bne     $a1, $zero, invalid_option                                  # If it tries to access an invalid position

        beq     $t3, $t4, invalid_option                                    # Position already played
        
        addi    $s3, $s3, 1                                                 # Increment valid moves
        sw      $s3, move_count                                             # Save the incremented value

        sw      $t3, 0($t2)                                                 # Put the value on the board (user)
        beq     $s3, $s4, victory_end                                       # If every possible valid move was made
        jr      $ra                                                         # Back to the loop

        bomb_ends_game:
            sw      $t3, 0($t2)                                             # Put the bomb on the board

            addi    $s3, $zero, 0                                           # Set
            
            addi    $sp, $sp, 4                                             # Increment sp
            sw      $ra, 0($sp)                                             # Put the value at sp
            jal     print_user_matrix
            lw      $ra, 0($sp)                                             # Get the value from sp
            addi    $sp, $sp, -4                                            # Decrement sp

            addi    $sp, $sp, 4                                             # Increment sp
            sw      $ra, 0($sp)                                             # Put the value at sp
            jal     print_system_matrix
            lw      $ra, 0($sp)                                             # Get the value from sp
            addi    $sp, $sp, -4                                            # Decrement sp
            
            la      $a0, msg_defeat                                         # Load msg
            li      $v0, 4                                                  # Call to print a string
            syscall
            
            lw      $a0, move_count                                         # $a0 = move_count
            li      $v0, 1                                                  # Call to print an int
            syscall

            li      $a0, '\n'                                               # 
            li      $v0, 11                                                 # Call to print a character
            syscall

            j       exit                                                    # End execution

        invalid_option:
            la      $a0, msg_invalid_option                                 #
            li      $v0, 4                                                  # String call
            syscall
            j       menu_loop                                               # Back to the loop

        victory_end:
            la      $a0, msg_victory                                        # 
            li      $v0, 4                                                  # String call
            syscall
            j       exit

print_user_matrix:
    # Print a line break
    li     $a0, '\n'                                        # Load the line break character into $a0
    li     $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
    syscall
    # Print 2 spaces for the indices:
    li     $a0, ' '                                         # Load the space character into $a0
    li     $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
    syscall
    syscall

    addi    $t0, $zero, 0                                   # Control variable (i)
    addi    $t1, $zero, 0                                   # Control variable (j)
    la      $s7, user_matrix                                # Matrix address
    addi    $t3, $zero, 0                                   # Shift logical left
    addi    $t4, $zero, 0                                   # Matrix address + shift left

    addi    $sp, $sp, 4                                     # Increment stack
    sw      $ra, 0($sp)                                     # Store the return address on top of the stack
    jal     print_user_matrix_column_indices                # Call function
    lw      $ra, 0($sp)                                     # Load the return address from the top of the stack into $ra
    addi    $sp, $sp, -4                                    # Decrement stack

    addi    $sp, $sp, 4                                     # Increment stack
    sw      $ra, 0($sp)                                     # Store the return address on top of the stack
    jal     print_user_matrix_separator                     # Call function
    lw      $ra, 0($sp)                                     # Load the return address from the top of the stack into $ra
    addi    $sp, $sp, -4                                    # Decrement stack

    addi    $sp, $sp, 4                                     # Increment stack
    sw      $ra, 0($sp)                                     # Store the return address on top of the stack
    jal     print_user_matrix_rows                          # Call function
    lw      $ra, 0($sp)                                     # Load the return address from the top of the stack into $ra
    addi    $sp, $sp, -4                                    # Decrement stack

    jr      $ra                                             # Return to the address in $ra
    
    print_user_matrix_rows:
        addi    $t1, $zero, 0                                    # j = 0
        mult    $s0, $t0                                         # n*i
        mflo    $s3                                              # $s3 = n*i
        beq     $t0, $s0, end_print_user_matrix_rows             #
        # Print a line break
        li      $a0, '\n'                                        # Load the line break character into $a0
        li      $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
        syscall
        # Print row index
        addi    $a0, $t0, 1                                      # $a0 gets the row value (i)
        li      $v0, 1                                           # $v0 = 1 Argument to print an integer via syscall (MARS)
        syscall
        # Print a space
        li      $a0, ' '                                         # Load the space character into $a0
        li      $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
        syscall
        # Print a bar
        li      $a0, '|'                                         # Load the bar character into $a0
        li      $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
        syscall

        addi    $sp, $sp, 4                                     # Increment stack
        sw      $ra, 0($sp)                                     # Store the return address on top of the stack
        jal     print_user_matrix_values                        # Call function
        lw      $ra, 0($sp)                                     # Load the return address from the top of the stack into $ra
        addi    $sp, $sp, -4                                    # Decrement stack

        addi    $sp, $sp, 4                                     # Increment stack
        sw      $ra, 0($sp)                                     # Store the return address on top of the stack
        jal     print_user_matrix_separator                     # Call function
        lw      $ra, 0($sp)                                     # Load the return address from the top of the stack into $ra
        addi    $sp, $sp, -4                                    # Decrement stack
        
        addi    $t0, $t0, 1                                      # Increment i

        j       print_user_matrix_rows                           # Back to the loop

    print_user_matrix_values:
        beq     $t1, $s0, end_print_user_matrix_values           # j == n

        add     $t4, $t1, $s3                                    # $t4 = j+(i*n)

        sll     $t4, $t4, 2                                      # Shift logical left
        add     $t4, $s7, $t4                                    # $t4 = address+offset
        addi    $t1, $t1, 1                                      # Increment j by 1

        lw      $a0, 0($t4)                                      # Load the value into $a0
        li      $v0, 11                                          # Call to print a character
        syscall
        # Print a bar
        li      $a0, '|'                                         # Load the bar character into $a0
        li      $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
        syscall
        j       print_user_matrix_values                         # Back to the loop
    
        end_print_user_matrix_values:
            jr      $ra                                          # Return to the calling address in $ra

    end_print_user_matrix_rows:
        jr      $ra                                              # Return to the calling address in $ra

    print_user_matrix_column_indices:
        li     $a0, ' '                                         # Load the space character into $a0
        li     $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
        syscall
        addi    $a0, $t0, 1                                     # Index to print
        li      $v0, 1                                          # Call to print an integer
        syscall
        addi    $t0, $t0, 1                                     # Increment index
        bne     $t0, $s0, print_user_matrix_column_indices      # Back to the loop
        add     $t0, $zero, $zero                               # Reset $t0 to 0
        jr      $ra                                             # Go back to the return address

    print_user_matrix_separator:
        li      $a0, 5                                      # Load 5 into $a0 to compare
        beq     $a0, $s0, print_separator_size_5            # If the matrix size is 5, call the function
        li      $a0, 7                                      # Load 7 into $a0 to compare
        beq     $a0, $s0, print_separator_size_7            # If the matrix size is 7, call the function        
        li      $a0, 9                                      # Load 9 into $a0 to compare
        beq     $a0, $s0, print_separator_size_9            # If the matrix size is 9, call the function

print_system_matrix:
    # Print a line break
    li     $a0, '\n'                                        # Load the line break character into $a0
    li     $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
    syscall
    # Print 2 spaces for the indices:
    li     $a0, ' '                                         # Load the space character into $a0
    li     $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
    syscall
    syscall

    addi    $t0, $zero, 0                                   # Control variable (i)
    addi    $t1, $zero, 0                                   # Control variable (j)
    la      $s7, system_matrix                              # Matrix address
    addi    $t3, $zero, 0                                   # Shift logical left
    addi    $t4, $zero, 0                                   # Matrix address + shift left

    addi    $sp, $sp, 4                                     # Increment stack
    sw      $ra, 0($sp)                                     # Store the return address on top of the stack
    jal     print_system_matrix_column_indices              # Call function
    lw      $ra, 0($sp)                                     # Load the return address from the top of the stack into $ra
    addi    $sp, $sp, -4                                    # Decrement stack

    addi    $sp, $sp, 4                                     # Increment stack
    sw      $ra, 0($sp)                                     # Store the return address on top of the stack
    jal     print_system_matrix_separator                   # Call function
    lw      $ra, 0($sp)                                     # Load the return address from the top of the stack into $ra
    addi    $sp, $sp, -4                                    # Decrement stack

    addi    $sp, $sp, 4                                     # Increment stack
    sw      $ra, 0($sp)                                     # Store the return address on top of the stack
    jal     print_system_matrix_rows                        # Call function
    lw      $ra, 0($sp)                                     # Load the return address from the top of the stack into $ra
    addi    $sp, $sp, -4                                    # Decrement stack

    jr      $ra                                             # Return to the address in $ra
    
    print_system_matrix_rows:
        addi    $t1, $zero, 0                                    # j = 0
        mult    $s0, $t0                                         # n*i
        mflo    $s3                                              # $s3 = n*i
        beq     $t0, $s0, end_print_system_matrix_rows           #
        # Print a line break
        li      $a0, '\n'                                        # Load the line break character into $a0
        li      $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
        syscall
        # Print row index
        addi    $a0, $t0, 1                                      # $a0 gets the row value (i)
        li      $v0, 1                                           # $v0 = 1 Argument to print an integer via syscall (MARS)
        syscall
        # Print a space
        li      $a0, ' '                                         # Load the space character into $a0
        li      $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
        syscall
        # Print a bar
        li      $a0, '|'                                         # Load the bar character into $a0
        li      $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
        syscall

        addi    $sp, $sp, 4                                     # Increment stack
        sw      $ra, 0($sp)                                     # Store the return address on top of the stack
        jal     print_system_matrix_values                      # Call function
        lw      $ra, 0($sp)                                     # Load the return address from the top of the stack into $ra
        addi    $sp, $sp, -4                                    # Decrement stack

        addi    $sp, $sp, 4                                     # Increment stack
        sw      $ra, 0($sp)                                     # Store the return address on top of the stack
        jal     print_system_matrix_separator                   # Call function
        lw      $ra, 0($sp)                                     # Load the return address from the top of the stack into $ra
        addi    $sp, $sp, -4                                    # Decrement stack
        
        addi    $t0, $t0, 1                                      # Increment i

        j       print_system_matrix_rows                         # Back to the loop

    print_system_matrix_values:
        beq     $t1, $s0, end_print_system_matrix_values         # j == n

        add     $t4, $t1, $s3                                    # $t4 = j+(i*n)

        sll     $t4, $t4, 2                                      # Shift logical left
        add     $t4, $s7, $t4                                    # $t4 = address+offset
        addi    $t1, $t1, 1                                      # Increment j by 1

        lw      $a0, 0($t4)                                      # Load the value into $a0
        li      $v0, 11                                          # Call to print a character
        syscall
        # Print a bar
        li      $a0, '|'                                         # Load the bar character into $a0
        li      $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
        syscall
        j       print_system_matrix_values                       # Back to the loop
    
        end_print_system_matrix_values:
            jr      $ra                                          # Return to the calling address in $ra

    end_print_system_matrix_rows:
        jr      $ra                                              # Return to the calling address in $ra

    print_system_matrix_column_indices:
        li     $a0, ' '                                         # Load the space character into $a0
        li     $v0, 11                                          # $v0 = 11 Argument to print a character via syscall (MARS)
        syscall
        addi    $a0, $t0, 1                                     # Index to print
        li      $v0, 1                                          # Call to print an integer
        syscall
        addi    $t0, $t0, 1                                     # Increment index
        bne     $t0, $s0, print_system_matrix_column_indices    # Back to the loop
        add     $t0, $zero, $zero                               # Reset $t0 to 0
        jr      $ra                                             # Go back to the return address

    print_system_matrix_separator:
        li      $a0, 5                                      # Load 5 into $a0 to compare
        beq     $a0, $s0, print_separator_size_5            # If the matrix size is 5, call the function
        li      $a0, 7                                      # Load 7 into $a0 to compare
        beq     $a0, $s0, print_separator_size_7            # If the matrix size is 7, call the function        
        li      $a0, 9                                      # Load 9 into $a0 to compare
        beq     $a0, $s0, print_separator_size_9            # If the matrix size is 9, call the function

print_separator_size_5:
    la      $a0, msg_bar_5                                      # Load the address of msg_bar_5 into $a0
    li      $v0, 4                                              # Call to print a string
    syscall
    jr      $ra                                                 # Go back to the return address in $ra

print_separator_size_7:
    la      $a0, msg_bar_7                                      # Load the address of msg_bar_7 into $a0
    li      $v0, 4                                              # Call to print a string
    syscall
    jr      $ra                                                 # Go back to the return address in $ra

print_separator_size_9:
    la      $a0, msg_bar_9                                      # Load the address of msg_bar_9 into $a0
    li      $v0, 4                                              # Call to print a string
    syscall
    jr      $ra                                                 # Go back to the return address in $ra

calculate_bombs:
    addi    $t0, $zero, 0                       # Start i
    addi    $t1, $zero, 0                       # Start j
    addi    $t2, $zero, 0                       # 
    addi    $t3, $zero, 0                       # 
    addi    $t4, $zero, 4                       # $t4 == 4
    addi    $s3, $zero, 0                       # $s3 is the address+offset
    addi    $s5, $zero, 0                       # Bomb counter
    la      $s7, system_matrix                  # Address
    li      $t9, '9'                            # Value to compare
    li      $s6, '0'                            # Value to insert
    j       calculate_bombs_rows_loop           # Jump to the calculate-bombs rows loop

    calculate_bombs_rows_loop:
        beq     $t0, $s0, end_calculation                               # if (i == n) break 
        mult    $t0, $s0                                                # i*n
        mflo    $t3                                                     # $t3 = i*n
        j		calculate_bombs_columns_loop                            # jump to calculate_bombs_columns_loop
        
        calculate_bombs_columns_loop:
            beq     $t1, $s0, increment_calculate_bombs_rows_loop       # if (j == n)

            add     $t4, $t3, $t1                                       # (i*n)+j
            sll     $t4, $t4, 2                                         # ((i*n)+j)*4
            add     $s3, $s7, $t4                                       # Address + Offset
            lw      $a0, 0($s3)                                         # Load the value into $a0

            beq     $t9, $a0, bomb_found                                # if(value == '9')
            
            #### Checks ####

            addi    $sp, $sp, 4                                         # Increment Stack Pointer
            sw      $ra, 0($sp)                                         # Save $ra on top of $sp
            jal     check_above                                         # 
            lw      $ra, 0($sp)                                         # Load $ra from the top of $sp
            addi    $sp, $sp, -4                                        # Increment Stack Pointer

            addi    $sp, $sp, 4                                         # Increment Stack Pointer
            sw      $ra, 0($sp)                                         # Save $ra on top of $sp
            jal     check_below                                         # 
            lw      $ra, 0($sp)                                         # Load $ra from the top of $sp
            addi    $sp, $sp, -4                                        # Increment Stack Pointer

            addi    $sp, $sp, 4                                         # Increment Stack Pointer
            sw      $ra, 0($sp)                                         # Save $ra on top of $sp
            jal     check_left                                          # 
            lw      $ra, 0($sp)                                         # Load $ra from the top of $sp
            addi    $sp, $sp, -4                                        # Increment Stack Pointer

            addi    $sp, $sp, 4                                         # Increment Stack Pointer
            sw      $ra, 0($sp)                                         # Save $ra on top of $sp
            jal     check_right                                         #
            lw      $ra, 0($sp)                                         # Load $ra from the top of $sp
            addi    $sp, $sp, -4                                        # Increment Stack Pointer

            addi    $sp, $sp, 4                                         # Increment Stack Pointer
            sw      $ra, 0($sp)                                         # Save $ra on top of $sp
            jal     check_lower_left_diagonal                           #
            lw      $ra, 0($sp)                                         # Load $ra from the top of $sp
            addi    $sp, $sp, -4                                        # Increment Stack Pointer

            addi    $sp, $sp, 4                                         # Increment Stack Pointer
            sw      $ra, 0($sp)                                         # Save $ra on top of $sp
            jal     check_lower_right_diagonal                          # 
            lw      $ra, 0($sp)                                         # Load $ra from the top of $sp
            addi    $sp, $sp, -4                                        # Increment Stack Pointer

            addi    $sp, $sp, 4                                         # Increment Stack Pointer
            sw      $ra, 0($sp)                                         # Save $ra on top of $sp
            jal     check_upper_left_diagonal                           # 
            lw      $ra, 0($sp)                                         # Load $ra from the top of $sp
            addi    $sp, $sp, -4                                        # Increment Stack Pointer

            addi    $sp, $sp, 4                                         # Increment Stack Pointer
            sw      $ra, 0($sp)                                         # Save $ra on top of $sp
            jal     check_upper_right_diagonal                          # 
            lw      $ra, 0($sp)                                         # Load $ra from the top of $sp
            addi    $sp, $sp, -4                                        # Increment Stack Pointer

            sw      $s6, 0($s3)                                         # Store new value
            li      $s6, '0'
            j       increment_calculate_bombs_columns_loop

    bomb_found:
        addi    $s5, $s5, 1                                             # Bomb counter incremented
        j   increment_calculate_bombs_columns_loop                      # Increment

    # if(i-1 >= 0)
    check_above:
        addi    $t5, $t0, -1                        # i-1
        addi    $t6, $t1, 0                         # j
        slt     $t7, $t5, $zero                     # i-1 < 0 ? 1 : 0
        beq     $t7, $zero, check_nine              # If i-1 >= 0
        jr      $ra                                 # Return;

    # if(i+1 < n)
    check_below:
        addi    $t5, $t0, 1                         # i+1
        addi    $t6, $t1, 0                         # j
        slt     $t7, $t5, $s0                       # i+1 < n ? 1 : 0
        bne     $t7, $zero, check_nine              # If i+1 < n
        jr      $ra                                 # Return;

    # if(j-1 >= 0)
    check_left:
        addi    $t5, $t0, 0                         # i
        addi    $t6, $t1, -1                        # j-1
        slt     $t7, $t6, $zero                     # j-1 < 0 ? 1 : 0
        beq     $t7, $zero, check_nine              # If i-1 >= 0
        #slt     $t7, $t5, $zero                     # i < 0 ? 1 : 0
        #beq     $t7, $zero, check_left_1            # If i >= 0
        jr      $ra                                 # Return;
        #check_left_1:
        #    slt     $t7, $t6, $zero                 # j-1 < 0 ? 1 : 0
        #    beq     $t7, $zero, check_nine          # If i-1 >= 0
        #    jr      $ra                             # Return;

    # if(i < n && j+1 < n)
    check_right:
        addi    $t5, $t0, 0                         # i
        addi    $t6, $t1, 1                         # j+1
        slt     $t7, $t0, $s0                       # i < n ? 1 : 0
        bne     $t7, $zero, check_right_1           # If i < n
        jr      $ra                                 # Return;
        check_right_1:
            slt     $t7, $t6, $s0                   # j+1 < n ? 1 : 0
            bne     $t7, $zero, check_nine          # If j+1 < n
            jr      $ra                             # Return;
    
    # if(i-1 >= 0 && j-1 >= 0)
    check_upper_left_diagonal:
        addi    $t5, $t0, -1                    # i-1
        addi    $t6, $t1, -1                    # j-1
        slt     $t7, $t5, $zero                 # i-1 < 0 ? 1 : 0
        beq     $t7, $zero, check_upper_left_diagonal_1             # If i-1 >= 0
        jr      $ra                             # Return;
        check_upper_left_diagonal_1:
            slt     $t7, $t6, $zero             # j-1 < 0 ? 1 : 0
            beq     $t7, $zero, check_nine      # If j-1 >= 0
            jr      $ra                         # Return;
    
    # if(i+1 < n && j-1 >= 0)
    check_lower_left_diagonal:
        addi    $t5, $t0, 1                     # i+1
        addi    $t6, $t1, -1                    # j-1
        slt     $t7, $t5, $s0                   # i+1 < n ? 1 : 0
        bne     $t7, $zero, check_lower_left_diagonal_1             # If i+1 < n
        jr      $ra                             # Return;
        check_lower_left_diagonal_1:
            slt     $t7, $t6, $zero             # j-1 < 0 ? 1 : 0
            beq     $t7, $zero, check_nine      # If j-1 >= 0
            jr      $ra                         # Return;

    # if(i-1 >= 0 && j+1 < n)
    check_upper_right_diagonal:
        addi    $t5, $t0, -1                    # i-1
        addi    $t6, $t1, 1                     # j+1
        slt     $t7, $t5, $zero                 # i-1 < 0 ? 1 : 0
        beq     $t7, $zero, check_upper_right_diagonal_1           # If i-1 >= 0
        jr      $ra                             # Return;
        check_upper_right_diagonal_1:
            slt     $t7, $t6, $s0               # j+1 < n ? 1 : 0
            bne     $t7, $zero, check_nine      # If j+1 < n
            jr      $ra                         # Return;

    # if(i+1 < n && j+1 < n)
    check_lower_right_diagonal:
        addi    $t5, $t0, 1                     # i+1
        addi    $t6, $t1, 1                     # j+1
        slt     $t7, $t5, $s0                   # i+1 < n ? 1 : 0
        bne     $t7, $zero, check_lower_right_diagonal_1           # If j+1 < n
        jr      $ra                             # Return;
        check_lower_right_diagonal_1:
            slt     $t7, $t6, $s0               # j+1 < n ? 1 : 0
            bne     $t7, $zero, check_nine      # If j+1 < n
            jr      $ra                         # Return;

    check_nine:
        mult    $t5, $s0                        # i*n
        mflo    $t7                             # t7 = i*n
        add     $t7, $t7, $t6                   # i*n+j
        sll     $t7, $t7, 2                     # (i*n+j)*4
        add     $t7, $s7, $t7                   # Address+Offset
        lw      $t8, 0($t7)                     # t8 checks whether there is a 9 at the position
        beq     $t9, $t8, check_insertion       # Go to insertion
        jr      $ra                             # Return;

    check_insertion:
        li      $a0, '0'                        # load 0 to compare
        beq     $a0, $s6, increment_1           # $s6 becomes '1'
        li      $a0, '1'                        # load 0 to compare
        beq     $a0, $s6, increment_2           # $s6 becomes '2'
        li      $a0, '2'                        # load 0 to compare
        beq     $a0, $s6, increment_3           # $s6 becomes '3'
        li      $a0, '3'                        # load 0 to compare
        beq     $a0, $s6, increment_4           # $s6 becomes '4'
        li      $a0, '4'                        # load 0 to compare
        beq     $a0, $s6, increment_5           # $s6 becomes '5'
        li      $a0, '5'                        # load 0 to compare
        beq     $a0, $s6, increment_6           # $s6 becomes '6'
        li      $a0, '6'                        # load 0 to compare
        beq     $a0, $s6, increment_7           # $s6 becomes '7'
        li      $a0, '7'                        # load 0 to compare
        beq     $a0, $s6, increment_8           # $s6 becomes '8'
        jr      $ra
        increment_1:
            li      $s6, '1'                    # $s6 == 1
            jr      $ra                         # Return;
        increment_2:
            li      $s6, '2'                    # $s6 == 1
            jr      $ra                         # Return;
        increment_3:
            li      $s6, '3'                    # $s6 == 1
            jr      $ra                         # Return;
        increment_4:
            li      $s6, '4'                    # $s6 == 1
            jr      $ra                         # Return;
        increment_5:
            li      $s6, '5'                    # $s6 == 1
            jr      $ra                         # Return;
        increment_6:
            li      $s6, '6'                    # $s6 == 1
            jr      $ra                         # Return;
        increment_7:
            li      $s6, '7'                    # $s6 == 1
            jr      $ra                         # Return;
        increment_8:
            li      $s6, '8'                    # $s6 == 1
            jr      $ra                         # Return;

    increment_calculate_bombs_rows_loop:
        addi    $t1, $zero, 0                   # j = 0;
        addi    $t0, $t0, 1                     # i++;
        j       calculate_bombs_rows_loop       # Back to the loop

    increment_calculate_bombs_columns_loop:
        addi    $t1, $t1, 1                     # j++;
        j       calculate_bombs_columns_loop    # Back to the loop

    end_calculation:
        jr      $ra                             # Return to $ra


# The routine from here to the end of the file, and the data marked "Função professor", came with the
# assignment and stay as they were.
#########################
#     Insere Bomba      #
#########################			
#
#Le Numero de bombas (x)
#Le semente (a)
#while (bombas < x) 
#   sorteia linha
#   sorteia coluna
#   le posi��o pos = (L X tam + C) * 4
#   if(pos != 9)
#    	grava posicao pos = 9
#   bombas++  
#	
insere_bombas:
		la	$t0, salva_S0
		sw  $s0, 0($t0)		# salva conteudo de s0 na memoria
		la	$t0, salva_ra
		sw  $ra, 0($t0)		# salva conteudo de ra na memoria
		
		add $t0, $zero, $a0	# salva a0 em t0
		add $t1, $zero, $a1	# salva a1 em t1

		li	$v0, 1
		add $a0, $zero, $a1 #
		syscall		
		
		li	$v0, 4			# 
		la	$a0, nova_linha
		syscall			

verifica_menor_que_5:
		slti $t3, $t1, 5
		beq	 $t3, $0, verifica_maior_que_9
		addi $t1, $0, 5			#se tamanho do matriz_sistema menor que 5 atribui 5
		add  $a1, $0, $t1
verifica_maior_que_9:
		slti $t3, $t1, 9
		bne	 $t3, $0, testa_5
		addi $t1, $0, 9			
		add  $a1, $0, $t1
testa_5:
		addi $t3, $0, 5
		bne  $t1, $t3, testa_7
		addi $t2, $0, 10 # 10 bombas no matriz_sistema 5x5
		j	 pega_semente
testa_7:
		addi $t3, $0, 7
		bne  $t1, $t3, testa_9
		addi $t2, $0, 20 # 20 bombas no matriz_sistema 7x7
		j	 pega_semente
testa_9:
		addi $t3, $0, 9
		bne  $t1, $t3, else_qtd_bombas
		addi $t2, $0, 40 # 40 bombas no matriz_sistema 9x9
		j	 pega_semente
else_qtd_bombas:
		addi $t2, $0, 25 # seta para 25 bomas no else		
pega_semente:
		jal SEED
		add $t3, $zero, $zero # inicia contador de bombas com 0
INICIO_LACO:
		beq $t2, $t3, FIM_LACO
		
		add $a0, $zero, $t1 # carrega limite para %
		jal PSEUDO_RAND
		add $t4, $zero, $v0	# pega linha sorteada e coloca em t4
   		jal PSEUDO_RAND
		add $t5, $zero, $v0	# pega coluna sorteada e coloca em t5

################ imprime valores na tela (para debug somente)
	
#		li	$v0, 4			# mostra linha sorteada
#		la	$a0, posicao
#		syscall
#		li	$v0, 1
#		add $a0, $zero, $t4 #linha
#		syscall
#
#		add $a0, $zero, $t5 #coluna
#		syscall
#		
#		li	$v0, 4			# mostra coluna sorteada
#		la	$a0, espaco
#		syscall
#		li	$v0, 1		
#		add $a0, $zero, $t3 #linha
#		syscall
		
#######################	
	
		mult $t4, $t1
		mflo $t4
		add  $t4, $t4, $t5  # calcula (L * tam) + C
		add  $t4, $t4, $t4  # multtiplica por 2
		add  $t4, $t4, $t4  # multtiplica por 4
		add	 $t4, $t4, $t0	# calcula Base + deslocamento
		lw	$t5, 0($t4)		# Le posicao de memoria LxC

		
		#addi $t6, $zero, 9
        li   $t6, '9'
		beq  $t5, $t6, PULA_ATRIB
		sw   $t6, 0($t4)
		addi $t3, $t3, 1		
PULA_ATRIB:
		j	INICIO_LACO
FIM_LACO:


#		la   $a0, matriz_sistema
#		addi $a1, $zero, 7
#		jal MOSTRA_matriz_sistema	
		
		la	$t0, salva_S0
		lw  $s0, 0($t0)		# recupera conteudo de s0 da mem�ria
		la	$t0, salva_ra
		lw  $ra, 0($t0)		# recupera conteudo de ra da mem�ria		
		jr $ra
		



SEED:
	li	$v0, 4			# lendo semente da funcao rand
	la	$a0, semente
	syscall
	li	$v0, 5		#
	syscall
	add	$a0, $zero, $v0	# coloca semente de bombas em a0
	bne  $a0, $zero, DESVIA
	lui  $s0,  1		# carrega semente 100001
 	ori $s0, $s0, 34465	# 
	jr $ra	
DESVIA:
	add	$s0, $zero, $a0		# carrega semente passada em a0
	jr $ra
	


#
#fun��o que gera um n�mero randomico
#
 #int rand1(int lim) {
 # static long a = 100001; 
 #a = (a * 125) % 2796203; 
 #return ((a % lim) + 1); 
 #} // 
  
PSEUDO_RAND:
	addi $t6, $zero, 125  	# carrega 125
	lui  $t5,  42			# carrega fator: 2796203
	ori $t5, $t5, 43691 	#-
	
	mult  $s0, $t6			# a * 125
	mflo $s0				# a = (a * 125)
	div  $s0, $t5			# a % 2796203
	mfhi $s0				# a = (a % 2796203)
	div  $s0, $a0			# a % lim
	mfhi $v0                # v0 = a % lim
	jr $ra
	
### RAND PROFESSOR