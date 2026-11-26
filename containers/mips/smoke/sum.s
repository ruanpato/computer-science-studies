# Adds the words of an array and prints the total.
        .data
values: .word 3, 1, 4, 1, 5, 9, 2, 6
count:  .word 8
label:  .asciiz "sum = "

        .text
        .globl main
main:
        la   $t0, values
        lw   $t1, count
        li   $t2, 0
loop:
        beqz $t1, done
        lw   $t3, 0($t0)
        add  $t2, $t2, $t3
        addi $t0, $t0, 4
        addi $t1, $t1, -1
        j    loop
done:
        li   $v0, 4
        la   $a0, label
        syscall
        move $a0, $t2
        li   $v0, 1
        syscall
        li   $a0, 10
        li   $v0, 11
        syscall
        li   $v0, 10
        syscall
