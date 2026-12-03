-- | Queries with every answer in order, worked by hand, and random programs against two other ways to find the answers.
module MachineTests (machineTests) where

import Check
import Control.Monad (forM, replicateM)
import Data.List (nub)
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Set (Set)
import Data.Set qualified as Set
import Data.Text (Text)
import Data.Text qualified as Text
import Generator
import Prolog.Answer (answerText)
import Prolog.Interpreter (Query (..), readQuery, startQuery)
import Prolog.Machine
import Prolog.Printer
import Prolog.Problem
import Prolog.Program
import Prolog.Reader
import Prolog.Term
import Prolog.Tree
import Prolog.Unify
import Reference
import Run

machineTests :: [Group]
machineTests =
  [ Group "Answers in order" [answered what text query expected | (what, text, query, expected) <- searches],
    Group "The cut" [answered what text query expected | (what, text, query, expected) <- cuts],
    Group "Errors are not failures" [check what (compared query <$> problem text query <*> pure (Just expected)) | (what, text, query, expected) <- errors],
    Group "Programs that are refused" [check what (pure (refused text expected)) | (what, text, expected) <- refusals],
    Group
      "The search looks no further than somebody wants"
      [ check "a first answer comes even when looking for the second one never ends" $
          first 1 "p(1). p(X) :- p(X), fail." "p(X)" (["X = 1"], Nothing),
        check "a query without end gives as many answers as somebody wants" $
          first 3 "n(z). n(s(X)) :- n(X)." "n(X)" (["X = z", "X = s(z)", "X = s(s(z))"], Nothing),
        check "a loop that a cut makes deterministic leaves no choice open" $ do
          interpreter <- program "count(0) :- !. count(N) :- M is N - 1, count(M)."
          firstAnswers interpreter 1 "count(60000)" >>= \outcome -> pure (compared "count(60000)" outcome (["true"], Nothing))
      ],
    Group
      "The resolution tree"
      [ check "a tree without an end stops at a number of nodes" $ do
          interpreter <- program "n(X) :- n(X)."
          query <- readQuery interpreter "the query" "n(a)." >>= either (fail . show) pure
          tree <- resolutionTree 3 (queryVariables query) <$> startQuery interpreter Quiet query
          pure (compared "n(a)" (maybe [] drawTree tree) ["n(a)", "└── [clause 1]  n(a)", "    └── [clause 1]  n(a)", "        └── [clause 1]  n(a)  ..."])
      ],
    Group
      "Random programs"
      [ forAll shownProgram 4000 "with cuts, conditions and negations: the same answers in the same order as an interpreter of lists" controlProgram sameAsReference,
        check "nearly all of those programs are short enough to be compared" $ do
          let long = length [() | Right (database, sentence) <- map parsed (sample 4000 controlProgram ++ sample 1500 datalogProgram), Nothing <- [machineAnswers database sentence]]
          pure (if long <= 100 then Passed else Failed [show long ++ " are too long"]),
        forAll shownProgram 1500 "the trace sees the same solutions" controlProgram sameWhenTraced,
        forAll shownProgram 1500 "the resolution tree has the same solutions from left to right" controlProgram sameInTree,
        forAll shownProgram 1500 "without them: the same solutions as working out everything that is true from the facts up" datalogProgram sameAsModel
      ]
  ]
  where
    first most text query expected = do
      interpreter <- program text
      outcome <- firstAnswers interpreter most query
      pure (compared query outcome expected)

compared :: (Eq a, Show a) => Text -> a -> a -> Outcome
compared query actual expected
  | actual == expected = Passed
  | otherwise = Failed [Text.unpack query, "expected " ++ show expected, "but got  " ++ show actual]

answered :: String -> Text -> Text -> [Text] -> Check
answered what text query expected = check what (compared query <$> answers text query <*> pure (expected, Nothing))

