-- | An interpreter that runs texts one after the other, keeps what they define and turns every error into a
-- 'Problem' with the line where it happened.
module Scheme.Interpreter
  ( Interpreter,
    newInterpreter,
    runText,
    Problem (..),
    describeProblem,
    expandText,
    userDefinitions,
    globalValue,
    globalNames,
  )
where

import Control.Exception (AsyncException (..), Handler (..), catches, throwIO)
import Control.Monad (forM_)
import Data.IORef
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Text (Text)
import Data.Text qualified as Text
import Scheme.Datum
import Scheme.Evaluator (evaluate)
import Scheme.Expander (expandTop, unexpand)
import Scheme.Prelude (preludeText)
import Scheme.Primitives (primitives, sameObject)
import Scheme.Reader
import Scheme.Types

data Interpreter = Interpreter
  { interpreterMachine :: Machine,
    -- | The lines of every text that ran, by the name of its source, to show the one with an error.
    interpreterSources :: IORef (Map Text [Text]),
    -- | Where the form that runs now starts.
    interpreterForm :: IORef Position,
    -- | The global values before any program ran.
    interpreterLibrary :: Map Name Value
  }

data Problem = Problem
  { problemPosition :: Maybe Position,
    problemMessage :: Text,
    -- | The text ended too early, and more text could complete it.
    problemIncomplete :: Bool
  }

-- | An interpreter with the library loaded, which writes what the programs print with the given action.
--
-- The library keeps its own global frame. The programs get another one, with a cell of their own for each
-- name, so a program that defines its own @reverse@ does not change the @map@ of the library.
newInterpreter :: (Text -> IO ()) -> IO Interpreter
newInterpreter output = do
  libraryGlobals <- mapM newIORef primitives >>= newIORef
  call <- newIORef noPosition
  let libraryMachine = Machine libraryGlobals output call
  forms <- either (failure . readErrorMessage) pure (readData "library/prelude.scm" preludeText)
  -- Without positions, an error inside the library is reported where the program called it.
  forM_ forms $ \form ->
    expandTop (withoutPositions form) >>= evaluate libraryMachine (Global libraryGlobals)
  library <- readIORef libraryGlobals >>= mapM readIORef
  globals <- mapM newIORef library >>= newIORef
  sources <- newIORef Map.empty
  form <- newIORef noPosition
  pure (Interpreter (Machine globals output call) sources form library)

-- | Reads a whole text and runs its forms in order, giving the value of each to the action. Nothing runs when
-- the text cannot be read. The first argument after the interpreter names the text in the messages.
runText :: Interpreter -> Text -> Text -> (Value -> IO ()) -> IO (Maybe Problem)
runText interpreter source text onValue = do
  remember interpreter source text
  case readData source text of
    Left (ReadError position message incomplete) -> pure (Just (Problem (Just position) message incomplete))
    Right forms -> do
      outcome <- guarded interpreter (mapM_ run forms)
      pure (either Just (const Nothing) outcome)
  where
    machine = interpreterMachine interpreter
    run form = do
      writeIORef (interpreterForm interpreter) (datumPosition form)
      writeIORef (machineCall machine) (datumPosition form)
      expandTop form >>= evaluate machine (Global (machineGlobals machine)) >>= onValue

remember :: Interpreter -> Text -> Text -> IO ()
remember interpreter source text =
  modifyIORef' (interpreterSources interpreter) (Map.insert source (Text.lines (Text.replace "\r\n" "\n" text)))

-- | Turns the errors of a program into a 'Problem'. A recursion that is too deep, a program that needs too
-- much memory and an interruption stop the program and not the interpreter;
-- they can happen at any call, so they are reported at the form that was running.
guarded :: Interpreter -> IO a -> IO (Either Problem a)
guarded interpreter action =
  (Right <$> action)
    `catches` [ Handler $ \(SchemeError position message) -> problem machineCall' position message,
                Handler $ \case
                  StackOverflow -> problem interpreterForm Nothing "the recursion is too deep: too many calls wait for another to end"
                  HeapOverflow -> problem interpreterForm Nothing "the program needs too much memory"
                  UserInterrupt -> problem interpreterForm Nothing "interrupted"
                  other -> throwIO other
              ]
  where
    machineCall' = machineCall . interpreterMachine
    problem fallback position message = do
      place <- maybe (readIORef (fallback interpreter)) pure position
      pure (Left (Problem (if place == noPosition then Nothing else Just place) message False))

-- | The message of a problem, with the line where it happened and a mark under the place.
describeProblem :: Interpreter -> Problem -> IO Text
describeProblem interpreter (Problem position message _) = do
  sources <- readIORef (interpreterSources interpreter)
  pure $ case position of
    Nothing -> "error: " <> message
    Just (Position source line column) ->
      Text.intercalate "\n" $
        ["error: " <> message, "  at " <> source <> ", line " <> shown line <> ", column " <> shown column]
          ++ case drop (line - 1) (Map.findWithDefault [] source sources) of
            found : _ -> ["    " <> Text.map blank found, "    " <> Text.replicate (column - 1) " " <> "^"]
            [] -> []
  where
    shown = Text.pack . show
    -- A tab takes one column here, so that the mark is under its place.
    blank '\t' = ' '
    blank c = c

-- | The core form of each form of a text, without running it.
expandText :: Interpreter -> Text -> Text -> IO (Either Problem [Datum])
expandText interpreter source text = do
  remember interpreter source text
  case readData source text of
    Left (ReadError position message incomplete) -> pure (Left (Problem (Just position) message incomplete))
    Right forms -> guarded interpreter (mapM (fmap unexpand . expandTop) forms)

-- | The global names that the programs defined or gave another value, with their values.
userDefinitions :: Interpreter -> IO [(Name, Value)]
userDefinitions interpreter = do
  values <- readIORef (machineGlobals (interpreterMachine interpreter)) >>= mapM readIORef
  pure (Map.toList (Map.differenceWith changed values (interpreterLibrary interpreter)))
  where
    changed new old = if sameObject new old then Nothing else Just new

globalValue :: Interpreter -> Name -> IO (Maybe Value)
globalValue interpreter name = do
  frame <- readIORef (machineGlobals (interpreterMachine interpreter))
  traverse readIORef (Map.lookup name frame)

globalNames :: Interpreter -> IO [Name]
globalNames interpreter = Map.keys <$> readIORef (machineGlobals (interpreterMachine interpreter))
