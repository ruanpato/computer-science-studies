-- | The recorded sessions: each file plays from start to end and has to give the recorded answers.
module SessionTests (sessionTests) where

import Check
import Data.List (isSuffixOf, sort)
import Data.Text (Text)
import Data.Text qualified as Text
import Prolog.Source (readSource)
import Prolog.Transcript
import System.Directory (listDirectory)

sessionTests :: IO [Group]
sessionTests = do
  files <- filter (".session" `isSuffixOf`) . sort <$> listDirectory "tests/sessions"
  sessions <- mapM (\file -> played file ("tests/sessions/" ++ file)) files
  demo <- played "the demonstration" "demo/tour.session"
  documents <- mapM (\path -> played (path ++ ": its examples") path) documentation
  pure
    [ Group "Recorded sessions" (sessions ++ [demo]),
      Group "The sessions in the documentation" documents,
      Group "Transcripts" transcripts
    ]

documentation :: [FilePath]
documentation =
  [ "README.md",
    "README.pt-BR.md",
    "../notes/unification-and-resolution.md",
    "../notes/unification-and-resolution.pt-BR.md"
  ]

-- | The check of a file, named after its first sentence when it has one.
played :: String -> FilePath -> IO Check
played title path = do
  contents <- readSource path
  let steps = either (const []) parseTranscript contents
      name = case steps of
        Comment sentence : _ -> title ++ ": " ++ Text.unpack sentence
        _ -> title
  pure $ check name $ case [() | Exchange _ _ <- steps] of
    [] -> pure (Failed [path ++ " has no recorded input"])
    _ -> explained <$> playTranscript (\_ _ -> pure ()) steps
  where
    explained AsRecorded = Passed
    explained (Different input expected actual) =
      Failed (block "input" input ++ block "recorded" expected ++ block "answer" actual)
    block label items = (label ++ ":") : map (("  " ++) . Text.unpack) items

transcripts :: [Check]
transcripts =
  [ equal "a transcript has comments, inputs of several lines and answers" (parseTranscript example) steps,
    equal "writing the steps gives the same file" (renderTranscript steps) example,
    check "each ; in the recorded answer asks for one more solution, and no more" $ do
      again <- recordTranscript steps
      pure (if again == steps then Passed else Failed [show again]),
    equal "only the sessions of a Markdown file count" (parseTranscript "# Title\n\n```text\n?- true.\ntrue.\n```\n\nText.\n") [Exchange ["true."] ["true."]],
    check "a wrong answer is noticed" $ do
      outcome <- playTranscript (\_ _ -> pure ()) [Exchange ["X = a."] ["X = b."]]
      pure (if outcome == Different ["X = a."] ["X = b."] ["X = a."] then Passed else Failed [show outcome])
  ]
  where
    example :: Text
    example = "%% First.\n?- member(X, [a, b,\n|            c]).\nX = a ;\nX = b .\n\n%% Second.\n?- fail.\nfalse.\n"
    steps = [Comment "First.", Exchange ["member(X, [a, b,", "          c])."] ["X = a ;", "X = b ."], Comment "Second.", Exchange ["fail."] ["false."]]
