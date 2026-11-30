{-# OPTIONS_GHC -Wall #-}

-- Properties and examples of the functions of the exercises. A property is checked for every value of a
-- small range; where the Prelude has the same function, the exercise is compared with it.
module Main (main) where

import ADT
import Basics
import Control.Monad (replicateM, unless)
import Data.IORef (IORef, modifyIORef, newIORef, readIORef)
import ExercisesList
import NAT
import PatternMatching
import Recursion
import System.Exit (exitFailure)

-- Prints "ok" or "FAILED" with the name of the property and, on a failure, the first counterexample.
property :: (Show a) => IORef Int -> String -> [a] -> (a -> Bool) -> IO ()
property failures name values holds =
  case filter (not . holds) values of
    [] -> putStrLn ("ok      " ++ name)
    (counterexample : _) -> do
      modifyIORef failures (+ 1)
      putStrLn ("FAILED  " ++ name ++ ": fails for " ++ show counterexample)

example :: (Eq a, Show a) => IORef Int -> String -> a -> a -> IO ()
example failures name actual expected
  | actual == expected = putStrLn ("ok      " ++ name)
  | otherwise = do
      modifyIORef failures (+ 1)
      putStrLn ("FAILED  " ++ name ++ ": got " ++ show actual ++ ", expected " ++ show expected)

closeTo :: Double -> Double -> Bool
closeTo x y = abs (x - y) <= 1e-9 * max 1 (abs y)

ints :: [Int]
ints = [-30 .. 30]

doubles :: [Double]
doubles = [-10, -9.75 .. 10]

pairs :: [a] -> [(a, a)]
pairs xs = [(x, y) | x <- xs, y <- xs]

triples :: [a] -> [(a, a, a)]
triples xs = [(x, y, z) | x <- xs, y <- xs, z <- xs]

-- Every list of up to four elements taken from "abc".
smallLists :: [String]
smallLists = concatMap (`replicateM` "abc") [0 .. 4]

naturals :: [Integer]
naturals = [0 .. 12]

main :: IO ()
main = do
  failures <- newIORef 0
  let check :: (Show a) => String -> [a] -> (a -> Bool) -> IO ()
      check = property failures
      same :: (Eq a, Show a) => String -> a -> a -> IO ()
      same = example failures

  putStrLn "-- Basics"
  check "double x is 2 * x" ints (\x -> double x == 2 * x)
  check "quadruple x is 4 * x" ints (\x -> quadruple x == 4 * x)
  check "circleArea r is pi * r * r" doubles (\r -> circleArea r `closeTo` (pi * r * r))
  check "vAbs n is abs n, also for zero" (map toInteger ints) (\n -> vAbs n == abs n)
  check "sign n is signum n" ints (\n -> sign n == signum n)
  same "verifyIfListOrFirstListIsEmpty [] is True" (verifyIfListOrFirstListIsEmpty ([] :: [[Int]])) True
  check
    "verifyIfListOrFirstListIsEmpty (x : xs) is null x"
    (pairs smallLists)
    (\(x, y) -> verifyIfListOrFirstListIsEmpty [x, y] == null x)
  check "lengthEqualOne xs is length xs == 1" smallLists (\xs -> lengthEqualOne xs == (length xs == 1))
  check "quadrupledSquare x is (2 * x) ^ 2" ints (\x -> quadrupledSquare x == 4 * x * x)
  check "squareQuadrupled x is 2 * x ^ 2" ints (\x -> squareQuadrupled x == 2 * x * x)
  check
    "averageGrades of Basics is the mean of the three"
    (triples [0, 2.5 .. 10])
    (\(a, b, c) -> (Basics.averageGrades a b c :: Double) `closeTo` ((a + b + c) / 3))
  same "calculateKilowatts 1500 200 is 200 kW at 300 each, less 15%" (calculateKilowatts 1500 200 :: Double) 51000
  check
    "triangleAreaIn and triangleAreaWhere agree"
    (triples [1, 1.5 .. 4])
    (\(a, b, c) -> isNaN (triangleAreaIn a b c :: Double) || triangleAreaIn a b c `closeTo` triangleAreaWhere a b c)
  same "the triangle of sides 3, 4 and 5 has area 6" (triangleAreaIn 3 4 5 :: Double) 6
  check "whereUsage x is 5 + 621 * x" ints (\x -> whereUsage x == 5 + 621 * x)

  putStrLn "-- ExercisesList"
  check "salaryCalculate s is s plus 10% less 7%" doubles (\s -> salaryCalculate s `closeTo` (1.03 * s))
  same "sides 3, 4 and 5 make a triangle" (triangle 3 4 5) True
  same "sides 0, 0 and 0 do not make a triangle" (triangle 0 0 0) False
  same "sides 1, 1 and 10 do not make a triangle" (triangle 1 1 10) False
  check
    "three sides make a triangle when each is shorter than the sum of the other two"
    (triples [0 .. 6])
    (\(x, y, z) -> triangle x y z == (x + y > z && x + z > y && y + z > x))
  check
    "averageGrades of ExercisesList of three equal values is that value"
    [0, 0.5 .. 10]
    (\g -> ExercisesList.averageGrades g g g `closeTo` g)
  same "averageGrades weighs 20%, 30% and 50%" (ExercisesList.averageGrades 10 0 0) 2
  same
    "studentGradeAsConcept at the lower bound of each concept"
    (map (\g -> studentGradeAsConcept g g g) [8, 7, 6, 5, 4.99])
    "ABCDE"
  check
    "filterContactsNames keeps the contacts with that name, in order"
    ["Samuel", "Maria", "Sandra", "Nobody"]
    (\name -> filterContactsNames contacts name == filter ((== name) . fst) contacts)

  putStrLn "-- NAT"
  let nat = integerToNat
      natPairs = pairs naturals
  check "natToInteger undoes integerToNat" naturals (\n -> natToInteger (nat n) == n)
  same "integerToNat 3 is Suc (Suc (Suc Zero))" (nat 3) (Suc (Suc (Suc Zero)))
  check "natAdd is +" natPairs (\(a, b) -> natToInteger (natAdd (nat a) (nat b)) == a + b)
  check "natSub is - with zero as its least value" natPairs (\(a, b) -> natToInteger (natSub (nat a) (nat b)) == max 0 (a - b))
  check "removeOneSuc n is n - 1 with zero as its least value" naturals (\n -> natToInteger (removeOneSuc (nat n)) == max 0 (n - 1))
  check "natMul is *" natPairs (\(a, b) -> natToInteger (natMul (nat a) (nat b)) == a * b)
  check "natPow is ^" (pairs [0 .. 5]) (\(a, b) -> natToInteger (natPow (nat a) (nat b)) == a ^ b)
  check "natBiggerThan is >" natPairs (\(a, b) -> natBiggerThan (nat a) (nat b) == (a > b))
  check "natLessThan is <" natPairs (\(a, b) -> natLessThan (nat a) (nat b) == (a < b))
  check
    "firstBiggerThanSecond is first > 0 and second == 0"
    natPairs
    (\(a, b) -> firstBiggerThanSecond (nat a) (nat b) == (a > 0 && b == 0))
  check "natIsZero is == 0" naturals (\n -> natIsZero (nat n) == (n == 0))
  same "oneInNat is Suc Zero" oneInNat (Suc Zero)
  check
    "+++, -=-, *** and ^^^ are natAdd, natSub, natMul and natPow"
    (pairs [0 .. 4])
    ( \(a, b) ->
        (nat a +++ nat b) == natAdd (nat a) (nat b)
          && (nat a -=- nat b) == natSub (nat a) (nat b)
          && (nat a *** nat b) == natMul (nat a) (nat b)
          && (nat a ^^^ nat b) == natPow (nat a) (nat b)
    )
  check
    ">>> and <<< are natBiggerThan and natLessThan"
    natPairs
    (\(a, b) -> (nat a >>> nat b) == natBiggerThan (nat a) (nat b) && (nat a <<< nat b) == natLessThan (nat a) (nat b))

  putStrLn "-- ADT and PatternMatching"
  same "a person is shown as written" (show (Person "Test" "Potato" Other)) "Person \"Test\" \"Potato\" Other"
  same "two clients of different kinds are not equal" (OrgGov "Test Potato" == Company "Test Potato" 10 "Manchester" "Trial") False
  same "clientName' of a government body is its name" (clientName' (OrgGov "Test Potato")) "Test Potato"
  same "clientName' of a company is its name" (clientName' (Company "Test Potato" 10 "Manchester" "Trial")) "Test Potato"
  check
    "clientName' of an individual is the name and the surname"
    (pairs ["Test", "Potato", ""])
    (\(name, surname) -> clientName' (Individual (Person name surname Female) False) == name ++ " " ++ surname)

  putStrLn "-- Recursion"
  check "factorial n is product [1 .. n]" [0 .. 25] (\n -> factorial n == product [1 .. n])
  check "mul a b is a * b for b >= 0" [(a, b) | a <- ints, b <- [0 .. 30]] (\(a, b) -> mul a b == a * b)
  check "lengthList is length" smallLists (\xs -> lengthList xs == toInteger (length xs))
  check "lengthList' is length" smallLists (\xs -> lengthList' xs == toInteger (length xs))
  check "++++ is ++" (pairs smallLists) (\(xs, ys) -> xs ++++ ys == xs ++ ys)
  check "reverse'' is reverse" smallLists (\xs -> reverse'' xs == reverse xs)

  count <- readIORef failures
  unless (count == 0) $ do
    putStrLn (show count ++ " properties failed.")
    exitFailure
