# Reads two integers a and b and multiplies them by shifts and adds, printing each addition: for every
# bit k of b that is 1, the product receives a shifted left by k bits. Products wrap modulo 2^32.
#   input: a and b, one per line

        .data
intro:  .asciz  "Multiplication by shifts and adds. Type two integers, one per line.\n"
times_text:     .asciz " x "
colon_text:     .asciz ":\n"
bit_text:       .asciz "  bit "
add_text:       .asciz " of b is 1: add a << "
equals_text:    .asciz " = "
total_text:     .asciz ", total "

        .text
        .globl  main
# main: s0 = a, s1 = b, s2 = a << k, s3 = the bits of b not used yet, s4 = k, s5 = the product so far
main:
        la      a0, intro
        li      a7, 4                   # PrintString
        ecall
        li      a7, 5                   # ReadInt
        ecall
        mv      s0, a0
        li      a7, 5
        ecall
        mv      s1, a0
        jal     print_a_times_b
        la      a0, colon_text
        li      a7, 4
        ecall

        mv      s2, s0
        mv      s3, s1
        li      s4, 0
        li      s5, 0
loop:
        beqz    s3, done                # no bit of b left
        andi    t0, s3, 1
        beqz    t0, next
        add     s5, s5, s2
        la      a0, bit_text            # "  bit k of b is 1: add a << k = <a << k>, total <product>"
        li      a7, 4
        ecall
        mv      a0, s4
        li      a7, 1                   # PrintInt
        ecall
        la      a0, add_text
        li      a7, 4
        ecall
        mv      a0, s4
        li      a7, 1
        ecall
        la      a0, equals_text
        li      a7, 4
        ecall
        mv      a0, s2
        li      a7, 1
        ecall
        la      a0, total_text
        li      a7, 4
        ecall
        mv      a0, s5
        li      a7, 1
        ecall
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
next:
        slli    s2, s2, 1
        srli    s3, s3, 1               # a logical shift: a negative b takes 32 steps
        addi    s4, s4, 1
        j       loop
done:
        jal     print_a_times_b
        la      a0, equals_text
        li      a7, 4
        ecall
        mv      a0, s5
        li      a7, 1
        ecall
        li      a0, 10
        li      a7, 11
        ecall
        li      a7, 10                  # Exit
        ecall

# print_a_times_b: prints "a x b".
#   reads:   s0 = a, s1 = b
#   changes: a0, a7
print_a_times_b:
        mv      a0, s0
        li      a7, 1                   # PrintInt
        ecall
        la      a0, times_text
        li      a7, 4                   # PrintString
        ecall
        mv      a0, s1
        li      a7, 1
        ecall
        ret
