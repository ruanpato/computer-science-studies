-- | Generators of random values from a fixed seed, so that every run checks the same cases.
module Generator
  ( Gen,
    sample,
    choose,
    oneOf,
    frequency,
    elementOf,
    listOf,
    resize,
    sized,
  )
where

import Control.Monad (join, replicateM)
import Data.Bits (shiftL, shiftR, xor)
import Data.Word (Word64)

-- | A generator takes a size, which bounds how deep and how long a value is, and the state of the random
-- numbers.
newtype Gen a = Gen (Int -> Word64 -> (a, Word64))

instance Functor Gen where
  fmap f (Gen run) = Gen (\size state -> let (value, next) = run size state in (f value, next))

instance Applicative Gen where
  pure value = Gen (\_ state -> (value, state))
  Gen runF <*> Gen run = Gen $ \size state ->
    let (f, middle) = runF size state
        (value, next) = run size middle
     in (f value, next)

instance Monad Gen where
  Gen run >>= continue = Gen $ \size state ->
    let (value, middle) = run size state
        Gen run' = continue value
     in run' size middle

-- | The first values of a generator, smaller first.
sample :: Int -> Gen a -> [a]
sample count (Gen run) = go (0 :: Int) 0x9E3779B97F4A7C15
  where
    go index state
      | index == count = []
      | otherwise = let (value, next) = run (2 + index `mod` 6) state in value : go (index + 1) next

-- | The next state of Marsaglia's xorshift generator of 64 bits.
step :: Word64 -> Word64
step x0 = x2 `xor` (x2 `shiftL` 17)
  where
    x1 = x0 `xor` (x0 `shiftL` 13)
    x2 = x1 `xor` (x1 `shiftR` 7)

choose :: Int -> Int -> Gen Int
choose low high = Gen $ \_ state ->
  (low + fromIntegral ((state `shiftR` 11) `mod` fromIntegral (high - low + 1)), step state)

sized :: (Int -> Gen a) -> Gen a
sized make = Gen (\size state -> let Gen run = make size in run size state)

resize :: Int -> Gen a -> Gen a
resize size (Gen run) = Gen (\_ state -> run size state)

elementOf :: [a] -> Gen a
elementOf items = (items !!) <$> choose 0 (length items - 1)

oneOf :: [Gen a] -> Gen a
oneOf generators = join (elementOf generators)

frequency :: [(Int, Gen a)] -> Gen a
frequency weighted = oneOf (concat [replicate weight generator | (weight, generator) <- weighted])

listOf :: Gen a -> Gen [a]
listOf generator = sized (choose 0) >>= (`replicateM` generator)
