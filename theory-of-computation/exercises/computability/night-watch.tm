# The night watch of the park walks between two gates and adds one, in binary, to the lamps between them: 0 is off
# and 1 is on. After the round in which every lamp goes off, the watch goes out by the gate on the left when it is
# open, (, and starts again when it is closed, |. The gate on the right is always closed, ).
alphabet  ( | ) 0 1
states    east add home
start     east
accept    home
east ) -> add  ) L
east _ -> home _ S
east * -> east * R
add  1 -> add  0 L
add  0 -> east 1 R
add  ( -> home ( L
add  | -> east | R
