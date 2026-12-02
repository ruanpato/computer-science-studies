module Main (main) where

import Check (runGroups)
import EvaluatorTests (evaluatorTests)
import ReaderTests (readerTests)

main :: IO ()
main = do
  evaluator <- evaluatorTests
  runGroups (readerTests ++ evaluator)
