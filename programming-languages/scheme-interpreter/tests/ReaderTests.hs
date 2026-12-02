-- | The reader and the printer.
module ReaderTests (readerTests) where

import Check
import Data.Text (Text)
import Data.Text qualified as Text
import Generator (generateDatum)
import Scheme.Datum
import Scheme.Printer
import Scheme.Reader

readerTests :: [Group]
readerTests =
  [ Group "Reader: what a text means, written again by the printer" (map reads' examples),
    Group "Reader: errors, with line and column" (map fails errors),
    Group
      "Reader and printer together"
      [ forAll (printDatum Write) 5000 "a datum that is printed and read again is the same datum" generateDatum $ \datum -> do
          let text = Text.pack (printDatum Write datum)
          pure $ case readData "test" text of
            Right [again] | withoutPositions again == datum -> Passed
            other -> Failed ["printed as " ++ show text, "read as " ++ show other]
      ]
  ]

reads' :: (String, Text, [Text]) -> Check
reads' (name, text, expected) =
  equal name (either (const ["error"]) (map (Text.pack . printDatum Write)) (readData "test" text)) expected

fails :: (String, Text, (Int, Int, Text, Bool)) -> Check
fails (name, text, expected) = equal name actual (Left expected)
  where
    actual = case readData "test" text of
      Right items -> Right (map (printDatum Write) items)
      Left (ReadError position message incomplete) ->
        Left (positionLine position, positionColumn position, message, incomplete)

examples :: [(String, Text, [Text])]
examples =
  [ ("nothing at all is no datum", "  ; only a comment\n", []),
    ("integers have any size and a sign", "0 -7 +7 123456789012345678901234567890", ["0", "-7", "7", "123456789012345678901234567890"]),
    ("fractions are kept in lowest terms", "6/4 -1/3 8/4", ["3/2", "-1/3", "2"]),
    ("reals have a point, an exponent or both", "1.5 .5 2. 1e3 -2.5e-3 1e20 1e21 1e-6 1e-7", ["1.5", "0.5", "2.0", "1000.0", "-0.0025", "100000000000000000000.0", "1e21", "0.000001", "1e-7"]),
    ("an exponent out of range gives infinity or zero, at once", "1e999999999999 1e-999999999999", ["+inf.0", "0.0"]),
    ("the reals that are not numbers have names", "+inf.0 -inf.0 +nan.0 -0.0", ["+inf.0", "-inf.0", "+nan.0", "-0.0"]),
    ("a symbol after a comma is not taken for a splice", "(unquote |@x|) ,@x", [",|@x|", ",@x"]),
    ("booleans have a short and a long form", "#t #f #true #false", ["#t", "#f", "#t", "#f"]),
    ("a symbol can hold signs and letters of any alphabet", "list->string + - ... cão λ", ["list->string", "+", "-", "...", "cão", "λ"]),
    ("upper and lower case are different", "Potato potato", ["Potato", "potato"]),
    ("bars allow any character in a symbol", "|hello world| || |12|", ["|hello world|", "||", "|12|"]),
    ("escapes in strings", "\"a\\tb\\\\c\\\"d\\x3bb;\"", ["\"a\\tb\\\\c\\\"dλ\""]),
    ("a string can continue on the next line", "\"one \\   \n   two\"", ["\"one two\""]),
    ("a string can hold a line break", "\"a\nb\"", ["\"a\\nb\""]),
    ("characters", "#\\a #\\space #\\( #\\x41 #\\x #\\newline", ["#\\a", "#\\space", "#\\(", "#\\A", "#\\x", "#\\newline"]),
    ("lists nest", "(a (b) ((c)) ())", ["(a (b) ((c)) ())"]),
    ("a dotted pair and a dotted list", "(a . b) (a b . c)", ["(a . b)", "(a b . c)"]),
    ("a dot before a list adds its elements", "(a . (b . (c . ())))", ["(a b c)"]),
    ("marks stand for lists of two elements", "'a (quote a) `(a ,b ,@c)", ["'a", "'a", "`(a ,b ,@c)"]),
    ("a quote inside a longer list is a plain symbol", "(quote a b) (quote . a)", ["(quote a b)", "(quote . a)"]),
    ("comments: line, block, nested block and datum", "a ; b\n#| c #| d |# e |# f #;(g h) i", ["a", "f", "i"]),
    ("a datum comment at the end of a list", "(a #;b) (a . b #;c)", ["(a)", "(a . b)"]),
    ("lines that end as on Windows", "(a\r\nb) \"c\r\nd\"", ["(a b)", "\"c\\nd\""])
  ]

errors :: [(String, Text, (Int, Int, Text, Bool))]
errors =
  [ ("a list that is never closed points at its parenthesis", "(a\n  (b c)", (1, 1, "this ( is never closed", True)),
    ("the innermost list that is open is the one reported", "(a\n  (b c", (2, 3, "this ( is never closed", True)),
    ("a string that is never closed", "(a \"b)", (1, 4, "this string is never closed", True)),
    ("a comment that is never closed", "#| a", (1, 1, "this comment is never closed", True)),
    ("a quote with nothing after it", "'", (1, 1, "a datum must come after this quote mark", True)),
    ("a quote before a parenthesis that closes", "(a ')", (1, 4, "a datum must come after this quote mark", False)),
    ("a parenthesis that closes nothing", "a\nb)", (2, 2, "this ) closes nothing", False)),
    ("a parenthesis that closes nothing comes before a later open string", ") \"a", (1, 1, "this ) closes nothing", False)),
    ("a dot outside a list", ".", (1, 1, "a dot belongs between the last two elements of a list", False)),
    ("a dot with nothing before it", "( . a)", (1, 3, "a dotted list needs an element before the dot", False)),
    ("a dot with nothing after it", "(a . )", (1, 4, "a datum must come after the dot", False)),
    ("a dot with two data after it", "(a . b c)", (1, 8, "only one datum can come after the dot", False)),
    ("a word that is almost a number", "12abc", (1, 1, "12abc is not a number, and a symbol cannot start like one", False)),
    ("a fraction over zero", "1/0", (1, 1, "1/0 is not a number, and a symbol cannot start like one", False)),
    ("an escape that does not exist", "\"a\\q\"", (1, 3, "unknown escape: \\q", False)),
    ("a character name that does not exist", "#\\potato", (1, 1, "unknown character name: #\\potato", False)),
    ("square brackets", "[a]", (1, 1, "lists are written with ( and ), not with [", False)),
    ("a vector", "#(1 2)", (1, 1, "vectors are not part of this subset; use a list", False)),
    ("a printed procedure", "#<procedure f>", (1, 1, "a value printed as #<...> cannot be read back", False))
  ]
