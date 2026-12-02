-- | The procedures written in Haskell: arithmetic, predicates, pairs, characters, strings and output. The
-- rest of the library is in Scheme, in @library\/prelude.scm@.
module Scheme.Primitives
  ( primitives,
    primitive,
    sameObject,
  )
where

import Control.Exception (throwIO)
import Control.Monad (foldM)
import Data.Char (chr, isAlpha, isDigit, isSpace, ord, toLower, toUpper)
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Maybe (isJust, isNothing)
import Data.Ratio (denominator, numerator)
import Data.Text (Text)
import Data.Text qualified as Text
import Scheme.Datum
import Scheme.Evaluator (apply)
import Scheme.Number
import Scheme.Types
import System.Exit (ExitCode (..))

primitives :: Map Name Value
primitives =
  Map.fromList
    [ (name, value)
    | value@(Primitive name _ _) <- concat [arithmetic, numbers, predicates, pairs, characters, strings, control]
    ]

-- | A primitive that is known to exist, for the code that the expander writes.
primitive :: Name -> Value
primitive name = Map.findWithDefault Unspecified name primitives

type Procedure = [Value] -> IO Value

fixed :: Int -> Name -> Procedure -> Value
fixed count name run = Primitive name (Arity count (Just count)) (const run)

between :: Int -> Int -> Name -> Procedure -> Value
between least most name run = Primitive name (Arity least (Just most)) (const run)

atLeast :: Int -> Name -> Procedure -> Value
atLeast least name run = Primitive name (Arity least Nothing) (const run)

-- Arguments -----------------------------------------------------------------------------------------------

mistaken :: Name -> Text -> Value -> IO a
mistaken name expected value = failure (name <> ": expected " <> expected <> ", got " <> shortened value)

numberOf :: Name -> Value -> IO Number
numberOf _ (Constant (Number n)) = pure n
numberOf name value = mistaken name "a number" value

-- | The value of an integer, which may be written as 4 or as 4.0.
integerOf :: Name -> Value -> IO Integer
integerOf name value = do
  n <- numberOf name value
  maybe (mistaken name "an integer" value) pure (integerPart n)

-- | An exact integer from 0 up to a limit, for a position or a length.
indexOf :: Name -> Int -> Value -> IO Int
indexOf name limit value = case value of
  Constant (Number (Integer n))
    | n >= 0 && n <= toInteger limit -> pure (fromInteger n)
    | otherwise -> mistaken name ("an integer from 0 to " <> Text.pack (show limit)) value
  _ -> mistaken name "an exact integer" value

stringOf :: Name -> Value -> IO Text
stringOf _ (Constant (String text)) = pure text
stringOf name value = mistaken name "a string" value

characterOf :: Name -> Value -> IO Char
characterOf _ (Constant (Character c)) = pure c
characterOf name value = mistaken name "a character" value

symbolOf :: Name -> Value -> IO Name
symbolOf _ (Constant (Symbol text)) = pure text
symbolOf name value = mistaken name "a symbol" value

listOf :: Name -> Value -> IO [Value]
listOf name value = maybe (mistaken name "a list" value) pure (toList value)

-- Numbers -------------------------------------------------------------------------------------------------

