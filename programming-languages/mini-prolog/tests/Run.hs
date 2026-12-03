-- | Runs queries for the tests.
module Run
  ( program,
    answers,
    answersOf,
    firstAnswers,
    problem,
  )
where

import Data.Text (Text)
import Data.Text qualified as Text
import Prolog.Answer (answerText)
import Prolog.Interpreter
import Prolog.Machine
import Prolog.Problem

-- | An interpreter with the program in the text.
program :: Text -> IO Interpreter
program text = do
  interpreter <- newInterpreter
  loadText interpreter "the program" text >>= either (fail . show) (const (pure interpreter))

-- | The answers of a query to a program, and the message of the problem that ended the search, when there is one. No test
-- has a thousand answers, so that many are an error too.
answers :: Text -> Text -> IO ([Text], Maybe Text)
answers text query = program text >>= (`answersOf` query)

answersOf :: Interpreter -> Text -> IO ([Text], Maybe Text)
answersOf interpreter = firstAnswers interpreter 1000

-- | The same, and no more than some answers. A search takes 200,000 steps between two answers at most.
firstAnswers :: Interpreter -> Int -> Text -> IO ([Text], Maybe Text)
firstAnswers interpreter most text = do
  query <- readQuery interpreter "the query" (text <> " .") >>= either (fail . show) pure
  let go :: Int -> Int -> Search -> ([Text], Maybe Text)
      go left !steps found = case found of
        _ | left == 0 -> ([], Nothing)
        Visited _ more
          | steps == 200_000 -> ([], Just "too many steps")
          | otherwise -> go left (steps + 1) more
        Traversed _ _ _ more -> go left steps more
        Wrote output more -> let (rest, end) = go left steps more in ("wrote " <> Text.pack (show output) : rest, end)
        Solved solution more ->
          let (rest, end) = go (left - 1) 0 more in (answerText (queryVariables query) (solutionValues solution) : rest, end)
        Exhausted -> ([], Nothing)
        Halted -> ([], Just "halted")
        Broken reason -> ([], Just (problemMessage reason))
  go most 0 <$> startQuery interpreter Quiet query

-- | The message of the problem of a query that gives no answer.
problem :: Text -> Text -> IO (Maybe Text)
problem text query = snd <$> answers text query
