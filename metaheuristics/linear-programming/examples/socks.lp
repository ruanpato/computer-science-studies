# Pairs of socks with one sock too many: a whole solution does not exist, and no finite tree of boxes shows it.
maximise
  joy: 0 left

subject to
  odd: 2 left - 2 right = 1

integer
  left right
