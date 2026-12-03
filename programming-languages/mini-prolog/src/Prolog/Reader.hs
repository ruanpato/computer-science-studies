-- | Turns text into terms: clauses, directives and queries, each of which ends with a full stop.
module Prolog.Reader
  ( Sentence (..),
    readSentences,
    readSentence,
  )
where

import Control.Monad (when)
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Maybe (isJust, isNothing)
import Data.Text (Text)
import Data.Text qualified as Text
import Prolog.Operators
import Prolog.Problem
import Prolog.Term
import Prolog.Token

-- | A term as it was written. Its variables have the keys 0, 1, 2 and so on.
data Sentence = Sentence
  { sentenceTerm :: Term,
    sentencePosition :: Position,
    -- | How many variables there are, with a different one for each @_@.
    sentenceSize :: Int,
    -- | The variables that have a name, in the order of the text.
    sentenceVariables :: [Variable],
    -- | The ones that appear only once and whose name does not start with an underscore.
    sentenceSingletons :: [Variable]
  }

-- | Every sentence of a text. The first argument names the text in the messages.
readSentences :: Text -> Text -> Either Problem [Sentence]
readSentences source text = go (tokenize source text)
  where
    go tokens = case tokens of
      [Located End _ _] -> Right []
      _ -> do
        (sentence, rest) <- sentenceOf tokens
        (sentence :) <$> go rest

-- | The only sentence of a text.
readSentence :: Text -> Text -> Either Problem Sentence
readSentence source text = do
  (sentence, rest) <- sentenceOf (tokenize source text)
  case rest of
    Located End _ _ : _ -> Right sentence
    Located (Wrong problem) _ _ : _ -> Left problem
    Located _ position _ : _ -> Left (problemAt position "one at a time: there is something after the full stop")
    [] -> Right sentence

sentenceOf :: [Located] -> Either Problem (Sentence, [Located])
sentenceOf [] = error "the tokens end with the end of the text"
sentenceOf tokens@(first : _) = do
  (term, after) <- runParser (parseTerm highestPriority <* expectStop) (Reading tokens Map.empty 0)
  let named = [(v, count) | (v, count) <- byKey (Map.elems (readingNames after))]
      byKey = map snd . Map.toList . Map.fromList . map (\entry@(v, _) -> (variableKey v, entry))
      sentence =
        Sentence
          { sentenceTerm = term,
            sentencePosition = locatedPosition first,
            sentenceSize = readingKey after,
            sentenceVariables = map fst named,
            sentenceSingletons = [v | (v, 1) <- named, not ("_" `Text.isPrefixOf` variableName v)]
          }
  pure (sentence, readingTokens after)
  where
    expectStop = do
      next <- peek
      case locatedToken next of
        Stop -> advance
        -- The text ended, and the problem is where the sentence starts.
        End -> failWith (Problem "this does not end with a full stop" [] (Just (locatedPosition first)) True)
        _ -> unexpected "an operator or the full stop"

-- The parser -----------------------------------------------------------------------------------------------

data Reading = Reading
  { readingTokens :: [Located],
    -- | The variables that have a name, and how many times each one appeared.
    readingNames :: Map Text (Variable, Int),
    -- | The key of the next new variable.
    readingKey :: !Int
  }

newtype Parser a = Parser {runParser :: Reading -> Either Problem (a, Reading)}

instance Functor Parser where
  fmap f (Parser run) = Parser $ \reading -> do
    (value, next) <- run reading
    pure (f value, next)

instance Applicative Parser where
  pure value = Parser (\reading -> Right (value, reading))
  Parser runF <*> Parser run = Parser $ \reading -> do
    (f, middle) <- runF reading
    (value, next) <- run middle
    pure (f value, next)

instance Monad Parser where
  Parser run >>= continue = Parser $ \reading -> do
    (value, middle) <- run reading
    runParser (continue value) middle

failWith :: Problem -> Parser a
failWith problem = Parser (const (Left problem))

-- | The next token. Text that is not a token is an error as soon as the parser gets to it.
peek :: Parser Located
peek = Parser $ \reading -> case readingTokens reading of
  Located (Wrong problem) _ _ : _ -> Left problem
  next : _ -> Right (next, reading)
  [] -> error "the tokens end with the end of the text"

advance :: Parser ()
advance = Parser $ \reading -> Right ((), reading {readingTokens = drop 1 (readingTokens reading)})

