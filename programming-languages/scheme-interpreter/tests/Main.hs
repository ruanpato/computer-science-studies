module Main (main) where

import Check (runGroups)
import EvaluatorTests (evaluatorTests)
import ReaderTests (readerTests)
import SessionTests (sessionTests)

main :: IO ()
main = do
  evaluator <- evaluatorTests
  sessions <- sessionTests
  runGroups (readerTests ++ evaluator ++ sessions)
