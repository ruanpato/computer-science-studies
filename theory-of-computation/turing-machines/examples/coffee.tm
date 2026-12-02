# A sleepy armadillo walks to the right until it smells coffee, c. It accepts the corridors that have some, and
# in the others it walks for ever: the machine recognises its language and does not decide it.
alphabet  . c
states    walk awake
start     walk
accept    awake

walk c -> awake c S
walk * -> walk  * R
