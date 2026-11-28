# One instruction of each kind that the programs of this work use, so that MARS assembles them and the test
# can compare their machine code with the table of the note on MIPS assembly. It is never run.
# Each line holds one instruction; labels stand on lines of their own, so that the test can pair the
# instructions with the words that MARS writes, in order.
.text
start:
    add     $s1, $s2, $s3
    sub     $s1, $s2, $s3
    addi    $s1, $s2, 10
    addu    $s1, $s2, $s3
    addiu   $s1, $s2, 10
    mult    $s2, $s3
    div     $s2, $s3
    mfhi    $s1
    mflo    $s1
    and     $s1, $s2, $s3
    or      $s1, $s2, $s3
    andi    $s1, $s2, 10
    ori     $s1, $s2, 10
    sll     $s1, $s2, 2
    srl     $s1, $s2, 2
    lw      $s1, 100($s2)
    sw      $s1, 100($s2)
    lui     $s1, 100
    slt     $s1, $s2, $s3
    slti    $s1, $s2, 10
    beq     $s1, $s2, skip
    bne     $s1, $s2, skip
    nop
skip:
    j       start
    jal     start
    jr      $ra
    syscall
