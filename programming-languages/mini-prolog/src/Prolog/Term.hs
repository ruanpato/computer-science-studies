-- | Terms, the only data of Prolog: a program, a query and an answer are all made of them.
module Prolog.Term
  ( Term (..),
    Variable (..),
    Position (..),
    Indicator (..),
    indicator,
    showIndicator,
    variables,
    list,
    partialList,
    nil,
    cons,
    conjunction,
  )
where

import Data.IntMap.Strict qualified as IntMap
import Data.Text (Text)
import Data.Text qualified as Text

data Term
  = Var Variable
  | Atom Text
  | Number !Integer
  | -- | A name and its arguments, at least one. @[a, b]@ is @'.'(a, '.'(b, []))@.
    Compound Text [Term]
  deriving (Eq, Show)

-- | Two variables are the same when they have the same key. The name is the one in the text of the program, and
-- the turn is the number of the resolution step that renamed it, or 0 in a query: both are there for people.
data Variable = Variable
  { variableKey :: !Int,
    variableName :: !Text,
    variableTurn :: !Int
  }
  deriving (Show)

instance Eq Variable where
  one == other = variableKey one == variableKey other

-- | A place in a text: the name of the text, the line and the column.
data Position = Position Text Int Int
  deriving (Eq, Show)

-- | The name of a predicate and how many arguments it takes, as in @parent/2@.
data Indicator = Indicator Text Int
  deriving (Eq, Ord, Show)

-- | The predicate that a goal calls. A number or a variable calls none.
indicator :: Term -> Maybe Indicator
indicator (Atom name) = Just (Indicator name 0)
indicator (Compound name arguments) = Just (Indicator name (length arguments))
indicator _ = Nothing

showIndicator :: Indicator -> Text
showIndicator (Indicator name arity) = name <> "/" <> Text.pack (show arity)

-- | The variables of a term, each once, in the order in which they appear.
variables :: Term -> [Variable]
variables term = go IntMap.empty [term]
  where
    go _ [] = []
    go seen (Var v : rest)
      | variableKey v `IntMap.member` seen = go seen rest
      | otherwise = v : go (IntMap.insert (variableKey v) () seen) rest
    go seen (Compound _ arguments : rest) = go seen (arguments ++ rest)
    go seen (_ : rest) = go seen rest

nil :: Term
nil = Atom "[]"

cons :: Term -> Term -> Term
cons item rest = Compound "." [item, rest]

list :: [Term] -> Term
list items = partialList items nil

-- | A list that ends with the given term, as in @[a, b | Rest]@.
partialList :: [Term] -> Term -> Term
partialList items end = foldr cons end items

-- | The goals of a body, joined by commas.
conjunction :: [Term] -> Term
conjunction [] = Atom "true"
conjunction goals = foldr1 (\goal rest -> Compound "," [goal, rest]) goals
