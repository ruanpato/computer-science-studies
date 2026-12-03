% Four generations of the capybaras of the municipal lake.

% parent(Parent, Child)
parent(jaci, amora).
parent(jaci, bento).
parent(jaci, caju).
parent(tonico, amora).
parent(tonico, bento).
parent(tonico, caju).
parent(amora, dadinho).
parent(amora, eulalia).
parent(farinha, dadinho).
parent(farinha, eulalia).
parent(bento, hortensia).
parent(goiaba, hortensia).
parent(hortensia, jilo).
parent(hortensia, melissa).
parent(limoeiro, jilo).
parent(limoeiro, melissa).

female(jaci).
female(amora).
female(eulalia).
female(goiaba).
female(hortensia).
female(melissa).

male(tonico).
male(bento).
male(caju).
male(dadinho).
male(farinha).
male(limoeiro).
male(jilo).

% What each one is known for.
habit(jaci, 'naps on the pedal boats').
habit(tonico, 'has been waiting for the same bus since spring').
habit(caju, 'owns three hats and lends none').
habit(eulalia, 'referees the races of the ducks').
habit(jilo, 'eats the flowers of the mayor').

capybara(X) :- female(X).
capybara(X) :- male(X).

mother(Mother, Child) :- parent(Mother, Child), female(Mother).
father(Father, Child) :- parent(Father, Child), male(Father).

grandparent(Grandparent, Child) :- parent(Grandparent, Parent), parent(Parent, Child).

% The ancestors of X are its parents, and the ancestors of those.
ancestor(Older, Younger) :- parent(Older, Younger).
ancestor(Older, Younger) :- parent(Older, Child), ancestor(Child, Younger).

% Through the mother only: through any parent, each pair would come once for each of the two parents.
sibling(X, Y) :- mother(Mother, X), mother(Mother, Y), X \= Y.

uncle(Uncle, Child) :- parent(Parent, Child), sibling(Uncle, Parent), male(Uncle).
aunt(Aunt, Child) :- parent(Parent, Child), sibling(Aunt, Parent), female(Aunt).
cousin(X, Y) :- parent(Parent, X), sibling(Parent, Other), parent(Other, Y).

% Not proved to be a parent, and so taken as having no children.
childless(X) :- capybara(X), \+ parent(X, _).

% generations(Older, Younger, Count): 1 for a child, 2 for a grandchild.
generations(Older, Younger, 1) :- parent(Older, Younger).
generations(Older, Younger, Count) :-
    parent(Older, Child),
    generations(Child, Younger, Below),
    Count is Below + 1.

% line(Older, Younger, Line): everybody from one to the other.
line(Capybara, Capybara, [Capybara]).
line(Older, Younger, [Older|Line]) :- parent(Older, Child), line(Child, Younger, Line).

descendants(Older, Sorted) :-
    findall(Younger, ancestor(Older, Younger), All),
    sort(All, Sorted).

% How the ducks greet a capybara. The cut stops at the first rule that fits, and the greeting is only compared
% after it: "greeting(jaci, 'Hey, you')" has to fail.
greeting(X, Words) :- generations(X, _, 3), !, Words = 'Your Majesty'.
greeting(X, Words) :- generations(X, _, 2), !, Words = 'Good morning, with respect'.
greeting(X, Words) :- parent(X, _), !, Words = 'Good morning'.
greeting(X, 'Hey, you') :- capybara(X).
