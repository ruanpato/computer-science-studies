module Main (main) where

import Control.Exception (AsyncException (..), catch, throwIO)
import Control.Monad (forM_, unless, void, when)
import Data.IORef
import Data.Text (Text)
import Data.Text qualified as Text
import Data.Text.IO qualified as Text
import Prolog.Answer (answerText)
import Prolog.Interpreter
import Prolog.Machine
import Prolog.Problem (Problem (..))
import Prolog.Session
import Prolog.Source (readSource)
import Prolog.Transcript
import Prolog.Tree
import Repl (interactive, piped)
import System.Environment (getArgs, lookupEnv)
import System.Exit
import System.IO
import Terminal
import Text.Read (readMaybe)

data Options = Options
  { optionAction :: Action,
    optionFiles :: [FilePath],
    optionMost :: Maybe Int,
    optionLimit :: Int,
    optionColour :: Bool,
    optionHistory :: Maybe FilePath
  }

data Action = Help | Session | Goal Text | Draw Text | Play [FilePath] | Record [FilePath]

usage :: [Text]
usage =
  [ "A small Prolog.",
    "",
    "  prolog [FILE...]             read the programs and start a session; ,help lists its commands",
    "  prolog -g QUERY [FILE...]    print every solution of a query, one per line",
    "  prolog --tree QUERY [FILE...]  print the resolution tree of a query as a Mermaid diagram",
    "  prolog --play FILE...        play recorded sessions and check their answers",
    "  prolog --record FILE...      write the answers of now in recorded sessions",
    "",
    "  --first NUMBER               with -g, stop after this many solutions",
    "  --limit NUMBER               how many steps a query can take without an answer (" <> countText defaultLimit <> ")",
    "  --history FILE               keep the lines typed in the session in FILE",
    "  --no-color                   no colours; the NO_COLOR variable does the same",
    "  --help                       show this text",
    "",
    "With -g the exit status is 0 when there is a solution, 1 when there is none and 2 after an error."
  ]

parseOptions :: Options -> [String] -> Either Text Options
parseOptions options arguments = case arguments of
  [] -> Right options
  flag : rest
    | flag `elem` ["--help", "-h"] -> Right options {optionAction = Help}
    | flag == "--no-color" -> parseOptions options {optionColour = False} rest
  "--history" : path : rest -> parseOptions options {optionHistory = Just path} rest
  "-g" : text : rest -> parseOptions options {optionAction = Goal (Text.pack text)} rest
  "--tree" : text : rest -> parseOptions options {optionAction = Draw (Text.pack text)} rest
  "--first" : text : rest | Just most <- positive text -> parseOptions options {optionMost = Just most} rest
  "--limit" : text : rest | Just limit <- positive text -> parseOptions options {optionLimit = limit} rest
  flag : _ : _ | flag `elem` ["--first", "--limit"] -> Left (Text.pack flag <> " needs a number above zero after it")
  "--play" : paths@(_ : _) -> Right options {optionAction = Play paths}
  "--record" : paths@(_ : _) -> Right options {optionAction = Record paths}
  [flag] | flag `elem` ["-g", "--tree", "--first", "--limit", "--play", "--record", "--history"] -> Left (Text.pack flag <> " needs something after it")
  flag@('-' : _) : _ -> Left ("there is no option " <> Text.pack flag)
  path : rest -> parseOptions options {optionFiles = optionFiles options ++ [path]} rest
  where
    positive text = case readMaybe text of
      Just number | number > 0 -> Just number
      _ -> Nothing

main :: IO ()
main = do
  -- Programs can print any character, also where the locale of the system cannot.
  mapM_ (`hSetEncoding` utf8) [stdin, stdout, stderr]
  noColour <- maybe False (not . null) <$> lookupEnv "NO_COLOR"
  arguments <- getArgs
  case parseOptions (Options Session [] Nothing defaultLimit (not noColour) Nothing) arguments of
    Left message -> do
      Text.hPutStrLn stderr ("error: " <> message <> "; prolog --help lists the options")
      exitWith (ExitFailure 2)
    Right options -> do
      colourOut <- (&& optionColour options) <$> hIsTerminalDevice stdout
      colourErr <- (&& optionColour options) <$> hIsTerminalDevice stderr
      case optionAction options of
        Help -> Text.putStr (Text.unlines usage)
        Goal text -> solve colourErr options text
        Draw text -> draw colourErr options text
        Play paths -> mapM_ (play colourOut) paths
        Record paths -> forM_ paths $ \path -> do
          steps <- parseTranscript <$> contentsOf path
          recordTranscript steps >>= Text.writeFile path . renderTranscript
        Session -> do
          person <- hIsTerminalDevice stdin
          let prepare session = do
                when (optionLimit options /= defaultLimit) $ void (submit session (",limit " <> Text.pack (show (optionLimit options))))
                forM_ (optionFiles options) $ \path -> do
                  outcome <- loadFile session path
                  hFlush stdout
                  case outcome of
                    Left message -> Text.hPutStrLn stderr (paint colourErr Bad message) >> exitWith (ExitFailure 2)
                    Right message -> when person (Text.putStrLn (paint colourOut Remark message))
          if person then interactive colourOut (optionHistory options) prepare else piped colourOut prepare

