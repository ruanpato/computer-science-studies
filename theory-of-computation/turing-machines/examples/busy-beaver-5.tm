# One state more: 47,176,870 steps. It needs a higher limit: tm run --limit 50000000 examples/busy-beaver-5.tm ''
alphabet  1
blank     0
states    A B C D E stop
start     A
accept    stop

A 0 -> B    1 R
A 1 -> C    1 L
B 0 -> C    1 R
B 1 -> B    1 R
C 0 -> D    1 R
C 1 -> E    0 L
D 0 -> A    1 L
D 1 -> D    1 L
E 0 -> stop 1 R
E 1 -> A    0 L
