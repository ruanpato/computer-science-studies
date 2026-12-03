# The largest of eight naps, in minutes, in MIPS. ../largest.s is the same program in RV32I, instruction by
# instruction where the two sets allow it.

        .data
naps:   .word   -20, 35, 90, 15, 240, 5, 239, 60        # the first one was owed

        .text
        .globl  main
main:
        la      $a0, naps
        li      $a1, 8
        jal     largest
        addu    $a0, $v0, $zero
        li      $v0, 1                  # print an integer
        syscall
        li      $a0, 10                 # a newline
        li      $v0, 11                 # print a character
        syscall
        li      $v0, 10                 # exit
        syscall

# largest: the largest element of an array of words.
#   reads:   $a0 = the address of the array, $a1 = how many elements, at least 1
#   returns: $v0 = the largest
#   changes: $a0, $t0 to $t3
largest:
        lw      $t0, 0($a0)             # $t0 = the largest so far
        sll     $t1, $a1, 2
        addu    $t1, $a0, $t1           # $t1 = the address after the last element
next:
        addiu   $a0, $a0, 4
        beq     $a0, $t1, done
        lw      $t2, 0($a0)
        slt     $t3, $t0, $t2           # 1 when this one is larger
        beq     $t3, $zero, next
        addu    $t0, $t2, $zero
        j       next
done:
        addu    $v0, $t0, $zero
        jr      $ra
