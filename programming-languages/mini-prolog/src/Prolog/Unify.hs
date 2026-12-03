-- | Substitutions and unification, with the occurs check.
--
-- Unifying two terms is finding values for their variables that make the terms equal. 'unify' finds the most
-- general values: every other way to make the terms equal is a special case of them.
module Prolog.Unify
  ( Substitution,
    emptySubstitution,
    bindings,
    walk,
    apply,
    unify,
    occurs,
  )
where

import Data.IntMap.Strict (IntMap)
import Data.IntMap.Strict qualified as IntMap
import Prolog.Term

-- | The value of each variable that has one. A value may have variables with values of their own: 'walk' and
-- 'apply' follow them. The occurs check keeps this from going round in circles.
newtype Substitution = Substitution (IntMap Term)

emptySubstitution :: Substitution
emptySubstitution = Substitution IntMap.empty

-- | The keys of the variables that have a value, with the value as it was stored.
bindings :: Substitution -> [(Int, Term)]
bindings (Substitution values) = IntMap.toList values

-- | The term itself, or what its variable stands for, without looking inside a compound term.
walk :: Substitution -> Term -> Term
walk substitution@(Substitution values) term = case term of
  Var v | Just value <- IntMap.lookup (variableKey v) values -> walk substitution value
  _ -> term

-- | The term with the value of every variable in its place.
apply :: Substitution -> Term -> Term
apply substitution term = case walk substitution term of
  Compound name arguments -> Compound name (map (apply substitution) arguments)
  other -> other

-- | Extends the substitution so that both terms become equal, or gives nothing when that is impossible.
unify :: Term -> Term -> Substitution -> Maybe Substitution
unify one other = solve [(one, other)]

-- | Solves the equations in order. The pending ones are a list and not a recursion, so long lists take no stack.
solve :: [(Term, Term)] -> Substitution -> Maybe Substitution
solve [] substitution = Just substitution
solve ((left, right) : rest) substitution = case (walk substitution left, walk substitution right) of
  (Var v, Var w)
    | v == w -> solve rest substitution
    -- The newer variable gets the older one as its value, so the variables of a query keep their names.
    | variableKey v < variableKey w -> bind w (Var v)
    | otherwise -> bind v (Var w)
  (Var v, term) -> bindChecked v term
  (term, Var v) -> bindChecked v term
  (Atom a, Atom b) | a == b -> solve rest substitution
  (Number a, Number b) | a == b -> solve rest substitution
  (Compound f xs, Compound g ys)
    | f == g && length xs == length ys -> solve (zip xs ys ++ rest) substitution
  _ -> Nothing
  where
    bindChecked v term
      | occurs substitution v term = Nothing
      | otherwise = bind v term
    bind v term = solve rest (insert v term substitution)

insert :: Variable -> Term -> Substitution -> Substitution
insert v term (Substitution values) = Substitution (IntMap.insert (variableKey v) term values)

-- | The occurs check: whether the variable is inside the term. No finite term is equal to a part of itself, so
-- @X@ and @f(X)@ do not unify.
occurs :: Substitution -> Variable -> Term -> Bool
occurs substitution v term = go [term]
  where
    go [] = False
    go (next : rest) = case walk substitution next of
      Var w -> v == w || go rest
      Compound _ arguments -> go (arguments ++ rest)
      _ -> go rest
