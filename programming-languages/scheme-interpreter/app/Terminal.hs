-- | Colours.
module Terminal (paint) where

import Data.Text (Text)
import Scheme.Session (Tone (..))

-- | The text in the colour of its tone, or as it is when colours are off.
paint :: Bool -> Tone -> Text -> Text
paint colour tone text
  | not colour || text == "" = text
  | otherwise = case tone of
      Plain -> text
      Prompt -> escape "1;34"
      Result -> escape "32"
      Bad -> escape "31"
      Remark -> escape "36"
  where
    escape code = "\ESC[" <> code <> "m" <> text <> "\ESC[0m"
