# The parrot of Café Quântico repeats every order: abb becomes abb#abb. It carries one letter at a time to the
# end, and leaves a capital letter behind to find its way back.
alphabet  a b
states    ask home pick carry-a carry-b back done
start     ask
accept    done

# Put a # after the order, and go back to its first letter.
ask     _ -> home     \# L
ask     * -> ask      * R
home    _ -> pick     _ R
home    * -> home     * L

# Pick a letter, and carry it to the end. When the next one is the #, everything was repeated.
pick    a -> carry-a  A R
pick    b -> carry-b  B R
pick    \# -> done    \# S
carry-a _ -> back     a L
carry-a * -> carry-a  * R
carry-b _ -> back     b L
carry-b * -> carry-b  * R

# Back to the capital letter, which turns small again.
back    A -> pick     a R
back    B -> pick     b R
back    * -> back     * L
