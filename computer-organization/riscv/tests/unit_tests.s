# Unit tests of the routines of lib/: each group calls one routine with known arguments and compares
# what it returns with the expected value. Every call goes through call_checked, which also fails the
# group when the routine does not give back s0 to s11 and sp as the calling convention asks.
# Assemble it with the files of lib/: rars tests/unit_tests.s lib/*.s

        .data
        .align 2
group_name:     .word   0               # the address of the name of the current group
group_failures: .word   0
groups_passed:  .word   0
groups_failed:  .word   0
saved_sp:       .word   0               # sp before the call made by call_checked

# multiply: a, b and a x b modulo 2^32
multiply_cases:
        .word   13, 11, 143
        .word   0, 5, 0
        .word   5, 0, 0
        .word   -7, 6, -42
        .word   6, -7, -42
        .word   -8, -9, 72
        .word   65536, 65536, 0
        .word   46341, 46341, 0x80001219     # 46341^2 = 2^31 + 4633, which wraps
        .word   1, -1, -1
        .word   0x80000000, -1, 0x80000000   # -2^31 x -1 wraps to -2^31
        .eqv    MULTIPLY_CASES, 10

# digit_count: a value and its characters in decimal
digit_cases:
        .word   0, 1, 9, 1, 10, 2, -5, 2, 99, 2, 100, 3, -100, 4
        .word   0x3b9aca00, 10, 0x7fffffff, 10, 0x80000000, 11  # 10^9, 2^31 - 1, -2^31
        .eqv    DIGIT_CASES, 10

factorials:
        .word   1, 1, 2, 6, 24, 120, 720, 5040, 40320, 362880, 3628800, 39916800, 479001600
fibonacci_numbers:
        .word   0, 1, 1, 2, 3, 5, 8, 13, 21, 34, 55, 89, 144, 233, 377, 610, 987, 1597, 2584, 4181
        .word   6765, 10946, 17711, 28657, 46368, 75025

small:  .word   5, -3, 8, -3, 0
three:  .word   1, 2, 3
descending:
        .word   5, 4, 3, 2, 1
mixed:  .word   31, -4, 15, 0, 15, -4, 0x7fffffff, 0x80000000, 8, 1, 1, 99, -1, 42, 7, 3
mixed_sorted:
        .word   0x80000000, -4, -4, -1, 0, 1, 1, 3, 7, 8, 15, 15, 31, 42, 99, 0x7fffffff

multiply_name:  .asciz "multiply: products modulo 2^32, with negative factors"
digit_name:     .asciz "digit_count: characters of an integer, with the minus sign"
factorial_name: .asciz "factorial: n! for n from 0 to 12"
fibonacci_name: .asciz "fibonacci: fib(n) for n from 0 to 24"
calls_name:     .asciz "fibonacci: fib(n) takes 2 fib(n + 1) - 1 calls"
min_name:       .asciz "min_index: index and value of the first smallest element"
swap_name:      .asciz "swap: exchanges two positions, or none when they are the same"
sort_name:      .asciz "selection_sort: 0, 1, 5 and 16 elements, with repeated and extreme values"
ok_text:        .asciz "ok      "
failed_text:    .asciz "FAILED  "
case_text:      .asciz "        | case "
got_text:       .asciz ": got "
expected_text:  .asciz ", expected "
broken_text:    .asciz "        | a call did not give back s0 to s11 or sp\n"
passed_text:    .asciz " groups passed, "
summary_end:    .asciz " failed.\n"

        .text
        .globl  main
main:
        # multiply
        la      a0, multiply_name
        jal     begin_group
        la      s0, multiply_cases      # s0 = the next case
        li      s1, 0                   # s1 = the case number
mul_case:
        li      t0, MULTIPLY_CASES
        beq     s1, t0, mul_end
        lw      a0, 0(s0)
        lw      a1, 4(s0)
        la      a5, multiply
        jal     call_checked
        lw      a1, 8(s0)
        mv      a2, s1
        jal     expect
        addi    s0, s0, 12
        addi    s1, s1, 1
        j       mul_case
