# A small circus shares out a week: how many shows of each act?
maximise
  coins: 325 llamas + 385 ducks + 140 bear + 345 snails

subject to
  tent:    4 llamas + 4 ducks + 3 bear + 4 snails <= 57   # hours of the tent
  hay:     4 llamas +   ducks + 5 bear + 4 snails <= 46   # bales
  glitter:   llamas + 4 ducks + 3 bear + 7 snails <= 47   # kilos, as the snails insist
  quiet:                        bear +   snails >= 5      # the bear plays chess, the snails race: the public can nap
  poster:    llamas -   ducks = 1                         # it is printed: one more llama show than duck operas

integer
  llamas ducks bear snails
