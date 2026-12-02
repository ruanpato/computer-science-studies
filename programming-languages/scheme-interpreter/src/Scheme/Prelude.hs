{-# LANGUAGE TemplateHaskell #-}

-- | The text of @library\/prelude.scm@, put inside the program when it is compiled, so that the program is a
-- single file that runs from any folder.
module Scheme.Prelude (preludeText) where

import Data.ByteString qualified as ByteString
import Data.Text (Text)
import Data.Text qualified as Text
import Data.Text.Encoding (decodeUtf8)
import Language.Haskell.TH.Syntax (addDependentFile, lift, runIO)

preludeText :: Text
preludeText =
  Text.pack
    $( do
         let path = "library/prelude.scm"
         addDependentFile path
         contents <- runIO (ByteString.readFile path)
         lift (Text.unpack (decodeUtf8 contents))
     )
