-- | Recorded sessions: text files with what a person typed and what the session answered. Playing one runs
-- the inputs again and compares the answers, so a transcript is an explanation and a test at once.
--
-- > ;; A sentence for the reader.
-- > > (define (double n)
-- > .   (* 2 n))
-- > > (double 21)
-- > 42
--
-- Every other line is skipped, so a Markdown file with sessions in its code blocks is a transcript too.
module Scheme.Transcript
  ( Step (..),
    parseTranscript,
    renderTranscript,
    Outcome (..),
    playTranscript,
    recordTranscript,
  )
where

import Data.IORef
import Data.Text (Text)
import Data.Text qualified as Text
import Scheme.Session

data Step
  = Comment Text
  | -- | The lines of an input and the lines that the session should answer.
    Exchange [Text] [Text]
  deriving (Eq, Show)

parseTranscript :: Text -> [Step]
parseTranscript = go . Text.lines . Text.replace "\r\n" "\n"
  where
    go [] = []
    go (line : rest)
      | Just comment <- Text.stripPrefix ";;" line = Comment (Text.strip comment) : go rest
      | Just input <- Text.stripPrefix mainPrompt line =
          let (continued, afterInput) = spanJust (Text.stripPrefix morePrompt) rest
              (answer, others) = break endsAnswer afterInput
           in Exchange (input : continued) (withoutBlankEnd answer) : go others
      | otherwise = go rest
    endsAnswer line = any (`Text.isPrefixOf` line) [";;", mainPrompt, "```"]
    spanJust convert items = case items of
      item : rest
        | Just value <- convert item ->
            let (values, others) = spanJust convert rest in (value : values, others)
      _ -> ([], items)

-- | The text of the steps, with an empty line before a comment that comes after an answer.
renderTranscript :: [Step] -> Text
renderTranscript steps = Text.unlines (concat (zipWith render (Comment "" : steps) steps))
  where
    render (Exchange _ _) (Comment text) = ["", Text.stripEnd (";; " <> text)]
    render _ (Comment text) = [Text.stripEnd (";; " <> text)]
    render _ (Exchange input answer) = zipWith (<>) (mainPrompt : repeat morePrompt) input ++ answer

data Outcome
  = AsRecorded
  | -- | The input of the exchange that went another way, the answer in the file and the answer now.
    Different [Text] [Text] [Text]
  deriving (Eq, Show)

-- | Plays the steps in a new session. The action shows each step and what the session answered, with the
-- tone of each part. The play stops at the first answer that is not the recorded one.
playTranscript :: (Step -> [(Tone, Text)] -> IO ()) -> [Step] -> IO Outcome
playTranscript display steps = do
  answer <- newPlayer
  let go [] = pure AsRecorded
      go (step@(Comment _) : rest) = display step [] >> go rest
      go (step@(Exchange input expected) : rest) = do
        parts <- answer input
        display step parts
        let actual = answerLines parts
        if actual == expected then go rest else pure (Different input expected actual)
  go steps

-- | The same steps with the answers that the session gives now.
recordTranscript :: [Step] -> IO [Step]
recordTranscript steps = do
  answer <- newPlayer
  let record (Exchange input _) = Exchange input . answerLines <$> answer input
      record comment = pure comment
  mapM record steps

-- | A new session, as a function from the lines of an input to its answer.
newPlayer :: IO ([Text] -> IO [(Tone, Text)])
newPlayer = do
  parts <- newIORef []
  session <- newSession (\tone text -> modifyIORef' parts ((tone, text) :))
  pure $ \input -> do
    writeIORef parts []
    mapM_ (submit session) input
    finish session
    reverse <$> readIORef parts

answerLines :: [(Tone, Text)] -> [Text]
answerLines = withoutBlankEnd . Text.lines . Text.concat . map snd

-- | Spaces at the end of a line and empty lines at the end of an answer do not count.
withoutBlankEnd :: [Text] -> [Text]
withoutBlankEnd = reverse . dropWhile Text.null . reverse . map Text.stripEnd
