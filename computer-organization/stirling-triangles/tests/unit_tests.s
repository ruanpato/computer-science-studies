# Unit tests of the routines of lib/. Each group calls routines with known arguments and compares what they
# return with the expected values. Every call goes through call_checked, which also fails the group when the
# routine does not give back s0 to s11 and sp as the calling convention asks.
# Assemble it with the files of lib/: rars tests/unit_tests.s lib/*.s

        .data
        .align 3
kept:   .space  6912                    # a copy of the table, to compare two methods
saved_sp:       .word   0               # sp before the call made by call_checked
group_name:     .word   0
group_failures: .word   0
groups_passed:  .word   0
groups_failed:  .word   0

# mul_add: x (low, high), m, y (low, high) and x * m + y (low, high)
mul_add_cases:
        .word   3, 0, 5, 7, 0, 22, 0
        .word   -1, 0, 1, 1, 0, 0, 1            # the sum of the low words carries
        .word   -1, 0, -1, 0, 0, 1, -2          # (2^32 - 1)^2 = 2^64 - 2^33 + 1
        .word   -1, 0, -1, -1, 0, 0, -1         # the largest product and the largest word
        .word   0, 1, 26, 9, 2, 9, 28           # the high word of x is multiplied too
        .word   0x80000000, 0, 2, 0, 0, 0, 1    # 2^31 has no sign here: the product is 2^32
        .word   -1, -1, 1, 1, 0, 0, 0           # 2^64 wraps to 0
        .eqv    MUL_ADD_CASES, 7

# format_grouped: a number (low, high), and its text in format_texts, each text ended by a zero byte
format_cases:
        .word   0, 0, 7, 0, 999, 0, 1000, 0, 65536, 0, 0, 1, 0, 0x80000000, -1, -1
        .eqv    FORMAT_CASES, 8
format_texts:
        .asciz  "0"
        .asciz  "7"
        .asciz  "999"
        .asciz  "1,000"
        .asciz  "65,536"
        .asciz  "4,294,967,296"                 # 2^32
        .asciz  "9,223,372,036,854,775,808"     # 2^63
        .asciz  "18,446,744,073,709,551,615"    # 2^64 - 1
format_buffer:
        .space  27
format_end:

# Rows 0 to 6 of the two triangles for k = 0 to 7, from A132393 and A008277 of the OEIS, with 0 for k = 0
# and for k > n.
        .align 2
known_first:
        .word   1, 0, 0, 0, 0, 0, 0, 0
        .word   0, 1, 0, 0, 0, 0, 0, 0
        .word   0, 1, 1, 0, 0, 0, 0, 0
        .word   0, 2, 3, 1, 0, 0, 0, 0
        .word   0, 6, 11, 6, 1, 0, 0, 0
        .word   0, 24, 50, 35, 10, 1, 0, 0
        .word   0, 120, 274, 225, 85, 15, 1, 0
known_second:
        .word   1, 0, 0, 0, 0, 0, 0, 0
        .word   0, 1, 0, 0, 0, 0, 0, 0
        .word   0, 1, 1, 0, 0, 0, 0, 0
        .word   0, 1, 3, 1, 0, 0, 0, 0
        .word   0, 1, 7, 6, 1, 0, 0, 0
        .word   0, 1, 15, 25, 10, 1, 0, 0
        .word   0, 1, 31, 90, 65, 15, 1, 0

mul_add_name:   .asciz "mul_add: x * m + y modulo 2^64, with the carries between the words"
format_name:    .asciz "format_grouped: 0 to 2^64 - 1, with a comma between groups of three digits"
known1_name:    .asciz "stirling1: rows 0 to 6 as published, with 0 for k = 0 and k > n"
known2_name:    .asciz "stirling2: rows 0 to 6 as published, with 0 for k = 0 and k > n"
word1_name:     .asciz "stirling1_word: the same rows, and 12! at the top of row 13"
word2_name:     .asciz "stirling2_word: the same rows, and S(15, 14) = 105"
calls_name:     .asciz "stirling1, stirling2: N rows take 2^(N + 2) - 4 - 2 N - N (N + 1) / 2 calls"
memo_name:      .asciz "stirling_memo: N rows take N (3 N - 1) / 2 calls"
same_name:      .asciz "fill_triangle: the three methods fill the same table, 10 rows of both kinds"
largest_name:   .asciz "fill_triangle: the largest rows agree, 21 and 26, and c(21, 1) = 20!"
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
        # mul_add: two checks per case, the low word and the high word
        la      a0, mul_add_name
        jal     begin_group
        la      s0, mul_add_cases       # s0 = the next case
        li      s1, 0                   # s1 = the number of the check
