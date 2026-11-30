{-# OPTIONS_GHC -Wno-x-partial #-}

module Basics where

-- Receives an int and returns it added to itself
double :: Int -> Int
double x = x + x

-- Receives an int and returns it quadrupled
quadruple :: Int -> Int
quadruple x = double(x) + double(x)

-- Calculates the area of a circle
circleArea :: Floating a => a -> a
circleArea r = pi * r ^ (2 :: Int)

-- Returns the absolute value of an integer
vAbs :: Integer -> Integer
vAbs n | n > 0 = n
       | n < 0 = -n

-- Return -1 if n is negative, 0 if n is zero, otherwise returns 1
sign :: Int -> Int
sign n | n < 0 = -1     -- conditional guards |
         | n == 0 = 0     -- conditional guards |
         | otherwise = 1  -- conditional guards default | otherwise

-- Checks whether the list is empty, or whether its first element is an empty list
verifyIfListOrFirstListIsEmpty :: Foldable t => [t a] -> Bool
verifyIfListOrFirstListIsEmpty x = (null x) || (null (head x))

-- Checks whether the list has exactly one element
lengthEqualOne :: [a] -> Bool
lengthEqualOne x = not (null x) && null (tail x)

-- Practice exercise 1: a function that calculates the square of twice its argument
quadrupledSquare :: Int -> Int
quadrupledSquare x = (x * 2) ^ (2 :: Int)

-- Practice exercise 2: a function that calculates twice the square of its argument
squareQuadrupled :: Int -> Int
squareQuadrupled x = (x ^ (2 :: Int)) * 2

-- Practice exercise 3: a function that receives three grades of a student and returns their average
averageGrades :: Fractional a => a -> a -> a -> a
averageGrades grade1 grade2 grade3 = (grade1 + grade2 + grade3)/3

{- Practice exercise 4: the price of a kilowatt is 1/5 of the minimum wage.
  A function that receives the minimum wage and the kilowatts consumed
  by a household and calculates the amount to be paid, with a discount of 15%.
-}
calculateKilowatts :: Fractional a => a -> a -> a
calculateKilowatts minimumWage kilowatts = (kilowatts * (minimumWage / 5)) * 0.85

-- let: a scope inside an expression
triangleAreaIn :: Floating a => a -> a -> a -> a
triangleAreaIn a b c = let s = (a + b + c) / 2
  in sqrt (s * (s - a) * (s - b) * (s - c))

-- where: a scope for the whole function
-- triangleAreaWhere :: Floating genericNum => genericNumA -> genericNumB -> genericNumC -> genericNumReturn
triangleAreaWhere :: Floating a => a -> a -> a -> a
triangleAreaWhere a b c = sqrt (s * (s - a) * (s - b) * (s - c))
  where
    s = (a + b + c) / 2

-- where with more than one clause
whereUsage :: Num genericNum => genericNum -> genericNum
whereUsage x = 3 + sumWithCMultipliedBySeven x + sumWithCMultipliedBySeven a + sumWithCMultipliedBySeven b
  where sumWithCMultipliedBySeven y = y + 7 * c
        a = 3 * c
        b = sumWithCMultipliedBySeven 2
        c = x * 20