mul_end:
        jal     end_group

        # digit_count
        la      a0, digit_name
        jal     begin_group
        la      s0, digit_cases
        li      s1, 0
digit_case:
        li      t0, DIGIT_CASES
        beq     s1, t0, digit_end
        lw      a0, 0(s0)
        la      a5, digit_count
        jal     call_checked
        lw      a1, 4(s0)
        mv      a2, s1
        jal     expect
        addi    s0, s0, 8
        addi    s1, s1, 1
        j       digit_case
digit_end:
        jal     end_group

        # factorial
        la      a0, factorial_name
        jal     begin_group
        la      s0, factorials
        li      s1, 0                   # s1 = n
fact_case:
        li      t0, 13
        beq     s1, t0, fact_end
        mv      a0, s1
        la      a5, factorial
        jal     call_checked
        lw      a1, 0(s0)
        mv      a2, s1
        jal     expect
        addi    s0, s0, 4
        addi    s1, s1, 1
        j       fact_case
fact_end:
        jal     end_group

        # fibonacci, its results
        la      a0, fibonacci_name
        jal     begin_group
        la      s0, fibonacci_numbers
        li      s1, 0                   # s1 = n
fib_case:
        li      t0, 25
        beq     s1, t0, fib_end
        mv      a0, s1
        la      a5, fibonacci
        jal     call_checked
        lw      a1, 0(s0)
        mv      a2, s1
        jal     expect
        addi    s0, s0, 4
        addi    s1, s1, 1
        j       fib_case
fib_end:
        jal     end_group

        # fibonacci, its calls
        la      a0, calls_name
        jal     begin_group
        la      s0, fibonacci_numbers
        li      s1, 0
calls_case:
        li      t0, 25
        beq     s1, t0, calls_end
        la      t0, fib_calls
        sw      zero, 0(t0)
        mv      a0, s1
        la      a5, fibonacci
        jal     call_checked
        la      t0, fib_calls
        lw      a0, 0(t0)               # a0 = the calls made
        lw      a1, 4(s0)               # a1 = fib(n + 1)
        add     a1, a1, a1
        addi    a1, a1, -1              # a1 = 2 fib(n + 1) - 1
        mv      a2, s1
        jal     expect
        addi    s0, s0, 4
        addi    s1, s1, 1
        j       calls_case
calls_end:
        jal     end_group

        # min_index: four arrays, two checks each, numbered 0 and 1, 2 and 3, ...
        la      a0, min_name
        jal     begin_group
        la      a0, small               # 5 -3 8 -3 0: the first -3
        li      a1, 5
        li      a2, 1
        li      a3, -3
        li      a4, 0
        jal     check_min
        la      a0, small               # 8 -3 0
        addi    a0, a0, 8
        li      a1, 3
        li      a2, 1
        li      a3, -3
        li      a4, 2
        jal     check_min
        la      a0, small               # 5 alone
        li      a1, 1
        li      a2, 0
        li      a3, 5
        li      a4, 4
        jal     check_min
        la      a0, mixed               # -2^31 at index 7
        li      a1, 16
        li      a2, 7
        li      a3, 0x80000000
        li      a4, 6
        jal     check_min
        jal     end_group

        # swap
        la      a0, swap_name
        jal     begin_group
        la      a0, three
        li      a1, 0
        li      a2, 2
        la      a5, swap
        jal     call_checked            # 1 2 3 becomes 3 2 1
        la      a0, three
        li      a1, 1
        li      a2, 1
        la      a5, swap
        jal     call_checked            # the same position: still 3 2 1
        la      s0, three
        lw      a0, 0(s0)
        li      a1, 3
        li      a2, 0
        jal     expect
        lw      a0, 4(s0)
        li      a1, 2
        li      a2, 1
        jal     expect
        lw      a0, 8(s0)
        li      a1, 1
        li      a2, 2
        jal     expect
        jal     end_group

        # selection_sort
        la      a0, sort_name
        jal     begin_group
        la      a0, descending          # n = 0 leaves the array alone
        li      a1, 0
        la      a5, selection_sort
        jal     call_checked
        la      a0, descending          # n = 1 too
        li      a1, 1
        la      a5, selection_sort
        jal     call_checked
        la      s0, descending
        lw      a0, 0(s0)
        li      a1, 5
        li      a2, 0
        jal     expect
        lw      a0, 4(s0)
        li      a1, 4
        li      a2, 1
        jal     expect
        la      a0, descending          # 5 4 3 2 1 becomes 1 2 3 4 5
        li      a1, 5
        la      a5, selection_sort
        jal     call_checked
        li      s1, 0                   # s1 = i
