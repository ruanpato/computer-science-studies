% A corner of family.pl, small enough for the resolution tree of a query to fit on a page.
parent(jaci, bento).
parent(goiaba, hortensia).
parent(bento, hortensia).
parent(hortensia, jilo).

grandparent(Grandparent, Child) :- parent(Grandparent, Parent), parent(Parent, Child).

% Only the first one that the search finds.
some_grandparent(Grandparent, Child) :- parent(Grandparent, Parent), parent(Parent, Child), !.
