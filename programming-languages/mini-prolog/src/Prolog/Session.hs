-- | A session that takes one line at a time: the same one for a person at the terminal, for a file piped in
-- and for a recorded transcript. It waits for the full stop of a query, shows one solution, and looks for the next
-- one only when the answer is a @;@.
module Prolog.Session
  ( Session,
    Tone (..),
    newSession,
    sessionInterpreter,
    Reply (..),
    submit,
    abandon,
    finish,
    loadFile,
    mainPrompt,
    morePrompt,
  )
where

import Control.Exception (AsyncException (..), catch, throwIO)
import Control.Monad (forM_, unless, when)
import Data.IORef
import Data.List (nub)
import Data.Maybe (fromMaybe)
import Data.Text (Text)
import Data.Text qualified as Text
import Prolog.Answer (answerText)
import Prolog.Interpreter
import Prolog.Machine
import Prolog.Printer
import Prolog.Problem
import Prolog.Program
import Prolog.Source (readSource)
import Prolog.Term
import Prolog.Tree
import Text.Read (readMaybe)

-- | What a text of the session is, so that the terminal can colour it.
data Tone = Plain | Prompt | Result | Bad | Remark
  deriving (Eq, Show)

data Session = Session
  { sessionInterpreter :: Interpreter,
    sessionState :: IORef State,
    -- | How many inputs there were, to name them in the messages.
    sessionInputs :: IORef Int,
    sessionLimit :: IORef Int,
    -- | Whether the program left the cursor in the middle of a line.
    sessionMidLine :: IORef Bool,
    sessionWrite :: Tone -> Text -> IO ()
  }

data State
  = Idle
  | -- | The lines of an input that is not complete yet, the last one first, and the problem if nothing else comes.
    Pending [Text] Problem
  | -- | A solution was shown, and this is the rest of the search.
    Choosing Query Search

-- | What the session does after a line.
data Reply
  = Ready
  | NeedsMore
  | -- | It wants a @;@ for the next solution, or anything else to stop.
    MoreSolutions
  | Finished
  deriving (Eq, Show)

mainPrompt, morePrompt :: Text
mainPrompt = "?- "
morePrompt = "|  "

newSession :: (Tone -> Text -> IO ()) -> IO Session
newSession write = do
  interpreter <- newInterpreter
  Session interpreter <$> newIORef Idle <*> newIORef 0 <*> newIORef defaultLimit <*> newIORef False <*> pure write

-- | Writes whole lines, after ending the one that the program left open.
say :: Session -> Tone -> Text -> IO ()
say session tone text = do
  freshLine session
  sessionWrite session tone text
  sessionWrite session Plain "\n"

freshLine :: Session -> IO ()
freshLine session = do
  middle <- readIORef (sessionMidLine session)
  when middle (sessionWrite session Plain "\n")
  writeIORef (sessionMidLine session) False

-- | Takes a line: a choice after a solution, or part of a query or of a command.
submit :: Session -> Text -> IO Reply
submit session line =
  readIORef (sessionState session) >>= \case
    Choosing query more
      | Text.strip line == ";" -> do
          sessionWrite session Plain ";\n"
          guarded session (follow session query more)
      | otherwise -> do
          abandon session
          if Text.null (Text.strip line) then pure Ready else submit session line
    Idle
      | Text.null (Text.strip line) -> pure Ready
      | Text.strip line == ";" -> say session Bad "error: there is no search to go on with" >> pure Ready
    Idle -> input [line]
    Pending before _ -> input (line : before)
  where
    input pending = do
      count <- readIORef (sessionInputs session)
      let text = Text.intercalate "\n" (reverse pending)
          source = "input " <> Text.pack (show (count + 1))
          given = case Text.uncons (Text.stripStart text) of
            -- The spaces keep the columns of the messages right.
            Just (',', rest) -> command session source (Text.break (`elem` (" \n" :: String)) rest)
            _ -> ask session Quiet source text
      outcome <- given
      case outcome of
        Left problem | problemIncomplete problem -> writeIORef (sessionState session) (Pending pending problem) >> pure NeedsMore
        _ -> do
          writeIORef (sessionInputs session) (count + 1)
          case outcome of
            Left problem -> writeIORef (sessionState session) Idle >> report session problem >> pure Ready
            Right reply -> pure reply

