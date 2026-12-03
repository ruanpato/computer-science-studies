-- | A small test runner: named checks in groups, with one line for each and a count at the end.
module Check
  ( Check,
    Outcome (..),
    Group (..),
    check,
    equal,
    forAll,
    runGroups,
  )
where

import Control.Exception (SomeException, evaluate, try)
import Control.Monad (forM, forM_, unless)
import Generator (Gen, sample)
import System.Exit (exitFailure)
import System.IO (BufferMode (..), hSetBuffering, stdout)

data Outcome = Passed | Failed [String]

data Check = Check String (IO Outcome)

data Group = Group String [Check]

check :: String -> IO Outcome -> Check
check = Check

-- | Passes when both values are equal, and otherwise shows the two.
equal :: (Eq a, Show a) => String -> a -> a -> Check
equal name actual expected = Check name $ do
  same <- evaluate (actual == expected)
  pure (if same then Passed else Failed ["expected " ++ show expected, "but got  " ++ show actual])

-- | Passes when the property gives no complaint for each of many generated values. The values are the same
-- in every run, and the first one that fails is shown.
forAll :: (a -> String) -> Int -> String -> Gen a -> (a -> IO Outcome) -> Check
forAll display count name generator property =
  Check (name ++ " (" ++ show count ++ " cases)") (go (zip [1 :: Int ..] (sample count generator)))
  where
    go [] = pure Passed
    go ((index, value) : rest) = do
      outcome <- property value
      case outcome of
        Passed -> go rest
        Failed reasons -> pure (Failed (("case " ++ show index ++ ": " ++ display value) : reasons))

runGroups :: [Group] -> IO ()
runGroups groups = do
  hSetBuffering stdout LineBuffering
  results <- forM groups $ \(Group title checks) -> do
    putStrLn ("-- " ++ title)
    forM checks $ \(Check name run) -> do
      outcome <- either crashed id <$> try run
      case outcome of
        Passed -> putStrLn ("ok      " ++ name)
        Failed reasons -> do
          putStrLn ("FAILED  " ++ name)
          forM_ reasons $ \reason -> putStrLn ("        | " ++ reason)
      pure outcome
  let outcomes = concat results
      failed = length [() | Failed _ <- outcomes]
  putStrLn ""
  putStrLn (show (length outcomes - failed) ++ " checks passed, " ++ show failed ++ " failed.")
  unless (failed == 0) exitFailure
  where
    crashed :: SomeException -> Outcome
    crashed exception = Failed ["exception: " ++ show exception]
