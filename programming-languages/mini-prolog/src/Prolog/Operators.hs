-- | The operators, with their priorities. A higher priority binds less: @:-@ has 1200 and @*@ has 400. The table is
-- part of the one in the standard, and a program cannot change it.
module Prolog.Operators
  ( Infix (..),
    infixOperator,
    prefixOperator,
    isOperator,
    isSymbolic,
    isNameCharacter,
    argumentPriority,
    highestPriority,
  )
where

import Data.Char (isAlphaNum)
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Text (Text)

-- | The priority of the operator, and the highest ones that its left and its right operand can have.
data Infix = Infix Int Int Int

infixes :: Map Text Infix
infixes =
  Map.fromList $
    [(name, Infix 700 699 699) | name <- ["=", "\\=", "==", "\\==", "@<", "@=<", "@>", "@>=", "=..", "is", "=:=", "=\\=", "<", "=<", ">", ">="]]
      ++ [(name, Infix 500 500 499) | name <- ["+", "-"]]
      ++ [(name, Infix 400 400 399) | name <- ["*", "/", "//", "mod", "rem"]]
      ++ [(":-", Infix 1200 1199 1199), (";", Infix 1100 1099 1100), ("->", Infix 1050 1049 1050), (",", Infix 1000 999 1000), ("^", Infix 200 199 200)]

-- | The priority of the operator and the highest one that its operand can have.
prefixes :: Map Text (Int, Int)
prefixes =
  Map.fromList
    [(":-", (1200, 1199)), ("?-", (1200, 1199)), ("dynamic", (1150, 1149)), ("\\+", (900, 900)), ("-", (200, 200)), ("+", (200, 200))]

infixOperator :: Text -> Maybe Infix
infixOperator name = Map.lookup name infixes

prefixOperator :: Text -> Maybe (Int, Int)
prefixOperator name = Map.lookup name prefixes

isOperator :: Text -> Bool
isOperator name = name `Map.member` infixes || name `Map.member` prefixes

-- | The characters that make names such as @=..@ and @:-@.
isSymbolic :: Char -> Bool
isSymbolic c = c `elem` ("+-*/\\^<>=~:.?@#&$" :: String)

isNameCharacter :: Char -> Bool
isNameCharacter c = isAlphaNum c || c == '_'

-- | The highest priority of an argument or of an item of a list, where a comma separates.
argumentPriority :: Int
argumentPriority = 999

highestPriority :: Int
highestPriority = 1200
