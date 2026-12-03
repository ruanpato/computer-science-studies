-- | Splits the text of a program into tokens.
module Prolog.Token
  ( Token (..),
    Located (..),
    tokenize,
    describeToken,
  )
where

import Data.Char (chr, digitToInt, isAlpha, isDigit, isHexDigit, isSpace, isUpper, ord)
import Data.Text (Text)
import Data.Text qualified as Text
import Prolog.Operators (isNameCharacter, isSymbolic)
import Prolog.Problem
import Prolog.Term (Position (..))

data Token
  = -- | A name, and whether it was between quotes. A quoted name is never an operator.
    Name Text Bool
  | VariableName Text
  | Digits Integer
  | -- | One of @( ) [ ] , |@
    Punctuation Char
  | -- | The full stop that ends a clause or a query.
    Stop
  | -- | The end of the text.
    End
  | -- | Text that is not a token. It is the last one of its list.
    Wrong Problem
  deriving (Eq, Show)

data Located = Located
  { locatedToken :: Token,
    locatedPosition :: Position,
    -- | Whether there are spaces or comments before it.
    locatedAfterSpace :: Bool
  }

-- | The tokens of a text. The first argument names the text in the messages.
tokenize :: Text -> Text -> [Located]
tokenize source text = go 1 1 False (Text.unpack (Text.replace "\r\n" "\n" text))
  where
    go :: Int -> Int -> Bool -> String -> [Located]
    go line column space input = case input of
      "" -> [found End]
      '\n' : rest -> go (line + 1) 1 True rest
      c : rest
        | isSpace c -> go line (column + 1) True rest
        | c == '%' -> go line column True (dropWhile (/= '\n') rest)
      '/' : '*' : rest -> skipComment line (column + 2) rest
      '.' : rest | endsHere rest -> found Stop : go line (column + 1) False rest
      c : rest
        | c `elem` ("()[],|" :: String) -> token 1 (Punctuation c) rest
        | c == '!' || c == ';' -> token 1 (Name (Text.singleton c) False) rest
        | c == '\'' -> quoted line (column + 1) [] rest
        | isDigit c -> number input
        | c == '_' || isUpper c -> word VariableName input
        | isAlpha c -> word (`Name` False) input
        | isSymbolic c ->
            let (name, others) = span isSymbolic input
             in token (length name) (Name (Text.pack name) False) others
        | c == '"' -> wrong "there are no strings here; write a name between single quotes instead, as in 'two words'"
        | c == '{' || c == '}' -> wrong "there are no braces in this language"
        | otherwise -> wrong ("the character " <> Text.pack (show c) <> " has no meaning here")
      where
        here = Position source line column
        found value = Located value here space
        token width value rest = found value : go line (column + width) False rest
        wrong message = [found (Wrong (problemAt here message))]
        unclosed what = [found (Wrong (Problem ("this " <> what <> " is never closed") [] (Just here) True))]
        word make whole =
          let (name, others) = span isNameCharacter whole
           in token (length name) (make (Text.pack name)) others
        number whole = case span isDigit whole of
          (_, '.' : d : _) | isDigit d -> wrong "there are only integers here, and this number has a fraction"
          (digits, '\'' : _) | digits == "0" -> wrong "there are no character codes here"
          (_, c : _) | isNameCharacter c -> wrong "a number cannot have letters in it"
          (digits, others) -> token (length digits) (Digits (read digits)) others

        skipComment l col rest = case rest of
          '*' : '/' : others -> go l (col + 2) True others
          '\n' : others -> skipComment (l + 1) 1 others
          _ : others -> skipComment l (col + 1) others
          "" -> unclosed "comment"

        -- The characters so far are in the opposite order.
        quoted l col characters rest = case rest of
          "" -> unclosed "quote"
          '\'' : '\'' : others -> quoted l (col + 2) ('\'' : characters) others
          '\'' : others -> found (Name (Text.pack (reverse characters)) True) : go l (col + 1) False others
          '\n' : _ -> wrong "a quoted name ends on its line; write \\n for a new line"
          '\\' : escape -> case escape of
            'x' : digits
              | (hex@(_ : _), '\\' : others) <- span isHexDigit digits,
                code <- foldl (\value digit -> min 0x110000 (value * 16 + digitToInt digit)) 0 hex,
                code <= ord maxBound ->
                  quoted l (col + length hex + 3) (chr code : characters) others
            c : others | Just character <- lookup c escapes -> quoted l (col + 2) (character : characters) others
            _ -> [Located (Wrong (problemAt (Position source l col) "there is no such escape; \\\\ is a backslash")) here space]
          c : others -> quoted l (col + 1) (c : characters) others

    endsHere rest = case rest of
      "" -> True
      c : _ -> isSpace c || c == '%'

escapes :: [(Char, Char)]
escapes = [('n', '\n'), ('t', '\t'), ('r', '\r'), ('a', '\a'), ('b', '\b'), ('\\', '\\'), ('\'', '\'')]

-- | How a message calls a token.
describeToken :: Token -> Text
describeToken token = case token of
  Name name True -> "'" <> name <> "'"
  Name name False -> name
  VariableName name -> name
  Digits value -> Text.pack (show value)
  Punctuation ',' -> "a comma"
  Punctuation c -> Text.singleton c
  Stop -> "the full stop"
  End -> "the end of the text"
  Wrong problem -> problemMessage problem
