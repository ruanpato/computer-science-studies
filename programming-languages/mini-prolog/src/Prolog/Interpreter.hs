-- | A program in memory, the texts that it came from, and queries with a limit of steps.
module Prolog.Interpreter
  ( Interpreter,
    newInterpreter,
    Loaded (..),
    loadText,
    addClauses,
    Query (..),
    readQuery,
    startQuery,
    describeProblem,
    describeWarnings,
    interpreterDatabase,
    defaultLimit,
    limitProblem,
    countText,
  )
where

import Data.IORef
import Data.Map.Strict (Map)
import Data.Map.Strict qualified as Map
import Data.Text (Text)
import Data.Text qualified as Text
import Prolog.Builtins (builtins)
import Prolog.Library (libraryText)
import Prolog.Machine
import Prolog.Printer
import Prolog.Problem
import Prolog.Program
import Prolog.Reader
import Prolog.Term

data Interpreter = Interpreter
  { interpreterProgram :: IORef Database,
    -- | The lines of every text that was read, by its name, to show the one with a problem.
    interpreterSources :: IORef (Map Text [Text])
  }

newInterpreter :: IO Interpreter
newInterpreter = case addText (const False) "library/lists.pl" libraryText emptyDatabase of
  Left problem -> fail ("the library is wrong: " ++ show problem)
  Right (database, _) -> Interpreter <$> newIORef (withLibrary database) <*> newIORef Map.empty

interpreterDatabase :: Interpreter -> IO Database
interpreterDatabase = readIORef . interpreterProgram

-- | The predicates that belong to the language.
reserved :: Indicator -> Bool
reserved name = name `Map.member` builtins || name `elem` controlConstructs

-- | How many clauses came, and the variables that look like a mistake.
data Loaded = Loaded Int [(Position, Text)]

-- | Reads a program. The clauses that a text with the same name gave before are forgotten first, so a file can be
-- changed and loaded again. When the text has a problem, the program in memory stays as it was.
loadText :: Interpreter -> Text -> Text -> IO (Either Problem Loaded)
loadText interpreter source text = do
  remember interpreter source text
  before <- forgetText source <$> interpreterDatabase interpreter
  insertText interpreter source text before

-- | Reads clauses and adds them to the program.
addClauses :: Interpreter -> Text -> Text -> IO (Either Problem Loaded)
addClauses interpreter source text = do
  remember interpreter source text
  interpreterDatabase interpreter >>= insertText interpreter source text

insertText :: Interpreter -> Text -> Text -> Database -> IO (Either Problem Loaded)
insertText interpreter source text before = case addText reserved source text before of
  Left problem -> pure (Left problem)
  Right (database, sentences) -> do
    writeIORef (interpreterProgram interpreter) database
    pure (Right (Loaded (length sentences) [(sentencePosition s, variableName v) | s <- sentences, v <- sentenceSingletons s]))

remember :: Interpreter -> Text -> Text -> IO ()
remember interpreter source text =
  modifyIORef' (interpreterSources interpreter) (Map.insert source (Text.lines (Text.replace "\r\n" "\n" text)))

-- Queries --------------------------------------------------------------------------------------------------

data Query = Query
  { queryGoals :: Term,
    queryVariables :: [Variable],
    querySize :: Int
  }

-- | Reads a query, with or without the @?-@ before it.
readQuery :: Interpreter -> Text -> Text -> IO (Either Problem Query)
readQuery interpreter source text = do
  remember interpreter source text
  pure $ do
    sentence <- readSentence source text
    let query goals = Query goals (sentenceVariables sentence) (sentenceSize sentence)
    case sentenceTerm sentence of
      Compound "?-" [goals] -> Right (query goals)
      Compound ":-" _ -> Left (problemAt (sentencePosition sentence) "this is a clause and not a query; ,add puts a clause in the program")
      goals -> Right (query goals)

-- | The search for the solutions of a query in the program of now.
startQuery :: Interpreter -> Tracing -> Query -> IO Search
startQuery interpreter tracing query = do
  database <- interpreterDatabase interpreter
  pure (search tracing database (querySize query) (queryGoals query))

-- | How many steps a query can take from one solution to the next.
defaultLimit :: Int
defaultLimit = 1_000_000

-- | The problem of a query that takes too many steps, with the goals that it got to.
limitProblem :: Int -> Visit -> Problem
limitProblem limit visit =
  Problem
    ("stopped after " <> countText limit <> " steps without an answer; the rules may go round in a circle")
    ["the next goals were " <> Text.intercalate ", " (map (shortTerm turnName) next <> ["..." | not (null others)])]
    Nothing
    False
  where
    (next, others) = splitAt 3 (visitGoals visit)

countText :: Int -> Text
countText = Text.pack . reverse . grouped . reverse . show
  where
    grouped digits = case splitAt 3 digits of
      (three, rest@(_ : _)) -> three ++ "," ++ grouped rest
      (three, []) -> three

-- Messages -------------------------------------------------------------------------------------------------

-- | The message of a problem and where it is. A problem in the text has a mark under the place, and one that happened
-- while a goal ran has the clause of the goal.
describeProblem :: Interpreter -> Problem -> IO Text
describeProblem interpreter (Problem message details position _) = do
  sources <- readIORef (interpreterSources interpreter)
  pure (Text.intercalate "\n" (("error: " <> message) : map ("  " <>) details ++ maybe [] (place sources) position))
  where
    place sources (Position source line column)
      | null details =
          ("  at " <> source <> ", line " <> shown line <> ", column " <> shown column)
            : case drop (line - 1) (Map.findWithDefault [] source sources) of
              found : _ -> ["    " <> Text.map blank found, "    " <> Text.replicate (column - 1) " " <> "^"]
              [] -> []
      | otherwise = ["  of the clause at " <> source <> ", line " <> shown line]
    shown = Text.pack . show
    -- A tab takes one column here, so that the mark is under its place.
    blank '\t' = ' '
    blank c = c

describeWarnings :: [(Position, Text)] -> [Text]
describeWarnings warnings =
  [ "warning: " <> name <> " is only once in the clause at " <> source <> ", line " <> Text.pack (show line) <> "; a _ before the name says that this is on purpose"
  | (Position source line _, name) <- warnings
  ]
