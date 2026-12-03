% The library: predicates on lists, counting and higher order. It goes inside the program, and a program that
% defines a predicate with one of these names uses its own instead. For that reason these never use each other, only
% helpers, whose names start with a $.

% append(Front, Back, Whole): Whole is Front followed by Back.
append([], Back, Back).
append([Item|Front], Back, [Item|Whole]) :- append(Front, Back, Whole).

% member(Item, List): Item is in List. Looking one item ahead leaves no choice open at the last one.
member(Item, [First|Rest]) :- '$member'(Rest, Item, First).

'$member'(_, Item, Item).
'$member'([Next|Rest], Item, _) :- '$member'(Rest, Item, Next).

% select(Item, List, Others): List without one occurrence of Item is Others.
select(Item, [Item|Rest], Rest).
select(Item, [First|Rest], [First|Others]) :- select(Item, Rest, Others).

% permutation(List, Other): the same items in some order.
permutation([], []).
permutation([First|Rest], [Item|Others]) :- '$select'(Item, [First|Rest], Left), permutation(Left, Others).

'$select'(Item, [Item|Rest], Rest).
'$select'(Item, [First|Rest], [First|Others]) :- '$select'(Item, Rest, Others).

reverse(List, Reversed) :- '$reverse'(List, [], Reversed).

'$reverse'([], Reversed, Reversed).
'$reverse'([Item|Rest], Before, Reversed) :- '$reverse'(Rest, [Item|Before], Reversed).

last([Item], Item).
last([_, Next|Rest], Item) :- last([Next|Rest], Item).

% length(List, Length): either of the two can be unknown.
length(List, Length) :- integer(Length), !, '$has_length'(Length, List).
length(List, Length) :- '$count'(List, 0, Length).

'$has_length'(0, List) :- !, List = [].
'$has_length'(Length, [_|Rest]) :- Length > 0, Less is Length - 1, '$has_length'(Less, Rest).

'$count'([], Length, Length).
'$count'([_|Rest], Before, Length) :- Now is Before + 1, '$count'(Rest, Now, Length).

sum_list(List, Sum) :- '$sum'(List, 0, Sum).

'$sum'([], Sum, Sum).
'$sum'([Number|Rest], Before, Sum) :- Now is Before + Number, '$sum'(Rest, Now, Sum).

% between(Low, High, Number): the integers from Low to High, one at a time or as a test.
between(Low, High, Number) :- integer(Number), !, Low =< Number, Number =< High.
between(Low, High, Number) :-
    First is Low, Last is High,
    First =< Last, '$count_up'(First, Last, Number).

'$count_up'(Last, Last, Number) :- !, Number = Last.
'$count_up'(Number, _, Number).
'$count_up'(Low, High, Number) :- Next is Low + 1, '$count_up'(Next, High, Number).

% once(Goal): the first solution of Goal only.
once(Goal) :- call(Goal), !.

% forall(Condition, Action): Action has a solution for every solution of Condition.
forall(Condition, Action) :- \+ (Condition, \+ Action).

% maplist(Goal, List): Goal holds for each item, or for the items of two lists in pairs.
maplist(Goal, List) :- '$maplist'(List, Goal).

'$maplist'([], _).
'$maplist'([Item|Rest], Goal) :- call(Goal, Item), '$maplist'(Rest, Goal).

maplist(Goal, List, Others) :- '$maplist'(List, Others, Goal).

'$maplist'([], [], _).
'$maplist'([Item|Rest], [Other|Others], Goal) :- call(Goal, Item, Other), '$maplist'(Rest, Others, Goal).
