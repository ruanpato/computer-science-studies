# Two flocks of macaws meet at a wire: 111+11 is three and two. The machine turns the + into one more macaw
# and shoos one away from the end, so that the number is right. 11111 is what stays on the tape.
alphabet  1 +
states    first second shoo home done
start     first
accept    done

first  1 -> first  1 R
first  + -> second 1 R
second 1 -> second 1 R
second _ -> shoo   _ L
shoo   1 -> home   _ L
home   1 -> home   1 L
home   _ -> done   _ R
