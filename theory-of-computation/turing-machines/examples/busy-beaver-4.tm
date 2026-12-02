# A busy beaver with four states and two symbols: from an empty tape, it writes 13 ones and stops after 107
# steps. Run it on the empty word: tm run --trace examples/busy-beaver-4.tm ''
alphabet  1
blank     0
states    A B C D stop
start     A
accept    stop

A 0 -> B    1 R
A 1 -> B    1 L
B 0 -> A    1 L
B 1 -> C    0 L
C 0 -> stop 1 R
C 1 -> D    1 L
D 0 -> D    1 R
D 1 -> A    0 R
