-- | What went wrong, in words, and where.
module Prolog.Problem (Problem (..), problemAt) where

import Data.Text (Text)
import Prolog.Term (Position)

data Problem = Problem
  { problemMessage :: Text,
    -- | More lines about the problem, such as the goal that was running.
    problemDetails :: [Text],
    problemPosition :: Maybe Position,
    -- | The text ended too early, and more text could complete it.
    problemIncomplete :: Bool
  }
  deriving (Eq, Show)

problemAt :: Position -> Text -> Problem
problemAt position message = Problem message [] (Just position) False
