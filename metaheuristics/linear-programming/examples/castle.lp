# A sand castle that cannot be built: higher than the flag, lower than the tide, and with less sand than both.
maximise
  pride: 3 towers + walls

subject to
  flag: 2 towers + walls >= 12
  tide:   towers + walls <= 7
  sand: 3 towers + walls <= 14
