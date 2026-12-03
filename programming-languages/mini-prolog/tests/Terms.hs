-- | Terms for the tests: random ones, and a way to write them that shows their structure.
module Terms
  ( structure,
    smallTerm,
    anyTerm,
    variable,
    readTerm,
    readTerms,
  )
where

import Data.List (intercalate)
import Data.Text (Text)
import Data.Text qualified as Text
import Generator
import Prolog.Problem (problemMessage)
import Prolog.Reader
import Prolog.Term

-- | A term with every name before its arguments and no operators, lists or quotes, so that a test does not depend on
-- the printer.
structure :: Term -> String
structure term = case term of
  Var v -> Text.unpack (variableName v)
  Atom name -> Text.unpack name
  Number value -> show value
  Compound name arguments -> Text.unpack name ++ "(" ++ intercalate "," (map structure arguments) ++ ")"

readTerm :: Text -> Either Text Term
readTerm text = either (Left . problemMessage) (Right . sentenceTerm) (readSentence "the test" (text <> " ."))

-- | Terms that share their variables, written with semicolons between them.
readTerms :: Text -> [Term]
readTerms text = either (error . Text.unpack) split (readTerm text)
  where
    split (Compound ";" [first, rest]) = first : split rest
    split term = [term]

variable :: Int -> Term
variable key = Var (Variable key (Text.pack ("V" ++ show key)) 0)

-- | A term with few names and three variables, so that two of them often unify.
smallTerm :: Gen Term
smallTerm = sized $ \size ->
  if size <= 0
    then leaf
    else frequency [(3, leaf), (2, (\one -> Compound "f" [one]) <$> smaller), (2, (\one other -> Compound "g" [one, other]) <$> smaller <*> smaller)]
  where
    smaller = sized (\size -> resize (size `div` 2) smallTerm)
    leaf = frequency [(3, variable <$> choose 0 2), (1, elementOf [Atom "a", Atom "b"])]

-- | A term with operators, lists and the names that a printer gets wrong most easily.
anyTerm :: Gen Term
anyTerm = sized $ \size ->
  if size <= 0
    then leaf
    else frequency [(2, leaf), (3, infix'), (2, prefix), (2, compound), (2, items)]
  where
    smaller = sized (\size -> resize (max 0 (size - 2)) anyTerm)
    leaf = oneOf [variable <$> choose 0 3, Number . toInteger <$> choose (-20) 20, Atom <$> name]
    infix' = (\operator left right -> Compound operator [left, right]) <$> elementOf infixes <*> smaller <*> smaller
    prefix = (\operator only -> Compound operator [only]) <$> elementOf prefixes <*> smaller
    compound = (\f first rest -> Compound f (first : rest)) <$> name <*> smaller <*> listOf smaller
    items = partialList <$> listOf smaller <*> frequency [(3, pure nil), (1, smaller)]
    infixes = [":-", ";", "->", ",", "=", "\\=", "==", "=..", "is", "<", ">=", "+", "-", "*", "/", "//", "mod", "^"]
    prefixes = [":-", "?-", "dynamic", "\\+", "-", "+"]
    name =
      oneOf
        [ elementOf (infixes ++ prefixes),
          elementOf ["a", "mate", "aB_1", "ção", "[]", "!", "{}", ".", "...", "/*", "%", "", "'", "\\", "two words", "Upper", "_x", "1", "|", "(", "#", "\n\t", "\x7", "\x1F954"],
          Text.pack <$> listOf (elementOf "aZ_0 .,'\\+-*/|\"\x301")
        ]
