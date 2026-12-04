# The sloth of the park reads a word of naps (z). Three naps are right: it goes back to the beginning and wakes up.
# With fewer it walks on for ever, looking for another one. With more it gives up.
alphabet  z
states    zero one two three back awake
start     zero
accept    awake
zero  z -> one   z R
zero  _ -> zero  _ R
one   z -> two   z R
one   _ -> one   _ R
two   z -> three z R
two   _ -> two   _ R
three _ -> back  _ L
back  z -> back  z L
back  _ -> awake _ R
