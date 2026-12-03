-- | The predicates that give one answer or none, and need nothing but their arguments: comparison, the kind of a
-- term, arithmetic and sorting.
module Prolog.Builtins
  ( Builtin,
    Complaint (..),
    builtins,
    compareTerms,
    evaluate,
  )
where

import Data.List (sortBy)
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Text (Text)
import GHC.Num (integerLog2)
import Prolog.Term
import Prolog.Unify

-- | Why a goal cannot run. It is not a failure, which only says that there is no solution.
data Complaint
  = -- | The first variable that needs a value, and what it needs a value for.
    Unbound Variable Text
  | -- | What was wanted, and the term that is something else.
    NotA Text Term
  | Other Text

-- | From the arguments and the values so far to the values after, or nothing for a failure.
type Builtin = [Term] -> Substitution -> Either Complaint (Maybe Substitution)

builtins :: Map Indicator Builtin
builtins =
  Map.fromList $
    [ (Indicator "true" 0, \_ s -> Right (Just s)),
      (Indicator "fail" 0, \_ _ -> Right Nothing),
      (Indicator "false" 0, \_ _ -> Right Nothing),
      (Indicator "=" 2, both (\a b s -> Right (unify a b s))),
      (Indicator "unify_with_occurs_check" 2, both (\a b s -> Right (unify a b s))),
      (Indicator "\\=" 2, both (\a b s -> Right (maybe (Just s) (const Nothing) (unify a b s)))),
      (Indicator "=.." 2, both univ),
      (Indicator "is" 2, both (\a b s -> (\value -> unify a (Number value) s) <$> evaluate s b)),
      (Indicator "sort" 2, both (\a b s -> (\items -> unify b (list (unique (sortBy (compareTerms s) items))) s) <$> properList s a))
    ]
      ++ [(Indicator name 2, both (\a b s -> Right (test (holds (compareTerms s a b)) s))) | (name, holds) <- orders ["==", "\\==", "@<", "@=<", "@>", "@>="]]
      ++ [ (Indicator name 2, both (\a b s -> (\x y -> test (holds (compare x y)) s) <$> evaluate s a <*> evaluate s b))
         | (name, holds) <- orders ["=:=", "=\\=", "<", "=<", ">", ">="]
         ]
      ++ [(Indicator name 1, \arguments s -> Right (test (all (is . walk s) arguments) s)) | (name, is) <- kinds]
  where
    both run [a, b] s = run a b s
    both _ _ s = Right (Just s)
    test holds s = if holds then Just s else Nothing
    orders names = zip names [(== EQ), (/= EQ), (== LT), (/= GT), (== GT), (/= LT)]
    unique (a : b : rest) | a == b = unique (b : rest)
    unique (a : rest) = a : unique rest
    unique [] = []
    kinds =
      [ ("var", isVar),
        ("nonvar", not . isVar),
        ("atom", \case Atom _ -> True; _ -> False),
        ("integer", isNumber),
        ("number", isNumber),
        ("atomic", \case Atom _ -> True; Number _ -> True; _ -> False),
        ("compound", \case Compound _ _ -> True; _ -> False)
      ]
    isVar = \case Var _ -> True; _ -> False
    isNumber = \case Number _ -> True; _ -> False

-- | @Term =.. List@: a term and the list of its name and its arguments.
univ :: Term -> Term -> Substitution -> Either Complaint (Maybe Substitution)
univ term items s = case walk s term of
  Compound name arguments -> Right (unify items (list (Atom name : arguments)) s)
  Var _ ->
    properList s items >>= \case
      [Var v] -> Left (Unbound v "the name of the term")
      [only@(Compound _ _)] -> Left (NotA "a name or a number" only)
      [only] -> Right (unify term only s)
      Atom name : arguments@(_ : _) -> Right (unify term (Compound name arguments) s)
      Var v : _ -> Left (Unbound v "the name of the term")
      name : _ -> Left (NotA "a name" name)
      [] -> Left (NotA "a list with something in it" nil)
  constant -> Right (unify items (list [constant]) s)

-- | The items of a list that has an end, with their values.
properList :: Substitution -> Term -> Either Complaint [Term]
properList s term = go (walk s term)
  where
    go = \case
      Atom "[]" -> Right []
      Compound "." [item, rest] -> (apply s item :) <$> go (walk s rest)
      Var v -> Left (Unbound v "a list")
      _ -> Left (NotA "a list" (apply s term))

-- | The standard order: variables by age, numbers, names, and compound terms by how many arguments they have, then
-- by name, then by argument.
compareTerms :: Substitution -> Term -> Term -> Ordering
compareTerms s one other = go [(one, other)]
  where
    go [] = EQ
    go ((left, right) : rest) = case (walk s left, walk s right) of
      (Var v, Var w) -> compare (variableKey v) (variableKey w) <> go rest
      (Number a, Number b) -> compare a b <> go rest
      (Atom a, Atom b) -> compare a b <> go rest
      (Compound f xs, Compound g ys) -> compare (length xs) (length ys) <> compare f g <> go (zip xs ys ++ rest)
      (a, b) -> compare (rank a) (rank b)
    rank :: Term -> Int
    rank = \case Var _ -> 0; Number _ -> 1; Atom _ -> 2; Compound _ _ -> 3

-- | The value of an expression of integers.
evaluate :: Substitution -> Term -> Either Complaint Integer
evaluate s expression = case walk s expression of
  Number value -> Right value
  Var v -> Left (Unbound v "a number")
  Compound name [a, b] | Just operation <- lookup name binary -> do
    x <- evaluate s a
    y <- evaluate s b
    operation x y
  Compound name [a] | Just operation <- lookup name unary -> operation <$> evaluate s a
  Compound "/" [_, _] -> Left (Other "there are only integers here, so / has no value; // divides and drops the fraction")
  other -> Left (NotA "a number or an operation on numbers" (apply s other))
  where
    unary = [("-", negate), ("+", id), ("abs", abs), ("sign", signum)]
    binary =
      [ ("+", total (+)),
        ("-", total (-)),
        ("*", total (*)),
        ("min", total min),
        ("max", total max),
        ("//", dividing quot),
        ("rem", dividing rem),
        ("mod", dividing mod),
        ("^", power)
      ]
    total operation x y = Right (operation x y)
    dividing operation x y
      | y == 0 = Left (Other "nothing can be divided by zero")
      | otherwise = Right (operation x y)
    power 0 y
      | y < 0 = Left (Other "nothing can be divided by zero")
      | otherwise = Right (if y == 0 then 1 else 0)
    power x y
      | abs x == 1 = Right (x ^ (y `mod` 2))
      | y < 0 = Left (Other "there are only integers here, and a negative power is a fraction")
      | y * toInteger (integerLog2 (abs x)) > 10_000_000 = Left (Other "this power has more than ten million bits")
      | otherwise = Right (x ^ y)
