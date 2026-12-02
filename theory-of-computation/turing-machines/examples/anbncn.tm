# The capybaras of the park cross the lake in threes: as many adults, babies and carers, in that order. No
# pushdown automaton can check it. Each round crosses out one a, one b and one c.
alphabet  a b c
states    next find-b find-c back check dry
start     next
accept    dry

next   a -> find-b X R
next   Y -> check  Y R
next   _ -> dry    _ S

find-b a -> find-b a R
find-b Y -> find-b Y R
find-b b -> find-c Y R
find-c b -> find-c b R
find-c Z -> find-c Z R
find-c c -> back   Z L

back   X -> next   X R
back   * -> back   * L

# No a is left: there must be no b and no c either.
check  Y -> check  Y R
check  Z -> check  Z R
check  _ -> dry    _ S
