module Main (main) where

import Control.Exception (handle)
import Control.Monad (forM_, unless, when)
import Data.IORef
import Data.Text (Text)
import Data.Text qualified as Text
import Data.Text.IO qualified as Text
import Repl (interactive, piped)
import Scheme.Interpreter
import Scheme.Session (Tone (..), mainPrompt, morePrompt)
import Scheme.Source (readSource)
import Scheme.Transcript
import Scheme.Types (ExitRequest (..), Value (..), written)
import System.Environment (getArgs, lookupEnv)
import System.Exit
import System.IO
import Terminal

data Options = Options
  { optionAction :: Action,
    optionColour :: Bool,
    optionHistory :: Maybe FilePath
  }

data Action = Help | Session | Expression Text | Files [FilePath] | Play [FilePath] | Record [FilePath]

usage :: [Text]
usage =
  [ "An interpreter for a subset of Scheme.",
    "",
    "  scheme                    start a session; ,help lists its commands",
    "  scheme FILE...            run the files in order, in one environment",
    "  scheme -e EXPRESSION      print the values of one or more expressions",
    "  scheme --play FILE...     play recorded sessions and check their answers",
    "  scheme --record FILE...   write the answers of now in recorded sessions",
    "",
    "  --history FILE            keep the lines typed in the session in FILE",
    "  --no-color                no colours; the NO_COLOR variable does the same",
    "  --help                    show this text"
  ]

parseOptions :: Options -> [String] -> Either Text Options
parseOptions options arguments = case arguments of
  [] -> Right options
  flag : rest
    | flag `elem` ["--help", "-h"] -> Right options {optionAction = Help}
    | flag == "--no-color" -> parseOptions options {optionColour = False} rest
  "--history" : path : rest -> parseOptions options {optionHistory = Just path} rest
  "-e" : text : rest -> parseOptions options {optionAction = Expression (Text.pack text)} rest
  "--play" : paths@(_ : _) -> Right options {optionAction = Play paths}
  "--record" : paths@(_ : _) -> Right options {optionAction = Record paths}
  [flag] | flag `elem` ["-e", "--play", "--record", "--history"] -> Left (Text.pack flag <> " needs something after it")
  flag@('-' : _) : _ -> Left ("there is no option " <> Text.pack flag)
  paths -> Right options {optionAction = Files paths}

main :: IO ()
main = handle (\(ExitRequest code) -> hFlush stdout >> exitWith code) $ do
  -- Programs can print any character, also where the locale of the system cannot.
  mapM_ (`hSetEncoding` utf8) [stdin, stdout, stderr]
  noColour <- maybe False (not . null) <$> lookupEnv "NO_COLOR"
  arguments <- getArgs
  case parseOptions (Options Session (not noColour) Nothing) arguments of
    Left message -> do
      Text.hPutStrLn stderr ("error: " <> message <> "; scheme --help lists the options")
      exitWith (ExitFailure 2)
    Right options -> do
      colourOut <- (&& optionColour options) <$> hIsTerminalDevice stdout
      colourErr <- (&& optionColour options) <$> hIsTerminalDevice stderr
      case optionAction options of
        Help -> Text.putStr (Text.unlines usage)
        Expression text -> runOne colourErr "the expression" text $ \value -> case value of
          Unspecified -> pure ()
          _ -> Text.putStrLn (written value)
        Files paths -> runFiles colourErr paths
        Play paths -> mapM_ (play colourOut) paths
        Record paths -> forM_ paths $ \path -> do
          steps <- parseTranscript <$> contentsOf path
          recordTranscript steps >>= Text.writeFile path . renderTranscript
        Session -> do
          person <- hIsTerminalDevice stdin
          if person then interactive colourOut (optionHistory options) else piped colourOut

runOne :: Bool -> Text -> Text -> (Value -> IO ()) -> IO ()
runOne colour source text onValue = do
  interpreter <- newInterpreter Text.putStr
  runText interpreter source text onValue >>= mapM_ (stop colour interpreter)

runFiles :: Bool -> [FilePath] -> IO ()
runFiles colour paths = do
  interpreter <- newInterpreter Text.putStr
  forM_ paths $ \path -> do
    text <- contentsOf path
    runText interpreter (Text.pack path) text (const (pure ())) >>= mapM_ (stop colour interpreter)

stop :: Bool -> Interpreter -> Problem -> IO ()
stop colour interpreter problem = do
  hFlush stdout
  describeProblem interpreter problem >>= Text.hPutStrLn stderr . paint colour Bad
  exitWith (ExitFailure 1)

-- | The text of a file. A file that cannot be read ends the program.
contentsOf :: FilePath -> IO Text
contentsOf path = readSource path >>= either complain pure
  where
    complain message = do
      Text.hPutStrLn stderr ("error: " <> message)
      exitWith (ExitFailure 1)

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
    display answered (Exchange input _) answer = do
      writeIORef answered True
      forM_ (zip (mainPrompt : repeat morePrompt) input) $ \(prompt, line) ->
        Text.putStrLn (paint colour Prompt prompt <> line)
      forM_ answer $ \(tone, text) -> Text.putStr (paint colour tone text)