-- | What it shows, the program, the query and every answer.
searches :: [(String, Text, Text, [Text])]
searches =
  [ ("clauses from top to bottom", "p(b). p(a). p(b).", "p(X)", ["X = b", "X = a", "X = b"]),
    ("goals from left to right", "p(1). p(2). q(a). q(b).", "p(X), q(Y)", ["X = 1, Y = a", "X = 1, Y = b", "X = 2, Y = a", "X = 2, Y = b"]),
    ("each use of a clause has its own variables", "same(X, X).", "same(X, a), same(Y, b), same(Z, Z)", ["X = a, Y = b"]),
    ("a variable keeps its value only on its own branch", "", "(X = 1 ; X = 2 ; Y = 3)", ["X = 1", "X = 2", "Y = 3"]),
    ("a list is taken apart by unification", "", "[First, _|Rest] = [tea, cake, jam, scones]", ["First = tea, Rest = [jam, scones]"]),
    ("the occurs check: nothing is inside itself", "", "X = f(X)", []),
    ("append joins two lists", "", "append([a], [b, c], L)", ["L = [a, b, c]"]),
    ("append finds every way to split one", "", "append(X, Y, [a, b])", ["X = [], Y = [a, b]", "X = [a], Y = [b]", "X = [a, b], Y = []"]),
    ("append finds what goes before", "", "append(X, [c], [a, b, c])", ["X = [a, b]"]),
    ("free variables have names in an answer", "", "X = f(Y, Z, _), Z = W, length(L, 2)", ["X = f(Y, Z, _A), W = Z, L = [_B, _C]"]),
    ("the names of free variables do not repeat those of the query", "", "X = f(_), _A = 1", ["X = f(_B)"]),
    ("negation as failure", "p(a).", "\\+ p(b), \\+ \\+ p(a)", ["true"]),
    ("negation gives no values", "p(a).", "\\+ \\+ p(X)", ["true"]),
    ("the order matters with negation: first a value", "p(a). p(b). q(a).", "p(X), \\+ q(X)", ["X = b"]),
    ("the order matters with negation: first the test", "p(a). p(b). q(a).", "\\+ q(X), p(X)", []),
    ("findall collects every solution, with new free variables", "", "findall(X-Y, member(X, [1, 2]), L)", ["L = [1-_A, 2-_B]"]),
    ("findall of nothing is an empty list, and gives no values", "", "findall(X, (member(X, [1, 2]), X > 2), L)", ["L = []"]),
    ("findall inside findall", "", "findall(L, (member(N, [1, 2]), findall(N-M, member(M, [a, b]), L)), Ls)", ["Ls = [[1-a, 1-b], [2-a, 2-b]]"]),
    ("variables made after a findall are new ones", "", "findall(X, member(X, [_, _]), [A, B]), length(L, 1), A = 1, B = 2, L = [C], C = 3", ["A = 1, B = 2, L = [3], C = 3"]),
    ("call adds arguments", "plus(A, B, C) :- C is A + B.", "maplist(plus(10), [1, 2], L), G = plus(1), call(G, 2, X)", ["L = [11, 12], G = plus(1), X = 3"]),
    ("clause shows the program as data", "p(a). p(X) :- q(X), r. q(_). r.", "clause(p(X), B)", ["X = a, B = true", "B = (q(X), r)"]),
    ("=.. takes a term apart and puts it together", "", "f(a, B) =.. L, T =.. [g, 1], 3 =.. M", ["L = [f, a, B], T = g(1), M = [3]"]),
    ("arithmetic rounds // to zero and mod down", "", "A is -7 // 2, B is -7 mod 2, C is -7 rem 2, D is 7 mod -2", ["A = -3, B = 1, C = -1, D = -1"]),
    ("integers have no limit", "", "X is 2 ^ 70, Y is (-3) ^ 3, Z is 0 ^ 0, W is (-1) ^ -3", ["X = 1180591620717411303424, Y = -27, Z = 1, W = -1"]),
    ("is gives a value, and = does not compute", "", "3 is 1 + 2, \\+ 1 + 2 is 1 + 2, 1 + 2 =:= 2 + 1, X = 1 + 2", ["X = 1+2"]),
    ("the standard order, and sort without repetition", "", "sort([b, f(a), 2, g(1), a, 1, f(a, a), b, 10], L)", ["L = [1, 2, 10, a, b, f(a), g(1), f(a, a)]"]),
    ("== compares without giving values", "", "\\+ X == Y, X = Y, X == Y, a \\== b", ["Y = X"]),
    ("kinds of terms", "", "findall(T, (member(T, [a, 1, f(x), [], _]), atomic(T)), L), var(_), nonvar(a), compound([a]), atom([])", ["L = [a, 1, []]"]),
    ("between counts, and stops", "", "between(1, 2 + 1, X)", ["X = 1", "X = 2", "X = 3"]),
    ("between as a test", "", "between(1, 3, 3), \\+ between(1, 3, 4), \\+ between(3, 1, _)", ["true"]),
    ("length in both directions", "", "length([a, b], N), length(L, 1), \\+ length(_, -1)", ["N = 2, L = [_A]"]),
    ("permutation", "", "permutation([1, 2, 3], P)", ["P = [1, 2, 3]", "P = [1, 3, 2]", "P = [2, 1, 3]", "P = [2, 3, 1]", "P = [3, 1, 2]", "P = [3, 2, 1]"]),
    ("the rest of the library", "", "select(b, [a, b, c], S), reverse([1, 2, 3], R), last([1, 2, 3], Z), sum_list([1, 2, 3], N), once(member(O, [x, y])), forall(member(Q, [1, 2]), Q > 0)", ["S = [a, c], R = [3, 2, 1], Z = 3, N = 6, O = x"]),
    ("a program replaces a predicate of the library and not the ones next to it", "append(_, _, nonsense).", "append([a], [b], X), reverse([1, 2], Y), permutation([1], P)", ["X = nonsense, Y = [2, 1], P = [1]"]),
    ("a declared predicate without clauses fails", ":- dynamic ghost/1.", "ghost(X)", []),
    ("output happens as the search goes, also on branches that fail", "", "member(X, [a, 'B c']), write(X), writeq(X), fail", ["wrote \"a\"", "wrote \"a\"", "wrote \"B c\"", "wrote \"'B c'\""])
  ]

