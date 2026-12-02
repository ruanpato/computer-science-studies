# Submissions to Kaggle

One row for each file sent to the Titanic competition, in order. The date is the day of the submission,
the commit subject names the commit the file was made from, and the SHA-256 is that of the file sent: the
same code, data and seed write the same bytes again with `python -m titanic predict`. The CV accuracy is
the mean of stratified 5-fold cross-validation repeated 5 times with seed 67, and the public score is the
accuracy Kaggle showed on the public part of the test list. Kaggle drops a submission from the leaderboard
two months after it is made; the score stays here. `python -m titanic log` reads this table.

| # | Date | Model | Commit subject | Submission SHA-256 | CV accuracy | Public score |
|---|---|---|---|---|---|---|
