-- | The session at the terminal, with line editing, history and completion, and the one that reads lines
-- from a pipe.
module Repl
  ( interactive,
    piped,
  )
where

import Control.Monad (unless)
import Control.Monad.IO.Class (liftIO)
import Data.List (isPrefixOf)
import Data.Map.Strict qualified as Map
import Data.Text (Text)
import Data.Text qualified as Text
import Data.Text.IO qualified as Text
import Scheme.Datum (isSymbolCharacter)
import Scheme.Expander (keywords)
import Scheme.Interpreter (globalNames)
import Scheme.Session
import System.Console.Haskeline
import System.IO
import Terminal (paint)

-- | Reads lines with the keys of readline. Ctrl-C drops the form that is being typed or stops the program
-- that runs, and Ctrl-D leaves.
interactive :: Bool -> Maybe FilePath -> IO ()
interactive colour history = do
  session <- newSession (write colour)
  Text.putStrLn "A subset of Scheme. Type an expression, ,help for the commands or ,quit to leave."
  hFlush stdout
  let settings = Settings {complete = completeWord Nothing wordBreaks (completions session), historyFile = history, autoAddHistory = True}
      loop prompt = do
        line <- handleInterrupt (pure Interrupted) (withInterrupt (maybe EndOfInput Line <$> getInputLine (shown prompt)))
        case line of
          EndOfInput -> liftIO (finish session)
          Interrupted -> liftIO (abandon session) >> loop mainPrompt
          Line text -> do
            reply <- liftIO (submit session (Text.pack text))
            liftIO (hFlush stdout)
            case reply of
              Ready -> loop mainPrompt
              NeedsMore -> loop morePrompt
              Finished -> pure ()
  runInputT settings (loop mainPrompt)
  where
    -- The \STX after each escape tells haskeline that the text before it takes no column.
    shown prompt
      | colour = "\ESC[1;34m\STX" ++ Text.unpack prompt ++ "\ESC[0m\STX"
      | otherwise = Text.unpack prompt
    wordBreaks = filter (not . isSymbolCharacter) ['\0' .. '\DEL']

data Line = EndOfInput | Interrupted | Line String

write :: Bool -> Tone -> Text -> IO ()
write colour tone text = Text.putStr (paint colour tone text)

-- | The keywords and the global names that start with what was typed.
completions :: Session -> String -> IO [Completion]
completions session start = do
  names <- globalNames (sessionInterpreter session)
  pure (map simpleCompletion (filter (start `isPrefixOf`) (map Text.unpack (Map.keys keywords ++ names))))

-- | Answers the lines of a pipe, with no prompt, until the end or @,quit@.
piped :: Bool -> IO ()
piped colour = do
  hSetBuffering stdout LineBuffering
  session <- newSession (write colour)
  let loop = do
        end <- isEOF
        if end
          then finish session
          else do
            reply <- Text.getLine >>= submit session
            hFlush stdout
            unless (reply == Finished) loop
  loop
