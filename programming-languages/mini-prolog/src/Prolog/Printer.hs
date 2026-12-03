-- | Turns terms into text. What 'quotedTerm' writes reads back as the same term.
module Prolog.Printer
  ( Naming,
    quotedTerm,
    quotedOperand,
    shortTerm,
    plainTerm,
    turnName,
    keyName,
    stopped,
  )
where

import Data.Char (isAlpha, isPrint, isUpper, ord)
import Data.Text (Text)
import Data.Text qualified as Text
import Numeric (showHex)
import Prolog.Operators
import Prolog.Term

-- | What a variable is called in the text.
type Naming = Variable -> Text

-- | The name in the program with the number of the resolution step that renamed it, as in @Middle_3@.
turnName :: Naming
turnName (Variable key name turn)
  | turn == 0 && name /= "_" = name
  | name == "_" = keyName (Variable key name turn)
  | otherwise = name <> "_" <> Text.pack (show turn)

keyName :: Naming
keyName v = "_" <> Text.pack (show (variableKey v))

-- | A term with quotes where a name needs them.
quotedTerm :: Naming -> Term -> Text
quotedTerm naming term = Text.concat (glue (render (Style quoteName naming) highestPriority term []))

-- | The same, as the right side of a @=@.
quotedOperand :: Naming -> Term -> Text
quotedOperand naming term = Text.concat (glue (operand (Style quoteName naming) 699 term []))

-- | The start of a term, which may be much longer, or have no end that fits in the memory.
shortTerm :: Naming -> Term -> Text
shortTerm naming term = go (0 :: Int) (glue (render (Style quoteName naming) argumentPriority term []))
  where
    go size pieces = case pieces of
      [] -> ""
      next : rest
        | size + Text.length next > 100 -> "..."
        | otherwise -> next <> go (size + Text.length next) rest

-- | A term without quotes, as @write/1@ shows it.
plainTerm :: Naming -> Term -> Text
plainTerm naming term = Text.concat (glue (render (Style id naming) highestPriority term []))

-- | The text with a full stop after it, and a space between them when they would join.
stopped :: Text -> Text
stopped text
  | Text.any isSymbolic (Text.takeEnd 1 text) = text <> " ."
  | otherwise = text <> "."

data Style = Style
  { styleName :: Text -> Text,
    styleVariable :: Naming
  }

-- | A term becomes a list of pieces, made as they are read, so a long term takes neither stack nor many copies.
data Piece
  = Piece Text
  | -- | A space when there are symbols on both sides, which would make one name.
    BetweenSymbols
  | -- | What goes after the sign of @-a@: nothing before a letter, and otherwise a space. A digit next to the sign would
    -- make a negative number, and a parenthesis would hold arguments.
    AfterSign

glue :: [Piece] -> [Text]
glue = go ""
  where
    go before pieces = case pieces of
      [] -> []
      Piece text : rest -> text : go (if Text.null text then before else text) rest
      BetweenSymbols : rest -> [" " | Text.any isSymbolic (Text.takeEnd 1 before) && Text.any isSymbolic (nextCharacter rest)] ++ go "" rest
      AfterSign : rest -> [" " | not (Text.any (\c -> isAlpha c || c == '_') (nextCharacter rest))] ++ go "" rest
    nextCharacter pieces = case pieces of
      Piece text : rest -> if Text.null text then nextCharacter rest else Text.take 1 text
      _ : rest -> nextCharacter rest
      [] -> ""

-- | The pieces of a term, where operators above the priority need parentheses, and then the ones given.
render :: Style -> Int -> Term -> [Piece] -> [Piece]
render style highest term = case term of
  Var v -> piece (styleVariable style v)
  Number value -> piece (Text.pack (show value))
  Atom name -> piece (styleName style name)
  Compound "." [item, rest] -> piece "[" . argument item . listRest rest
  Compound name [left, right]
    | Just (Infix own leftMost rightMost) <- infixOperator name ->
        parenthesised own (operand style leftMost left . between name own . operand style rightMost right)
  Compound name [only]
    | Number value <- only, name `elem` ["-", "+"], value >= 0 -> canonical name [only]
    | Just (own, most) <- prefixOperator name ->
        parenthesised own (piece name . (if name `elem` ["-", "+"] then (AfterSign :) else piece " ") . operand style most only)
  Compound name arguments -> canonical name arguments
  where
    argument = render style argumentPriority
    -- The empty list has a name that reads as a list when a parenthesis comes after it.
    canonical name arguments = piece (if name == "[]" then "'[]'" else styleName style name) . piece "(" . foldr1 (\one others -> one . piece ", " . others) (map argument arguments) . piece ")"
    parenthesised own inner = if own > highest then piece "(" . inner . piece ")" else inner
    listRest rest = case rest of
      Atom "[]" -> piece "]"
      Compound "." [item, others] -> piece ", " . argument item . listRest others
      _ -> piece "|" . argument rest . piece "]"
    -- The operators of arithmetic, as in @1+2*3@, have no spaces around them.
    between "," _ = piece ", "
    between name own
      | own >= 700 || Text.any isAlpha name = piece (" " <> name <> " ")
      | otherwise = (BetweenSymbols :) . piece name . (BetweenSymbols :)

piece :: Text -> [Piece] -> [Piece]
piece text = (Piece text :)

-- | A term next to an operator, where a name that is an operator itself needs parentheses.
operand :: Style -> Int -> Term -> [Piece] -> [Piece]
operand style highest term = case term of
  Atom name | isOperator name -> enclosed
  Compound name arguments | Just _ <- infixOperator name, Nothing <- prefixOperator name, length arguments /= 2 -> enclosed
  _ -> render style highest term
  where
    enclosed = piece "(" . render style highest term . piece ")"

quoteName :: Text -> Text
quoteName name
  | plain = name
  | otherwise = "'" <> Text.concatMap escaped name <> "'"
  where
    plain = case Text.uncons name of
      Nothing -> False
      Just (first, _)
        | name `elem` ["[]", "!", ";"] -> True
        | isSymbolic first -> Text.all isSymbolic name && name /= "." && not ("/*" `Text.isPrefixOf` name)
        | otherwise -> isAlpha first && not (isUpper first) && Text.all isNameCharacter name
    escaped c = case c of
      '\'' -> "\\'"
      '\\' -> "\\\\"
      '\n' -> "\\n"
      '\t' -> "\\t"
      _
        | isPrint c -> Text.singleton c
        | otherwise -> "\\x" <> Text.pack (showHex (ord c) "\\")