desc_check:
        li      t0, 5
        beq     s1, t0, desc_done
        slli    t0, s1, 2
        add     t0, s0, t0
        lw      a0, 0(t0)
        addi    a1, s1, 1
        addi    a2, s1, 2               # cases 2 to 6
        jal     expect
        addi    s1, s1, 1
        j       desc_check
desc_done:
        la      a0, mixed
        li      a1, 16
        la      a5, selection_sort
        jal     call_checked
        la      s0, mixed
        la      s2, mixed_sorted
        li      s1, 0
mixed_check:
        li      t0, 16
        beq     s1, t0, mixed_done
        slli    t0, s1, 2
        add     t1, s0, t0
        add     t2, s2, t0
        lw      a0, 0(t1)
        lw      a1, 0(t2)
        addi    a2, s1, 7               # cases 7 to 22
        jal     expect
        addi    s1, s1, 1
        j       mixed_check
mixed_done:
        jal     end_group

        # summary
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        la      t0, groups_passed
        lw      a0, 0(t0)
        li      a7, 1                   # PrintInt
        ecall
        la      a0, passed_text
        li      a7, 4                   # PrintString
        ecall
        la      t0, groups_failed
        lw      a0, 0(t0)
        li      a7, 1
        ecall
        la      a0, summary_end
        li      a7, 4
        ecall
        la      t0, groups_failed
        lw      a0, 0(t0)
        snez    a0, a0                  # exit status 1 when a group failed
        li      a7, 93                  # Exit2
        ecall

# check_min: calls min_index and compares the index and the value with the expected ones.
#   reads:   a0 = base, a1 = n, a2 = the expected index, a3 = the expected value,
#            a4 = the number of the first of the two checks
#   changes: a0 to a5, a7, t0 to t6
#   stack:   16 bytes for ra, s0, s1 and s2
check_min:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        sw      s1, 4(sp)
        sw      s2, 0(sp)
        mv      s0, a2
        mv      s1, a3
        mv      s2, a4
        la      a5, min_index
        jal     call_checked
        mv      t0, a1                  # t0 = the value found
        mv      a1, s0
        mv      a2, s2
        mv      s0, t0
        jal     expect                  # the index
        mv      a0, s0
        mv      a1, s1
        addi    a2, s2, 1
        jal     expect                  # the value
        lw      s2, 0(sp)
        lw      s1, 4(sp)
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret

# begin_group: starts a group of checks.
#   reads:   a0 = the address of its name
#   changes: t0
begin_group:
        la      t0, group_name
        sw      a0, 0(t0)
        la      t0, group_failures
        sw      zero, 0(t0)
        ret

# expect: counts a failure of the group, and prints the case, when got differs from expected.
#   reads:   a0 = got, a1 = expected, a2 = the number of the case
#   changes: a0, a7, t0 to t3
expect:
        bne     a0, a1, ex_differs
        ret
ex_differs:
        mv      t0, a0
        mv      t1, a1
        mv      t2, a2
        la      a0, case_text
        li      a7, 4                   # PrintString
        ecall
        mv      a0, t2
        li      a7, 1                   # PrintInt
        ecall
        la      a0, got_text
        li      a7, 4
        ecall
        mv      a0, t0
        li      a7, 1
        ecall
        la      a0, expected_text
        li      a7, 4
        ecall
        mv      a0, t1
        li      a7, 1
        ecall
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        la      t0, group_failures
        lw      t3, 0(t0)
        addi    t3, t3, 1
        sw      t3, 0(t0)
        ret

