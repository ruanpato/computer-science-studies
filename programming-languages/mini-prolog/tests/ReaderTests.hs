-- | The reader against structures written by hand, the place and the words of its errors, and the printer against the
-- reader.
module ReaderTests (readerTests) where

import Check
import Data.Text (Text)
import Data.Text qualified as Text
import Generator (Gen, frequency)
import Prolog.Printer
import Prolog.Problem
import Prolog.Reader
import Prolog.Term
import Terms

readerTests :: [Group]
readerTests =
  [ Group "Reader" ([equal (shownInput text) (structure <$> readTerm text) (Right expected) | (text, expected) <- readings] ++ [variablesOfAClause]),
    Group "Errors of the reader" [equal (show text) (found text) expected | (text, expected) <- mistakes],
    Group
      "Printer"
      [ forAll (Text.unpack . quotedTerm variableName) 6000 "a term that is written reads back as the same term" withClauses $ \term ->
          let text = stopped (quotedTerm variableName term)
           in pure $ case readSentence "the term" text of
                Right sentence | structured (sentenceTerm sentence) == structured term -> Passed
                Right sentence -> Failed [Text.unpack text, "came back as " ++ structure (sentenceTerm sentence), "and it was    " ++ structure term]
                Left problem -> Failed [Text.unpack text, Text.unpack (problemMessage problem)],
        equal "a long list is cut short in a message" (shortTerm variableName (list (map Number [1 ..]))) (Text.pack ("[" ++ concatMap (\n -> show n ++ ", ") [1 .. 27 :: Int] ++ "..."))
      ]
  ]
  where
    withClauses :: Gen Term
    withClauses = frequency [(5, anyTerm), (1, (\a b -> Compound ":-" [a, b]) <$> anyTerm <*> anyTerm)]

-- | The term with its variables by name, because the reader numbers them again. Unlike 'structure', it keeps a name and
-- a number with the same text apart.
structured :: Term -> String
structured term = case term of
  Var v -> "var " ++ show (variableName v)
  Compound name arguments -> show name ++ show (map structured arguments)
  other -> show other

readings :: [(Text, String)]
readings =
  [ ("likes(bento, carrots)", "likes(bento,carrots)"),
    ("p(X, _, 'Two words', -3, 12)", "p(X,_,Two words,-3,12)"),
    ("[]", "[]"),
    ("[a, b]", ".(a,.(b,[]))"),
    ("[a, b|Rest]", ".(a,.(b,Rest))"),
    ("[[a]|[b]]", ".(.(a,[]),.(b,[]))"),
    ("a :- b, c, d", ":-(a,,(b,,(c,d)))"),
    ("a ; b -> c ; d", ";(a,;(->(b,c),d))"),
    ("1 + 2 * 3", "+(1,*(2,3))"),
    ("1 - 2 - 3", "-(-(1,2),3)"),
    ("2 ^ 3 ^ 4", "^(2,^(3,4))"),
    ("(1 + 2) * 3", "*(+(1,2),3)"),
    ("X is N - 1", "is(X,-(N,1))"),
    ("X is N -1", "is(X,-(N,1))"),
    ("-1 ^ 2", "^(-1,2)"),
    ("- 1 ^ 2", "-(^(1,2))"),
    ("-(1)", "-(1)"),
    ("- a", "-(a)"),
    ("a - (-1)", "-(a,-1)"),
    ("\\+ a, b", ",(\\+(a),b)"),
    ("\\+ (a, b)", "\\+(,(a,b))"),
    ("\\+(a, b)", "\\+(a,b)"),
    ("X = -", "=(X,-)"),
    ("[-, +|-]", ".(-,.(+,-))"),
    ("- - a", "-(-(a))"),
    ("f(:-, a)", "f(:-,a)"),
    ("f((a :- b))", "f(:-(a,b))"),
    ("+(1, 2)", "+(1,2)"),
    (":- dynamic a/1, b/2", ":-(dynamic(,(/(a,1),/(b,2))))"),
    ("a = 'It''s' ; b = 'It\\'s\\x21\\'", ";(=(a,It's),=(b,It's!))"),
    ("a % a comment\n , /* another\n one */ b", ",(a,b)"),
    ("a\r\n,\tb", ",(a,b)"),
    ("ação(É)", "ação(É)"),
    ("'='(a, b)", "=(a,b)")
  ]

