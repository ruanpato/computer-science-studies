# The cheapest picnic for a family of badgers: bounds, an equality, a balance that can be negative, and a line too many.
minimise
  price: 3 cheese + 2 bread + 4 cake + debt

subject to
  hunger:  2 cheese + 3 bread +   cake >= 24
  plates:    cheese +   bread +   cake = 10
  again:   2 cheese + 2 bread + 2 cake = 20     # the uncle repeats what the aunt said
  grudge: -  cheese           +   debt >= -5    # debt can be negative: the neighbours owe them cheese

bounds
  1 <= cheese <= 6
  cake >= 2
  debt free
