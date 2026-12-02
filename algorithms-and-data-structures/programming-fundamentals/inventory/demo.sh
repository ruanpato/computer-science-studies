#!/bin/sh
# A scripted session of the inventory, with the storeroom of a villain's lair. It plays by itself, says what
# each step shows and stops with an error at the first step that fails.
set -eu
cd "$(dirname "$0")/.."
file=build/inventory/demo-lair.txt
mkdir -p build/inventory
cp inventory/lair.txt "$file"

step=0
show() { # what the step shows, the lines to type
    step=$((step + 1))
    printf '\n== %d. %s\n\n' "$step" "$1"
    printf "$2" | build/inventory/inventory "$file"
}

expect() { # a line that the saved file must have
    grep -qx "$1" "$file" || { echo "error: the file does not have the line: $1" >&2; exit 1; }
}

show "The menu, and the items of the lair. The ones below their minimum are marked as low." '1\n0\n'
show "A search by part of a name, in upper or lower case." '3\nSHARK\n0\n'
show "Today's scheme takes 5 cardboard sharks, and the supplier brings 20 banana peels. 9 saves." \
    '5\n3\n5\n4\n2\n20\n9\n0\n'
expect '3;7;4;89.90;B1;Cardboard shark'
expect '2;23;10;0.40;A2;Banana peel, slippery side up'
show "Nobody can take out more than there is: the lair has only one self-destruct button." '5\n4\n2\n0\n'
show "A new item. Its first place is taken, so the program asks for another one; it is saved on the way out." \
    '2\n9\nCape, dramatic\n3\n2\n120\nB1\nB3\n0\ny\n'
expect '9;3;2;120.00;B3;Cape, dramatic'
show "What to buy before the next scheme." '8\n0\n'
show "The same items by value, the most valuable first. The order is not saved this time." '7\n3\n0\nn\n'

printf '\nThe demo is over. Try it by hand with the run command; the README of the work shows how.\n'