# end_group: prints "ok" or "FAILED" and the name of the group, and adds it to the totals.
#   changes: a0, a7, t0, t1
end_group:
        la      t0, group_failures
        lw      t0, 0(t0)
        bnez    t0, eg_failed
        la      a0, ok_text
        la      t0, groups_passed
        j       eg_print
eg_failed:
        la      a0, failed_text
        la      t0, groups_failed
eg_print:
        lw      t1, 0(t0)
        addi    t1, t1, 1
        sw      t1, 0(t0)
        li      a7, 4                   # PrintString
        ecall
        la      t0, group_name
        lw      a0, 0(t0)
        ecall
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        ret

# call_checked: fills s0 to s11 with known values, calls the routine whose address is in a5 with the
# arguments a0 to a4, and then checks that s0 to s11 and sp hold what they held before the call. When
# they do not, it prints so and counts a failure of the group.
#   reads:   a0 to a4 = the arguments, a5 = the address of the routine
#   returns: a0, a1 = what the routine returned
#   changes: whatever the routine changes, and t0 to t6
#   stack:   64 bytes for ra and s0 to s11
call_checked:
        addi    sp, sp, -64
        sw      ra, 60(sp)
        sw      s0, 0(sp)
        sw      s1, 4(sp)
        sw      s2, 8(sp)
        sw      s3, 12(sp)
        sw      s4, 16(sp)
        sw      s5, 20(sp)
        sw      s6, 24(sp)
        sw      s7, 28(sp)
        sw      s8, 32(sp)
        sw      s9, 36(sp)
        sw      s10, 40(sp)
        sw      s11, 44(sp)
        li      s0, 0x5a5a0000          # a known value per register
        li      s1, 0x5a5a0001
        li      s2, 0x5a5a0002
        li      s3, 0x5a5a0003
        li      s4, 0x5a5a0004
        li      s5, 0x5a5a0005
        li      s6, 0x5a5a0006
        li      s7, 0x5a5a0007
        li      s8, 0x5a5a0008
        li      s9, 0x5a5a0009
        li      s10, 0x5a5a000a
        li      s11, 0x5a5a000b
        la      t0, saved_sp
        sw      sp, 0(t0)
        jalr    a5                      # call the routine
        la      t0, saved_sp
        lw      t0, 0(t0)
        bne     sp, t0, cc_broken
        li      t0, 0x5a5a0000
        bne     s0, t0, cc_broken
        addi    t0, t0, 1
        bne     s1, t0, cc_broken
        addi    t0, t0, 1
        bne     s2, t0, cc_broken
        addi    t0, t0, 1
        bne     s3, t0, cc_broken
        addi    t0, t0, 1
        bne     s4, t0, cc_broken
        addi    t0, t0, 1
        bne     s5, t0, cc_broken
        addi    t0, t0, 1
        bne     s6, t0, cc_broken
        addi    t0, t0, 1
        bne     s7, t0, cc_broken
        addi    t0, t0, 1
        bne     s8, t0, cc_broken
        addi    t0, t0, 1
        bne     s9, t0, cc_broken
        addi    t0, t0, 1
        bne     s10, t0, cc_broken
        addi    t0, t0, 1
        bne     s11, t0, cc_broken
        j       cc_restore
cc_broken:
        la      t0, saved_sp
        lw      sp, 0(t0)               # back to the frame of call_checked
        mv      t5, a0
        mv      t6, a1
        la      a0, broken_text
        li      a7, 4                   # PrintString
        ecall
        la      t0, group_failures
        lw      t1, 0(t0)
        addi    t1, t1, 1
        sw      t1, 0(t0)
        mv      a0, t5
        mv      a1, t6
cc_restore:
        lw      s0, 0(sp)
        lw      s1, 4(sp)
        lw      s2, 8(sp)
        lw      s3, 12(sp)
        lw      s4, 16(sp)
        lw      s5, 20(sp)
        lw      s6, 24(sp)
        lw      s7, 28(sp)
        lw      s8, 32(sp)
        lw      s9, 36(sp)
        lw      s10, 40(sp)
        lw      s11, 44(sp)
        lw      ra, 60(sp)
        addi    sp, sp, 64
        ret
