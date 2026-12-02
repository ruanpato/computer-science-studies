# The same parrot with a notepad: it writes the order on the second tape while it listens, and reads it out
# after the #. It goes over the order three times, whatever its length, and never walks back and forth.
alphabet  a b
tapes     2
states    listen rewind repeat done
start     listen
accept    done

listen a _ -> listen a  a R R
listen b _ -> listen b  b R R
listen _ _ -> rewind \# _ R L
rewind _ _ -> repeat _  _ S R
rewind _ * -> rewind _  * S L
repeat _ a -> repeat a  a R R
repeat _ b -> repeat b  b R R
repeat _ _ -> done   _  _ S S