cuts :: [(String, Text, Text, [Text])]
cuts =
  [ ("it drops the other clauses, and the choices before it in its own", "p(X) :- q(X), !. p(c). q(a). q(b).", "p(X)", ["X = a"]),
    ("it keeps the choices made after it", "p(X, Y) :- q(X), !, q(Y). q(a). q(b).", "p(X, Y)", ["X = a, Y = a", "X = a, Y = b"]),
    ("it does not touch the predicate that called", "p(X) :- q(X). p(z). q(X) :- r(X), !. r(a). r(b).", "p(X)", ["X = a", "X = z"]),
    ("a predicate that cuts is tried again for each value before it", "p(X, Y) :- r(X), q(Y). q(Y) :- r(Y), !. r(a). r(b).", "p(X, Y)", ["X = a, Y = a", "X = b, Y = a"]),
    ("in a query it drops the choices of the query", "q(a). q(b).", "q(X), !, q(Y)", ["X = a, Y = a", "X = a, Y = b"]),
    ("inside call it stays inside", "p(X) :- call((q(X), !)). p(z). q(a). q(b).", "p(X)", ["X = a", "X = z"]),
    ("inside a variable that is a goal it stays inside", "p(X) :- G = (q(X), !), G. p(z). q(a). q(b).", "p(X)", ["X = a", "X = z"]),
    ("inside a negation it stays inside", "p(X) :- \\+ (q(X), !, fail), q(X). q(a). q(b).", "p(X)", ["X = a", "X = b"]),
    ("inside a predicate that a negation calls, after a choice", "top(X) :- q(X), safe(X). top(end). safe(X) :- \\+ bad(X). bad(X) :- q(Y), !, X = Y. bad(c). q(a). q(b). q(c).", "top(X)", ["X = b", "X = c", "X = end"]),
    ("inside a condition it stays inside", "p(X) :- ( q(X), ! -> true ; X = none ). p(z). q(a). q(b).", "p(X)", ["X = a", "X = z"]),
    ("in the branches of a condition it belongs to the clause", "p(X) :- ( true -> q(X), ! ; true ). p(z). q(a). q(b).", "p(X)", ["X = a"]),
    ("in a disjunction it belongs to the clause", "p(X) :- ( q(X), ! ; X = y ). p(z). q(a). q(b).", "p(X)", ["X = a"]),
    ("a condition takes only its first solution, and the branch takes all", "q(a). q(b).", "( q(X) -> q(Y) ; Y = none )", ["X = a, Y = a", "X = a, Y = b"]),
    ("a condition without else fails when it has no solution", "q(a).", "( q(b) -> true )", []),
    ("negation written with a cut", "not_(G) :- call(G), !, fail. not_(_). q(a).", "not_(q(b)), \\+ not_(q(a))", ["true"]),
    ("findall sees only what the cut leaves", "q(a). q(b). p(X) :- q(X), !.", "findall(X, p(X), L), q(Y)", ["L = [a], Y = a", "L = [a], Y = b"]),
    ("a cut that comes too late for a value that is given", "max(X, Y, X) :- X >= Y, !. max(_, Y, Y).", "max(3, 1, 1)", ["true"]),
    ("and the same with the value after the cut", "max(X, Y, Z) :- X >= Y, !, Z = X. max(_, Y, Y).", "max(3, 1, 1)", [])
  ]