arithmetic :: [Value]
arithmetic =
  [ atLeast 0 "+" (folded "+" add (Integer 0)),
    atLeast 0 "*" (folded "*" multiply (Integer 1)),
    atLeast 1 "-" $ \arguments -> do
      values <- mapM (numberOf "-") arguments
      pure . number $ case values of
        [n] -> negated n
        _ -> foldl1 subtract' values,
    atLeast 1 "/" $ \arguments -> do
      values <- mapM (numberOf "/") arguments
      number <$> case values of
        [n] -> quotientOf (Integer 1) n
        first : rest -> foldM quotientOf first rest
        [] -> pure (Integer 1),
    comparison "=" (== EQ),
    comparison "<" (== LT),
    comparison ">" (== GT),
    comparison "<=" (/= GT),
    comparison ">=" (/= LT)
  ]
  where
    folded name operation start arguments = do
      values <- mapM (numberOf name) arguments
      pure (number (foldl' operation start values))
    quotientOf a b = maybe (failure "/: division by zero") pure (divide a b)

negated :: Number -> Number
negated = multiply (Integer (-1))

comparison :: Name -> (Ordering -> Bool) -> Value
comparison name holds = atLeast 1 name $ \arguments -> do
  values <- mapM (numberOf name) arguments
  pure (boolean (and (zipWith (\a b -> maybe False holds (compareNumbers a b)) values (drop 1 values))))

numbers :: [Value]
numbers =
  [ division "quotient" quot,
    division "remainder" rem,
    division "modulo" mod,
    onNumber "abs" $ \n -> if compareNumbers n (Integer 0) == Just LT then negated n else n,
    extreme "max" GT,
    extreme "min" LT,
    integers "gcd" gcd 0,
    integers "lcm" lcm 1,
    rounding "floor" floor,
    rounding "ceiling" ceiling,
    rounding "truncate" truncate,
    rounding "round" round,
    onRational "numerator" numerator,
    onRational "denominator" denominator,
    fixed 2 "expt" $ \arguments -> do
      values <- mapM (numberOf "expt") arguments
      case values of
        [Integer 0, n] | compareNumbers n (Integer 0) == Just LT -> failure "expt: division by zero"
        [base, n] -> maybe (failure "expt: the result is not a real number") (pure . number) (power base n)
        _ -> pure Unspecified,
    fixed 1 "sqrt" $ withOne $ \value -> do
      n <- numberOf "sqrt" value
      maybe (failure ("sqrt: the root of " <> shortened value <> " is not a real number")) (pure . number) (squareRoot n),
    onReal "exp" exp,
    onReal "sin" sin,
    onReal "cos" cos,
    onReal "tan" tan,
    onReal "atan" atan,
    fixed 1 "log" $ withOne $ \value -> do
      n <- numberOf "log" value
      case compareNumbers n (Integer 0) of
        Just LT -> failure ("log: the logarithm of " <> shortened value <> " is not a real number")
        Just EQ | isExact n -> failure "log: the logarithm of 0 is not a number"
        _ -> pure (number (Real (log (toReal n)))),
    onNumber "inexact" (Real . toReal),
    fixed 1 "exact" $ withOne $ \value -> do
      n <- numberOf "exact" value
      maybe (mistaken "exact" "a finite number" value) (pure . number) (toExact n),
    between 1 2 "number->string" $ \arguments -> do
      let (value, base) = withBase arguments
      n <- numberOf "number->string" value
      string . (`formatNumber` n) <$> baseOf "number->string" base,
    between 1 2 "string->number" $ \arguments -> do
      let (value, base) = withBase arguments
      text <- stringOf "string->number" value
      maybe (boolean False) number . (`parseNumber` text) <$> baseOf "string->number" base
  ]
  where
    onNumber name f = fixed 1 name (withOne (fmap (number . f) . numberOf name))
    onReal name f = onNumber name (Real . f . toReal)
    rounding name f = onNumber name (roundWith f)
    onRational name part = fixed 1 name $ withOne $ \value -> do
      n <- numberOf name value
      case toRatio n of
        Just q | isExact n -> pure (number (Integer (part q)))
        Just q -> pure (number (Real (fromInteger (part q))))
        Nothing -> mistaken name "a fraction or an integer" value
    division name operation = fixed 2 name $ \arguments -> do
      values <- mapM (integerOf name) arguments
      exact <- and <$> mapM (fmap isExact . numberOf name) arguments
      case values of
        [_, 0] -> failure (name <> ": division by zero")
        [a, b] -> pure (number (if exact then Integer (operation a b) else Real (fromInteger (operation a b))))
        _ -> pure Unspecified
    integers name operation start = atLeast 0 name $ \arguments -> do
      values <- mapM (integerOf name) arguments
      exact <- and <$> mapM (fmap isExact . numberOf name) arguments
      let result = foldl' operation start values
      pure (number (if exact then Integer result else Real (fromInteger result)))
    -- One inexact argument makes the result inexact, also when another argument wins.
    extreme name wanted = atLeast 1 name $ \arguments -> do
      values <- mapM (numberOf name) arguments
      let pick a b = case compareNumbers a b of
            Nothing -> Real (0 / 0)
            Just order -> if order == wanted then a else b
          result = foldl1 pick values
      pure (number (if all isExact values then result else Real (toReal result)))

withBase :: [Value] -> (Value, Value)
withBase (value : base : _) = (value, base)
withBase [value] = (value, number (Integer 10))
withBase [] = (Unspecified, Unspecified)

baseOf :: Name -> Value -> IO Integer
baseOf name value = case value of
  Constant (Number (Integer n)) | n >= 2 && n <= 16 -> pure n
  _ -> mistaken name "a base from 2 to 16" value

withOne :: (Value -> IO Value) -> Procedure
withOne run [value] = run value
withOne _ _ = pure Unspecified

-- Predicates ----------------------------------------------------------------------------------------------

predicates :: [Value]
predicates =
  [ onNumbers "number?" (const True),
    onNumbers "real?" (const True),
    onNumbers "rational?" isRational,
    onNumbers "integer?" isInteger,
    numeric "exact?" isExact,
    numeric "inexact?" (not . isExact),
    numeric "nan?" (\n -> isNothing (compareNumbers n n)),
    test "boolean?" $ \case
      Constant (Boolean _) -> True
      _ -> False,
    test "symbol?" $ \case
      Constant (Symbol _) -> True
      _ -> False,
    test "string?" $ \case
      Constant (String _) -> True
      _ -> False,
    test "char?" $ \case
      Constant (Character _) -> True
      _ -> False,
    test "null?" $ \case
      Empty -> True
      _ -> False,
    test "pair?" $ \case
      Pair {} -> True
      _ -> False,
    test "list?" (isJust . toList),
    test "procedure?" $ \case
      Closure {} -> True
      Primitive {} -> True
      _ -> False,
    test "not" (not . isTrue),
    equivalence "eq?" sameObject,
    equivalence "eqv?" sameObject,
    equivalence "equal?" sameContent
  ]
  where
    test name holds = fixed 1 name (withOne (pure . boolean . holds))
    onNumbers name holds = test name $ \case
      Constant (Number n) -> holds n
      _ -> False
    numeric name holds = fixed 1 name (withOne (fmap (boolean . holds) . numberOf name))
    equivalence name same = fixed 2 name $ \case
      [a, b] -> pure (boolean (same a b))
      _ -> pure Unspecified

-- | The same object. Pairs and closures are compared by identity; everything else never changes and is
-- compared by what it is, so two strings with the same characters are the same.
sameObject :: Value -> Value -> Bool
sameObject (Constant (Number a)) (Constant (Number b)) = sameNumber a b
sameObject (Constant a) (Constant b) = a == b
sameObject Empty Empty = True
sameObject (Pair a _ _) (Pair b _ _) = a == b
sameObject (Closure a _ _) (Closure b _ _) = a == b
sameObject (Primitive a _ _) (Primitive b _ _) = a == b
sameObject Unspecified Unspecified = True
sameObject _ _ = False

-- | The same shape with the same objects in it.
sameContent :: Value -> Value -> Bool
sameContent (Pair a first rest) (Pair b first' rest') =
  a == b || (sameContent first first' && sameContent rest rest')
sameContent a b = sameObject a b

-- Pairs ---------------------------------------------------------------------------------------------------

pairs :: [Value]
pairs =
  [ fixed 2 "cons" $ \case
      [first, rest] -> cons first rest
      _ -> pure Unspecified,
    fixed 1 "car" $ withOne $ \value -> case value of
      Pair _ first _ -> pure first
      _ -> mistaken "car" "a pair" value,
    fixed 1 "cdr" $ withOne $ \value -> case value of
      Pair _ _ rest -> pure rest
      _ -> mistaken "cdr" "a pair" value,
    atLeast 0 "list" fromList,
    fixed 1 "length" (withOne (fmap (number . Integer . toInteger . length) . listOf "length")),
    fixed 1 "reverse" $ withOne $ \value -> do
      items <- listOf "reverse" value
      foldM (flip cons) Empty items,
    atLeast 0 "append" $ \arguments -> case reverse arguments of
      [] -> pure Empty
      final : others -> foldM (\end value -> listOf "append" value >>= appendTo end) final others,
    member "memq",
    member "memv",
    Primitive "apply" (Arity 2 Nothing) $ \machine arguments ->
      case (arguments, reverse arguments) of
        (procedure : _, final : others) -> do
          items <- listOf "apply" final
          apply machine procedure (drop 1 (reverse others) ++ items)
        _ -> pure Unspecified
  ]
  where
    member name = fixed 2 name $ \case
      [item, items] -> listOf name items >> pure (tailFrom item items)
      _ -> pure Unspecified
    tailFrom item items = case items of
      Pair _ first rest
        | sameObject item first -> items
        | otherwise -> tailFrom item rest
      _ -> boolean False

-- Characters and strings ----------------------------------------------------------------------------------

characters :: [Value]
characters =
  [ fixed 1 "char->integer" (withOne (fmap (number . Integer . toInteger . ord) . characterOf "char->integer")),
    fixed 1 "integer->char" $ withOne $ \value -> case value of
      Constant (Number (Integer n))
        | (n >= 0 && n < 0xD800) || (n > 0xDFFF && n <= 0x10FFFF) -> pure (Constant (Character (chr (fromInteger n))))
      _ -> mistaken "integer->char" "the code of a character" value,
    mapped "char-upcase" toUpper,
    mapped "char-downcase" toLower,
    asks "char-alphabetic?" isAlpha,
    asks "char-numeric?" isDigit,
    asks "char-whitespace?" isSpace,
    ordered "char=?" characterOf (==),
    ordered "char<?" characterOf (<)
  ]
  where
    mapped name f = fixed 1 name (withOne (fmap (Constant . Character . f) . characterOf name))
    asks name holds = fixed 1 name (withOne (fmap (boolean . holds) . characterOf name))

ordered :: Name -> (Name -> Value -> IO a) -> (a -> a -> Bool) -> Value
ordered name convert holds = atLeast 1 name $ \arguments -> do
  values <- mapM (convert name) arguments
  pure (boolean (and (zipWith holds values (drop 1 values))))

strings :: [Value]
strings =
  [ fixed 1 "string-length" (withOne (fmap (number . Integer . toInteger . Text.length) . stringOf "string-length")),
    fixed 2 "string-ref" $ \case
      [value, position] -> do
        text <- stringOf "string-ref" value
        if Text.null text
          then failure "string-ref: the string is empty"
          else Constant . Character . Text.index text <$> indexOf "string-ref" (Text.length text - 1) position
      _ -> pure Unspecified,
    fixed 3 "substring" $ \case
      [value, start, end] -> do
        text <- stringOf "substring" value
        from <- indexOf "substring" (Text.length text) start
        to <- indexOf "substring" (Text.length text) end
        if from > to
          then failure "substring: the end comes before the start"
          else pure (string (Text.take (to - from) (Text.drop from text)))
      _ -> pure Unspecified,
    atLeast 0 "string-append" (fmap (string . Text.concat) . mapM (stringOf "string-append")),
    atLeast 0 "string" (fmap (string . Text.pack) . mapM (characterOf "string")),
    converted "string-upcase" (string . Text.toUpper),
    converted "string-downcase" (string . Text.toLower),
    converted "string->symbol" (Constant . Symbol),
    fixed 1 "symbol->string" (withOne (fmap string . symbolOf "symbol->string")),
    fixed 1 "string->list" $ withOne $ \value -> do
      text <- stringOf "string->list" value
      fromList (map (Constant . Character) (Text.unpack text)),
    fixed 1 "list->string" $ withOne $ \value -> do
      items <- listOf "list->string" value
      string . Text.pack <$> mapM (characterOf "list->string") items,
    ordered "string=?" stringOf (==),
    ordered "string<?" stringOf (<)
  ]
  where
    converted name f = fixed 1 name (withOne (fmap f . stringOf name))

-- Output and control --------------------------------------------------------------------------------------

control :: [Value]
control =
  [ printing "display" displayed,
    printing "write" written,
    Primitive "newline" (Arity 0 (Just 0)) $ \machine _ -> do
      machineOutput machine "\n"
      pure Unspecified,
    atLeast 1 "error" $ \case
      message : irritants ->
        failure (Text.unwords (textOf message : map shortened irritants))
      [] -> pure Unspecified,
    between 0 1 "exit" $ \arguments ->
      throwIO . ExitRequest =<< case arguments of
        [] -> pure ExitSuccess
        [Constant (Boolean True)] -> pure ExitSuccess
        [Constant (Boolean False)] -> pure (ExitFailure 1)
        [value] -> do
          code <- indexOf "exit" 255 value
          pure (if code == 0 then ExitSuccess else ExitFailure code)
        _ -> pure ExitSuccess
  ]
  where
    printing name text = Primitive name (Arity 1 (Just 1)) $ \machine arguments -> do
      mapM_ (machineOutput machine . text) arguments
      pure Unspecified
    textOf (Constant (String text)) = text
    textOf value = shortened value
