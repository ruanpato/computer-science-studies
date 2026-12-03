% The car that sells pamonhas and went silent: the rules of artificial-intelligence/expert-system, in Prolog.
%
% Over there a case is loaded, and its facts are about that case only. Here the case is an argument, so the same
% rules answer "what is wrong in this case?" and "in which cases is this wrong?".

% said(Case, Question, Answer): what the driver answered.
said(all_is_well, dashboard, bright).
said(all_is_well, engine, starts).
said(all_is_well, amplifier_light, green).
said(all_is_well, loudspeaker, 'the pamonha song').

said(corn_cob, dashboard, bright).
said(corn_cob, engine, starts).
said(corn_cob, amplifier_light, green).
said(corn_cob, loudspeaker, silence).
said(corn_cob, volume_knob, 'to the street').
said(corn_cob, pen_drive, 'a corn cob').
said(corn_cob, smell, corn).

said(farofa, dashboard, bright).
said(farofa, engine, starts).
said(farofa, fuel_gauge, half).
said(farofa, weather, dry).
said(farofa, amplifier_light, off).
said(farofa, loudspeaker, silence).
said(farofa, smell, corn).
said(farofa, dog, 'on the cables').
said(farofa, speed_bump, no).

said(flat_battery, dashboard, dark).
said(flat_battery, engine, nothing).
said(flat_battery, amplifier_light, off).
said(flat_battery, loudspeaker, silence).

said(speed_bump, dashboard, bright).
said(speed_bump, amplifier_light, green).
said(speed_bump, loudspeaker, crackling).

said(two_faults, dashboard, bright).
said(two_faults, engine, coughs).
said(two_faults, fuel_gauge, half).
said(two_faults, weather, rain).
said(two_faults, amplifier_light, off).
said(two_faults, smell, 'burnt plastic').
said(two_faults, dog, 'on the roof').

car(_, 'a Kombi').

battery(Case, charged) :- said(Case, dashboard, bright).
battery(Case, charged) :- said(Case, engine, starts).
battery(Case, weak) :- said(Case, dashboard, dim), said(Case, engine, clicks).
battery(Case, flat) :- said(Case, dashboard, dark).

amplifier(Case, working) :- battery(Case, charged), said(Case, amplifier_light, green).
amplifier(Case, 'without power') :- battery(Case, charged), said(Case, amplifier_light, off).

fault(Case, 'an empty tank') :-
    battery(Case, charged), said(Case, engine, coughs), said(Case, fuel_gauge, empty).
fault(Case, 'wet spark plugs') :-
    battery(Case, charged), said(Case, engine, coughs), said(Case, fuel_gauge, half), said(Case, weather, rain).
fault(Case, 'a flat battery') :- battery(Case, flat).
fault(Case, 'a tired battery') :- battery(Case, weak).
fault(Case, 'a blown fuse') :- amplifier(Case, 'without power'), said(Case, smell, 'burnt plastic').
fault(Case, 'an unplugged cable') :- amplifier(Case, 'without power'), said(Case, dog, 'on the cables').
fault(Case, 'a hot amplifier') :- said(Case, amplifier_light, red).
fault(Case, 'a loose wire') :- amplifier(Case, working), said(Case, loudspeaker, crackling), said(Case, speed_bump, yes).
fault(Case, 'a bad earth connection') :- amplifier(Case, working), said(Case, loudspeaker, 'a hum').
fault(Case, 'the volume knob') :-
    amplifier(Case, working), said(Case, loudspeaker, silence), said(Case, volume_knob, 'to the floor').
fault(Case, 'a corn cob in the wrong socket') :-
    amplifier(Case, working), said(Case, loudspeaker, silence), said(Case, pen_drive, 'a corn cob').

remedy(Case, 'a push downhill') :- fault(Case, 'a flat battery').
remedy(Case, 'a push downhill') :- fault(Case, 'a tired battery').
remedy(Case, 'a walk to the petrol station') :- fault(Case, 'an empty tank').
remedy(Case, 'a hair dryer and patience') :- fault(Case, 'wet spark plugs').
remedy(Case, 'a biscuit at the other end of the car') :- fault(Case, 'an unplugged cable').
remedy(Case, 'a new fuse and not the foil of a chocolate') :- fault(Case, 'a blown fuse').

town(Case, 'at the gate with coins in hand') :- amplifier(Case, working), said(Case, loudspeaker, 'the pamonha song').
town(Case, 'eating bread') :- said(Case, loudspeaker, silence).

% Everything that the rules conclude.
concluded(Case, car, Value) :- car(Case, Value).
concluded(Case, battery, Value) :- battery(Case, Value).
concluded(Case, amplifier, Value) :- amplifier(Case, Value).
concluded(Case, fault, Value) :- fault(Case, Value).
concluded(Case, remedy, Value) :- remedy(Case, Value).
concluded(Case, town, Value) :- town(Case, Value).

% how(Goal) proves the goal again and shows the clauses that it used. A proof is the goal and the proofs of the goals
% of its clause, so the interpreter of this language is four clauses of this language.
how(Goal) :- proof(Goal, Proof), explain(Proof, 0).

proof((A, B), both(ProofA, ProofB)) :- !, proof(A, ProofA), proof(B, ProofB).
proof(true, true) :- !.
proof(Goal, because(Goal, Proof)) :- clause(Goal, Body), proof(Body, Proof).

explain(true, _).
explain(both(A, B), Depth) :- explain(A, Depth), explain(B, Depth).
explain(because(Goal, Proof), Depth) :-
    indent(Depth), writeq(Goal), nl,
    Deeper is Depth + 1, explain(Proof, Deeper).

indent(0) :- !.
indent(Depth) :- write('  '), Less is Depth - 1, indent(Less).
