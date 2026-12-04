# A workshop makes umbrellas for ducks and hats for snails, and sells them for acorns.
maximise
  acorns: 9 umbrellas + 7 hats

subject to
  felt:  2 umbrellas + 3 hats <= 23   # metres
  glue:  2 umbrellas +   hats <= 20   # pots
  stall:   umbrellas +   hats >= 2    # an empty stall scares the customers away

integer
  umbrellas hats
