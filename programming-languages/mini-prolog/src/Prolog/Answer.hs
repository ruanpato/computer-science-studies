-- | Solutions as text: the values of the variables of the query, such as @X = ana, Y = bento@.
module Prolog.Answer (answerText) where

import Data.List (partition)
import Data.Map.Strict qualified as Map
import Data.Text (Text)
import Data.Text qualified as Text
import Prolog.Printer
import Prolog.Term
import Prolog.Unify

-- | The values of the named variables of a query, or @true@ when there is nothing to say about them. A variable whose
-- name starts with an underscore is not shown. The answer reads back as a query that has that solution.
answerText :: [Variable] -> Substitution -> Text
answerText queried solution
  | null shown = "true"
  | Text.length oneLine <= 100 = oneLine
  | otherwise = Text.intercalate ",\n" shown
  where
    (hidden, visible) = partition (("_" `Text.isPrefixOf`) . variableName) queried
    values = [(v, apply solution (Var v)) | v <- visible]
    oneLine = Text.intercalate ", " shown
    shown =
      [ variableName v <> " = " <> quotedOperand naming value
      | (v, value) <- values,
        Just (variableName v) /= freeName value
      ]
    freeName value = case value of
      Var w -> Just (naming w)
      _ -> Nothing
    -- A free variable has the name of the first variable of the query that stands for it.
    queryNames = Map.fromListWith (\_ first -> first) [(variableKey w, variableName v) | v <- visible ++ hidden, Var w <- [apply solution (Var v)]]
    others = filter (\w -> variableKey w `Map.notMember` queryNames) (variables (list (map snd values)))
    otherNames = Map.fromList (zip (map variableKey others) (filter (`notElem` map variableName queried) letters))
    naming w = Map.findWithDefault (keyName w) (variableKey w) (queryNames <> otherNames)

-- | @_A@ to @_Z@, then @_A1@ and so on.
letters :: [Text]
letters = [Text.cons '_' (Text.cons letter number) | number <- "" : map (Text.pack . show) [1 :: Int ..], letter <- ['A' .. 'Z']]
