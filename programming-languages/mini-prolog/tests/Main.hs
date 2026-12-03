module Main (main) where

import Check (runGroups)
import MachineTests (machineTests)
import ReaderTests (readerTests)
import SampleTests (sampleTests)
import SessionTests (sessionTests)
import UnifyTests (unifyTests)

main :: IO ()
main = do
  samples <- sampleTests
  sessions <- sessionTests
  runGroups (readerTests ++ unifyTests ++ machineTests ++ samples ++ sessions)
