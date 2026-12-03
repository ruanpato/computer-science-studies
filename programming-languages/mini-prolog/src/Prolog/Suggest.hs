-- | Names that are nearly the same.
module Prolog.Suggest (closest) where

import Data.List (sortOn)
import Data.Text (Text)
import Data.Text qualified as Text

-- | The name that takes the fewest changes of one character to get, when those are few for its length.
closest :: Text -> [Text] -> Maybe Text
closest name candidates = case sortOn fst [(changes, other) | other <- candidates, let changes = distance name other, changes <= limit] of
  (_, other) : _ -> Just other
  [] -> Nothing
  where
    limit = if Text.length name <= 5 then 1 else 2

-- | The edit distance, where swapping two neighbours counts as two changes.
distance :: Text -> Text -> Int
distance from to = last (Text.foldl' row [0 .. Text.length to] from)
  where
    row previous c = scanl step (sum (take 1 previous) + 1) (zip3 (Text.unpack to) previous (drop 1 previous))
      where
        step left (d, diagonal, above) = minimum [left + 1, above + 1, if c == d then diagonal else diagonal + 1]
