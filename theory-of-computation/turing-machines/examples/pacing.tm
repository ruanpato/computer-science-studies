# A capybara waits for the ferry: one step to the right, one step to the left, and so on. The second time it
# stands in the same place nothing has changed, so it will never stop. With no pier it goes straight to its nap.
alphabet  .
states    there here nap
start     there
accept    nap

there _ -> nap   _ S
there . -> here  . R
here  * -> there * L