errors :: [(String, Text, Text, Text)]
errors =
  [ ("arithmetic with a variable that has no value", "", "X is Y + 1", "Y has no value, and a number is needed there"),
    ("a comparison of numbers with one", "p(N) :- N > 0.", "p(_)", "_0 has no value, and a number is needed there"),
    ("also behind a negation", "", "\\+ 1 < X", "X has no value, and a number is needed there"),
    ("also inside findall", "", "findall(X, 1 < X, _)", "X has no value, and a number is needed there"),
    ("arithmetic with a name", "", "X is potato * 2", "expected a number or an operation on numbers, and got potato"),
    ("a division by zero", "", "X is 1 mod 0", "nothing can be divided by zero"),
    ("a division that is not whole", "", "X is 1 / 2", "there are only integers here, so / has no value; // divides and drops the fraction"),
    ("a negative power", "", "X is 2 ^ -1", "there are only integers here, and a negative power is a fraction"),
    ("a power that does not fit", "", "X is 10 ^ 10 ^ 10", "this power has more than ten million bits"),
    ("a predicate that nobody defined", "parent(a, b).", "parnet(a, X)", "parnet/2 is not defined; did you mean parent/2?"),
    ("one with another number of arguments", "parent(a, b).", "parent(a)", "parent/1 is not defined; did you mean parent/2?"),
    ("also inside a clause", "p :- zzzzzz.", "p", "zzzzzz/0 is not defined"),
    ("a goal that is a variable", "", "X", "X has no value, and a goal is needed there"),
    ("call with arguments and no name", "", "call(_, a)", "_0 has no value, and a goal is needed there"),
    ("a goal that is a number", "", "G = 3, G", "expected a goal, and got 3"),
    ("a number in the middle of a goal", "", "G = (true, 3), call(G)", "expected a goal, and got (true, 3)"),
    ("a list that has no end, for sort", "", "sort([a|_], L)", "_0 has no value, and a list is needed there"),
    ("=.. without a name", "", "T =.. [F, a]", "F has no value, and the name of the term is needed there"),
    ("clause of something that has no clauses", "", "clause(write(_), B)", "write/1 belongs to the language and has no clauses"),
    ("a search that never ends", "p(X) :- p(X).", "p(a)", "too many steps"),
    ("halt", "", "halt", "halted")
  ]

refused :: Text -> Text -> Outcome
refused text expected = case addText (== Indicator "write" 1) "the program" text emptyDatabase of
  Right _ -> Failed ["it was accepted"]
  Left found -> compared text (problemMessage found) expected

refusals :: [(String, Text, Text)]
refusals =
  [ ("a clause for a predicate of the language", "write(X) :- p(X).", "write/1 belongs to the language, and a program cannot define it"),
    ("a clause for a variable", "X :- p(X).", "a clause defines a predicate, and its head is a name, with or without arguments"),
    ("a clause for a number", "3.", "a clause defines a predicate, and its head is a name, with or without arguments"),
    ("a body with a number", "p :- q, 3.", "a body has goals, and a number is not one"),
    ("another directive", ":- write(hello).", "the only directive here is :- dynamic, as in :- dynamic likes/2."),
    ("a query", "?- p(X).", "a query goes in the session or after -g, and not in a program")
  ]

