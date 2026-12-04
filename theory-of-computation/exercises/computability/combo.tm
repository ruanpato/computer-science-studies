# The combo price at Café Quântico: i coffees (c), j biscuits (b) and i times j coins (m). For each coffee, the
# machine crosses out one coin per biscuit: X is a coffee that is done, B a biscuit of this round, M a coin used.
alphabet  c b m
states    coffee biscuit coin back restore check rest done
start     coffee
accept    done

# A coffee that is not done yet begins a round. Without one, only the look at the end is missing.
coffee  c -> biscuit X R
coffee  b -> check   b R
coffee  M -> rest    M R
coffee  _ -> done    _ S

# One coin for each biscuit of the round.
biscuit c -> biscuit c R
biscuit b -> coin    B R
biscuit M -> restore M L
biscuit _ -> restore _ L
coin    b -> coin    b R
coin    M -> coin    M R
coin    m -> back    M L
back    B -> biscuit B R
back    * -> back    * L

# The end of a round: the biscuits are whole again, and the head is after the last coffee done.
restore B -> restore b L
restore c -> restore c L
restore X -> coffee  X R

# No coffee is left: there must be only biscuits, and then only used coins.
check   b -> check   b R
check   M -> rest    M R
check   _ -> done    _ S
rest    M -> rest    M R
rest    _ -> done    _ S