ma_case:
        li      t0, MUL_ADD_CASES
        slli    t0, t0, 1
        beq     s1, t0, ma_end
        lw      a0, 0(s0)
        lw      a1, 4(s0)
        lw      a2, 8(s0)
        lw      a3, 12(s0)
        lw      a4, 16(s0)
        la      a5, mul_add
        jal     call_checked
        mv      s2, a1
        lw      a1, 20(s0)
        mv      a2, s1
        jal     expect
        mv      a0, s2
        lw      a1, 24(s0)
        addi    a2, s1, 1
        jal     expect
        addi    s0, s0, 28
        addi    s1, s1, 2
        j       ma_case
ma_end:
        jal     end_group

        # format_grouped: the length, and then each character with its zero byte
        la      a0, format_name
        jal     begin_group
        la      s0, format_cases        # s0 = the next number
        la      s1, format_texts        # s1 = the next character expected
        li      s2, 0                   # s2 = the number of the case
fo_case:
        li      t0, FORMAT_CASES
        beq     s2, t0, fo_end
        lw      a0, 0(s0)
        lw      a1, 4(s0)
        la      a2, format_end
        la      a5, format_grouped
        jal     call_checked
        mv      s3, a0                  # s3 = the next character got
        add     s4, a0, a1              # s4 = where the zero byte should be
fo_character:
        lbu     a0, 0(s3)
        lbu     a1, 0(s1)
        mv      s5, a1
        mv      a2, s2
        jal     expect
        addi    s3, s3, 1
        addi    s1, s1, 1
        bnez    s5, fo_character
        addi    a0, s3, -1
        mv      a1, s4
        mv      a2, s2
        jal     expect                  # the length that came back ends at the zero byte
        addi    s0, s0, 8
        addi    s2, s2, 1
        j       fo_case
fo_end:
        jal     end_group

        # the recursive routines against the published rows
        la      a0, known1_name
        jal     begin_group
        la      a0, stirling1
        la      a1, known_first
        li      a2, 1
        jal     check_known
        jal     end_group
        la      a0, known2_name
        jal     begin_group
        la      a0, stirling2
        la      a1, known_second
        li      a2, 1
        jal     check_known
        jal     end_group
        la      a0, word1_name
        jal     begin_group
        la      a0, stirling1_word
        la      a1, known_first
        li      a2, 0
        jal     check_known
        li      a0, 13
        li      a1, 1
        la      a5, stirling1_word
        jal     call_checked
        li      a1, 479001600           # 12!
        li      a2, 56
        jal     expect
        jal     end_group
        la      a0, word2_name
        jal     begin_group
        la      a0, stirling2_word
        la      a1, known_second
        li      a2, 0
        jal     check_known
        li      a0, 15
        li      a1, 14
        la      a5, stirling2_word
        jal     call_checked
        li      a1, 105                 # the pairs of 15 things
        li      a2, 56
        jal     expect
        jal     end_group

        # the calls of N rows, for N from 1 to 10
        la      a0, calls_name
        jal     begin_group
        li      s0, 1                   # s0 = N
        li      s1, 4                   # s1 = 2^(N + 1)
co_rows:
        li      t0, 11
        beq     s0, t0, co_end
        addi    t0, s0, 1
        mul     t0, s0, t0
        srli    t0, t0, 1               # N (N + 1) / 2
        slli    t1, s0, 1
        add     t0, t0, t1
        addi    t0, t0, 4
        slli    t1, s1, 1
        sub     s2, t1, t0              # s2 = the calls expected
        li      a0, 1
        li      a1, 1
        mv      a2, s0
        jal     fill_checked
        la      t0, stirling_calls
        lw      a0, 0(t0)
        mv      a1, s2
        mv      a2, s0
        jal     expect
        li      a0, 2
        li      a1, 1
        mv      a2, s0
        jal     fill_checked
        la      t0, stirling_calls
        lw      a0, 0(t0)
        mv      a1, s2
        mv      a2, s0
        jal     expect
        slli    s1, s1, 1
        addi    s0, s0, 1
        j       co_rows
co_end:
        jal     end_group

        la      a0, memo_name
        jal     begin_group
        li      s0, 1                   # s0 = N
me_rows:
        li      t0, 22
        beq     s0, t0, me_end
        li      a0, 2
        li      a1, 2
        mv      a2, s0
        jal     fill_checked
        la      t0, stirling_calls
        lw      a0, 0(t0)
        slli    t0, s0, 1
        add     t0, t0, s0
        addi    t0, t0, -1
        mul     t0, t0, s0
        srli    a1, t0, 1
        mv      a2, s0
        jal     expect
        addi    s0, s0, 1
        j       me_rows
