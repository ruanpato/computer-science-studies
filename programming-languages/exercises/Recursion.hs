{-# OPTIONS_GHC -Wno-x-partial #-}

-- Examples of recursive functions
module Recursion where

-- Returns the factorial of n, with pattern matching
factorial :: Integer -> Integer
factorial 0 = 1
factorial n = n * factorial (n - 1)

-- Multiplication as repeated addition
mul :: Int -> Int -> Int
mul firstValue secondValue
  | secondValue == 0 = 0
  | secondValue > 0 = firstValue + mul firstValue (secondValue - 1)
  | otherwise = negate (mul firstValue (negate secondValue))

-- Gets the length of a list recursively
lengthList :: (Num p) => [a] -> p
lengthList list =
  if null list
    then 0
    else 1 + lengthList (tail list)

-- lengthList [1, 2, 3, 4]
-- lengthList 1 + lengthList[2, 3, 4]
-- lengthList 1 + lengthList[3, 4]
-- lengthList 1 + lengthList[4]
-- lengthList 1 + lengthList[]
-- lengthList 1 + 0

-- Gets the length of a list recursively, with pattern matching
lengthList' :: (Num p) => [a] -> p
lengthList' [] = 0
lengthList' (_ : xs) = 1 + lengthList' xs

-- Concatenates two lists, with pattern matching
(++++) :: [a] -> [a] -> [a]
[] ++++ secondList = secondList
(first : rest) ++++ secondList = first : (rest ++++ secondList)

reverse'' :: [a] -> [a]
reverse'' [] = []
reverse'' (first : rest) = reverse'' rest ++++ [first]
