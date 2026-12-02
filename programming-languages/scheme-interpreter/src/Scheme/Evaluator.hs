-- | Runs expressions. The evaluator is a plain recursive function, and a call in tail position is the last
-- thing that it does: the Haskell call that evaluates the body of a procedure replaces the one that
-- evaluated the call, so a loop written as a recursive procedure needs no more stack as it goes.
module Scheme.Evaluator
  ( evaluate,
    apply,
  )
where

import Control.Monad (unless, zipWithM)
import Data.IORef
import Data.List (sortOn)
import Data.Map.Strict qualified as Map
import Data.Maybe (fromMaybe)
import Data.Text (Text)
import Data.Text qualified as Text
import Data.Unique (newUnique)
import Scheme.Datum
import Scheme.Types

evaluate :: Machine -> Environment -> Expression -> IO Value
evaluate machine environment expression = case expression of
  Literal value -> pure value
  Variable position name -> do
    value <- findCell position name environment >>= readIORef
    case value of
      Unassigned -> failAt position (name <> " is used before its definition runs")
      _ -> pure value
  Assign position name expression' -> do
    value <- evaluate machine environment expression'
    cell <- findCell position name environment
    old <- readIORef cell
    case old of
      Unassigned -> failAt position (name <> " is assigned before its definition runs")
      _ -> writeIORef cell $! value
    pure Unspecified
  Define name expression' -> do
    value <- evaluate machine environment expression'
    define environment name $! value
    pure Unspecified
  If test consequent alternative -> do
    value <- evaluate machine environment test
    evaluate machine environment (if isTrue value then consequent else alternative)
  Function lambda -> do
    identity <- newUnique
    pure (Closure identity lambda environment)
  Sequence expressions -> inSequence expressions
  Call position operator operands -> do
    procedure <- evaluate machine environment operator
    arguments <- mapM (evaluate machine environment) operands
    unless (position == noPosition) (writeIORef (machineCall machine) position)
    apply machine procedure arguments
  where
    inSequence [] = pure Unspecified
    inSequence [final] = evaluate machine environment final
    inSequence (first : rest) = evaluate machine environment first >> inSequence rest

-- | Calls a procedure. The body of a closure runs in the environment where the closure was made, with a new
-- frame for the parameters: the environment of the caller is not even known here.
apply :: Machine -> Value -> [Value] -> IO Value
apply machine procedure arguments = case procedure of
  Closure _ lambda environment -> do
    parameters <- bind lambda arguments
    let Body definitions expression = lambdaBody lambda
        inside = Local parameters environment
    if null definitions
      then evaluate machine inside expression
      else do
        cells <- mapM (const (newIORef Unassigned)) definitions
        evaluate machine (Local (Map.fromList (zip definitions cells)) inside) expression
  Primitive name arity run
    | arity `accepts` length arguments -> run machine arguments
    | otherwise -> wrongCount name arity (length arguments)
  _ -> failure (shortened procedure <> " is not a procedure, so it cannot be called")

-- | The frame of a call: a new cell for each parameter.
bind :: Lambda -> [Value] -> IO Frame
bind lambda arguments
  | not (arity `accepts` length arguments) =
      wrongCount (fromMaybe "the procedure" (lambdaName lambda)) arity (length arguments)
  | otherwise = do
      let (positional, extra) = splitAt required arguments
      cells <- zipWithM cellFor (lambdaParameters lambda) positional
      rest <- case lambdaRest lambda of
        Nothing -> pure []
        Just name -> do
          value <- fromList extra
          (: []) <$> cellFor name value
      pure (Map.fromList (rest ++ cells))
  where
    required = length (lambdaParameters lambda)
    arity = Arity required (maybe (Just required) (const Nothing) (lambdaRest lambda))
    cellFor name value = (,) name <$> (newIORef $! value)

accepts :: Arity -> Int -> Bool
accepts (Arity least most) count = count >= least && maybe True (count <=) most

wrongCount :: Name -> Arity -> Int -> IO a
wrongCount name (Arity least most) count =
  failure (name <> ": expected " <> expected <> ", got " <> shown count)
  where
    expected = case most of
      Nothing -> "at least " <> arguments least
      Just limit
        | limit == least -> arguments least
        | otherwise -> shown least <> " or " <> arguments limit
    arguments 1 = "1 argument"
    arguments n = shown n <> " arguments"
    shown = Text.pack . show

-- | Adds a name to the innermost frame, or gives it a new value when it is already there. The frame of a
-- body has a cell for each of its definitions from the start.
define :: Environment -> Name -> Value -> IO ()
define (Local frame _) name value = mapM_ (`writeIORef` value) (Map.lookup name frame)
define (Global globals) name value = do
  frame <- readIORef globals
  case Map.lookup name frame of
    Just cell -> writeIORef cell value
    Nothing -> do
      cell <- newIORef value
      writeIORef globals (Map.insert name cell frame)

-- | The cell of a name, in the innermost frame that has it.
findCell :: Position -> Name -> Environment -> IO (IORef Value)
findCell position name start = go start
  where
    go (Local frame outer) = maybe (go outer) pure (Map.lookup name frame)
    go (Global globals) = do
      frame <- readIORef globals
      maybe unbound pure (Map.lookup name frame)
    unbound = do
      names <- visibleNames start
      failAt position (name <> " is not defined" <> maybe "" (\near -> "; did you mean " <> near <> "?") (closest name names))

visibleNames :: Environment -> IO [Name]
visibleNames (Local frame outer) = (Map.keys frame ++) <$> visibleNames outer
visibleNames (Global globals) = Map.keys <$> readIORef globals

-- | The name that takes the fewest changes of one character to get, when those are few for its length.
closest :: Name -> [Name] -> Maybe Name
closest name candidates = case sortOn fst [(distance name other, other) | other <- candidates, near other] of
  (changes, other) : _ | changes <= limit -> Just other
  _ -> Nothing
  where
    limit = if Text.length name <= 3 then 1 else 2
    near other = abs (Text.length other - Text.length name) <= limit && Text.length other > 1

-- | The edit distance, where swapping two neighbours counts as two changes.
distance :: Text -> Text -> Int
distance from to = last (Text.foldl' row [0 .. Text.length to] from)
  where
    row previous c = scanl step (head' previous + 1) (zip3 (Text.unpack to) previous (drop 1 previous))
      where
        step left (d, diagonal, above) = minimum [left + 1, above + 1, if c == d then diagonal else diagonal + 1]
    head' (first : _) = first
    head' [] = 0