me_end:
        jal     end_group

        # the three methods, 10 rows of each kind
        la      a0, same_name
        jal     begin_group
        li      s0, 1                   # s0 = the kind
sa_kind:
        li      t0, 3
        beq     s0, t0, sa_end
        mv      a0, s0
        li      a1, 3
        li      a2, 10
        jal     fill_checked
        jal     keep_table
        mv      a0, s0
        li      a1, 1
        li      a2, 10
        jal     fill_checked
        li      a0, 10
        jal     compare_tables
        mv      a0, s0
        li      a1, 2
        li      a2, 10
        jal     fill_checked
        li      a0, 10
        jal     compare_tables
        addi    s0, s0, 1
        j       sa_kind
sa_end:
        jal     end_group

        # the largest tables: the two methods that reach them agree, and c(21, 1) = 20! = 0x21c3677c82b40000
        la      a0, largest_name
        jal     begin_group
        li      a0, 1
        li      a1, 3
        li      a2, 21
        jal     fill_checked
        jal     keep_table
        li      a0, 1
        li      a1, 2
        li      a2, 21
        jal     fill_checked
        li      a0, 21
        jal     compare_tables
        li      a0, 21
        li      a1, 1
        la      a5, cell_address
        jal     call_checked
        mv      s0, a0
        lw      a0, 0(s0)
        li      a1, 0x82b40000
        li      a2, 0
        jal     expect
        lw      a0, 4(s0)
        li      a1, 0x21c3677c
        li      a2, 1
        jal     expect
        li      a0, 2
        li      a1, 3
        li      a2, 26
        jal     fill_checked
        jal     keep_table
        li      a0, 2
        li      a1, 2
        li      a2, 26
        jal     fill_checked
        li      a0, 26
        jal     compare_tables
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

# check_known: calls a routine for n from 0 to 6 and k from 0 to 7, and compares each result with a table of
# 8 words per row. The number of a check is 8 n + k.
#   reads:   a0 = the address of the routine, a1 = the table, a2 = 1 when the result has a high word, 0 if not
#   changes: a0 to a5, a7, t0 to t6
#   stack:   32 bytes for ra and s0 to s3
check_known:
        addi    sp, sp, -32
        sw      ra, 28(sp)
        sw      s0, 24(sp)
        sw      s1, 20(sp)
        sw      s2, 16(sp)
        sw      s3, 12(sp)
        mv      s0, a0                  # s0 = the routine
        mv      s1, a1                  # s1 = the address of the next value
        mv      s2, a2                  # s2 = whether there is a high word
        li      s3, 0                   # s3 = 8 n + k
ck_next:
        li      t0, 56
        beq     s3, t0, ck_done
        srli    a0, s3, 3
        andi    a1, s3, 7
        mv      a5, s0
        jal     call_checked
        beqz    s2, ck_low
        beqz    a1, ck_low              # every value of these rows is below 2^32
        li      a0, -1                  # a high word that is not 0 fails the check
ck_low:
        lw      a1, 0(s1)
        mv      a2, s3
        jal     expect
        addi    s1, s1, 4
        addi    s3, s3, 1
        j       ck_next
ck_done:
        lw      s3, 12(sp)
        lw      s2, 16(sp)
        lw      s1, 20(sp)
        lw      s0, 24(sp)
        lw      ra, 28(sp)
        addi    sp, sp, 32
        ret

# fill_checked: empties the table and the count of calls, and calls fill_triangle through call_checked.
#   reads:   a0 = the kind, a1 = the method, a2 = rows
#   changes: a0 to a5, a7, t0 to t6
#   stack:   16 bytes for ra
fill_checked:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        la      t0, stirling_calls
        sw      zero, 0(t0)
        la      t0, triangle
        li      t1, 6912
        add     t1, t0, t1
fc_clear:
        sw      zero, 0(t0)
        addi    t0, t0, 4
        bne     t0, t1, fc_clear
        la      a5, fill_triangle
        jal     call_checked
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret

# keep_table: copies the table to `kept`.
#   changes: t0 to t3
keep_table:
        la      t0, triangle
        la      t1, kept
        li      t2, 6912
        add     t2, t0, t2
kt_word:
        lw      t3, 0(t0)
        sw      t3, 0(t1)
        addi    t0, t0, 4
        addi    t1, t1, 4
        bne     t0, t2, kt_word
        ret

