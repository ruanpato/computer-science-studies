# A universal machine: it reads the code of a machine with one tape, 111 and the code of a word, and does what
# that machine does on that word. tm encode writes such codes. A rule "in state q with symbol a, go to state p,
# write b and move d" is
#
#     0^q 1 0^a 1 0^p 1 0^b 1 0^d
#
# with 11 between two rules. State 1 is the start, 2 accepts and 3 rejects; symbol 1 is the blank; the moves are
# L = 1, R = 2 and S = 3. A word is its symbols with a 1 between them.
#
# The tapes:
#
#     1  the code, which never changes
#     2  the cells to the left of the simulated head, as a stack with the nearest one on top
#     3  the cells to the right of it, the same way
#     4  the simulated state, 0^q
#     5  the symbol under the simulated head, 0^a
#
# A cell of a stack is 1 0^a, with the top at the right end. Two stacks are a tape: moving right puts the symbol of
# tape 5 on tape 2 and takes the next one from tape 3. An empty stack stands for endless blanks.
alphabet  0 1
tapes     5
start     begin
accept    accept
reject    reject

# The simulated state is 1, and the word goes on tape 3, its last symbol first.
begin      * * * * * -> to-end     * * * 0 *  S S S S S
to-end     _ * * * * -> load       * * * * *  L S S S S
to-end     * * * * * -> to-end     * * * * *  R S S S S
load       0 * * * * -> load-cell  * * * * *  S S R S S
load       1 * * * * -> pop-right  * * * * *  S S S S S
load-cell  * * * * * -> load-zeros * * 1 * *  S S R S S
load-zeros 0 * * * * -> load-zeros * * 0 * *  L S R S S
load-zeros 1 * * * * -> load       * * * * *  L S L S S

# Take the top of tape 3 to tape 5: the blank when the stack is empty.
pop-right  * * _ * * -> home-4     * * * * 0  S S S S S
pop-right  * * 0 * * -> pop-right  * * _ * 0  S S L S R
pop-right  * * 1 * * -> home-5     * * _ * *  S S L S L

# The same from tape 2.
pop-left   * _ * * * -> home-4     * * * * 0  S S S S S
pop-left   * 0 * * * -> pop-left   * _ * * 0  S L S S R
pop-left   * 1 * * * -> home-5     * _ * * *  S L S S L

# The heads of tapes 5 and 4 go back to the first zero.
home-5     * * * * 0 -> home-5     * * * * *  S S S S L
home-5     * * * * _ -> home-4     * * * * *  S S S S R
home-4     * * * 0 * -> home-4     * * * * *  S S S L S
home-4     * * * _ * -> state-1    * * * * *  S S S R S

# State 2 accepts and state 3 rejects. In any other, go back to the first rule.
state-1    * * * 0 * -> state-2    * * * * *  S S S R S
state-2    * * * 0 * -> state-3    * * * * *  S S S R S
state-2    * * * _ * -> rewind     * * * * *  S S S L S
state-3    * * * _ * -> accept     * * * * *  S S S S S
state-3    * * * 0 * -> state-4    * * * * *  S S S R S
state-4    * * * _ * -> reject     * * * * *  S S S S S
state-4    * * * 0 * -> home-again * * * * *  S S S L S
home-again * * * 0 * -> home-again * * * * *  S S S L S
home-again * * * _ * -> rewind     * * * * *  S S S R S
rewind     _ * * * * -> rule       * * * * *  R S S S S
rewind     * * * * * -> rewind     * * * * *  L S S S S

# Compare the first two parts of a rule with tapes 4 and 5. A rule that begins with 1 is the end of the rules.
rule       1 * * * * -> reject     * * * * *  S S S S S
rule       0 * * 0 * -> match-4    * * * * *  R S S R S
match-4    0 * * 0 * -> match-4    * * * * *  R S S R S
match-4    1 * * _ * -> match-5    * * * * *  R S S S S
match-4    * * * * * -> skip       * * * * *  S S S S S
match-5    0 * * * 0 -> match-5    * * * * *  R S S S R
match-5    1 * * * _ -> forget     * * * * *  R S S L L
match-5    * * * * * -> skip       * * * * *  S S S S S

# Not this rule: go past the next 11. A third 1 there is the end of the rules, and the machine has no move.
skip       0 * * * * -> skip       * * * * *  R S S S S
skip       1 * * * * -> skip-1     * * * * *  R S S S S
skip-1     0 * * * * -> skip       * * * * *  R S S S S
skip-1     1 * * * * -> skip-11    * * * * *  R S S S S
skip-11    1 * * * * -> reject     * * * * *  S S S S S
skip-11    0 * * * * -> both-home  * * * * *  S S S L L
both-home  * * * 0 0 -> both-home  * * * * *  S S S L L
both-home  * * * 0 _ -> both-home  * * * * *  S S S L S
both-home  * * * _ 0 -> both-home  * * * * *  S S S S L
both-home  * * * _ _ -> rule       * * * * *  S S S R R

# This rule: the new state goes on tape 4 and the new symbol on tape 5, in the place of the old ones.
forget     * * * 0 0 -> forget     * * * _ _  S S S L L
forget     * * * 0 _ -> forget     * * * _ *  S S S L S
forget     * * * _ 0 -> forget     * * * * _  S S S S L
forget     * * * _ _ -> new-state  * * * * *  S S S S S
new-state  0 * * * * -> new-state  * * * 0 *  R S S R S
new-state  1 * * * * -> new-symbol * * * * *  R S S L S
new-symbol 0 * * * * -> new-symbol * * * * 0  R S S S R
new-symbol 1 * * * * -> move-1     * * * * *  R S S S L

# One zero is left, two are right, three stay. To move left, put tape 5 on tape 3 and take the top of tape 2.
move-1     0 * * * * -> move-2     * * * * *  R S S S S
move-2     0 * * * * -> move-3     * * * * *  R S S S S
move-2     * * * * * -> push-right * * * * *  S S R S S
move-3     0 * * * * -> home-5     * * * * *  S S S S S
move-3     * * * * * -> push-left  * * * * *  S R S S S

push-right * * * * * -> to-right   * * 1 * *  S S R S S
to-right   * * * * 0 -> to-right   * * 0 * _  S S R S L
to-right   * * * * _ -> pop-left   * * * * *  S S L S S
push-left  * * * * * -> to-left    * 1 * * *  S R S S S
to-left    * * * * 0 -> to-left    * 0 * * _  S R S S L
to-left    * * * * _ -> pop-right  * * * * *  S L S S S
