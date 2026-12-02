-- | The numbers of the subset: exact integers of any size, exact fractions and inexact reals. An operation
-- on exact numbers is exact; an inexact operand makes the result inexact.
module Scheme.Number
  ( Number (..),
    ratio,
    toRatio,
    toReal,
    isExact,
    isInteger,
    isRational,
    add,
    subtract',
    multiply,
    divide,
    compareNumbers,
    sameNumber,
    toExact,
    roundWith,
    integerPart,
    squareRoot,
    power,
    formatNumber,
    parseNumber,
    startsLikeNumber,
  )
where

import Data.Char (digitToInt, intToDigit, isDigit, isHexDigit)
import Data.Maybe (isJust)
import Data.Ratio (denominator, numerator, (%))
import Data.Text (Text)
import Data.Text qualified as Text
import Numeric (floatToDigits, showIntAtBase)

-- | A 'Fraction' is never an integer; 'ratio' keeps it that way.
data Number
  = Integer !Integer
  | Fraction !Rational
  | Real !Double
  deriving (Eq, Show)

ratio :: Rational -> Number
ratio value
  | denominator value == 1 = Integer (numerator value)
  | otherwise = Fraction value

-- | The exact value of a number, or nothing for an infinity or a NaN.
toRatio :: Number -> Maybe Rational
toRatio (Integer n) = Just (fromInteger n)
toRatio (Fraction q) = Just q
toRatio (Real x)
  | isNaN x || isInfinite x = Nothing
  | otherwise = Just (toRational x)

toReal :: Number -> Double
toReal (Integer n) = fromInteger n
toReal (Fraction q) = fromRational q
toReal (Real x) = x

isExact :: Number -> Bool
isExact (Real _) = False
isExact _ = True

isInteger :: Number -> Bool
isInteger (Integer _) = True
isInteger (Fraction _) = False
isInteger number = fmap denominator (toRatio number) == Just 1

isRational :: Number -> Bool
isRational = isJust . toRatio

arithmetic ::
  (Integer -> Integer -> Integer) ->
  (Rational -> Rational -> Rational) ->
  (Double -> Double -> Double) ->
  Number ->
  Number ->
  Number
arithmetic onIntegers _ _ (Integer a) (Integer b) = Integer (onIntegers a b)
arithmetic _ onFractions onReals a b
  | isExact a && isExact b = ratio (onFractions (exactValue a) (exactValue b))
  | otherwise = Real (onReals (toReal a) (toReal b))

exactValue :: Number -> Rational
exactValue (Integer n) = fromInteger n
exactValue (Fraction q) = q
exactValue (Real x) = toRational x

add, subtract', multiply :: Number -> Number -> Number
add = arithmetic (+) (+) (+)
subtract' = arithmetic (-) (-) (-)
multiply = arithmetic (*) (*) (*)

-- | Nothing when the divisor is an exact zero. Dividing by an inexact zero gives an infinity or a NaN.
divide :: Number -> Number -> Maybe Number
divide _ (Integer 0) = Nothing
divide a b
  | isExact a && isExact b = Just (ratio (exactValue a / exactValue b))
  | otherwise = Just (Real (toReal a / toReal b))

-- | Nothing when one of the numbers is a NaN. An exact and an inexact number are compared by their exact
-- values, so that the order stays transitive.
compareNumbers :: Number -> Number -> Maybe Ordering
compareNumbers (Integer a) (Integer b) = Just (compare a b)
compareNumbers (Real x) _ | isNaN x = Nothing
compareNumbers _ (Real y) | isNaN y = Nothing
compareNumbers a b = case (toRatio a, toRatio b) of
  (Just p, Just q) -> Just (compare p q)
  _ -> Just (compare (toReal a) (toReal b))

-- | The equivalence of @eqv?@: the same value and the same exactness. A NaN is the same as itself, and the
-- two zeros of the reals are different.
sameNumber :: Number -> Number -> Bool
sameNumber (Real x) (Real y)
  | isNaN x = isNaN y
  | otherwise = x == y && isNegativeZero x == isNegativeZero y
sameNumber a b = a == b

toExact :: Number -> Maybe Number
toExact = fmap ratio . toRatio

-- | Rounds to an integer and keeps the exactness. An infinity and a NaN stay as they are.
roundWith :: (Rational -> Integer) -> Number -> Number
roundWith rounding number = case (number, toRatio number) of
  (Integer _, _) -> number
  (Fraction q, _) -> Integer (rounding q)
  (Real x, Just q)
    | rounded == 0 && (x < 0 || isNegativeZero x) -> Real (-0.0)
    | otherwise -> Real (fromInteger rounded)
    where
      rounded = rounding q
  (Real _, Nothing) -> number

-- | The value of an integer, exact or not.
integerPart :: Number -> Maybe Integer
integerPart number
  | isInteger number = numerator <$> toRatio number
  | otherwise = Nothing

-- | Exact when the argument is an exact square. Nothing for a negative number.
squareRoot :: Number -> Maybe Number
squareRoot number
  | compareNumbers number (Integer 0) == Just LT = Nothing
  | isExact number,
    Just top <- perfectRoot (numerator value),
    Just bottom <- perfectRoot (denominator value) =
      Just (ratio (top % bottom))
  | otherwise = Just (Real (sqrt (toReal number)))
  where
    value = exactValue number
    perfectRoot n = let root = integerRoot n in if root * root == n then Just root else Nothing

