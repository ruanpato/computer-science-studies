# Routines on arrays of 32-bit words: reading and printing them, the index and value of the smallest
# element, swapping two positions, and a selection sort built on the two. Every routine follows the
# RISC-V calling convention. Element i of an array that starts at address `base` is at base + 4i.

        .data
empty_text:     .asciz "(empty)"

        .text
        .globl  read_values
        .globl  print_array
        .globl  min_index
        .globl  swap
        .globl  selection_sort

# read_values: reads n integers from standard input, one per line, into an array.
#   reads:   a0 = base, a1 = n
#   changes: a0, a7, t0, t1
read_values:
        mv      t0, a0                  # t0 = the address of the next element
        slli    t1, a1, 2
        add     t1, t0, t1              # t1 = the address after the last element
rv_loop:
        beq     t0, t1, rv_done
        li      a7, 5                   # ReadInt
        ecall
        sw      a0, 0(t0)
        addi    t0, t0, 4
        j       rv_loop
rv_done:
        ret

# print_array: prints the elements separated by spaces and ends the line; "(empty)" when n is 0.
#   reads:   a0 = base, a1 = n
#   changes: a0, a7, t0, t1
print_array:
        mv      t0, a0                  # t0 = the address of the next element
        slli    t1, a1, 2
        add     t1, t0, t1              # t1 = the address after the last element
        bne     t0, t1, pa_first
        la      a0, empty_text
        li      a7, 4                   # PrintString
        ecall
        j       pa_newline
pa_first:
        lw      a0, 0(t0)
        li      a7, 1                   # PrintInt
        ecall
        addi    t0, t0, 4
pa_loop:
        beq     t0, t1, pa_newline
        li      a0, 32                  # a space
        li      a7, 11                  # PrintChar
        ecall
        lw      a0, 0(t0)
        li      a7, 1
        ecall
        addi    t0, t0, 4
        j       pa_loop
pa_newline:
        li      a0, 10                  # a newline
        li      a7, 11
        ecall
        ret

# min_index: the index and the value of the smallest element; of equal values, the first one wins.
#   reads:   a0 = base, a1 = n, at least 1
#   returns: a0 = the index, a1 = the value
#   changes: t0 to t4
min_index:
        lw      t2, 0(a0)               # t2 = the smallest value so far
        li      t3, 0                   # t3 = its index
        li      t0, 1                   # t0 = i
        addi    t1, a0, 4               # t1 = the address of element i
mi_loop:
        bge     t0, a1, mi_done
        lw      t4, 0(t1)
        bge     t4, t2, mi_next         # not smaller: keep the first one
        mv      t2, t4
        mv      t3, t0
mi_next:
        addi    t0, t0, 1
        addi    t1, t1, 4
        j       mi_loop
mi_done:
        mv      a0, t3
        mv      a1, t2
        ret

# swap: exchanges the elements at positions i and j.
#   reads:   a0 = base, a1 = i, a2 = j
#   changes: t0 to t3
swap:
        slli    t0, a1, 2
        add     t0, a0, t0              # t0 = the address of element i
        slli    t1, a2, 2
        add     t1, a0, t1              # t1 = the address of element j
        lw      t2, 0(t0)
        lw      t3, 0(t1)
        sw      t3, 0(t0)
        sw      t2, 0(t1)
        ret

# selection_sort: sorts the array in ascending order. Position i receives the smallest element of
# positions i to n - 1, found by min_index and moved there by swap, for i from 0 to n - 2.
#   reads:   a0 = base, a1 = n
#   changes: a0 to a2, t0 to t4
#   stack:   16 bytes for ra, s0, s1 and s2
selection_sort:
        addi    sp, sp, -16
        sw      ra, 12(sp)
        sw      s0, 8(sp)
        sw      s1, 4(sp)
        sw      s2, 0(sp)
        mv      s0, a0                  # s0 = base
        mv      s1, a1                  # s1 = n
        li      s2, 0                   # s2 = i
ss_loop:
        addi    t0, s1, -1
        bge     s2, t0, ss_done         # stop when i >= n - 1
        slli    t1, s2, 2
        add     a0, s0, t1              # a0 = the address of element i: the rest of the array
        sub     a1, s1, s2              # a1 = n - i elements in it
        jal     min_index               # a0 = the index of the smallest, counted from i
        add     a2, a0, s2              # a2 = its index in the whole array
        beq     a2, s2, ss_next         # already in place
        mv      a0, s0
        mv      a1, s2
        jal     swap
ss_next:
        addi    s2, s2, 1
        j       ss_loop
ss_done:
        lw      s2, 0(sp)
        lw      s1, 4(sp)
        lw      s0, 8(sp)
        lw      ra, 12(sp)
        addi    sp, sp, 16
        ret
