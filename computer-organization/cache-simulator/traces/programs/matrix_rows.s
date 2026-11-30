# Fills a 16 x 16 matrix of words with grid[i][j] = i + j and adds it up, both row by row,
# so that consecutive accesses touch consecutive words. Prints the total.
# The matrix holds the pancakes served at the Sleepy Walrus diner: one row per table, one
# column per day of a very busy fortnight and two days.
#
# Registers: s0 address of grid, s1 the size (16), t0 i, t1 j, t2 address of grid[i][j],
# t3 the value of the cell, t4 the total.
        .data
grid:   .space 1024
label:  .asciz "pancakes = "

        .text
        .globl main
main:
        la   s0, grid
        li   s1, 16
        mv   t2, s0
        li   t0, 0
fill_rows:
        li   t1, 0
fill_cells:
        add  t3, t0, t1
        sw   t3, 0(t2)
        addi t2, t2, 4
        addi t1, t1, 1
        blt  t1, s1, fill_cells
        addi t0, t0, 1
        blt  t0, s1, fill_rows

        mv   t2, s0
        li   t4, 0
        li   t0, 0
sum_rows:
        li   t1, 0
sum_cells:
        lw   t3, 0(t2)
        add  t4, t4, t3
        addi t2, t2, 4
        addi t1, t1, 1
        blt  t1, s1, sum_cells
        addi t0, t0, 1
        blt  t0, s1, sum_rows

        li   a7, 4
        la   a0, label
        ecall
        mv   a0, t4
        li   a7, 1
        ecall
        li   a0, 10
        li   a7, 11
        ecall
        li   a7, 10
        ecall