-- | The largest integer whose square is not above the argument, by Newton's method from above.
integerRoot :: Integer -> Integer
integerRoot 0 = 0
integerRoot n = descend start
  where
    start = until (\x -> x * x >= n) (* 2) 1
    descend x
      | next >= x = x
      | otherwise = descend next
      where
        next = (x + n `div` x) `div` 2

-- | Exact for an exact base and an exact integer exponent. Nothing when the result would divide by an exact
-- zero or would not be real.
power :: Number -> Number -> Maybe Number
power base (Integer n)
  | n >= 0 = Just (raise base n)
  | otherwise = divide (Integer 1) (raise base (negate n))
power base exponent'
  | negative && not (isInteger exponent') = Nothing
  | otherwise = Just (Real (toReal base ** toReal exponent'))
  where
    negative = compareNumbers base (Integer 0) == Just LT

raise :: Number -> Integer -> Number
raise (Integer b) n = Integer (b ^ n)
raise (Fraction q) n = ratio (q ^ n)
raise (Real x) n = Real (x ^^ n)

-- | Writes a number in a base from 2 to 16. A real is always written in base 10.
formatNumber :: Integer -> Number -> Text
formatNumber base number = case number of
  Integer n -> Text.pack (integer n)
  Fraction q -> Text.pack (integer (numerator q) ++ "/" ++ integer (denominator q))
  Real x -> Text.pack (real x)
  where
    integer n
      | n < 0 = '-' : integer (negate n)
      | base == 10 = show n
      | otherwise = showIntAtBase base intToDigit n ""

-- | The shortest digits that read back as the same real, with an exponent when there would be many zeros.
real :: Double -> String
real x
  | isNaN x = "+nan.0"
  | isInfinite x = if x > 0 then "+inf.0" else "-inf.0"
  | x < 0 || isNegativeZero x = '-' : real (negate x)
  | x == 0 = "0.0"
  | point > 21 || point < -5 = scientific
  | point <= 0 = "0." ++ replicate (negate point) '0' ++ digits
  | length digits <= point = digits ++ replicate (point - length digits) '0' ++ ".0"
  | otherwise = let (whole, part) = splitAt point digits in whole ++ "." ++ part
  where
    (digitValues, point) = floatToDigits 10 x
    digits = map intToDigit digitValues
    scientific = case digits of
      [first] -> first : 'e' : show (point - 1)
      first : rest -> first : '.' : rest ++ "e" ++ show (point - 1)
      [] -> "0.0"

-- | Reads a number in a base from 2 to 16, or nothing when the text is not one. Fractions are written
-- @1\/3@; a decimal point and an exponent are for base 10 only.
parseNumber :: Integer -> Text -> Maybe Number
parseNumber base text = case Text.unpack text of
  "+inf.0" -> Just (Real (1 / 0))
  "-inf.0" -> Just (Real (-(1 / 0)))
  "+nan.0" -> Just (Real (0 / 0))
  "-nan.0" -> Just (Real (0 / 0))
  '-' : rest -> negative <$> unsigned rest
  '+' : rest -> unsigned rest
  rest -> unsigned rest
  where
    negative (Integer n) = Integer (negate n)
    negative (Fraction q) = Fraction (negate q)
    negative (Real x) = Real (negate x)
    unsigned digits = case break (== '/') digits of
      (whole, "") -> case natural whole of
        Just n -> Just (Integer n)
        Nothing | base == 10 -> decimal digits
        Nothing -> Nothing
      (top, _ : bottom) -> do
        n <- natural top
        d <- natural bottom
        if d == 0 then Nothing else Just (ratio (n % d))
    natural digits
      | not (null digits) && all isBaseDigit digits = Just (digitsToInteger base digits)
      | otherwise = Nothing
    isBaseDigit c = isHexDigit c && toInteger (digitToInt c) < base

-- | Whether a text can only be a number: a digit comes first, perhaps after a sign and a point. A symbol
-- never starts like this.
startsLikeNumber :: Text -> Bool
startsLikeNumber text = case optional "." (optional "+-" (Text.unpack text)) of
  first : _ -> isDigit first
  [] -> False
  where
    optional marks (c : rest) | c `elem` (marks :: String) = rest
    optional _ rest = rest

-- | A number with a decimal point, an exponent or both.
decimal :: String -> Maybe Number
decimal text
  | null whole && null part = Nothing
  | otherwise = Real . scale <$> exponentOf afterPart
  where
    (whole, afterWhole) = span isDigit text
    (part, afterPart) = case afterWhole of
      '.' : rest -> span isDigit rest
      _ -> ("", afterWhole)
    exponentOf "" = Just 0
    exponentOf (e : rest) | e `elem` ("eE" :: String) = case rest of
      '-' : digits -> negate <$> exponentDigits digits
      '+' : digits -> exponentDigits digits
      digits -> exponentDigits digits
    exponentOf _ = Nothing
    exponentDigits digits
      | not (null digits) && all isDigit digits = Just (digitsToInteger 10 digits)
      | otherwise = Nothing
    significant = dropWhile (== '0') (whole ++ part)
    -- Far from the range of a double the result is known without computing the power of ten.
    scale e
      | null significant = 0
      | magnitude > 400 = 1 / 0
      | magnitude < -400 = 0
      | shift >= 0 = fromInteger (digitsValue * 10 ^ shift)
      | otherwise = fromRational (digitsValue % (10 ^ negate shift))
      where
        shift = e - toInteger (length part)
        magnitude = toInteger (length significant) + shift
        digitsValue = digitsToInteger 10 significant

digitsToInteger :: Integer -> String -> Integer
digitsToInteger base = foldl' (\total digit -> total * base + toInteger (digitToInt digit)) 0
