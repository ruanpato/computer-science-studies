-- | Turns text into data, in two steps: characters into tokens and tokens into lists. Every token carries
-- its position, so an error says where it is.
module Scheme.Reader
  ( ReadError (..),
    readData,
    Token (..),
    tokens,
  )
where

import Data.Char (chr, digitToInt, isHexDigit, isSpace, ord)
import Data.Text (Text)
import Data.Text qualified as Text
import Scheme.Datum
import Scheme.Number (parseNumber, startsLikeNumber)

data ReadError = ReadError
  { readErrorPosition :: Position,
    readErrorMessage :: Text,
    -- | The text ended inside a datum, so more text could complete it. The session asks for another line.
    readErrorIncomplete :: Bool
  }
  deriving (Eq, Show)

-- Tokens --------------------------------------------------------------------------------------------------

data Token
  = Open
  | Close
  | Dot
  | -- | One of the marks @'@, @`@, @,@ and @,\@@, by the name of the list that it stands for.
    Mark Name
  | -- | @#;@, which hides the datum after it.
    SkipDatum
  | Leaf Atom
  | -- | The text is wrong here. It is always the last token.
    Failure ReadError
  deriving (Eq, Show)

-- | The rest of the text and the position of its first character.
data Cursor = Cursor
  { cursorPosition :: !Position,
    cursorText :: String
  }

advance :: Cursor -> Cursor
advance (Cursor position text) = case text of
  [] -> Cursor position []
  '\n' : rest -> Cursor position {positionLine = positionLine position + 1, positionColumn = 1} rest
  _ : rest -> Cursor position {positionColumn = positionColumn position + 1} rest

advanceBy :: Int -> Cursor -> Cursor
advanceBy count cursor
  | count <= 0 = cursor
  | otherwise = advanceBy (count - 1) (advance cursor)

skipWhile :: (Char -> Bool) -> Cursor -> Cursor
skipWhile matches cursor = case cursorText cursor of
  c : _ | matches c -> skipWhile matches (advance cursor)
  _ -> cursor

isDelimiter :: Char -> Bool
isDelimiter c = isSpace c || c `elem` ("()[]{}\";'`,|" :: String)

-- | The tokens of a text, lazily. The first argument names the source in the positions.
tokens :: Text -> Text -> [(Position, Token)]
tokens source text = tokensFrom (Cursor (Position source 1 1) (Text.unpack (Text.replace "\r\n" "\n" text)))

tokensFrom :: Cursor -> [(Position, Token)]
tokensFrom cursor@(Cursor position text) = case text of
  [] -> []
  c : _ | isSpace c -> tokensFrom (advance cursor)
  ';' : _ -> tokensFrom (skipWhile (/= '\n') cursor)
  '(' : _ -> token Open 1
  ')' : _ -> token Close 1
  '\'' : _ -> token (Mark "quote") 1
  '`' : _ -> token (Mark "quasiquote") 1
  ',' : '@' : _ -> token (Mark "unquote-splicing") 2
  ',' : _ -> token (Mark "unquote") 1
  '"' : _ -> quoted String '"' "string"
  '|' : _ -> quoted Symbol '|' "symbol"
  '#' : ';' : _ -> token SkipDatum 2
  '#' : '|' : _ -> either failure tokensFrom (skipBlockComment position (advanceBy 2 cursor))
  '#' : '\\' : c : rest -> character c (takeWhile (not . isDelimiter) rest)
  '#' : '(' : _ -> failure (wrong position "vectors are not part of this subset; use a list")
  c : _
    | c `elem` ("[]{}" :: String) ->
        failure (wrong position (Text.snoc "lists are written with ( and ), not with " c))
    | otherwise ->
        let word = takeWhile (not . isDelimiter) text
         in (position, plain position (Text.pack word)) : tokensFrom (advanceBy (length word) cursor)
  where
    token kind width = (position, kind) : tokensFrom (advanceBy width cursor)
    failure err = [(readErrorPosition err, Failure err)]
    quoted make mark what =
      case delimitedText mark (advance cursor) of
        Right (content, after) -> (position, Leaf (make (Text.pack content))) : tokensFrom after
        Left (Just err) -> failure err
        Left Nothing -> failure (ReadError position ("this " <> what <> " is never closed") True)
    character first more = case namedCharacter (first : more) of
      Just c -> (position, Leaf (Character c)) : tokensFrom (advanceBy (3 + length more) cursor)
      Nothing -> failure (wrong position ("unknown character name: #\\" <> Text.pack (first : more)))

wrong :: Position -> Text -> ReadError
wrong position message = ReadError position message False

-- | A word that is neither a string nor a character: a number, a boolean, a dot or a symbol.
plain :: Position -> Text -> Token
plain position word
  | word == "." = Dot
  | word `elem` ["#t", "#true"] = Leaf (Boolean True)
  | word `elem` ["#f", "#false"] = Leaf (Boolean False)
  | Just number <- parseNumber 10 word = Leaf (Number number)
  | "#<" `Text.isPrefixOf` word = bad "a value printed as #<...> cannot be read back"
  | startsLikeNumber word = bad (word <> " is not a number, and a symbol cannot start like one")
  | Text.all isSymbolCharacter word = Leaf (Symbol word)
  | otherwise = bad ("cannot read " <> word)
  where
    bad = Failure . wrong position

-- | Skips to the end of a block comment, which can hold others.
skipBlockComment :: Position -> Cursor -> Either ReadError Cursor
skipBlockComment start = go (1 :: Int)
  where
    go 0 cursor = Right cursor
    go depth cursor = case cursorText cursor of
      [] -> Left (ReadError start "this comment is never closed" True)
      '|' : '#' : _ -> go (depth - 1) (advanceBy 2 cursor)
      '#' : '|' : _ -> go (depth + 1) (advanceBy 2 cursor)
      _ -> go depth (advance cursor)

