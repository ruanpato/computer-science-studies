module Main (main) where

import Check (runGroups)
import MachineTests (machineTests)
import ReaderTests (readerTests)
import SampleTests (sampleTests)
import UnifyTests (unifyTests)

main :: IO ()
main = do
  samples <- sampleTests
  runGroups (readerTests ++ unifyTests ++ machineTests ++ samples)
