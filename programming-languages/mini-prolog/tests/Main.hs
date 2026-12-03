module Main (main) where

import Check (runGroups)
import ReaderTests (readerTests)

main :: IO ()
main = runGroups readerTests
