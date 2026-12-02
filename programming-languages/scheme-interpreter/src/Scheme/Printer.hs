-- | Writes a datum. 'Write' gives text that the reader turns back into the same datum; 'Display' gives text
-- for people, with strings and characters as they are.
module Scheme.Printer
  ( Style (..),
    printDatum,
  )
where

import Data.Char (isPrint, isSpace, ord)
import Data.Maybe (isNothing)
import Data.Text (Text)
import Data.Text qualified as Text
import Numeric (showHex)
import Scheme.Datum
import Scheme.Number (formatNumber, parseNumber, startsLikeNumber)

data Style = Write | Display
  deriving (Eq, Show)

-- | The text of a datum. It is produced lazily, so taking the start of it is cheap for any datum.
printDatum :: Style -> Datum -> String
printDatum style datum = render datum ""
  where
    render (Atom _ atom) = showString (printAtom style atom)
    render (List _ [Atom _ (Symbol keyword), item] Nothing)
      | Just mark <- lookup keyword abbreviations = showString mark . render item
    render (List _ items end) =
      showChar '(' . separated (map render items) . maybe id dotted end . showChar ')'
    dotted end = showString " . " . render end
    separated [] = id
    separated [item] = item
    separated (item : rest) = item . showChar ' ' . separated rest

-- | The marks that stand for a list of two elements: @'x@ is @(quote x)@.
abbreviations :: [(Name, String)]
abbreviations =
  [ ("quote", "'"),
    ("quasiquote", "`"),
    ("unquote", ","),
    ("unquote-splicing", ",@")
  ]

printAtom :: Style -> Atom -> String
printAtom _ (Number number) = Text.unpack (formatNumber 10 number)
printAtom _ (Boolean True) = "#t"
printAtom _ (Boolean False) = "#f"
printAtom _ (Opaque text) = Text.unpack text
printAtom Display (String text) = Text.unpack text
printAtom Display (Symbol name) = Text.unpack name
printAtom Display (Character c) = [c]
printAtom Write (String text) = delimited '"' text
printAtom Write (Symbol name)
  | isPlain name = Text.unpack name
  | otherwise = delimited '|' name
printAtom Write (Character c) = "#\\" ++ characterName c

-- | Puts the text between two marks, with an escape where a character would end it or could not be seen.
delimited :: Char -> Text -> String
delimited mark text = mark : concatMap escape (Text.unpack text) ++ [mark]
  where
    escape '\\' = "\\\\"
    escape '\n' = "\\n"
    escape '\t' = "\\t"
    escape '\r' = "\\r"
    escape c
      | c == mark = ['\\', c]
      | c == ' ' || isPrint c = [c]
      | otherwise = "\\x" ++ showHex (ord c) ";"

characterName :: Char -> String
characterName c = case c of
  ' ' -> "space"
  '\n' -> "newline"
  '\t' -> "tab"
  '\r' -> "return"
  '\0' -> "null"
  '\a' -> "alarm"
  '\b' -> "backspace"
  '\DEL' -> "delete"
  '\ESC' -> "escape"
  _
    | isSpace c || not (isPrint c) -> 'x' : showHex (ord c) ""
    | otherwise -> [c]

-- | Whether a symbol can be written without bars around it.
isPlain :: Name -> Bool
isPlain name =
  not (Text.null name)
    && Text.all isSymbolCharacter name
    && name /= "."
    -- With an @ in front, the symbol after a comma would look like ,@ and another symbol.
    && Text.head name /= '@'
    && not (startsLikeNumber name)
    && isNothing (parseNumber 10 name)