unexpected :: Text -> Parser a
unexpected wanted = do
  next <- peek
  let message = "expected " <> wanted <> ", and found " <> describeToken (locatedToken next)
      hint = case locatedToken next of
        Punctuation '(' -> "; there is no space between a name and the ( of its arguments"
        _ -> ""
  failWith (Problem (message <> hint) [] (Just (locatedPosition next)) (locatedToken next == End))

punctuation :: Char -> Text -> Parser ()
punctuation c wanted = do
  next <- peek
  if locatedToken next == Punctuation c then advance else unexpected wanted

variable :: Text -> Parser Variable
variable name = Parser $ \reading ->
  let key = readingKey reading
      new = Variable key name 0
   in Right $ case Map.lookup name (readingNames reading) of
        _ | name == "_" -> (new, reading {readingKey = key + 1})
        Just (known, count) -> (known, reading {readingNames = Map.insert name (known, count + 1) (readingNames reading)})
        Nothing -> (new, reading {readingKey = key + 1, readingNames = Map.insert name (new, 1) (readingNames reading)})

-- | A term whose operators have at most the given priority: an operand, and then each operator that can follow it.
parseTerm :: Int -> Parser Term
parseTerm highest = operand highest >>= uncurry (continueWith highest)

-- | Goes on after a term of the priority given with it.
continueWith :: Int -> Term -> Int -> Parser Term
continueWith highest left priority = do
  next <- peek
  case operatorOf (locatedToken next) of
    Just (name, Infix own leftMost rightMost)
      | own <= highest -> do
          when (priority > leftMost) $
            failWith (problemAt (locatedPosition next) ("the left side of " <> name <> " needs parentheses around it"))
          advance
          right <- parseTerm rightMost
          continueWith highest (Compound name [left, right]) own
    _ -> pure left
  where
    operatorOf token = case token of
      Name name False -> (name,) <$> infixOperator name
      Punctuation ',' -> (",",) <$> infixOperator ","
      _ -> Nothing

-- | A term that starts with no operand to its left, and its priority.
operand :: Int -> Parser (Term, Int)
operand highest = do
  next <- peek
  case locatedToken next of
    Digits value -> advance >> simple (Number value)
    VariableName name -> advance >> variable name >>= simple . Var
    Punctuation '(' -> do
      advance
      term <- parseTerm highestPriority
      punctuation ')' "an operator or )"
      simple term
    Punctuation '[' -> advance >> listItems >>= simple
    Name name quoted -> do
      advance
      following <- peek
      let touching = not (locatedAfterSpace following)
      case locatedToken following of
        Punctuation '(' | touching -> do
          advance
          arguments <- items
          punctuation ')' "a comma or )"
          simple (Compound name arguments)
        Digits value | touching, name == "-", not quoted -> advance >> simple (Number (negate value))
        token
          | not quoted,
            Just (own, most) <- prefixOperator name,
            startsOperand token -> do
              when (own > highest) $
                failWith (problemAt (locatedPosition next) (name <> " and what comes after it need parentheses around them"))
              term <- parseTerm most
              pure (Compound name [term], own)
        _ -> simple (Atom name)
    _ -> unexpected "a term"
  where
    simple term = pure (term, 0)
    -- A prefix operator with nothing to apply to is a name like any other, as in "X = -".
    startsOperand token = case token of
      Name name False -> isNothing (infixOperator name) || isJust (prefixOperator name)
      Name _ True -> True
      Digits _ -> True
      VariableName _ -> True
      Punctuation c -> c `elem` ("([" :: String)
      _ -> False

-- | One or more terms with commas between them.
items :: Parser [Term]
items = do
  item <- parseTerm argumentPriority
  next <- peek
  case locatedToken next of
    Punctuation ',' -> advance >> (item :) <$> items
    _ -> pure [item]

-- | What comes after the @[@ of a list.
listItems :: Parser Term
listItems = do
  next <- peek
  case locatedToken next of
    Punctuation ']' -> advance >> pure nil
    _ -> do
      front <- items
      bar <- peek
      case locatedToken bar of
        Punctuation '|' -> do
          advance
          end <- parseTerm argumentPriority
          punctuation ']' "an operator or ]"
          pure (partialList front end)
        _ -> punctuation ']' "a comma, | or ]" >> pure (list front)
