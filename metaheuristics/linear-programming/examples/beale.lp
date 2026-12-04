# The example of Beale (1955), which goes round in circles with the rule of the largest coefficient.
maximise
  z: 3/4 x4 - 20 x5 + 1/2 x6 - 6 x7

subject to
  first:  1/4 x4 -  8 x5 -     x6 + 9 x7 <= 0
  second: 1/2 x4 - 12 x5 - 1/2 x6 + 3 x7 <= 0
  third:                       x6        <= 1