-- | The characters up to the closing mark, with the escapes replaced, and what comes after the mark.
-- @Left Nothing@ is a text that ends before the mark.
delimitedText :: Char -> Cursor -> Either (Maybe ReadError) (String, Cursor)
delimitedText mark = go ""
  where
    go reversed cursor = case cursorText cursor of
      [] -> Left Nothing
      '\\' : rest -> escape reversed cursor rest
      c : _
        | c == mark -> Right (reverse reversed, advance cursor)
        | otherwise -> go (c : reversed) (advance cursor)
    escape reversed cursor rest = case rest of
      [] -> Left Nothing
      'x' : digits
        | (code, ';' : _) <- span isHexDigit digits,
          Just c <- scalarValue code ->
            go (c : reversed) (advanceBy (length code + 3) cursor)
      c : _
        | Just replacement <- lookup c escapes -> go (replacement : reversed) (advanceBy 2 cursor)
        | '\n' : _ <- dropWhile isBlank rest ->
            -- A backslash at the end of a line joins it to the next one, without the spaces around.
            go reversed (skipWhile isBlank (advance (skipWhile isBlank (advance cursor))))
        | otherwise ->
            Left (Just (wrong (cursorPosition cursor) ("unknown escape: \\" <> Text.singleton c)))
    isBlank c = isSpace c && c /= '\n'
    escapes =
      [ ('n', '\n'),
        ('t', '\t'),
        ('r', '\r'),
        ('a', '\a'),
        ('b', '\b'),
        ('"', '"'),
        ('\\', '\\'),
        ('|', '|')
      ]

namedCharacter :: String -> Maybe Char
namedCharacter [c] = Just c
namedCharacter ('x' : code) | all isHexDigit code = scalarValue code
namedCharacter name =
  lookup
    name
    [ ("space", ' '),
      ("newline", '\n'),
      ("tab", '\t'),
      ("return", '\r'),
      ("null", '\0'),
      ("alarm", '\a'),
      ("backspace", '\b'),
      ("delete", '\DEL'),
      ("escape", '\ESC')
    ]

-- | The character with a code in hexadecimal. The surrogates are not characters.
scalarValue :: String -> Maybe Char
scalarValue digits
  | null digits || length significant > 6 || code > ord maxBound = Nothing
  | code >= 0xD800 && code <= 0xDFFF = Nothing
  | otherwise = Just (chr code)
  where
    significant = dropWhile (== '0') digits
    code = foldl' (\total digit -> total * 16 + digitToInt digit) 0 significant

-- Lists ---------------------------------------------------------------------------------------------------

type Parser a = [(Position, Token)] -> Either ReadError (a, [(Position, Token)])

-- | Every datum of a text. The first argument names the source in the positions.
readData :: Text -> Text -> Either ReadError [Datum]
readData source text = go [] (tokens source text)
  where
    go reversed input = do
      rest <- skipHidden input
      if null rest
        then Right (reverse reversed)
        else do
          (item, after) <- datum rest
          go (item : reversed) after

-- | Skips the data hidden by @#;@.
skipHidden :: [(Position, Token)] -> Either ReadError [(Position, Token)]
skipHidden ((position, SkipDatum) : rest) = do
  (_, after) <- operand position "#; hides the datum after it, but none comes" rest
  skipHidden after
skipHidden input = Right input

-- | The datum that must come after a mark or a dot.
operand :: Position -> Text -> Parser Datum
operand position message input = do
  rest <- skipHidden input
  case rest of
    [] -> Left (ReadError position message True)
    (_, Close) : _ -> Left (wrong position message)
    _ -> datum rest

-- | The datum that starts at the first token. There is always a first token.
datum :: Parser Datum
datum [] = Left (wrong noPosition "there is nothing to read")
datum ((position, token) : rest) = case token of
  Leaf atom -> Right (Atom position atom, rest)
  Open -> elements position [] rest
  Mark name -> do
    (item, after) <- operand position ("a datum must come after this " <> name <> " mark") rest
    Right (List position [Atom position (Symbol name), item] Nothing, after)
  SkipDatum -> skipHidden ((position, token) : rest) >>= datum
  Close -> Left (wrong position "this ) closes nothing")
  Dot -> Left (wrong position "a dot belongs between the last two elements of a list")
  Failure err -> Left err

-- | The elements of a list whose opening parenthesis is at the position, with those read so far reversed.
elements :: Position -> [Datum] -> Parser Datum
elements start reversed input = do
  rest <- skipHidden input
  case rest of
    [] -> unclosed
    (_, Close) : after -> Right (List start (reverse reversed) Nothing, after)
    (position, Dot) : after
      | null reversed -> Left (wrong position "a dotted list needs an element before the dot")
      | otherwise -> do
          (end, afterEnd) <- operand position "a datum must come after the dot" after
          closing <- skipHidden afterEnd
          case closing of
            [] -> unclosed
            (_, Close) : remaining -> Right (dotted end, remaining)
            (_, Failure err) : _ -> Left err
            (extra, _) : _ -> Left (wrong extra "only one datum can come after the dot")
    _ -> do
      (item, after) <- datum rest
      elements start (item : reversed) after
  where
    unclosed = Left (ReadError start "this ( is never closed" True)
    -- (a . (b c)) is another way to write (a b c).
    dotted (List _ items end) = List start (reverse reversed ++ items) end
    dotted end = List start (reverse reversed) (Just end)