-- | Reads the programs and the query. A problem ends the program.
prepared :: Bool -> Options -> Text -> IO (Interpreter, Query, Search)
prepared colour options text = do
  interpreter <- newInterpreter
  forM_ (optionFiles options) $ \path -> do
    contents <- contentsOf path
    loadText interpreter (Text.pack path) contents >>= \case
      Left problem -> stop colour interpreter problem
      Right (Loaded _ warnings) -> mapM_ (Text.hPutStrLn stderr . paint colour Remark) (describeWarnings warnings)
  let ended = if "." `Text.isSuffixOf` Text.stripEnd text then text else text <> " ."
  query <- readQuery interpreter "the query" ended >>= either (stop colour interpreter) pure
  search' <- startQuery interpreter Quiet query
  pure (interpreter, query, search')

solve :: Bool -> Options -> Text -> IO ()
solve colour options text = do
  (interpreter, query, start) <- prepared colour options text
  let go !steps !found search' = case search' of
        _ | Just found == optionMost options -> pure ()
        Visited visit more
          | steps >= optionLimit options -> stop colour interpreter (limitProblem (optionLimit options) visit)
          | otherwise -> go (steps + 1) found more
        Traversed _ _ _ more -> go steps found more
        Wrote output more -> Text.putStr output >> go steps found more
        Solved solution more -> do
          Text.putStrLn (Text.replace "\n" " " (answerText (queryVariables query) (solutionValues solution)))
          go (0 :: Int) (found + 1) more
        Exhausted -> when (found == 0) (exitWith (ExitFailure 1))
        Halted -> pure ()
        Broken problem -> stop colour interpreter problem
  go 0 0 start `catch` \case
    HeapOverflow -> stop colour interpreter (Problem "the query needs too much memory" [] Nothing False)
    StackOverflow -> stop colour interpreter (Problem "the query needs too much stack" [] Nothing False)
    other -> throwIO other

draw :: Bool -> Options -> Text -> IO ()
draw colour options text = do
  (_, query, start) <- prepared colour options text
  forM_ (resolutionTree 200 (queryVariables query) start) (Text.putStr . Text.unlines . mermaidTree)

stop :: Bool -> Interpreter -> Problem -> IO a
stop colour interpreter problem = do
  hFlush stdout
  describeProblem interpreter problem >>= Text.hPutStrLn stderr . paint colour Bad
  exitWith (ExitFailure 2)

-- | The text of a file. A file that cannot be read ends the program.
contentsOf :: FilePath -> IO Text
contentsOf path = readSource path >>= either complain pure
  where
    complain message = do
      Text.hPutStrLn stderr ("error: " <> message)
      exitWith (ExitFailure 2)

-- | Shows a recorded session as it happens. An answer that is not the recorded one ends the program with an
-- error.
play :: Bool -> FilePath -> IO ()
play colour path = do
  steps <- parseTranscript <$> contentsOf path
  when (null [() | Exchange _ _ <- steps]) $ do
    Text.hPutStrLn stderr ("error: " <> Text.pack path <> " has no recorded input")
    exitWith (ExitFailure 1)
  answered <- newIORef False
  outcome <- playTranscript (display answered) steps
  case outcome of
    AsRecorded -> Text.putStrLn ("\n" <> Text.pack (show (length [() | Exchange _ _ <- steps])) <> " inputs, all with the recorded answers.")
    Different _ expected _ -> do
      hFlush stdout
      Text.hPutStrLn stderr (paint colour Bad "error: that is not the recorded answer, which is")
      unless (null expected) (Text.hPutStr stderr (Text.unlines (map ("  " <>) expected)))
      exitWith (ExitFailure 1)
  where
    -- An empty line goes between an answer and the next comment.
    display answered (Comment text) _ = do
      after <- readIORef answered
      when after (Text.putStrLn "")
      writeIORef answered False
      Text.putStrLn (paint colour Remark text)
    display answered (Exchange input _) parts = do
      writeIORef answered True
      forM_ (zip (mainPrompt : repeat morePrompt) input) $ \(prompt, line) ->
        Text.putStrLn (paint colour Prompt prompt <> line)
      forM_ parts $ \(tone, text) -> Text.putStr (paint colour tone text)
