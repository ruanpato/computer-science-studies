-- | The external representations of Scheme: what the reader returns and the printer writes. A program is
-- made of the same data that it works on, so the expander takes a 'Datum' too.
module Scheme.Datum
  ( Name,
    Position (..),
    noPosition,
    isSymbolCharacter,
    Atom (..),
    Datum (..),
    datumPosition,
    withoutPositions,
    symbol,
    list,
  )
where

import Data.Char (isAlphaNum, isAscii)
import Data.Text (Text)
import Scheme.Number (Number)

type Name = Text

-- | The characters of a symbol written without bars.
isSymbolCharacter :: Char -> Bool
isSymbolCharacter c = isAlphaNum c || (isAscii c && c `elem` ("!$%&*/:<=>?^_~+-.@" :: String))

-- | Where a datum starts: the source it came from (a file or an input of the session), line and column,
-- both counted from 1.
data Position = Position
  { positionSource :: Text,
    positionLine :: !Int,
    positionColumn :: !Int
  }
  deriving (Eq, Show)

noPosition :: Position
noPosition = Position "" 0 0

-- | Everything that is not a list. 'Opaque' is the text printed for a value that has no written form, such
-- as a procedure; the reader never returns it.
data Atom
  = Number !Number
  | String !Text
  | Symbol !Name
  | Boolean !Bool
  | Character !Char
  | Opaque Text
  deriving (Eq, Show)

-- | A list holds its elements and, when it is a dotted list such as @(a b . c)@, what comes after the dot.
-- The empty list is @List _ [] Nothing@, and the tail of a dotted list is always an atom.
data Datum
  = Atom Position Atom
  | List Position [Datum] (Maybe Datum)
  deriving (Eq, Show)

datumPosition :: Datum -> Position
datumPosition (Atom position _) = position
datumPosition (List position _ _) = position

-- | The same datum with every position erased, to compare two data by what they say.
withoutPositions :: Datum -> Datum
withoutPositions (Atom _ atom) = Atom noPosition atom
withoutPositions (List _ items end) =
  List noPosition (map withoutPositions items) (fmap withoutPositions end)

symbol :: Name -> Datum
symbol = Atom noPosition . Symbol

list :: [Datum] -> Datum
list items = List noPosition items Nothing
