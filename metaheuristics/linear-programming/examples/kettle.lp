# A magic kettle pays for its own tea, so nobody ever has to stop.
maximise
  cups: 2 tea - biscuits

subject to
  magic: - 3 tea + 2 biscuits <= 4
  guests:    tea -   biscuits <= 3/2

integer
  tea biscuits
