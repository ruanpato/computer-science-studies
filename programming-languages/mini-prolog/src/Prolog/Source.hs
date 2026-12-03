-- | Reads the files that hold programs and transcripts.
module Prolog.Source (readSource) where

import Data.ByteString qualified as ByteString
import Data.Text (Text)
import Data.Text qualified as Text
import Data.Text.Encoding (decodeUtf8Lenient)
import System.IO.Error (ioeGetErrorString, tryIOError)

-- | The text of a file in UTF-8, whatever the locale of the system is, or a message that says why it cannot
-- be read.
readSource :: FilePath -> IO (Either Text Text)
readSource path = do
  contents <- tryIOError (ByteString.readFile path)
  pure $ case contents of
    Right bytes -> Right (decodeUtf8Lenient bytes)
    Left err -> Left ("cannot read " <> Text.pack path <> ": " <> Text.pack (ioeGetErrorString err))