-- | Forgets an input that is not complete, or the solutions that nobody asked for.
abandon :: Session -> IO ()
abandon session = do
  state <- readIORef (sessionState session)
  case state of
    Choosing _ _ -> sessionWrite session Plain ".\n"
    _ -> pure ()
  writeIORef (sessionState session) Idle

-- | Ends the session. Lines that never made a whole input are an error.
finish :: Session -> IO ()
finish session = do
  state <- readIORef (sessionState session)
  case state of
    Pending _ problem -> modifyIORef' (sessionInputs session) (+ 1) >> report session problem
    _ -> pure ()
  abandon session

report :: Session -> Problem -> IO ()
report session problem = describeProblem (sessionInterpreter session) problem >>= say session Bad

-- Queries --------------------------------------------------------------------------------------------------

ask :: Session -> Tracing -> Text -> Text -> IO (Either Problem Reply)
ask session tracing source text =
  readQuery (sessionInterpreter session) source text >>= traverse (\query -> guarded session (startQuery (sessionInterpreter session) tracing query >>= follow session query))

-- | An interruption and a program that needs too much memory stop the query and not the session.
guarded :: Session -> IO Reply -> IO Reply
guarded session action =
  action `catch` \case
    UserInterrupt -> stop "interrupted"
    StackOverflow -> stop "the query needs too much stack"
    HeapOverflow -> stop "the query needs too much memory"
    other -> throwIO other
  where
    stop message = do
      writeIORef (sessionState session) Idle
      report session (Problem message [] Nothing False)
      pure Ready

-- | Reads a search up to the next solution and shows it.
follow :: Session -> Query -> Search -> IO Reply
follow session query start = do
  writeIORef (sessionState session) Idle
  limit <- readIORef (sessionLimit session)
  let go !steps found = case found of
        Visited visit more
          | steps >= limit -> report session (limitProblem limit visit) >> pure Ready
          | otherwise -> go (steps + 1) more
        Traversed port depth goal more -> do
          say session Remark (portText port depth goal)
          go steps more
        Wrote text more -> do
          unless (Text.null text) (writeIORef (sessionMidLine session) (Text.last text /= '\n'))
          sessionWrite session Plain text
          go steps more
        Solved solution more -> do
          let answer = answerText (queryVariables query) (solutionValues solution)
          if solutionMore solution
            then do
              freshLine session
              sessionWrite session Result answer
              sessionWrite session Plain " "
              writeIORef (sessionState session) (Choosing query more)
              pure MoreSolutions
            else say session Result (stopped answer) >> pure Ready
        Exhausted -> say session Result "false." >> pure Ready
        Halted -> freshLine session >> pure Finished
        Broken problem -> report session problem >> pure Ready
  go (0 :: Int) start

-- | A line of the trace, with the depth of the call in a number and in the margin.
portText :: Port -> Int -> Term -> Text
portText port depth goal =
  Text.pack (show port) <> " " <> Text.justifyRight 2 ' ' (Text.pack (show depth)) <> Text.replicate (min 20 depth) "  " <> quotedTerm turnName goal

-- Commands -------------------------------------------------------------------------------------------------

commandHelp :: [(Text, Text)]
commandHelp =
  [ (",help", "show this list"),
    (",load FILE", "read a program; a file that was read before is replaced"),
    (",add CLAUSES", "add clauses to the program"),
    (",list", "show the program"),
    (",list NAME", "show the clauses of a predicate, also of the library"),
    (",trace QUERY", "run a query and show each call, exit, redo and failure"),
    (",tree QUERY", "draw the resolution tree of a query, with all its solutions"),
    (",limit", "show how many steps a query can take without an answer"),
    (",limit NUMBER", "change it"),
    (",quit", "leave (Ctrl-D and halt. do the same)")
  ]

-- | The largest tree that @,tree@ draws.
treeSize :: Int
treeSize = 200

