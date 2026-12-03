-- | The session at the terminal, with line editing, history and completion, and the one that reads lines
-- from a pipe.
module Repl
  ( interactive,
    piped,
  )
where

import Control.Exception (bracket)
import Control.Monad (unless)
import Control.Monad.IO.Class (liftIO)
import Data.List (isPrefixOf, nub)
import Data.Text (Text)
import Data.Text qualified as Text
import Data.Text.IO qualified as Text
import Prolog.Interpreter (interpreterDatabase)
import Prolog.Machine (predicateNames)
import Prolog.Operators (isNameCharacter)
import Prolog.Session
import Prolog.Term (Indicator (..))
import System.Console.Haskeline
import System.IO
import System.IO.Error (catchIOError)
import Terminal (paint)

-- | Reads lines with the keys of readline, and a single key after a solution. Ctrl-C drops what is being typed or stops
-- the query that runs, and Ctrl-D leaves.
interactive :: Bool -> Maybe FilePath -> (Session -> IO ()) -> IO ()
interactive colour history prepare = do
  session <- newSession (write colour)
  prepare session
  Text.putStrLn "A small Prolog. Type a query that ends with a full stop, ,help for the commands or ,quit to leave."
  hFlush stdout
  let settings = Settings {complete = completeWord Nothing wordBreaks (completions session), historyFile = history, autoAddHistory = True}
      loop prompt = do
        line <- interruptible (maybe EndOfInput Line <$> getInputLine (shown prompt))
        case line of
          EndOfInput -> liftIO (finish session)
          Interrupted -> liftIO (abandon session) >> loop mainPrompt
          Line text -> liftIO (answer session (Text.pack text)) >>= continue
      continue reply = case reply of
        Ready -> loop mainPrompt
        NeedsMore -> loop morePrompt
        MoreSolutions -> do
          key <- interruptible (Line . pure <$> liftIO pressedKey)
          liftIO (answer session (if key `elem` map Line [";", " ", "n", "\t"] then ";" else "")) >>= continue
        Finished -> pure ()
  runInputT settings (loop mainPrompt)
  where
    interruptible = handleInterrupt (pure Interrupted) . withInterrupt
    -- The \STX after each escape tells haskeline that the text before it takes no column.
    shown prompt
      | colour = "\ESC[1;34m\STX" ++ Text.unpack prompt ++ "\ESC[0m\STX"
      | otherwise = Text.unpack prompt
    wordBreaks = filter (not . isNameCharacter) ['\0' .. '\DEL']

data Line = EndOfInput | Interrupted | Line String
  deriving (Eq)

-- | One key, without waiting for Enter. The one of haskeline takes no Enter, which is the key that stops.
pressedKey :: IO Char
pressedKey = bracket ((,) <$> hGetBuffering stdin <*> hGetEcho stdin) restore $ \_ -> do
  hSetEcho stdin False
  hSetBuffering stdin NoBuffering
  getChar `catchIOError` const (pure '\EOT')
  where
    restore (buffering, echo) = hSetBuffering stdin buffering >> hSetEcho stdin echo

write :: Bool -> Tone -> Text -> IO ()
write colour tone text = Text.putStr (paint colour tone text)

answer :: Session -> Text -> IO Reply
answer session line = submit session line <* hFlush stdout

-- | The names of the predicates that start with what was typed.
completions :: Session -> String -> IO [Completion]
completions session start = do
  names <- predicateNames <$> interpreterDatabase (sessionInterpreter session)
  pure (map unfinished (nub (filter (start `isPrefixOf`) [Text.unpack name | Indicator name _ <- names])))
  where
    -- Without a space after the name, because the parenthesis of the arguments has to touch it.
    unfinished name = (simpleCompletion name) {isFinished = False}

-- | Answers the lines of a pipe, with no prompt, until the end, @halt.@ or @,quit@.
piped :: Bool -> (Session -> IO ()) -> IO ()
piped colour prepare = do
  hSetBuffering stdout LineBuffering
  session <- newSession (write colour)
  prepare session
  let loop = do
        end <- isEOF
        if end
          then finish session
          else do
            reply <- Text.getLine >>= answer session
            unless (reply == Finished) loop
  loop
