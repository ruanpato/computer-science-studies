{-# LANGUAGE TemplateHaskell #-}

-- | The library in Prolog, as it was when the program was built.
module Prolog.Library (libraryText) where

import Data.ByteString qualified as ByteString
import Data.Text (Text)
import Data.Text qualified as Text
import Data.Text.Encoding (decodeUtf8)
import Language.Haskell.TH.Syntax (addDependentFile, lift, runIO)

libraryText :: Text
libraryText =
  Text.pack
    $( do
         let path = "library/lists.pl"
         addDependentFile path
         contents <- runIO (ByteString.readFile path)
         lift (Text.unpack (decodeUtf8 contents))
     )