-- Random programs ------------------------------------------------------------------------------------------

-- | The clauses of p0, p1, p2 and p3, and a query. A clause only calls predicates with a smaller number, so every search
-- ends.
data Program = Program [Text] Term

shownProgram :: Program -> String
shownProgram (Program clauses query) = Text.unpack (Text.intercalate " " (clauses ++ ["?- " <> quotedTerm variableName query]))

controlProgram, datalogProgram :: Gen Program
controlProgram = randomProgram goal
  where
    goal level =
      frequency
        [ (8, callOf level),
          (3, pure (Atom "!")),
          (2, equation),
          (1, elementOf [Atom "true", Atom "fail"]),
          (1, with1 "\\+" <$> body level),
          (1, with1 "call" <$> body level),
          (1, with2 ";" <$> body level <*> body level),
          (1, (\a b c -> with2 ";" (with2 "->" a b) c) <$> body level <*> body level <*> body level),
          (1, with2 "->" <$> body level <*> body level)
        ]
    body level = conjunction <$> (choose 1 2 >>= \count -> replicateM count (simple level))
    simple level = frequency [(4, callOf level), (2, pure (Atom "!")), (1, equation), (1, pure (Atom "fail"))]
    callOf level
      | level == 0 = equation
      | otherwise = predicateCall argument (level - 1)
    equation = with2 "=" <$> argument <*> argument
    argument = frequency [(5, named), (4, constant), (1, with1 "f" <$> named)]
    with1 name a = Compound name [a]
    with2 name a b = Compound name [a, b]
datalogProgram = randomProgram $ \level ->
  if level == 0 then pure (Atom "true") else predicateCall (frequency [(4, named), (1, constant)]) (level - 1)

predicateCall :: Gen Term -> Int -> Gen Term
predicateCall argument highest = do
  number <- choose 0 highest
  (\a b -> Compound ("p" <> Text.pack (show number)) [a, b]) <$> argument <*> argument

named, constant :: Gen Term
named = elementOf [Var (Variable index name 0) | (index, name) <- zip [0 ..] ["X", "Y", "Z"]]
constant = Atom <$> elementOf constants

constants :: [Text]
constants = ["a", "b", "c"]

randomProgram :: (Int -> Gen Term) -> Gen Program
randomProgram goal = do
  clauses <- forM [0 .. 3] $ \level -> do
    count <- if level == 0 then choose 2 4 else choose 1 3
    replicateM count $ do
      size <- if level == 0 then pure 0 else choose 0 3
      top <- (\a b -> Compound ("p" <> Text.pack (show level)) [a, b]) <$> argument level <*> argument level
      goals <- replicateM size (goal level)
      pure (stopped (quotedTerm variableName (if null goals then top else Compound ":-" [top, conjunction goals])))
  Program (concat clauses) <$> predicateCall (frequency [(5, named), (1, constant)]) 3
  where
    argument level = if level == 0 then frequency [(4, constant), (1, named)] else frequency [(4, named), (1, constant)]

parsed :: Program -> Either String (Database, Sentence)
parsed (Program clauses query) = either (Left . show) Right $ do
  (database, _) <- addText (const False) "the program" (Text.unlines clauses) emptyDatabase
  sentence <- readSentence "the query" (stopped (quotedTerm variableName query))
  pure (database, sentence)

-- | The query with the values of each solution, or nothing when the search takes more than 10,000 steps. The other ways
-- to find the answers have no limit, and are not tried with such a program.
machineAnswers :: Database -> Sentence -> Maybe [Term]
machineAnswers database sentence = go (0 :: Int) (search Quiet database (sentenceSize sentence) (sentenceTerm sentence))
  where
    go !steps found = case found of
      Visited _ more
        | steps == 10_000 -> Nothing
        | otherwise -> go (steps + 1) more
      Solved solution more -> (apply (solutionValues solution) (sentenceTerm sentence) :) <$> go steps more
      Exhausted -> Just []
      _ -> error "a random program has no errors and no output"

