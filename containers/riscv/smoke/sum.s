# Adds the words of an array, stores the total and prints it.
        .data
values: .word 3, 1, 4, 1, 5, 9, 2, 6
count:  .word 8
total:  .word 0
label:  .asciz "sum = "

        .text
        .globl main
main:
        la   t0, values
        lw   t1, count
        li   t2, 0
loop:
        beqz t1, done
        lw   t3, 0(t0)
        add  t2, t2, t3
        addi t0, t0, 4
        addi t1, t1, -1
        j    loop
done:
        sw   t2, total, t4
        li   a7, 4
        la   a0, label
        ecall
        mv   a0, t2
        li   a7, 1
        ecall
        li   a0, 10
        li   a7, 11
        ecall
        li   a7, 10
        ecall
