module Main (main) where

import Check (runGroups)
import ReaderTests (readerTests)
import UnifyTests (unifyTests)

main :: IO ()
main = runGroups (readerTests ++ unifyTests)
