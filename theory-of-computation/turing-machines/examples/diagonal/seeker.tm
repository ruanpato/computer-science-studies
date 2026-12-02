# Looks for 1111 to the right, for ever if need be. No code of a machine has it.
alphabet 0 1
start  seek
accept yes
seek  1 -> one   1 R
seek  * -> seek  * R
one   1 -> two   1 R
one   * -> seek  * R
two   1 -> three 1 R
two   * -> seek  * R
three 1 -> yes   1 S
three * -> seek  * R
