#for(x = 0; x < 10; x++)
#    A[x] = B[x] + x;

.data
    vector_A:               .space  40
# vector_B:             .space  40
    vector_B:               .word   31, 5, -2, 5, -10, 11, 30, 7, 0, -6

.text

# main: for x from 0 to 9, writes B[x] + x into A[x].
#   uses: $s0 = address of A, $s1 = address of B, $s2 = x, $t0 = loop condition,
#         $t1 = 4x, $t2 = B[x] + x, $t3 = address of B[x], then of A[x]
#   ends after the last instruction, without the exit syscall
main:
        la      $s0, vector_A                   # s0 holds the address of A[0]
        la      $s1, vector_B                   # s1 holds the address of B[0]
        add     $s2, $zero, $zero               # s2 holds x
loop_test:
        slti    $t0, $s2, 10                    # Tests the loop condition
        beq     $t0, $zero, end
        # Prepares the access to B[x]
        sll     $t1, $s2, 2                     # Multiplies x by 4
        # add     $t1, $s2, $s2                 # Multiplies x by 2
        # add     $t1, $t1, $t1                 # Multiplies x by 4
        add     $t3, $s1, $t1                   # Computes the address of B[x]
        # Reads B[x]
        lw      $t2, 0($t3)                     # Reads B[x]
        # Adds
        add     $t2, $t2, $s2                   # computes B[x]+x

        # Prepares the access to A[x]
        # sll     $t1, $s2, 2                   # Multiplies x by 4
        # add     $t1, $s2, $s2                 # Multiplies x by 2
        # add     $t1, $s1, $t1                 # Multiplies x by 4
        add     $t3, $s0, $t1                   # Computes the address of A[x]

        # Writes A[x]
        sw      $t2, 0($t3)                     # Writes A[x]
        # Updates the loop variable
        addi    $s2, $s2, 1                     # x = x + 1
        j       loop_test                       # Goes back to the line "loop_test"
end:
