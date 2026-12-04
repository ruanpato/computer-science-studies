# combo.tm after the reduction of exercise T5. The state done no longer stops the machine: it writes ~, which no
# other rule writes, and only then does the machine accept.
alphabet  c b m
states    coffee biscuit coin back restore check rest done spill
start     coffee
accept    spill
coffee  c -> biscuit X R
coffee  b -> check   b R
coffee  M -> rest    M R
coffee  _ -> done    _ S
biscuit c -> biscuit c R
biscuit b -> coin    B R
biscuit M -> restore M L
biscuit _ -> restore _ L
coin    b -> coin    b R
coin    M -> coin    M R
coin    m -> back    M L
back    B -> biscuit B R
back    * -> back    * L
restore B -> restore b L
restore c -> restore c L
restore X -> coffee  X R
check   b -> check   b R
check   M -> rest    M R
check   _ -> done    _ S
rest    M -> rest    M R
rest    _ -> done    _ S
done    * -> spill   ~ S