# compare_tables: compares rows 1 to `rows` of the table with `kept`, word by word. The number of a check is
# the place of the word in the table.
#   reads:   a0 = rows
#   changes: a0 to a2, a7, t0 to t3
#   stack:   16 bytes for ra, s0 and s1
compare_tables:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        sw      s1, 4(sp)
        li      s0, 256                 # s0 = the offset of the next word
        addi    a0, a0, 1
        slli    s1, a0, 8               # s1 = the offset after the last row
ct_word:
        beq     s0, s1, ct_done
        la      t0, triangle
        add     t0, t0, s0
        lw      a0, 0(t0)
        la      t0, kept
        add     t0, t0, s0
        lw      a1, 0(t0)
        srli    a2, s0, 2
        jal     expect
        addi    s0, s0, 4
        j       ct_word
ct_done:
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
#   changes: a0, a7, t0 to t2
expect:
        beq     a0, a1, ex_same
        mv      t0, a0
        la      a0, case_text
        li      a7, 4                   # PrintString
        ecall
        mv      a0, a2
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
        mv      a0, a1
        li      a7, 1
        ecall
        li      a0, 10                  # a newline
        li      a7, 11                  # PrintChar
        ecall
        la      t1, group_failures
        lw      t2, 0(t1)
        addi    t2, t2, 1
        sw      t2, 0(t1)
ex_same:
        ret

# end_group: prints "ok" or "FAILED" and the name of the group, and adds it to the totals.
#   changes: a0, a7, t0, t1
end_group:
        la      t0, group_failures
        lw      t1, 0(t0)
        la      a0, ok_text
        la      t0, groups_passed
        beqz    t1, eg_print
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

# call_checked: calls the routine whose address is in a5 with s0 to s11 holding -1 to -12, and checks that
# they and sp come back unchanged: the differences are gathered with `or`, which stays 0 only if all are 0.
#   reads:   a0 to a4 = the arguments, a5 = the address of the routine
#   returns: a0, a1 = what the routine returned
#   changes: whatever the routine changes, a7 and t0 to t2
#   stack:   64 bytes for ra and s0 to s11
call_checked:
        addi    sp, sp, -64
        sw      ra, 60(sp)
        sw      s0, 56(sp)
        sw      s1, 52(sp)
        sw      s2, 48(sp)
        sw      s3, 44(sp)
        sw      s4, 40(sp)
        sw      s5, 36(sp)
        sw      s6, 32(sp)
        sw      s7, 28(sp)
        sw      s8, 24(sp)
        sw      s9, 20(sp)
        sw      s10, 16(sp)
        sw      s11, 12(sp)
        li      s0, -1
        li      s1, -2
        li      s2, -3
        li      s3, -4
        li      s4, -5
        li      s5, -6
        li      s6, -7
        li      s7, -8
        li      s8, -9
        li      s9, -10
        li      s10, -11
        li      s11, -12
        la      t0, saved_sp
        sw      sp, 0(t0)
        jalr    a5                      # call the routine
        la      t0, saved_sp
        lw      t0, 0(t0)
        sub     t1, sp, t0              # t1 = 0 while everything came back
        mv      sp, t0
        addi    t2, s0, 1
        or      t1, t1, t2
        addi    t2, s1, 2
        or      t1, t1, t2
        addi    t2, s2, 3
        or      t1, t1, t2
        addi    t2, s3, 4
        or      t1, t1, t2
        addi    t2, s4, 5
        or      t1, t1, t2
        addi    t2, s5, 6
        or      t1, t1, t2
        addi    t2, s6, 7
        or      t1, t1, t2
        addi    t2, s7, 8
        or      t1, t1, t2
        addi    t2, s8, 9
        or      t1, t1, t2
        addi    t2, s9, 10
        or      t1, t1, t2
        addi    t2, s10, 11
        or      t1, t1, t2
        addi    t2, s11, 12
        or      t1, t1, t2
        beqz    t1, cc_restore
        mv      t2, a0
        la      a0, broken_text
        li      a7, 4                   # PrintString
        ecall
        la      t0, group_failures
        lw      t1, 0(t0)
        addi    t1, t1, 1
        sw      t1, 0(t0)
        mv      a0, t2
cc_restore:
        lw      s11, 12(sp)
        lw      s10, 16(sp)
        lw      s9, 20(sp)
        lw      s8, 24(sp)
        lw      s7, 28(sp)
        lw      s6, 32(sp)
        lw      s5, 36(sp)
        lw      s4, 40(sp)
        lw      s3, 44(sp)
        lw      s2, 48(sp)
        lw      s1, 52(sp)
        lw      s0, 56(sp)
        lw      ra, 60(sp)
        addi    sp, sp, 64
        ret
