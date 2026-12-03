-- | Another interpreter of the same control constructs, to compare with the machine. It has no stack of choices: the
-- meaning of a goal is the list of its answers, and whether a cut ran in it. A goal in which a cut ran has no other
-- ways, and each clause passes that on to its predicate.
module Reference (solveAll) where

import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Prolog.Program (Clause (..))
import Prolog.Term
import Prolog.Unify

-- | The values so far and the key of the next variable.
type Answer = (Substitution, Int)

-- | The answers in order, and whether a cut took the other ways of the clause away.
type Meaning = ([Answer], Bool)

-- | The terms that a query becomes with each solution.
solveAll :: Map Indicator [Clause] -> Int -> Term -> [Term]
solveAll clauses size query = [apply values query | (values, _) <- fst (meaning clauses query (emptySubstitution, size))]

meaning :: Map Indicator [Clause] -> Term -> Answer -> Meaning
meaning clauses = go
  where
    go goal answer@(values, key) = case walk values goal of
      Atom "!" -> ([answer], True)
      Atom "true" -> ([answer], False)
      Atom "fail" -> ([], False)
      Compound "," [a, b] -> let (found, cut) = go a answer in both b found cut
      Compound ";" [Compound "->" [condition, yes], no] -> case fst (go condition answer) of
        first : _ -> go yes first
        [] -> go no answer
      Compound "->" [condition, yes] -> case fst (go condition answer) of
        first : _ -> go yes first
        [] -> ([], False)
      Compound ";" [a, b] -> case go a answer of
        (found, True) -> (found, True)
        (found, False) -> let (others, cut) = go b answer in (found ++ others, cut)
      Compound "\\+" [a] -> ([answer | null (fst (go a answer))], False)
      Compound "call" [a] -> (fst (go a answer), False)
      Compound "=" [a, b] -> ([(after, key) | Just after <- [unify a b values]], False)
      called -> (choose called answer (maybe [] (\name -> Map.findWithDefault [] name clauses) (indicator called)), False)

    both _ [] cut = ([], cut)
    both b (first : others) cut = case go b first of
      (found, True) -> (found, True)
      (found, False) -> let (rest, cut') = both b others cut in (found ++ rest, cut')

    choose _ _ [] = []
    choose goal answer@(values, key) (clause : others) = case unify (renamed (clauseHead clause)) goal values of
      Nothing -> choose goal answer others
      Just after -> case go (renamed (clauseBody clause)) (after, key + clauseSize clause) of
        (found, True) -> found
        (found, False) -> found ++ choose goal answer others
      where
        renamed term = case term of
          Var v -> Var v {variableKey = variableKey v + key}
          Compound name arguments -> Compound name (map renamed arguments)
          constant -> constant