sameAsReference :: Program -> IO Outcome
sameAsReference text = pure $ case parsed text of
  Left message -> Failed [message]
  Right (database, sentence) -> case machineAnswers database sentence of
    Nothing -> Passed
    Just found ->
      let clauses = Map.fromList (definedClauses database)
          shown = map (quotedTerm variableName . freeNames)
       in compared "the answers" (shown found) (shown (solveAll clauses (sentenceSize sentence) (sentenceTerm sentence)))

sameWhenTraced :: Program -> IO Outcome
sameWhenTraced text = pure $ case parsed text of
  Left message -> Failed [message]
  Right (database, sentence) -> case machineAnswers database sentence of
    Nothing -> Passed
    Just found ->
      let traced = go (search Traced database (sentenceSize sentence) (sentenceTerm sentence))
          go events = case events of
            Visited _ more -> go more
            Traversed _ _ _ more -> go more
            Solved solution more -> apply (solutionValues solution) (sentenceTerm sentence) : go more
            _ -> []
       in compared "the answers" (map freeNames traced) (map freeNames found)

-- | The leaves of the tree with a solution, as the session writes them.
sameInTree :: Program -> IO Outcome
sameInTree text = pure $ case parsed text of
  Left message -> Failed [message]
  Right (database, sentence) ->
    let run = search Quiet database (sentenceSize sentence) (sentenceTerm sentence)
        written = go (0 :: Int) run
        go steps events = case events of
          Visited _ more
            | steps == 2000 -> Nothing
            | otherwise -> go (steps + 1) more
          Solved solution more -> (answerText (sentenceVariables sentence) (solutionValues solution) :) <$> go steps more
          _ -> Just []
        leaves (Tree _ _ leaf children) = [found | Just (SolvedWith found) <- [leaf]] ++ concatMap leaves children
     in case written of
          Nothing -> Passed
          Just found -> compared "the solutions" (concatMap leaves (resolutionTree 2000 (sentenceVariables sentence) run)) found

-- | The term with its free variables named by the order in which they appear.
freeNames :: Term -> Term
freeNames term = go term
  where
    places = Map.fromList (zip (map variableKey (variables term)) [0 ..])
    go part = case part of
      Var v -> let place = Map.findWithDefault 0 (variableKey v) places in Var (Variable place ("V" <> Text.pack (show place)) 0)
      Compound name arguments -> Compound name (map go arguments)
      other -> other

-- | A fact without variables: the predicate and its arguments.
type Fact = (Text, [Text])

-- | Everything that follows from the clauses when the variables stand for the three constants, one predicate after the
-- other, by trying every value of every variable.
model :: Map Indicator [Clause] -> Set Fact
model clauses = foldl extend Set.empty (Map.elems clauses)
  where
    extend known ofPredicate = known <> Set.fromList (concatMap (consequences known) ofPredicate)
    consequences known clause =
      [ fact values (clauseHead clause)
      | values <- replicateM (clauseSize clause) constants,
        all (\goal -> goal == Atom "true" || fact values goal `Set.member` known) (goalsOf (clauseBody clause))
      ]
    goalsOf term = case term of
      Compound "," [a, b] -> goalsOf a ++ goalsOf b
      _ -> [term]

fact :: [Text] -> Term -> Fact
fact values term = case term of
  Compound name arguments -> (name, map value arguments)
  _ -> ("", [])
  where
    value argument = case argument of
      Var v -> values !! variableKey v
      Atom name -> name
      _ -> ""

-- | A solution with free variables stands for every value of them.
sameAsModel :: Program -> IO Outcome
sameAsModel text = pure $ case parsed text of
  Left message -> Failed [message]
  Right (database, sentence) -> case machineAnswers database sentence of
    Nothing -> Passed
    Just found ->
      let true = model (Map.fromList (definedClauses database))
          expected = Set.filter (`Set.member` true) (Set.fromList (instances (freeNames (sentenceTerm sentence))))
       in compared "the solutions" (Set.fromList (concatMap instances (nub (map freeNames found)))) expected
  where
    instances term = [fact values term | values <- replicateM (length (variables term)) constants]