-- | The same name is the same variable in one clause and another one in the next, and each @_@ is a new one.
variablesOfAClause :: Check
variablesOfAClause =
  equal
    "the variables of a clause: same name, same variable; each _ is new; a name that is there only once is told"
    (map summary <$> readSentences "the test" "p(X, _, Y, _, X, _Z). p(X).")
    (Right [(5, [0, 1, 2, 3, 0, 4], ["X", "Y", "_Z"], ["Y"]), (1, [0], ["X"], ["X"])])
  where
    summary sentence =
      ( sentenceSize sentence,
        case sentenceTerm sentence of
          Compound _ arguments -> [variableKey v | Var v <- arguments]
          _ -> [],
        map variableName (sentenceVariables sentence),
        map variableName (sentenceSingletons sentence)
      )

-- | The line, the column, the message, and whether more text could complete what is there.
type Found = Either (Int, Int, Text, Bool) Int

found :: Text -> Found
found text = case readSentences "the test" text of
  Right sentences -> Right (length sentences)
  Left (Problem message _ (Just (Position _ line column)) incomplete) -> Left (line, column, message, incomplete)
  Left problem -> Left (0, 0, problemMessage problem, problemIncomplete problem)

mistakes :: [(Text, Found)]
mistakes =
  [ ("a. b.%c", Right 2),
    ("", Right 0),
    ("a.\np(a", Left (2, 4, "expected a comma or ), and found the end of the text", True)),
    ("a", Left (1, 1, "this does not end with a full stop", True)),
    ("a. b(X) :- c", Left (1, 4, "this does not end with a full stop", True)),
    ("p(a b).", Left (1, 5, "expected a comma or ), and found b", False)),
    ("p(a, ).", Left (1, 6, "expected a term, and found )", False)),
    ("p (a).", Left (1, 3, "expected an operator or the full stop, and found (; there is no space between a name and the ( of its arguments", False)),
    ("X Y.", Left (1, 3, "expected an operator or the full stop, and found Y", False)),
    ("[a, b.", Left (1, 6, "expected a comma, | or ], and found the full stop", False)),
    ("[a|b, c].", Left (1, 5, "expected an operator or ], and found a comma", False)),
    ("(a.", Left (1, 3, "expected an operator or ), and found the full stop", False)),
    ("a = b = c.", Left (1, 7, "the left side of = needs parentheses around it", False)),
    ("f(:- a).", Left (1, 3, ":- and what comes after it need parentheses around them", False)),
    ("X = 1.5.", Left (1, 5, "there are only integers here, and this number has a fraction", False)),
    ("X = 1a.", Left (1, 5, "a number cannot have letters in it", False)),
    ("X = 0'a.", Left (1, 5, "there are no character codes here", False)),
    ("X = \"hi\".", Left (1, 5, "there are no strings here; write a name between single quotes instead, as in 'two words'", False)),
    ("a --> {b}.", Left (1, 3, "expected an operator or the full stop, and found -->", False)),
    ("{}.", Left (1, 1, "there are no braces in this language", False)),
    ("x = 'abc", Left (1, 5, "this quote is never closed", True)),
    ("x = 'ab\nc'.", Left (1, 5, "a quoted name ends on its line; write \\n for a new line", False)),
    ("x = 'a\\q'.", Left (1, 7, "there is no such escape; \\\\ is a backslash", False)),
    ("x = '\\x110000\\'.", Left (1, 6, "there is no such escape; \\\\ is a backslash", False)),
    ("a. /* b.", Left (1, 4, "this comment is never closed", True))
  ]

-- | A text for the name of a check, in one line.
shownInput :: Text -> String
shownInput = Text.unpack . Text.replace "\n" "\\n" . Text.replace "\t" "\\t"
