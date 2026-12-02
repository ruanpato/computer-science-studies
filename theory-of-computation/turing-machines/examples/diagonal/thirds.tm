# Accepts the words in which the number of 0 is a multiple of three.
alphabet 0 1
start  zero
accept yes
reject no
zero 0 -> one  0 R
one  0 -> two  0 R
two  0 -> zero 0 R
zero _ -> yes  _ S
one  _ -> no   _ S
two  _ -> no   _ S
zero 1 -> zero 1 R
one  1 -> one  1 R
two  1 -> two  1 R
