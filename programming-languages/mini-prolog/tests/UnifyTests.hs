-- | Unification: cases worked by hand, and random terms compared with the search of every ground solution in a small
-- universe of terms, which does not use the unifier.
module UnifyTests (unifyTests) where

import Check
import Control.Monad (replicateM)
import Data.Maybe (isJust, isNothing)
import Data.Text (Text)
import Data.Text qualified as Text
import Generator
import Prolog.Printer
import Prolog.Program
import Prolog.Resolve
import Prolog.Term
import Prolog.Unify
import Terms

unifyTests :: [Group]
unifyTests =
  [ Group "Unification, by hand" [equal (Text.unpack text) (unified text) expected | (text, expected) <- cases],
    Group
      "Unification, against every ground solution"
      [ forAll showPair 4000 "the result makes the terms equal, and is the most general one" pair mostGeneral,
        forAll showPair 2000 "the order of the two terms does not matter" pair $ \(one, other) ->
          verdict ["only one order has a solution"] (isJust (unify one other emptySubstitution) == isJust (unify other one emptySubstitution)),
        forAll showPair 2000 "no variable is inside its own value" pair $ \(one, other) -> case unify one other emptySubstitution of
          Nothing -> pure Passed
          Just solution -> verdict ["a circle"] (and [not (occurs solution (Variable key "" 0) value) | (key, value) <- bindings solution])
      ],
    Group
      "Resolution"
      [ forAll showClause 4000 "taking a clause gives what renaming it and unifying its head gives" clauseAndGoal sameAsRenaming,
        forAll showClause 4000 "a clause that the quick look throws away does not match" clauseAndGoal $ \(clause, goal) ->
          verdict ["it matches"] (mayMatch emptySubstitution goal clause || isNothing (resolve 100 1 goal clause emptySubstitution))
      ]
  ]

verdict :: [String] -> Bool -> IO Outcome
verdict reasons good = pure (if good then Passed else Failed reasons)

-- | The values of the variables after unifying two terms, which are written with a @;@ between them.
unified :: Text -> Maybe [Text]
unified text = case readTerms text of
  [one, other] -> do
    solution <- unify one other emptySubstitution
    pure [variableName v <> " = " <> quotedOperand variableName value | v <- variables (Compound "both" [one, other]), let value = apply solution (Var v), value /= Var v]
  _ -> Nothing

cases :: [(Text, Maybe [Text])]
cases =
  [ ("a ; a", Just []),
    ("a ; b", Nothing),
    ("1 ; 1", Just []),
    ("'1' ; 1", Nothing),
    ("X ; a", Just ["X = a"]),
    ("f(X) ; X", Nothing),
    ("X ; X", Just []),
    ("X ; Y", Just ["Y = X"]),
    ("f(X, b) ; f(a, Y)", Just ["X = a", "Y = b"]),
    ("f(a) ; g(a)", Nothing),
    ("f(a) ; f(a, b)", Nothing),
    ("f ; f(a)", Nothing),
    ("f(X, X) ; f(a, b)", Nothing),
    ("f(X, X) ; f(a, Y)", Just ["X = a", "Y = a"]),
    ("f(X, Y) ; f(Y, X)", Just ["Y = X"]),
    ("f(X, g(X)) ; f(Y, Y)", Nothing),
    ("f(X, Y, Z) ; f(g(Y, Y), g(Z, Z), a)", Just ["X = g(g(a, a), g(a, a))", "Y = g(a, a)", "Z = a"]),
    ("f(X, Y) ; f(g(Y), g(X))", Nothing),
    ("[a, b, c] ; [First|Rest]", Just ["First = a", "Rest = [b, c]"]),
    ("[X] ; []", Nothing),
    ("[X, Y|Z] ; [a, b]", Just ["X = a", "Y = b", "Z = []"])
  ]

pair :: Gen (Term, Term)
pair = (,) <$> smallTerm <*> smallTerm

showPair :: (Term, Term) -> String
showPair (one, other) = structure one ++ "  and  " ++ structure other

-- | Every ground term that is at most two levels deep, with two names, a function of one argument and one of two.
universe :: [Term]
universe = level ++ [Compound "f" [one] | one <- level] ++ [Compound "g" [one, other] | one <- level, other <- level]
  where
    level = [Atom "a", Atom "b"]

-- | The term with ground values for the three variables. It is written again here, so that the test does not use 'apply'.
grounded :: [Term] -> Term -> Term
grounded values term = case term of
  Var v -> values !! variableKey v
  Compound name arguments -> Compound name (map (grounded values) arguments)
  constant -> constant

-- | When the unifier finds nothing, no values in the universe make the terms equal. When it finds a solution, the
-- terms become equal with it, and all values that make them equal are a case of it: giving those values to the solution
-- changes nothing, since each variable and its value in the solution get the same term.
mostGeneral :: (Term, Term) -> IO Outcome
mostGeneral (one, other) = pure $ case unify one other emptySubstitution of
  Nothing
    | values : _ <- solutions -> Failed ["it finds none, and there is one: " ++ show (map structure values)]
    | otherwise -> Passed
  Just solution
    | apply solution one /= apply solution other -> Failed ["the terms are still different: " ++ showPair (apply solution one, apply solution other)]
    | values : _ <- [values | values <- solutions, any (\v -> grounded values (apply solution v) /= grounded values v) unknowns] ->
        Failed ["it is not the most general one, because it does not cover " ++ show (map structure values)]
    | otherwise -> Passed
  where
    unknowns = map variable [0 .. 2]
    solutions = [values | values <- replicateM 3 universe, grounded values one == grounded values other]

-- | A clause with the variables 0 to 2, and a goal with the same ones, which are not the ones of the clause.
clauseAndGoal :: Gen (Clause, Term)
clauseAndGoal = do
  patterns <- (,) <$> smallTerm <*> smallTerm
  body <- smallTerm
  goal <- (,) <$> smallTerm <*> smallTerm
  let clause = Clause (two patterns) (Compound "q" [body]) 3 (Position "" 1 1) 1
  pure (clause, two goal)
  where
    two (first, second) = Compound "p" [first, second]

showClause :: (Clause, Term) -> String
showClause (clause, goal) = structure (clauseHead clause) ++ " :- " ++ structure (clauseBody clause) ++ "  for  " ++ structure goal

-- | The goal and the body after the step, with the variables that stay free numbered in the order of the text, because
-- the two ways may name them differently.
sameAsRenaming :: (Clause, Term) -> IO Outcome
sameAsRenaming (clause, goal) = verdict [show taken, show renamed] (taken == renamed)
  where
    taken = result <$> resolve 100 1 goal clause emptySubstitution
    renamed = (\solution -> result (shifted (clauseBody clause), solution)) <$> unify (shifted (clauseHead clause)) goal emptySubstitution
    result (body, solution) = structure (numbered (apply solution (Compound "after" [goal, body])))
    -- The names go away, and the places become the names.
    numbered term = rename (zip (map variableKey (variables term)) [0 :: Int ..]) term
    rename keys term = case term of
      Var v -> Var (Variable (variableKey v) (Text.pack (maybe "?" show (lookup (variableKey v) keys))) 0)
      Compound name arguments -> Compound name (map (rename keys) arguments)
      constant -> constant
    shifted term = case term of
      Var v -> Var v {variableKey = variableKey v + 100}
      Compound name arguments -> Compound name (map shifted arguments)
      constant -> constant
