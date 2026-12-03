% Who knows about the surprise party of Dona Zuleide? The rules of artificial-intelligence/expert-system again, and
% this time they go round in a circle: Neide knows what Clodoaldo knows, and Clodoaldo knows what Neide knows.

% window(Case, Cake): what Seu Clodoaldo saw in the window of the bakery.
window(cake, 'a cake with her name').
window(bread, bread).

% The rules in the order of the original. The first clause for clodoaldo calls neide, and neide calls clodoaldo, with
% the same goals again and again: "informed(cake, zuleide)" never ends, although it follows from the rules.
informed(Case, clodoaldo) :- informed(Case, neide).
informed(Case, neide) :- informed(Case, clodoaldo).
informed(Case, clodoaldo) :- window(Case, 'a cake with her name').
informed(Case, zuleide) :- informed(Case, clodoaldo), informed(Case, neide).

% The same rules with the one from outside the circle first. Now "eager(cake, zuleide)" has an answer, and then the
% same one again and again, once for each way around the circle. "eager(bread, zuleide)", where there is nothing to
% find, still never ends.
eager(Case, clodoaldo) :- window(Case, 'a cake with her name').
eager(Case, clodoaldo) :- eager(Case, neide).
eager(Case, neide) :- eager(Case, clodoaldo).
eager(Case, zuleide) :- eager(Case, clodoaldo), eager(Case, neide).

% The same rules with a list of the goals that wait for this one. A goal that is in its own list is a circle, and
% fails there. A proof never needs a goal inside its own proof, so nothing is lost.
knows(Case, Person) :- knows(Case, Person, []).

knows(Case, Person, Waiting) :-
    \+ member(Person, Waiting),
    reason(Person, Reason),
    holds(Reason, Case, [Person|Waiting]).

reason(clodoaldo, told_by([neide])).
reason(clodoaldo, saw('a cake with her name')).
reason(neide, told_by([clodoaldo])).
reason(zuleide, told_by([clodoaldo, neide])).

holds(saw(Cake), Case, _) :- window(Case, Cake).
holds(told_by([]), _, _).
holds(told_by([Person|Others]), Case, Waiting) :-
    knows(Case, Person, Waiting),
    holds(told_by(Others), Case, Waiting).

party(Case, 'no surprise') :- knows(Case, zuleide).
