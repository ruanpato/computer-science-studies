# Accepts the words of even length.
alphabet 0 1
start  even
accept yes
reject no
even _ -> yes  _ S
even * -> odd  * R
odd  _ -> no   _ S
odd  * -> even * R
