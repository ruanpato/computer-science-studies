-- | The evaluator and the library against a reference written in Haskell: random programs, lists and
-- numbers, the same in every run.
module EvaluatorTests (evaluatorTests) where

import Check
import Data.IORef
import Data.List (sort)
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Ratio (denominator, numerator, (%))
import Data.Text (Text)
import Data.Text qualified as Text
import Generator
import Scheme.Datum
import Scheme.Interpreter
import Scheme.Printer
import Scheme.Types (toDatum, written)

evaluatorTests :: IO [Group]
evaluatorTests = do
  interpreter <- newInterpreter (const (pure ()))
  _ <- runText interpreter "test" "(define (natural n) (if (< n 0) #f n))" (const (pure ()))
  let gives = answer interpreter
      same text expected = pure $ \actual -> if actual == Right [expected] then Passed else Failed ["ran " ++ Text.unpack text, "expected " ++ Text.unpack expected, "but got  " ++ show actual]
      agrees text expected = same text expected <*> gives text
  pure
    [ Group
        "Evaluator against a reference in Haskell"
        [ forAll (Text.unpack . source) 3000 "a program with let, let*, lambda, if, and, or, cond and set! gives the value of the reference" (resize 5 (generateProgram everyName ["x", "y"])) $ \program ->
            let text = wrapped (source program)
             in agrees text (showInteger (reference initial program)),
          forAll (Text.unpack . source) 1000 "its core form gives the same value" (resize 5 (generateProgram (filter (`notElem` ["if", "let", "or", "cond"]) everyName) ["x", "y"])) $ \program -> do
            expanded <- expandText interpreter "test" (wrapped (source program))
            case expanded of
              Right [core] -> agrees (Text.pack (printDatum Write core)) (showInteger (reference initial program))
              _ -> pure (Failed ["no core form"]),
          forAll (printDatum Write) 2000 "a quoted datum is the value that it describes" generateDatum $ \datum -> do
            values <- newIORef []
            problem <- runText interpreter "test" (Text.pack (printDatum Write (list [symbol "quote", datum]))) (\value -> modifyIORef values (value :))
            result <- readIORef values
            pure $ case (problem, map toDatum result) of
              (Nothing, [value]) | value == datum -> Passed
              _ -> Failed ["got " ++ show (map written result)]
        ],
      Group
        "Library against Haskell"
        [ forAll show 500 "lists: length, reverse, append, map, filter, the folds, list-ref and list-sort" ((,) <$> integers <*> integers) $ \(xs, ys) ->
            let a = quoted xs
                b = quoted ys
                calls =
                  [ ("(length " <> a <> ")", showInteger (toInteger (length xs))),
                    ("(reverse " <> a <> ")", listText (reverse xs)),
                    ("(append " <> a <> " " <> b <> ")", listText (xs ++ ys)),
                    ("(map (lambda (n) (* n n)) " <> a <> ")", listText (map (^ (2 :: Int)) xs)),
                    ("(map - " <> a <> " " <> b <> ")", listText (zipWith (-) xs ys)),
                    ("(filter even? " <> a <> ")", listText (filter even xs)),
                    ("(fold-left - 0 " <> a <> ")", showInteger (foldl' (-) 0 xs)),
                    ("(fold-right - 0 " <> a <> ")", showInteger (foldr (-) 0 xs)),
                    ("(list-sort < " <> a <> ")", listText (sort xs)),
                    ("(map (lambda (i) (list-ref " <> a <> " i)) (iota " <> showInteger (toInteger (length xs)) <> "))", listText xs)
                  ]
             in together (map (uncurry agrees) calls),
          forAll show 1000 "integers: quotient, remainder, modulo, gcd and lcm" ((,) <$> large <*> large) $ \(a, b) ->
            if b == 0
              then pure Passed
              else
                together
                  [ agrees (call name a b) (showInteger (operation a b))
                  | (name, operation) <- [("quotient", quot), ("remainder", rem), ("modulo", mod), ("gcd", gcd), ("lcm", lcm)]
                  ],
          forAll show 1000 "fractions: the four operations and the comparisons" ((,) <$> fraction <*> fraction) $ \(a, b) ->
            together $
              [ agrees (callFraction name a b) (fractionText (operation a b))
              | (name, operation) <- [("+", (+)), ("-", (-)), ("*", (*))] ++ [("/", (/)) | b /= 0]
              ]
                ++ [ agrees (callFraction name a b) (if holds a b then "#t" else "#f")
                   | (name, holds) <- [("<", (<)), ("=", (==)), (">=", (>=))]
                   ],
          forAll show 500 "the square root of an exact square, and of a number next to it" large $ \n -> do
            exact <- agrees ("(sqrt " <> showInteger (n * n) <> ")") (showInteger (abs n))
            near <- agrees ("(exact? (sqrt " <> showInteger (n * n + 1) <> "))") (if n == 0 then "#t" else "#f")
            pure (firstFailure [exact, near])
        ]
    ]
  where
    integers = resize 12 (listOf (toInteger <$> choose (-50) 50))
    large = (\a b -> toInteger a * toInteger b) <$> choose (-10000000) 10000000 <*> choose (-10000000) 10000000
    fraction = (\a b -> toInteger a % toInteger b) <$> choose (-60) 60 <*> choose 1 12
    call name a b = "(" <> name <> " " <> showInteger a <> " " <> showInteger b <> ")"
    callFraction name a b = "(" <> name <> " " <> fractionText a <> " " <> fractionText b <> ")"
    quoted xs = "'" <> listText xs
    listText xs = "(" <> Text.unwords (map showInteger xs) <> ")"
    fractionText q
      | denominator q == 1 = showInteger (numerator q)
      | otherwise = showInteger (numerator q) <> "/" <> showInteger (denominator q)
    together outcomes = firstFailure <$> sequence outcomes
    firstFailure outcomes = case [failed | failed@(Failed _) <- outcomes] of
      failed : _ -> failed
      [] -> Passed

-- | The values that a text prints, or its error.
answer :: Interpreter -> Text -> IO (Either Text [Text])
answer interpreter text = do
  values <- newIORef []
  problem <- runText interpreter "test" text (\value -> modifyIORef values (written value :))
  maybe (Right . reverse <$> readIORef values) (pure . Left . problemMessage) problem

showInteger :: Integer -> Text
showInteger = Text.pack . show

-- Random programs -----------------------------------------------------------------------------------------

-- | A small language of integers. Few names are used, and some are those of keywords or of the variables that
-- the expander makes, so that they hide each other often.
data Program
  = Whole Integer
  | Name Text
  | Plus Program Program
  | Minus Program Program
  | IfLess Program Program Program Program
  | CondElse [(Program, Program)] Program
  | OrElse Program Program
  | AndThen Program Program
  | Let [(Text, Program)] Program
  | LetStar [(Text, Program)] Program
  | Apply [Text] Program [Program]
  | SetThen Text Program Program

everyName :: [Text]
everyName = ["x", "y", "value", "key", "if", "let", "or", "cond"]

-- | A program that makes variables with the first names and whose free names are the second ones. A form
-- comes only where its keyword is not hidden.
generateProgram :: [Text] -> [Text] -> Gen Program
generateProgram pool names = sized $ \size ->
  if size <= 0
    then leaf
    else
      frequency $
        (2, leaf)
          : concat
            [ [(3, resize (size - 1) (Plus <$> inner <*> inner)), (2, resize (size - 1) (Minus <$> inner <*> inner))],
              [(2, resize (size - 1) (IfLess <$> inner <*> inner <*> inner <*> inner)) | free "if"],
              [(1, resize (size - 1) (CondElse <$> resize 2 (listOf ((,) <$> inner <*> inner)) <*> inner)) | free "cond"],
              [(1, resize (size - 1) (OrElse <$> inner <*> inner)) | free "or"],
              [(1, resize (size - 1) (AndThen <$> inner <*> inner)) | free "and"],
              [(3, resize (size - 1) parallel) | free "let"],
              [(2, resize (size - 1) sequential) | free "let*"],
              [(2, resize (size - 1) application)],
              [(1, resize (size - 1) (SetThen <$> elementOf names <*> inner <*> inner))]
            ]
  where
    inner = generateProgram pool names
    free keyword = keyword `notElem` names
    leaf = oneOf [Whole . toInteger <$> choose (-9) 9, Name <$> elementOf names]
    newNames = do
      count <- choose 1 3
      start <- choose 0 (length pool - 1)
      pure (take count (drop start (cycle pool)))
    parallel = do
      bound <- newNames
      values <- mapM (const inner) bound
      Let (zip bound values) <$> generateProgram pool (bound ++ names)
    sequential = do
      bound <- newNames
      (bindings, visible) <- go names bound
      LetStar bindings <$> generateProgram pool visible
    go visible [] = pure ([], visible)
    go visible (name : rest) = do
      value <- generateProgram pool visible
      (bindings, final) <- go (name : visible) rest
      pure ((name, value) : bindings, final)
    application = do
      parameters <- newNames
      Apply parameters <$> generateProgram pool (parameters ++ names) <*> mapM (const inner) parameters

source :: Program -> Text
source program = case program of
  Whole n -> showInteger n
  Name name -> name
  Plus a b -> form ["+", source a, source b]
  Minus a b -> form ["-", source a, source b]
  IfLess a b c d -> form ["if", form ["<", source a, source b], source c, source d]
  CondElse clauses final ->
    form ("cond" : [form [form ["<", source test, "0"], source value] | (test, value) <- clauses] ++ [form ["else", source final]])
  OrElse a b -> form ["or", form ["natural", source a], source b]
  AndThen a b -> form ["and", source a, source b]
  Let bindings body -> form ["let", bindingList bindings, source body]
  LetStar bindings body -> form ["let*", bindingList bindings, source body]
  Apply parameters body arguments ->
    form (form ["lambda", form parameters, source body] : map source arguments)
  SetThen name value body -> form [form ["lambda", "ignored", source body], form ["set!", name, source value]]
  where
    form parts = "(" <> Text.unwords parts <> ")"
    bindingList bindings = form [form [name, source value] | (name, value) <- bindings]

-- | The two variables that a program starts with.
wrapped :: Text -> Text
wrapped text = "(let ((x 10) (y 20)) " <> text <> ")"

initial :: Map Text Integer
initial = Map.fromList [("x", 10), ("y", 20)]

-- | The value of a program, with the variables in a map: the store is passed along, because @set!@ changes
-- it for what runs later.
reference :: Map Text Integer -> Program -> Integer
reference environment program = fst (run (fmap fst start) (Map.fromList (map snd (Map.elems start))) program)
  where
    start = Map.fromList (zipWith (\cell (name, value) -> (name, (cell, (cell, value)))) [0 :: Int ..] (Map.toList environment))

type Store = Map Int Integer

run :: Map Text Int -> Store -> Program -> (Integer, Store)
run scope store program = case program of
  Whole n -> (n, store)
  Name name -> (store Map.! (scope Map.! name), store)
  Plus a b -> binary (+) a b
  Minus a b -> binary (-) a b
  IfLess a b c d ->
    let (x, store1) = run scope store a
        (y, store2) = run scope store1 b
     in run scope store2 (if x < y then c else d)
  CondElse [] final -> run scope store final
  CondElse ((test, value) : rest) final ->
    let (x, store1) = run scope store test
     in if x < 0 then run scope store1 value else run scope store1 (CondElse rest final)
  OrElse a b ->
    let (x, store1) = run scope store a
     in if x < 0 then run scope store1 b else (x, store1)
  AndThen a b -> run scope (snd (run scope store a)) b
  Let bindings body ->
    let (values, store1) = inOrder store (map snd bindings)
     in enter (zip (map fst bindings) values) store1 body
  LetStar [] body -> run scope store body
  LetStar ((name, value) : rest) body ->
    let (x, store1) = run scope store value
        (scope', store2) = bind [(name, x)] store1
     in run scope' store2 (LetStar rest body)
  Apply parameters body arguments ->
    let (values, store1) = inOrder store arguments
     in enter (zip parameters values) store1 body
  SetThen name value body ->
    let (x, store1) = run scope store value
     in run scope (Map.insert (scope Map.! name) x store1) body
  where
    binary operation a b =
      let (x, store1) = run scope store a
          (y, store2) = run scope store1 b
       in (operation x y, store2)
    inOrder current [] = ([], current)
    inOrder current (item : rest) =
      let (x, store1) = run scope current item
          (xs, store2) = inOrder store1 rest
       in (x : xs, store2)
    bind entries current =
      let first = Map.size current
          cells = [first ..]
       in ( foldl' (\names (cell, (name, _)) -> Map.insert name cell names) scope (zip cells entries),
            foldl' (\cellValues (cell, (_, value)) -> Map.insert cell value cellValues) current (zip cells entries)
          )
    enter entries current body = let (scope', store1) = bind entries current in run scope' store1 body