command :: Session -> Text -> (Text, Text) -> IO (Either Problem Reply)
command session source (name, rest) = case (name, Text.strip rest) of
  ("help", "") -> ready $ do
    say session Plain "Type a query that ends with a full stop. After a solution, ; looks for the next one and Enter stops."
    let width = maximum (map (Text.length . fst) commandHelp)
    forM_ commandHelp (\(left, right) -> say session Plain ("  " <> Text.justifyLeft width ' ' left <> "  " <> right))
  ("load", path) | not (Text.null path) -> ready (loadFile session (Text.unpack path) >>= either (say session Bad) (say session Remark))
  ("add", text) | not (Text.null text) -> do
    added <- addClauses interpreter source padded
    case added of
      Left problem -> pure (Left problem)
      Right (Loaded _ warnings) -> ready (mapM_ (say session Remark) (describeWarnings warnings))
  ("list", "") -> ready $ do
    database <- interpreterDatabase interpreter
    case definedClauses database of
      [] -> say session Remark "the program is empty; ,load FILE reads one and ,add puts a clause in it"
      predicates -> showPredicates predicates
  ("list", wanted) -> ready $ do
    database <- interpreterDatabase interpreter
    let called = [key | key@(Indicator known _) <- defined database ++ libraryNames database, wanted `elem` [known, showIndicator key]]
    case called of
      [] -> say session Bad ("error: the program has no predicate " <> wanted)
      _ -> showPredicates [(key, fromMaybe [] (clausesOf key database)) | key <- nub called]
  ("trace", text) | not (Text.null text) -> ask session Traced source padded
  ("tree", text) | not (Text.null text) -> do
    found <- readQuery interpreter source padded
    case found of
      Left problem -> pure (Left problem)
      Right query ->
        Right
          <$> guarded
            session
            ( do
                start <- startQuery interpreter Quiet query
                forM_ (resolutionTree treeSize (queryVariables query) start) (mapM_ (say session Result) . drawTree)
                pure Ready
            )
  ("limit", "") -> ready (readIORef (sessionLimit session) >>= \limit -> say session Plain (countText limit <> " steps"))
  ("limit", text) | Just limit <- readMaybe (filter (/= ',') (Text.unpack text)), limit > 0 -> ready (writeIORef (sessionLimit session) limit)
  ("quit", "") -> pure (Right Finished)
  _ -> ready . say session Bad $ case [form | (form, _) <- commandHelp, Text.takeWhile (/= ' ') form == "," <> name] of
    [] -> "error: there is no command ," <> name <> "; ,help lists them"
    forms -> "error: this command is written " <> Text.intercalate " or " forms
  where
    interpreter = sessionInterpreter session
    ready action = action >> writeIORef (sessionState session) Idle >> pure (Right Ready)
    -- The name of the command becomes spaces, so that the columns of a problem are the ones of the line.
    padded = Text.replicate (Text.length name + 1) " " <> rest
    -- With an empty line between two predicates.
    showPredicates = say session Result . Text.intercalate "\n\n" . map predicateText
    predicateText (key, []) = ":- dynamic " <> showIndicator key <> "."
    predicateText (_, clauses) = Text.intercalate "\n" (map clauseText clauses)

-- | Reads a program from a file. The result is a line for the person, good or bad.
loadFile :: Session -> FilePath -> IO (Either Text Text)
loadFile session path = do
  contents <- readSource path
  case contents of
    Left message -> pure (Left ("error: " <> message))
    Right text -> do
      loaded <- loadText (sessionInterpreter session) (Text.pack path) text
      case loaded of
        Left problem -> Left <$> describeProblem (sessionInterpreter session) problem
        Right (Loaded count warnings) ->
          pure (Right (Text.intercalate "\n" (describeWarnings warnings ++ [countText count <> (if count == 1 then " clause from " else " clauses from ") <> Text.pack path])))

-- | A clause as a person writes it, with a goal per line.
clauseText :: Clause -> Text
clauseText clause = case clauseBody clause of
  Atom "true" -> stopped (shown (clauseHead clause))
  body -> stopped (shown (clauseHead clause) <> " :-\n    " <> Text.intercalate ",\n    " (map goalText (goals body)))
  where
    shown = quotedTerm variableName
    goalText goal = case goal of
      Compound operator [_, _] | operator `elem` [";", "->"] -> "(" <> shown goal <> ")"
      _ -> shown goal
    goals term = case term of
      Compound "," [left, right] -> left : goals right
      _ -> [term]
