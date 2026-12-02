-- | A session that takes one line at a time: the same one for a person at the terminal, for a file piped in
-- and for a recorded transcript. It waits for the lines that complete a form, prints the value of each form
-- and goes on after an error.
module Scheme.Session
  ( Session,
    Tone (..),
    newSession,
    sessionInterpreter,
    Reply (..),
    submit,
    abandon,
    finish,
    mainPrompt,
    morePrompt,
    commandHelp,
  )
where

import Control.Monad (forM_, unless, when)
import Data.IORef
import Data.Map.Strict qualified as Map
import Data.Text (Text)
import Data.Text qualified as Text
import Scheme.Expander (unexpand)
import Scheme.Interpreter
import Scheme.Printer
import Scheme.Source (readSource)
import Scheme.Types

-- | What a text of the session is, so that the terminal can colour it.
data Tone = Plain | Prompt | Result | Bad | Remark
  deriving (Eq, Show)

data Session = Session
  { sessionInterpreter :: Interpreter,
    -- | The lines of a form that is not complete yet, the last one first.
    sessionPending :: IORef [Text],
    -- | How many inputs there were, to name them in the messages.
    sessionInputs :: IORef Int,
    -- | Whether the program left the cursor in the middle of a line.
    sessionMidLine :: IORef Bool,
    sessionWrite :: Tone -> Text -> IO ()
  }

-- | What the session does after a line.
data Reply = Ready | NeedsMore | Finished
  deriving (Eq, Show)

mainPrompt, morePrompt :: Text
mainPrompt = "> "
morePrompt = ". "

newSession :: (Tone -> Text -> IO ()) -> IO Session
newSession write = do
  midLine <- newIORef False
  interpreter <- newInterpreter $ \text -> do
    unless (Text.null text) (writeIORef midLine (Text.last text /= '\n'))
    write Plain text
  pending <- newIORef []
  inputs <- newIORef 0
  pure (Session interpreter pending inputs midLine write)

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

-- | Takes a line. When the line and the ones before it make whole forms, runs them; a line that starts with a
-- comma and a name is a command.
submit :: Session -> Text -> IO Reply
submit session line = do
  pending <- readIORef (sessionPending session)
  case Text.uncons (Text.strip line) of
    Just (',', command) | null pending -> obey session (Text.breakOn " " command)
    _ -> run session (line : pending)

run :: Session -> [Text] -> IO Reply
run session pending = do
  source <- inputName session
  problem <- runText (sessionInterpreter session) source (Text.intercalate "\n" (reverse pending)) (showValue session)
  case problem of
    Just found | problemIncomplete found -> do
      writeIORef (sessionPending session) pending
      pure NeedsMore
    _ -> do
      unless (Text.null (Text.strip (Text.concat pending))) (modifyIORef' (sessionInputs session) (+ 1))
      writeIORef (sessionPending session) []
      mapM_ (report session) problem
      freshLine session
      pure Ready

inputName :: Session -> IO Text
inputName session = do
  count <- readIORef (sessionInputs session)
  pure ("input " <> Text.pack (show (count + 1)))

showValue :: Session -> Value -> IO ()
showValue _ Unspecified = pure ()
showValue session value = say session Result (written value)

report :: Session -> Problem -> IO ()
report session problem = describeProblem (sessionInterpreter session) problem >>= say session Bad

-- | Forgets the lines of a form that is not complete.
abandon :: Session -> IO ()
abandon session = writeIORef (sessionPending session) []

-- | Ends the session. Lines that never made a whole form are an error.
finish :: Session -> IO ()
finish session = do
  pending <- readIORef (sessionPending session)
  unless (null pending) $ do
    source <- inputName session
    runText (sessionInterpreter session) source (Text.intercalate "\n" (reverse pending)) (const (pure ()))
      >>= mapM_ (report session)
  abandon session

-- Commands ------------------------------------------------------------------------------------------------

commandHelp :: [(Text, Text)]
commandHelp =
  [ (",help", "show this list"),
    (",env", "list the names that you defined, with their values"),
    (",env NAME", "show the frames that the procedure NAME closes over"),
    (",expand FORM", "show the core form that FORM becomes, without running it"),
    (",load FILE", "run a file in this session"),
    (",quit", "leave (Ctrl-D does the same)")
  ]

obey :: Session -> (Text, Text) -> IO Reply
obey session (command, rest) = case (command, Text.strip rest) of
  ("help", "") -> do
    say session Plain "Type an expression to see its value. A form can take several lines."
    table session commandHelp
    pure Ready
  ("env", "") -> do
    definitions <- userDefinitions interpreter
    if null definitions
      then say session Remark "nothing is defined yet besides the library"
      else table session [(name, shortened value) | (name, value) <- definitions]
    pure Ready
  ("env", name) -> do
    globalValue interpreter name >>= maybe (say session Bad ("error: " <> name <> " is not defined")) (frames name)
    pure Ready
  ("expand", text) | not (Text.null text) -> do
    result <- expandText interpreter "the form" text
    case result of
      Left problem -> report session problem
      Right forms -> mapM_ (say session Result . Text.pack . printDatum Write) forms
    pure Ready
  ("load", path) | not (Text.null path) -> do
    contents <- readSource (Text.unpack path)
    case contents of
      Left message -> say session Bad ("error: " <> message)
      Right text -> runText interpreter path text (const (pure ())) >>= mapM_ (report session)
    freshLine session
    pure Ready
  ("quit", "") -> pure Finished
  _ -> do
    say session Bad ("error: there is no command ," <> Text.strip (command <> rest) <> "; ,help lists them")
    pure Ready
  where
    interpreter = sessionInterpreter session
    frames name value = case value of
      Closure _ lambda environment -> do
        say session Result (written value)
        say session Remark ("  code: " <> Text.pack (printDatum Write (unexpand (Function lambda))))
        showFrames (1 :: Int) environment
      _ -> say session Remark (name <> " is " <> shortened value <> ", which closes over no frame")
    showFrames index environment = case environment of
      Global _ -> say session Remark ("  frame " <> shown index <> ": the global names")
      Local frame outer -> do
        entries <- mapM (\(name, cell) -> (\value -> name <> " = " <> shortened value) <$> readIORef cell) (Map.toList frame)
        say session Remark ("  frame " <> shown index <> ": " <> if null entries then "no names" else Text.intercalate ", " entries)
        showFrames (index + 1) outer
    shown = Text.pack . show

-- | Two aligned columns.
table :: Session -> [(Text, Text)] -> IO ()
table session rows = forM_ rows $ \(left, right) ->
  say session Plain ("  " <> Text.justifyLeft width ' ' left <> "  " <> right)
  where
    width = maximum (0 : map (Text.length . fst) rows)
