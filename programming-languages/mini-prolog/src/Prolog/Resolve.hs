-- | One resolution step: renames the variables of a clause and unifies its head with a goal.
module Prolog.Resolve
  ( resolve,
    mayMatch,
    freshCopy,
  )
where

import Data.IntMap.Strict (IntMap)
import Data.IntMap.Strict qualified as IntMap
import Prolog.Program (Clause (..))
import Prolog.Term
import Prolog.Unify

-- | What the variables of a clause stand for in one use of it.
type Renaming = IntMap Term

-- | Unifies a goal with the head of a clause whose variables get the keys from the given one on, and the given turn.
-- The result has the renamed body.
--
-- It does what renaming the clause and calling 'unify' does, with less work: the first time that a variable of the
-- head meets a part of the goal, it becomes that part. A new variable is nowhere else yet, so this needs neither a
-- binding nor the occurs check, and following a list does not walk the rest of it at every step.
resolve :: Int -> Int -> Term -> Clause -> Substitution -> Maybe (Term, Substitution)
resolve key turn goal clause start = finish <$> match [(clauseHead clause, goal)] IntMap.empty start
  where
    finish (renaming, substitution) = (rename renaming (clauseBody clause), substitution)

    match :: [(Term, Term)] -> Renaming -> Substitution -> Maybe (Renaming, Substitution)
    match [] !renaming substitution = Just (renaming, substitution)
    match ((part, term) : rest) !renaming substitution = case part of
      Var v -> case IntMap.lookup (variableKey v) renaming of
        Nothing -> match rest (IntMap.insert (variableKey v) (walk substitution term) renaming) substitution
        Just known -> unify known term substitution >>= match rest renaming
      Compound name parts -> case walk substitution term of
        Compound other arguments
          | name == other && length parts == length arguments -> match (zip parts arguments ++ rest) renaming substitution
          | otherwise -> Nothing
        -- The part of the head goes into the value of a variable of the goal, so its own variables become real ones.
        unbound@(Var _) -> do
          let settled = foldl' settle renaming (variables part)
          unify unbound (rename settled part) substitution >>= match rest settled
        _ -> Nothing
      constant -> unify constant term substitution >>= match rest renaming

    settle renaming v = IntMap.insertWith (\_ old -> old) (variableKey v) (Var (fresh v)) renaming
    fresh v = v {variableKey = key + variableKey v, variableTurn = turn}

    rename renaming term = case term of
      Var v -> IntMap.findWithDefault (Var (fresh v)) (variableKey v) renaming
      Compound name arguments -> Compound name (map (rename renaming) arguments)
      constant -> constant

-- | Whether the outermost names and numbers of a goal and of the head of a clause agree. When they do not, the clause
-- cannot match, and there is no need to come back to it.
mayMatch :: Substitution -> Term -> Clause -> Bool
mayMatch substitution goal clause = case (goal, clauseHead clause) of
  (Compound _ arguments, Compound _ parts) -> and (zipWith agree arguments parts)
  _ -> True
  where
    agree _ (Var _) = True
    agree argument part = case (walk substitution argument, part) of
      (Var _, _) -> True
      (Atom a, Atom b) -> a == b
      (Number a, Number b) -> a == b
      (Compound f xs, Compound g ys) -> f == g && length xs == length ys
      _ -> False

-- | The term with new variables, with keys from the given one on, and how many there are.
freshCopy :: Int -> Term -> (Term, Int)
freshCopy key term = (copy term, length found)
  where
    found = variables term
    new = IntMap.fromList (zip (map variableKey found) [key ..])
    copy part = case part of
      Var v -> Var v {variableKey = IntMap.findWithDefault (variableKey v) (variableKey v) new}
      Compound name arguments -> Compound name (map copy arguments)
      constant -> constant
