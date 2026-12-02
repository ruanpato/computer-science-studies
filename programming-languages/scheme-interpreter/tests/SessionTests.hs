-- | The recorded sessions: each file plays from start to end and has to give the recorded answers.
module SessionTests (sessionTests) where

import Check
import Data.List (isSuffixOf, sort)
import Data.Text (Text)
import Data.Text qualified as Text
import Scheme.Source (readSource)
import Scheme.Transcript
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
    "../notes/evaluation-scope-and-closures.md",
    "../notes/evaluation-scope-and-closures.pt-BR.md"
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
    equal "only the sessions of a Markdown file count" (parseTranscript "# Title\n\n```text\n> 1\n1\n```\n\nText.\n") [Exchange ["1"] ["1"]],
    check "a wrong answer is noticed" $ do
      outcome <- playTranscript (\_ _ -> pure ()) [Exchange ["(+ 1 1)"] ["3"]]
      pure (if outcome == Different ["(+ 1 1)"] ["3"] ["2"] then Passed else Failed [show outcome])
  ]
  where
    example :: Text
    example = ";; First.\n> (list 1\n.   2)\n(1 2)\n\n;; Second.\n> 3\n3\n"
    steps = [Comment "First.", Exchange ["(list 1", "  2)"] ["(1 2)"], Comment "Second.", Exchange ["3"] ["3"]]
